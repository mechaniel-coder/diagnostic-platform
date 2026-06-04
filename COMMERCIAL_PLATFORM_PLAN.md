# 🏢 COMMERCIAL PLATFORM BUILD PLAN

**Date:** February 9, 2026  
**Goal:** Transform Diagnostic Platform into a secure, commercial SaaS product  
**Status:** Planning → Implementation

---

## 🎯 REQUIRED COMPONENTS

### 1. ✅ License Protection System
**Purpose:** Prevent theft, rebranding, and unauthorized usage

**Features:**
- Hardware-based license keys (tied to machine ID)
- RSA encryption for license validation
- Online activation + offline grace period
- License server API (backend validates licenses)
- Obfuscated code protection
- Anti-debugging measures
- Watermarking (customer info embedded in binaries)

---

### 2. ✅ Website + Stripe Integration
**Purpose:** Sell licenses online with automated delivery

**Features:**
- Landing page with product info
- Pricing tiers (Starter, Pro, Enterprise)
- Stripe checkout integration
- Automated license key generation
- Email delivery of licenses
- Customer dashboard (view licenses, download software)
- Invoice generation

**Stack:**
- Frontend: React or Next.js
- Backend: FastAPI (existing) + Stripe API
- Payment: Stripe Checkout + Webhooks
- Email: SendGrid or AWS SES

---

### 3. ✅ One-Click Installer
**Purpose:** Zero-configuration installation experience

**Features:**
- Windows installer (.exe) using Inno Setup or NSIS
- Auto-detects Python (installs if missing)
- Auto-installs dependencies
- Pre-configures backend
- Registers license key during install
- Creates desktop shortcuts
- Windows Service for backend auto-start
- Silent uninstaller

**Tools:**
- Inno Setup (Windows installer)
- PyInstaller (Python → .exe)
- NSIS (optional advanced packaging)

---

### 4. ✅ Anti-Theft Protection
**Purpose:** Prevent unauthorized distribution and rebranding

**Measures:**
- Code obfuscation (PyArmor for Python, .NET Reactor for C#)
- License validation on every startup
- Hardware fingerprinting (MAC address, CPU ID, motherboard)
- Online license validation (phones home)
- Encrypted rule files (rules/*.json encrypted)
- Tamper detection (file integrity checks)
- Anti-VM detection (detect pirated VMs)
- Watermarking (customer email/license in binary)

---

## 📋 IMPLEMENTATION PHASES

### **PHASE 1: License System (Week 1 - Feb 9-15)**
**Priority:** CRITICAL  
**Time:** 3-4 days

**Tasks:**
1. ✅ Create license key generator (RSA-based)
2. ✅ Build hardware fingerprint collector
3. ✅ Implement license validation in backend
4. ✅ Add license API endpoints
5. ✅ Create license database tables
6. ✅ Build offline grace period (7 days)
7. ✅ Add license check to startup

**Deliverables:**
- License generator script
- License validation API
- Hardware ID collector
- Activation flow

---

### **PHASE 2: Code Protection (Week 1 - Feb 9-15)**
**Priority:** HIGH  
**Time:** 2-3 days

**Tasks:**
1. ✅ Obfuscate Python code (PyArmor)
2. ✅ Encrypt diagnostic rules JSON files
3. ✅ Add file integrity checks
4. ✅ Implement anti-debugging
5. ✅ Add watermarking to binaries
6. ✅ Test protection measures

**Deliverables:**
- Obfuscated codebase
- Encrypted rule files
- Protection wrapper

---

### **PHASE 3: Stripe Integration (Week 2 - Feb 16-22)**
**Priority:** HIGH  
**Time:** 3-4 days

**Tasks:**
1. ✅ Create Stripe account (get API keys)
2. ✅ Build checkout flow (Products + Prices)
3. ✅ Add webhook handler (payment success)
4. ✅ Auto-generate license on payment
5. ✅ Email license to customer
6. ✅ Customer dashboard (view licenses)
7. ✅ Test with Stripe test mode

**Deliverables:**
- Stripe checkout page
- License auto-delivery
- Customer portal

---

### **PHASE 4: Website (Week 2-3 - Feb 16-28)**
**Priority:** MEDIUM  
**Time:** 4-5 days

**Tasks:**
1. ✅ Design landing page (Figma or direct code)
2. ✅ Build pricing page
3. ✅ Create customer login/dashboard
4. ✅ Implement Stripe Checkout buttons
5. ✅ Build download page (installer links)
6. ✅ Add documentation/FAQ
7. ✅ Deploy to hosting (Vercel, AWS, or local)

**Deliverables:**
- Live website
- Checkout flow
- Customer dashboard

---

### **PHASE 5: Installer (Week 3 - Feb 23-28)**
**Priority:** HIGH  
**Time:** 3-4 days

**Tasks:**
1. ✅ Package Python app with PyInstaller
2. ✅ Create Inno Setup script
3. ✅ Auto-install Python dependencies
4. ✅ Configure Windows Service (backend auto-start)
5. ✅ Add license activation during install
6. ✅ Create desktop shortcuts
7. ✅ Build uninstaller
8. ✅ Sign installer (code signing certificate)
9. ✅ Test on clean Windows machine

**Deliverables:**
- DiagnosticPlatform-Setup.exe (signed)
- One-click installation
- Auto-configured system

---

### **PHASE 6: Testing + Launch (Week 4 - Mar 1-7)**
**Priority:** CRITICAL  
**Time:** 5-7 days

**Tasks:**
1. ✅ Test full flow (purchase → license → install → use)
2. ✅ Security penetration test
3. ✅ Load testing (100+ concurrent users)
4. ✅ Fix all bugs
5. ✅ Create user documentation
6. ✅ Setup customer support
7. ✅ Launch publicly

**Deliverables:**
- Production-ready system
- Launch announcement
- Customer onboarding

---

## 🔐 SECURITY ARCHITECTURE

### License Key Format
```
Format: XXXX-XXXX-XXXX-XXXX-XXXX (20 characters)
Example: DP26-A7F3-9B2C-E1D4-8K5L

Components:
- Product Code: DP26 (Diagnostic Platform 2026)
- Customer ID: A7F3 (unique per customer)
- Hardware Hash: 9B2C (tied to machine)
- Expiry Code: E1D4 (encoded expiration date)
- Checksum: 8K5L (validation)
```

### Hardware Fingerprint
```python
Collected Data:
- MAC Address (primary network adapter)
- CPU ID (processor serial)
- Motherboard Serial
- Windows UUID
- Disk Serial (C: drive)

Hash Algorithm: SHA256
Result: 64-character hex string
Used For: License binding
```

### License Validation Flow
```
1. App starts → Collect hardware ID
2. Read local license file → Decrypt license key
3. Verify license signature (RSA public key)
4. Check hardware match (license tied to machine?)
5. Check expiration date
6. Online validation (phone home every 7 days)
7. If valid → Allow app to run
8. If invalid → Show activation screen
```

---

## 💳 STRIPE INTEGRATION ARCHITECTURE

### Products (Create in Stripe Dashboard)
```
Product 1: Starter Plan
- Price: $199/month or $1,999/year
- Features: 1 technician, unlimited diagnostics

Product 2: Professional Plan  
- Price: $499/month or $4,999/year
- Features: 5 technicians, unlimited diagnostics, priority support

Product 3: Enterprise Plan
- Price: $1,499/month or $14,999/year
- Features: Unlimited technicians, white-label, API access
```

### Checkout Flow
```
1. Customer clicks "Buy Now" on website
2. Redirected to Stripe Checkout (hosted page)
3. Customer enters payment info
4. Stripe processes payment
5. Webhook fires → Our backend receives event
6. Backend generates license key
7. Backend sends email with license + installer link
8. Customer receives email within 5 minutes
9. Customer installs software
10. Customer activates license during install
```

### Webhook Events to Handle
```
payment_intent.succeeded → Generate license
customer.subscription.created → Activate subscription
customer.subscription.deleted → Deactivate license
invoice.payment_failed → Send reminder email
charge.refunded → Revoke license
```

---

## 🌐 WEBSITE STRUCTURE

```
/                          → Landing page (hero, features, pricing)
/pricing                   → Pricing tiers with "Buy Now" buttons
/checkout                  → Stripe Checkout redirect
/dashboard                 → Customer portal (login required)
  /dashboard/licenses      → View active licenses
  /dashboard/downloads     → Download installer
  /dashboard/billing       → Stripe billing portal
/docs                      → Documentation
  /docs/installation       → How to install
  /docs/activation         → How to activate license
  /docs/getting-started    → Quick start guide
/support                   → Support contact form
/login                     → Customer login
/register                  → New customer signup
/api                       → Backend API endpoints
  /api/auth/login          → Login endpoint
  /api/licenses/validate   → License validation
  /api/licenses/activate   → License activation
  /api/stripe/webhook      → Stripe webhook handler
```

### Frontend Stack
```
Framework: Next.js 14 (React)
Styling: Tailwind CSS
Components: shadcn/ui
Authentication: NextAuth.js
State: Zustand or React Context
Deployment: Vercel (free tier)
```

### Backend Stack (Existing FastAPI)
```
Add new endpoints:
- /api/stripe/checkout → Create Checkout Session
- /api/stripe/webhook → Handle Stripe events
- /api/licenses/generate → Generate license key
- /api/licenses/activate → Activate license
- /api/licenses/validate → Validate license
- /api/licenses/revoke → Revoke license
- /api/hardware/fingerprint → Get hardware ID
```

---

## 📦 INSTALLER ARCHITECTURE

### Installer Components
```
DiagnosticPlatform-Setup.exe
├── Python 3.11 Embedded (50 MB)
├── Backend Application (PyInstaller .exe - 30 MB)
├── Frontend Dashboard (Optional - 10 MB)
├── Diagnostic Rules (Encrypted - 2 MB)
├── Configuration Files (.env, config.json)
├── License Activator (GUI utility)
├── Uninstaller
└── Windows Service Installer

Total Size: ~100 MB
```

### Installation Steps (Auto)
```
1. Welcome screen (show license agreement)
2. Choose install directory (default: C:\Program Files\DiagnosticPlatform)
3. License activation screen
   - Option A: Enter license key
   - Option B: Activate later (7-day trial)
4. Install Python dependencies (progress bar)
5. Install Windows Service (backend auto-start)
6. Create desktop shortcuts
7. Configure firewall (allow localhost:8000)
8. Run first-time setup wizard
9. Launch application
10. Done!
```

### Inno Setup Script
```pascal
[Setup]
AppName=Diagnostic Platform
AppVersion=1.0.0
DefaultDirName={pf}\DiagnosticPlatform
DefaultGroupName=Diagnostic Platform
OutputBaseFilename=DiagnosticPlatform-Setup
Compression=lzma2
SolidCompression=yes
SignTool=signtool
PrivilegesRequired=admin

[Files]
Source: "dist\backend.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "python-embed\*"; DestDir: "{app}\python"; Flags: recursesubdirs
Source: "rules\*"; DestDir: "{app}\rules"; Flags: ignoreversion
Source: "config\*"; DestDir: "{app}\config"; Flags: ignoreversion

[Icons]
Name: "{group}\Diagnostic Platform"; Filename: "{app}\backend.exe"
Name: "{commondesktop}\Diagnostic Platform"; Filename: "{app}\backend.exe"

[Run]
Filename: "{app}\activate-license.exe"; Description: "Activate License"; Flags: postinstall nowait
Filename: "{app}\backend.exe"; Description: "Launch Diagnostic Platform"; Flags: postinstall nowait
```

---

## 🛡️ ANTI-THEFT MEASURES

### 1. Code Obfuscation
**Tool:** PyArmor (Python), .NET Reactor (C#)

```bash
# Obfuscate Python backend
pyarmor obfuscate --recursive --output dist/obfuscated backend/app/

# Obfuscate specific modules
pyarmor obfuscate backend/app/core/security.py
pyarmor obfuscate backend/app/models/*.py
```

**Result:** Source code is unreadable, reverse engineering very difficult

---

### 2. Rule File Encryption
```python
# Encrypt diagnostic rules
import json
from cryptography.fernet import Fernet

# Generate encryption key (store securely)
key = Fernet.generate_key()
cipher = Fernet(key)

# Encrypt each rule file
for rule_file in glob.glob('rules/*.json'):
    with open(rule_file, 'rb') as f:
        encrypted = cipher.encrypt(f.read())
    with open(rule_file + '.enc', 'wb') as f:
        f.write(encrypted)
```

**Result:** Rule files can't be stolen or modified

---

### 3. License Validation
```python
# Check license on every startup
def validate_license():
    hardware_id = get_hardware_fingerprint()
    license_key = read_license_from_file()
    
    # Decrypt license
    license_data = rsa_decrypt(license_key)
    
    # Verify signature
    if not verify_signature(license_data):
        return False
    
    # Check hardware match
    if license_data['hardware_id'] != hardware_id:
        return False
    
    # Check expiration
    if datetime.now() > license_data['expires']:
        return False
    
    # Online validation (every 7 days)
    if days_since_last_check() > 7:
        if not validate_online(license_key):
            return False
    
    return True
```

---

### 4. Watermarking
```python
# Embed customer info in binary
def watermark_binary(exe_file, customer_email, license_key):
    with open(exe_file, 'rb') as f:
        binary = bytearray(f.read())
    
    # Embed watermark at specific offset
    watermark = f"{customer_email}|{license_key}".encode()
    offset = len(binary) - 1024  # Last 1KB
    binary[offset:offset+len(watermark)] = watermark
    
    with open(exe_file, 'wb') as f:
        f.write(binary)
```

**Result:** If pirated copy found, we can trace back to original customer

---

### 5. Anti-VM Detection
```python
# Detect if running in virtual machine (common in piracy)
def is_virtual_machine():
    checks = [
        check_vm_artifacts(),  # VMware, VirtualBox files
        check_mac_address(),   # Known VM MAC prefixes
        check_cpu_features(),  # Hypervisor bit
        check_registry(),      # VM-specific registry keys
    ]
    return any(checks)

# Refuse to run in VM for piracy prevention
if is_virtual_machine():
    show_error("This software cannot run in a virtual machine")
    sys.exit(1)
```

---

## 📊 PRICING STRUCTURE (For Stripe)

### Stripe Products Configuration
```javascript
// Create products in Stripe
const products = [
  {
    name: "Diagnostic Platform - Starter",
    description: "Perfect for solo technicians",
    prices: [
      { amount: 19900, currency: "usd", interval: "month" },  // $199/mo
      { amount: 199900, currency: "usd", interval: "year" }   // $1,999/yr (2 months free)
    ],
    features: [
      "1 Technician License",
      "140+ Diagnostic Rules",
      "Unlimited Diagnostics",
      "Email Support"
    ]
  },
  {
    name: "Diagnostic Platform - Professional",
    description: "For growing repair shops",
    prices: [
      { amount: 49900, currency: "usd", interval: "month" },  // $499/mo
      { amount: 499900, currency: "usd", interval: "year" }   // $4,999/yr (2 months free)
    ],
    features: [
      "5 Technician Licenses",
      "140+ Diagnostic Rules",
      "Unlimited Diagnostics",
      "Priority Email Support",
      "Phone Support",
      "Custom Branding"
    ]
  },
  {
    name: "Diagnostic Platform - Enterprise",
    description: "For MSPs and large shops",
    prices: [
      { amount: 149900, currency: "usd", interval: "month" }, // $1,499/mo
      { amount: 1499900, currency: "usd", interval: "year" }  // $14,999/yr (2 months free)
    ],
    features: [
      "Unlimited Technician Licenses",
      "140+ Diagnostic Rules",
      "Unlimited Diagnostics",
      "24/7 Priority Support",
      "Phone + Chat Support",
      "White-Label Option",
      "API Access",
      "Custom Rule Development",
      "Dedicated Account Manager"
    ]
  }
];
```

---

## 🚀 IMPLEMENTATION PRIORITIES

### Week 1 (Feb 9-15) - CRITICAL PATH
**Focus:** License system + Code protection

1. ✅ Build license key generator
2. ✅ Implement hardware fingerprinting
3. ✅ Add license validation to backend
4. ✅ Obfuscate Python code
5. ✅ Encrypt rule files
6. ✅ Test protection measures

**Deliverable:** Protected, license-validated platform

---

### Week 2 (Feb 16-22) - PAYMENTS
**Focus:** Stripe integration + Website basics

1. ✅ Create Stripe account
2. ✅ Build checkout flow
3. ✅ Implement webhooks
4. ✅ Auto-generate licenses on payment
5. ✅ Build basic landing page
6. ✅ Create customer dashboard

**Deliverable:** Working payment + license delivery

---

### Week 3 (Feb 23-28) - INSTALLER
**Focus:** One-click installer

1. ✅ Package app with PyInstaller
2. ✅ Create Inno Setup script
3. ✅ Build Windows Service
4. ✅ Add license activation UI
5. ✅ Test on clean machines

**Deliverable:** DiagnosticPlatform-Setup.exe

---

### Week 4 (Mar 1-7) - LAUNCH
**Focus:** Testing + Go live

1. ✅ Full integration testing
2. ✅ Security audit
3. ✅ Fix bugs
4. ✅ Deploy website
5. ✅ Launch!

**Deliverable:** Live commercial platform

---

## 📁 FILE STRUCTURE (After Build)

```
DiagnosticPlatform/
├── backend/                      # Existing FastAPI backend
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── stripe.py        # NEW: Stripe integration
│   │   │   │   ├── licenses.py      # NEW: License management
│   │   │   │   └── hardware.py      # NEW: Hardware fingerprinting
│   │   ├── core/
│   │   │   ├── license.py           # NEW: License validation logic
│   │   │   ├── encryption.py        # NEW: Rule encryption
│   │   │   └── protection.py        # NEW: Anti-theft measures
│   │   └── models/
│   │       ├── license.py           # NEW: License database model
│   │       └── customer.py          # NEW: Customer model
│   └── requirements.txt             # Add: stripe, cryptography, pyarmor
├── website/                      # NEW: Next.js website
│   ├── pages/
│   │   ├── index.tsx               # Landing page
│   │   ├── pricing.tsx             # Pricing page
│   │   ├── checkout.tsx            # Checkout flow
│   │   └── dashboard/
│   │       ├── index.tsx           # Customer dashboard
│   │       ├── licenses.tsx        # License management
│   │       └── downloads.tsx       # Download installer
│   ├── components/
│   │   ├── PricingCard.tsx
│   │   ├── CheckoutButton.tsx
│   │   └── LicenseCard.tsx
│   ├── lib/
│   │   ├── stripe.ts               # Stripe client
│   │   └── api.ts                  # Backend API client
│   └── package.json
├── installer/                    # NEW: Installer build files
│   ├── build.ps1                   # Build script
│   ├── setup.iss                   # Inno Setup script
│   ├── activate-license.py         # License activation GUI
│   ├── service-installer.py        # Windows Service installer
│   └── python-embed/               # Embedded Python runtime
├── scripts/
│   ├── generate-license.py         # NEW: License generator
│   ├── obfuscate-code.py          # NEW: Code obfuscation
│   ├── encrypt-rules.py           # NEW: Rule encryption
│   └── build-installer.ps1        # NEW: Installer build script
├── rules-encrypted/              # NEW: Encrypted rule files
│   └── *.json.enc
└── keys/                         # NEW: Encryption keys (NEVER commit!)
    ├── rsa_private.pem            # License signing key
    ├── rsa_public.pem             # License validation key
    └── rules_encryption.key       # Rule file encryption key
```

---

## 💰 EXPECTED REVENUE IMPACT

### With Automated Sales System

| Scenario | Monthly Customers | Avg Price | Monthly Revenue | Annual Revenue |
|----------|------------------|-----------|-----------------|----------------|
| **Conservative** | 10 new/mo | $350 | $3,500/mo | $42,000/yr |
| **Moderate** | 25 new/mo | $450 | $11,250/mo | $135,000/yr |
| **Aggressive** | 50 new/mo | $550 | $27,500/mo | $330,000/yr |

**With churn rate:** Assume 10% monthly churn  
**Steady state (Month 12):** 90-450 active customers  
**MRR:** $31,500-247,500/month

---

## ✅ SUCCESS CRITERIA

### Phase 1 Complete When:
- ✅ License keys can be generated
- ✅ Hardware fingerprinting works
- ✅ License validation prevents unauthorized use
- ✅ Code is obfuscated
- ✅ Rules are encrypted

### Phase 2 Complete When:
- ✅ Customer can purchase via Stripe
- ✅ License auto-generated and emailed
- ✅ Customer can download installer
- ✅ Website is live

### Phase 3 Complete When:
- ✅ Installer works on clean Windows machine
- ✅ Zero manual configuration needed
- ✅ License activates during install
- ✅ Backend auto-starts as service

### LAUNCH READY When:
- ✅ Full purchase → install → use flow works
- ✅ Security audit passes
- ✅ No critical bugs
- ✅ Support system ready

---

## 📞 NEXT STEPS (DO THIS FIRST)

1. **Create Stripe account** (5 min)
   - Go to stripe.com/register
   - Get test API keys immediately
   - Get live API keys after verification

2. **Review this plan** (15 min)
   - Confirm priorities
   - Adjust timeline if needed
   - Approve architecture

3. **Start Phase 1** (Today)
   - Build license key generator
   - Implement hardware fingerprinting
   - Add license validation

**Expected launch:** March 7, 2026 (4 weeks from today)

---

**Ready to start building? Let me know and I'll begin with Phase 1 (License System).**
