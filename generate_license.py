"""
License Key Generator for Diagnostic Platform
Generates RSA-encrypted license keys with hardware binding

Usage:
    python generate_license.py --customer-email john@example.com --plan starter --duration 365
"""

import argparse
import json
import secrets
import string
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import base64


class LicenseGenerator:
    """Generate and validate license keys"""
    
    def __init__(self, keys_dir: Optional[Path] = None):
        self.keys_dir = keys_dir or Path(__file__).parent.parent / "keys"
        self.keys_dir.mkdir(exist_ok=True)
        self._ensure_keys_exist()
    
    def _ensure_keys_exist(self):
        """Generate RSA key pair if they don't exist"""
        private_key_path = self.keys_dir / "rsa_private.pem"
        public_key_path = self.keys_dir / "rsa_public.pem"
        
        if not private_key_path.exists() or not public_key_path.exists():
            print("Generating new RSA key pair...")
            
            # Generate private key
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=4096,
                backend=default_backend()
            )
            
            # Save private key
            with open(private_key_path, 'wb') as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # Generate and save public key
            public_key = private_key.public_key()
            with open(public_key_path, 'wb') as f:
                f.write(public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))
            
            print(f"[OK] RSA keys generated in {self.keys_dir}")
            
            # IMPORTANT: Add to .gitignore
            gitignore = Path(__file__).parent.parent / ".gitignore"
            if gitignore.exists():
                with open(gitignore, 'a') as f:
                    f.write("\n# License encryption keys - NEVER COMMIT\n")
                    f.write("keys/\n")
                    f.write("*.pem\n")
    
    def _load_private_key(self):
        """Load RSA private key"""
        private_key_path = self.keys_dir / "rsa_private.pem"
        with open(private_key_path, 'rb') as f:
            return serialization.load_pem_private_key(
                f.read(),
                password=None,
                backend=default_backend()
            )
    
    def _generate_license_id(self) -> str:
        """Generate unique license ID"""
        chars = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(chars) for _ in range(16))
    
    def _generate_product_code(self) -> str:
        """Generate product code (DP26 = Diagnostic Platform 2026)"""
        return "DP26"
    
    def _generate_checksum(self, data: str) -> str:
        """Generate checksum for verification"""
        hash_obj = hashes.Hash(hashes.SHA256(), backend=default_backend())
        hash_obj.update(data.encode())
        digest = hash_obj.finalize()
        # Use first 4 characters of hex digest
        return digest.hex()[:4].upper()
    
    def generate_license_key(self, 
                            customer_email: str,
                            plan: str,
                            duration_days: int = 365,
                            hardware_id: str = None,
                            max_activations: int = 1) -> dict:
        """
        Generate a complete license key
        
        Args:
            customer_email: Customer's email address
            plan: Plan name (starter, professional, enterprise)
            duration_days: License validity in days
            hardware_id: Optional hardware ID to bind license
            max_activations: Maximum number of activations allowed
        
        Returns:
            dict: License data including key, metadata, and encrypted payload
        """
        
        # Generate license data
        license_id = self._generate_license_id()
        product_code = self._generate_product_code()
        created_at = datetime.now(timezone.utc)
        expires_at = created_at + timedelta(days=duration_days)
        
        # Create license payload
        license_data = {
            "license_id": license_id,
            "product_code": product_code,
            "customer_email": customer_email,
            "plan": plan.lower(),
            "created_at": created_at.isoformat(),
            "expires_at": expires_at.isoformat(),
            "hardware_id": hardware_id,
            "max_activations": max_activations,
            "is_trial": False,
            "features": self._get_plan_features(plan)
        }
        
        # Generate license key in format: DP26-XXXX-XXXX-XXXX-XXXX
        key_parts = [
            product_code,
            license_id[:4],
            license_id[4:8],
            license_id[8:12],
            license_id[12:16]
        ]
        
        # Add checksum
        key_string = ''.join(key_parts)
        checksum = self._generate_checksum(key_string)
        key_parts.append(checksum)
        
        license_key = '-'.join(key_parts)
        
        # Sign license data with RSA private key
        private_key = self._load_private_key()
        license_json = json.dumps(license_data, sort_keys=True)
        
        signature = private_key.sign(
            license_json.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        # Encode signature to base64
        signature_b64 = base64.b64encode(signature).decode()
        
        # Create complete license package
        license_package = {
            "license_key": license_key,
            "license_data": license_data,
            "signature": signature_b64,
            "version": "1.0"
        }
        
        return license_package
    
    def _get_plan_features(self, plan: str) -> dict:
        """Get features for a specific plan"""
        features = {
            "starter": {
                "max_technicians": 1,
                "max_diagnostics_per_month": -1,  # Unlimited
                "priority_support": False,
                "phone_support": False,
                "custom_branding": False,
                "api_access": False,
                "white_label": False
            },
            "professional": {
                "max_technicians": 5,
                "max_diagnostics_per_month": -1,
                "priority_support": True,
                "phone_support": True,
                "custom_branding": True,
                "api_access": False,
                "white_label": False
            },
            "enterprise": {
                "max_technicians": -1,  # Unlimited
                "max_diagnostics_per_month": -1,
                "priority_support": True,
                "phone_support": True,
                "custom_branding": True,
                "api_access": True,
                "white_label": True
            }
        }
        
        return features.get(plan.lower(), features["starter"])
    
    def save_license(self, license_package: dict, output_dir: Path = None):
        """Save license package to file"""
        output_dir = output_dir or Path.cwd()
        output_dir.mkdir(exist_ok=True)
        
        license_id = license_package["license_data"]["license_id"]
        filename = f"license_{license_id}.json"
        filepath = output_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(license_package, f, indent=2)
        
        print(f"[OK] License saved to: {filepath}")
        return filepath
    
    def generate_trial_license(self, customer_email: str, duration_days: int = 14) -> dict:
        """Generate a trial license"""
        license_package = self.generate_license_key(
            customer_email=customer_email,
            plan="trial",
            duration_days=duration_days,
            hardware_id=None,
            max_activations=1
        )
        
        # Mark as trial
        license_package["license_data"]["is_trial"] = True
        license_package["license_data"]["plan"] = "trial"
        
        return license_package


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(description="Generate Diagnostic Platform license keys")
    parser.add_argument("--customer-email", required=True, help="Customer email address")
    parser.add_argument("--plan", required=True, choices=["starter", "professional", "enterprise", "trial"],
                       help="License plan")
    parser.add_argument("--duration", type=int, default=365, help="License duration in days (default: 365)")
    parser.add_argument("--hardware-id", help="Hardware ID to bind license (optional)")
    parser.add_argument("--max-activations", type=int, default=1, help="Max activations (default: 1)")
    parser.add_argument("--output", help="Output directory (default: current directory)")
    parser.add_argument("--trial", action="store_true", help="Generate trial license (14 days)")
    
    args = parser.parse_args()
    
    # Initialize generator
    generator = LicenseGenerator()
    
    # Generate license
    if args.trial:
        print(f"\nGenerating TRIAL license for {args.customer_email}...")
        license_package = generator.generate_trial_license(
            customer_email=args.customer_email,
            duration_days=14
        )
    else:
        print(f"\nGenerating {args.plan.upper()} license for {args.customer_email}...")
        license_package = generator.generate_license_key(
            customer_email=args.customer_email,
            plan=args.plan,
            duration_days=args.duration,
            hardware_id=args.hardware_id,
            max_activations=args.max_activations
        )
    
    # Save license
    output_dir = Path(args.output) if args.output else Path.cwd()
    filepath = generator.save_license(license_package, output_dir)
    
    # Display license info
    print("\n" + "="*60)
    print("LICENSE GENERATED SUCCESSFULLY")
    print("="*60)
    print(f"\nLicense Key: {license_package['license_key']}")
    print(f"Customer: {license_package['license_data']['customer_email']}")
    print(f"Plan: {license_package['license_data']['plan'].upper()}")
    print(f"Created: {license_package['license_data']['created_at']}")
    print(f"Expires: {license_package['license_data']['expires_at']}")
    print(f"Max Activations: {license_package['license_data']['max_activations']}")
    
    if license_package['license_data'].get('is_trial'):
        print(f"\n[TRIAL] TRIAL LICENSE - 14 days validity")
    
    print(f"\n[FILE] License file: {filepath}")
    print("\n" + "="*60)
    
    # Display features
    features = license_package['license_data']['features']
    print("\nPLAN FEATURES:")
    print(f"  Max Technicians: {'Unlimited' if features['max_technicians'] == -1 else features['max_technicians']}")
    print(f"  Max Diagnostics/Month: Unlimited")
    print(f"  Priority Support: {'YES' if features['priority_support'] else 'NO'}")
    print(f"  Phone Support: {'YES' if features['phone_support'] else 'NO'}")
    print(f"  Custom Branding: {'YES' if features['custom_branding'] else 'NO'}")
    print(f"  API Access: {'YES' if features['api_access'] else 'NO'}")
    print(f"  White Label: {'YES' if features['white_label'] else 'NO'}")
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
