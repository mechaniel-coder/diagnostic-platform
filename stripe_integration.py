"""
Stripe payment integration
Handles checkout and webhooks
"""
from fastapi import APIRouter, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel, EmailStr
import stripe
import os
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


# Initialize Stripe (will be set from environment variable)
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")

router = APIRouter(prefix="/stripe", tags=["stripe"])


# Request/Response Models
class CheckoutRequest(BaseModel):
    plan: str  # trial_3d, premium_user, business_admin, etc.
    customer_email: EmailStr
    return_url: str  # Where to redirect after payment


class CheckoutResponse(BaseModel):
    checkout_url: str
    session_id: str


# Stripe Price IDs (create these in Stripe Dashboard)
# Test mode prices for development
STRIPE_PRICES = {
    "trial_1d": None,  # Free 1-day trial
    "trial_3d": None,  # Free 3-day trial
    "premium_user": "price_premium_user_yearly",  # $49/year
    "premium_technician": "price_premium_tech_yearly",  # $99/year
    "business_trial": None,  # Free 14-day business trial
    "business_admin": "price_business_admin_yearly",  # $499/year
    "business_user": "price_business_user_yearly",  # $299/year
    "business_technician": "price_business_tech_yearly",  # $399/year
}


# Plan pricing (in USD)
PLAN_PRICING = {
    "trial_1d": 0,
    "trial_3d": 0,
    "premium_user": 49,
    "premium_technician": 99,
    "business_trial": 0,
    "business_admin": 499,
    "business_user": 299,
    "business_technician": 399,
}


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout_session(request: CheckoutRequest):
    """
    Create Stripe checkout session for payment
    
    Free plans (trial_*) skip checkout and generate license directly
    Paid plans go through Stripe Checkout
    """
    
    # Check if Stripe is configured
    if not stripe.api_key or stripe.api_key == "":
        raise HTTPException(
            status_code=503,
            detail="Payment processing not configured. Contact support."
        )
    
    # Free trial - no Stripe needed
    if PLAN_PRICING.get(request.plan, -1) == 0:
        from ...scripts.generate_license import LicenseGenerator
        
        generator = LicenseGenerator()
        
        # Determine duration based on plan
        duration_days = 1 if request.plan == "trial_1d" else 3
        if request.plan == "business_trial":
            duration_days = 14
        
        license_data = generator.generate_license_key(
            plan=request.plan,
            customer_email=request.customer_email,
            duration_days=duration_days,
            hardware_id=None,
            max_activations=1
        )
        
        # Save license file
        generator.save_license(license_data)
        
        # TODO: Email license to customer (background task)
        # send_license_email.delay(request.customer_email, license_data)
        
        return CheckoutResponse(
            checkout_url=request.return_url,  # Redirect directly
            session_id="free_trial"
        )
    
    # Paid plans - use Stripe
    price_id = STRIPE_PRICES.get(request.plan)
    if not price_id:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown plan: {request.plan}"
        )
    
    try:
        # Get plan price in cents
        plan_price = PLAN_PRICING.get(request.plan, 0)
        price_in_cents = plan_price * 100
        
        # Create Stripe checkout session
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": f"Diagnostic Platform - {request.plan.replace('_', ' ').title()}",
                            "description": f"Annual license for {request.plan.replace('_', ' ').title()} plan"
                        },
                        "unit_amount": price_in_cents,
                        "recurring": {
                            "interval": "year",
                            "interval_count": 1,
                        }
                    },
                    "quantity": 1,
                }
            ],
            mode="subscription",  # Recurring billing
            success_url=f"{request.return_url}?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{request.return_url}?cancelled=true",
            customer_email=request.customer_email,
            metadata={
                "plan": request.plan,
                "customer_email": request.customer_email,
            }
        )
        
        return CheckoutResponse(
            checkout_url=session.url,
            session_id=session.id
        )
    
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/webhook")
async def stripe_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Handle Stripe webhook events
    Must verify webhook signature for security
    """
    
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    if not webhook_secret:
        raise HTTPException(
            status_code=503,
            detail="Webhook secret not configured"
        )
    
    body = await request.body()
    
    # Verify webhook signature
    try:
        event = stripe.Webhook.construct_event(
            body,
            request.headers.get("Stripe-Signature", ""),
            webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle different event types
    event_type = event.get("type", "")
    
    if event_type == "checkout.session.completed":
        session = event["data"]["object"]
        background_tasks.add_task(handle_successful_payment, session)
    
    elif event_type == "customer.subscription.updated":
        subscription = event["data"]["object"]
        background_tasks.add_task(handle_subscription_update, subscription)
    
    elif event_type == "customer.subscription.deleted":
        subscription = event["data"]["object"]
        background_tasks.add_task(handle_subscription_cancelled, subscription)
    
    elif event_type == "invoice.payment_failed":
        invoice = event["data"]["object"]
        background_tasks.add_task(handle_payment_failed, invoice)
    
    return {"status": "received"}


async def handle_successful_payment(session: dict):
    """Generate and email license after successful payment"""
    
    plan = session.get("metadata", {}).get("plan", "")
    customer_email = session.get("metadata", {}).get("customer_email", "")
    stripe_customer_id = session.get("customer", "")
    stripe_subscription_id = session.get("subscription", "")
    
    if not plan or not customer_email:
        print("Error: Missing plan or customer_email in webhook metadata")
        return
    
    # Generate license
    from ...scripts.generate_license import LicenseGenerator
    generator = LicenseGenerator()
    
    license_data = generator.generate_license_key(
        plan=plan,
        customer_email=customer_email,
        duration_days=365,
        hardware_id=None,
        max_activations=-1  # Unlimited for paid plans
    )
    
    # Save license file
    generator.save_license(license_data)
    
    # Save to database
    try:
        from ...database import SessionLocal
        from ...models.license import License
        
        db = SessionLocal()
        license_obj = License(
            license_key=license_data["license_key"],
            plan=plan,
            customer_email=customer_email,
            stripe_customer_id=stripe_customer_id,
            stripe_subscription_id=stripe_subscription_id,
            stripe_payment_intent_id=session.get("payment_intent", ""),
            is_active=True,
            created_at=datetime.now(timezone.utc),
            expires_at=datetime.fromisoformat(license_data["expires_at"])
        )
        db.add(license_obj)
        db.commit()
        db.close()
        
        print(f"[OK] License generated for {customer_email}: {license_data['license_key']}")
    
    except Exception as e:
        print(f"[ERROR] Failed to save license to database: {e}")


async def handle_subscription_update(subscription: dict):
    """Handle subscription changes"""
    customer_id = subscription.get("customer", "")
    subscription_id = subscription.get("id", "")
    status = subscription.get("status", "")
    
    print(f"[INFO] Subscription {subscription_id} updated for customer {customer_id}, status: {status}")
    
    # Update database if needed
    try:
        from ...database import SessionLocal
        from ...models.license import License
        
        db = SessionLocal()
        license_obj = db.query(License).filter(
            License.stripe_subscription_id == subscription_id
        ).first()
        
        if license_obj:
            # Update license status based on subscription status
            if status in ["active", "trialing"]:
                license_obj.is_active = True
                license_obj.is_revoked = False
            elif status in ["canceled", "unpaid", "past_due"]:
                license_obj.is_active = False
            
            db.commit()
        
        db.close()
    
    except Exception as e:
        print(f"[ERROR] Failed to update license: {e}")


async def handle_subscription_cancelled(subscription: dict):
    """Revoke license when subscription cancelled"""
    
    subscription_id = subscription.get("id", "")
    
    try:
        from ...database import SessionLocal
        from ...models.license import License
        
        db = SessionLocal()
        
        # Find and revoke license
        license_obj = db.query(License).filter(
            License.stripe_subscription_id == subscription_id
        ).first()
        
        if license_obj:
            license_obj.is_revoked = True
            license_obj.is_active = False
            license_obj.revoked_at = datetime.now(timezone.utc)
            db.commit()
            
            print(f"[OK] License revoked for subscription {subscription_id}")
        
        db.close()
    
    except Exception as e:
        print(f"[ERROR] Failed to revoke license: {e}")


async def handle_payment_failed(invoice: dict):
    """Send reminder email for failed payment"""
    customer_id = invoice.get("customer", "")
    amount_due = invoice.get("amount_due", 0) / 100  # Convert from cents
    
    print(f"[WARNING] Payment failed for customer {customer_id}, amount: ${amount_due:.2f}")
    
    # TODO: Send reminder email to customer
    # Email template: "Your payment of $X failed. Please update your payment method."
