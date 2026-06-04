# Manual Deployment Guide for 420andgames.shop
# Using your encrypted SSH key

## Step 1: Connect via SSH
Open a NEW PowerShell window and run:

```powershell
ssh -i "C:\Users\Jenni\OneDrive\Desktop\SSH\MAINSSHKEY" dpneislj@420andgames.shop
```

When prompted for passphrase, enter the password you used when creating the SSH key.

## Step 2: Once Connected, Create Directory
```bash
mkdir -p ~/public_html/DiagnosticPlatform
cd ~/public_html/DiagnosticPlatform
```

## Step 3: In ANOTHER PowerShell window (on local machine), Upload Files
```powershell
# Create deployment package
cd "c:\workspace\Wife's Ecommerce Business"
Compress-Archive -Path DiagnosticPlatform -DestinationPath DiagnosticPlatform-deploy.zip -Force

# Upload via SCP (will ask for passphrase again)
scp -i "C:\Users\Jenni\OneDrive\Desktop\SSH\MAINSSHKEY" DiagnosticPlatform-deploy.zip dpneislj@420andgames.shop:~/public_html/
```

## Step 4: Back in SSH Session, Extract and Deploy
```bash
cd ~/public_html
unzip DiagnosticPlatform-deploy.zip
cd DiagnosticPlatform

# Make deploy script executable
chmod +x deploy.sh

# Run automated deployment
bash deploy.sh
```

## Step 5: Configure Environment
```bash
# Edit .env file with database credentials
nano .env

# Update these values:
# - DB_USER, DB_PASSWORD, DB_NAME
# - SECRET_KEY (generate with: openssl rand -hex 32)
# - JWT_SECRET (generate with: openssl rand -hex 32)

# Save: Ctrl+X, Y, Enter
```

## Step 6: Create Database
In cPanel web interface (https://420andgames.shop:2083):
1. MySQL Databases → Create Database: diagnostic_platform
2. Create User: diagnostic_user
3. Add user to database with ALL PRIVILEGES

## Step 7: Initialize and Start
```bash
# Activate virtual environment
source .venv/bin/activate

# Initialize database
python -m backend.app.database_manager --init

# Start application
./run.sh
```

## Step 8: Verify
```bash
curl http://localhost:8000/api/health
```

Should return: {"status":"healthy"}

---

# Alternative: Use cPanel File Manager

1. Login to cPanel: https://420andgames.shop:2083
2. File Manager → public_html
3. Upload DiagnosticPlatform-deploy.zip
4. Extract it
5. Follow steps 4-8 above

---

# SSH Connection Details
- Username: dpneislj
- Domain: 420andgames.shop  
- SSH Port: 22 (or try 2222)
- Key: C:\Users\Jenni\OneDrive\Desktop\SSH\MAINSSHKEY
- Key is ENCRYPTED - needs passphrase
