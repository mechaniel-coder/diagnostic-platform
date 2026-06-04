# cPanel Deployment Guide for Diagnostic Platform
## Domain: 420andgames.shop | cPanel Version: 126.0.39

---

## Pre-Deployment Checklist

- [ ] SSH access to cPanel server configured
- [ ] Python 3.9+ available on hosting
- [ ] Virtual environment support enabled
- [ ] PostgreSQL or MySQL available
- [ ] SSL certificate ready (auto-issued by cPanel)
- [ ] Domain pointing to correct server

---

## Step 1: Access Your cPanel Server

### Via Terminal/SSH

```bash
# SSH into your cPanel account
# Replace 'username' with your cPanel username and 'server' with your host
ssh username@420andgames.shop

# Or if using direct IP:
ssh username@126.0.39.420
```

### Via cPanel File Manager

1. Log into cPanel at `https://420andgames.shop:2083`
2. Navigate to **File Manager**
3. Create directory structure

---

## Step 2: Create Application Directory Structure

### Via SSH (Recommended)

```bash
# Navigate to public_html or home directory
cd ~/public_html

# Create project directory
mkdir diagnostic-platform
cd diagnostic-platform

# Create subdirectories
mkdir backend
mkdir frontend
mkdir config
mkdir logs
mkdir tmp
```

### Directory Structure

```
~/public_html/diagnostic-platform/
├── backend/           # Python FastAPI application
├── frontend/          # React/Vue web application
├── config/            # Configuration files
├── logs/              # Application logs
├── .env               # Environment variables (never commit)
├── .venv/             # Python virtual environment
├── requirements.txt   # Python dependencies
├── wsgi.py            # WSGI entry point for production
├── run.sh             # Startup script
└── nginx.conf         # Web server configuration
```

---

## Step 3: Upload Application Code

### Option A: Git Clone (Recommended)

```bash
cd ~/public_html/diagnostic-platform

# Clone your repository
git clone https://github.com/your-username/diagnostic-platform.git .

# Or if private repo:
git clone https://<token>@github.com/your-username/diagnostic-platform.git .
```

### Option B: Upload via cPanel File Manager

1. In cPanel, go to **File Manager**
2. Navigate to `/public_html/diagnostic-platform/`
3. Click **Upload** and select backend files
4. Extract tar/zip files as needed

### Option C: FTP Upload

```bash
# Using FileZilla or command line
ftp username@420andgames.shop
# Follow prompts to enter password
# Upload backend/ and frontend/ directories
```

---

## Step 4: Set Up Python Virtual Environment

```bash
cd ~/public_html/diagnostic-platform

# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install production server
pip install gunicorn uvicorn
pip install psycopg2-binary  # For PostgreSQL
```

---

## Step 5: Configure Environment Variables

### Create .env file

```bash
# Create environment file
nano .env
```

### .env Contents

```bash
# Application Settings
ENV=production
APP_NAME=DiagnosticPlatform
DEBUG=False

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_USER=diagnostic_user
DB_PASSWORD=your_secure_password
DB_NAME=diagnostic_platform

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
API_URL=https://420andgames.shop/api

# Frontend URL
FRONTEND_URL=https://420andgames.shop

# Security
SECRET_KEY=your-secret-key-minimum-32-chars-long
JWT_SECRET=your-jwt-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=["https://420andgames.shop"]

# Logging
LOG_LEVEL=info
LOG_FILE=./logs/app.log

# Email Configuration (if needed)
SMTP_SERVER=smtp.rocketmail.com
SMTP_PORT=587
SMTP_USER=your-email@rocketmail.com
SMTP_PASSWORD=your-email-password

# Optional: Third-party integrations
STRIPE_API_KEY=
QUICKBOOKS_API_KEY=
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
```

### Secure .env file

```bash
# Make .env readable only by owner
chmod 600 .env

# Never commit to git
echo ".env" >> .gitignore
```

---

## Step 6: Set Up Database

### Using cPanel MySQL/PostgreSQL Manager

1. **Log into cPanel**
2. **Find "MySQL Databases" or "PostgreSQL Databases"**
3. **Create New Database**
   - Database Name: `diagnostic_platform`
   - Database User: `diagnostic_user`
   - Password: (use strong password)
4. **Grant All Privileges**

### Via SSH (PostgreSQL)

```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create database
CREATE DATABASE diagnostic_platform;

# Create user
CREATE USER diagnostic_user WITH PASSWORD 'your_secure_password';

# Grant permissions
ALTER ROLE diagnostic_user SET client_encoding TO 'utf8';
ALTER ROLE diagnostic_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE diagnostic_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE diagnostic_platform TO diagnostic_user;

# Exit
\q
```

### Initialize Database Schema

```bash
cd ~/public_html/diagnostic-platform

# Activate virtual environment
source .venv/bin/activate

# Run migrations/schema creation
python -m backend.app.database_manager --init
```

---

## Step 7: Create WSGI Entry Point

### Create wsgi.py

```bash
cat > ~/public_html/diagnostic-platform/wsgi.py << 'EOF'
"""
WSGI entry point for production deployment
Compatible with gunicorn and other WSGI servers
"""

from backend.app.main import app

# For gunicorn: gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
EOF
```

---

## Step 8: Create Startup Script

### Create run.sh

```bash
cat > ~/public_html/diagnostic-platform/run.sh << 'EOF'
#!/bin/bash

# Diagnostic Platform Startup Script

# Navigate to app directory
cd "$(dirname "$0")"

# Activate virtual environment
source .venv/bin/activate

# Export environment
export PYTHONUNBUFFERED=1

# Create logs directory if not exists
mkdir -p logs

# Start application with gunicorn
gunicorn -w 4 \
  -b 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log \
  --log-level info \
  wsgi:app

EOF

# Make executable
chmod +x ~/public_html/diagnostic-platform/run.sh
```

---

## Step 9: Set Up Web Server Configuration

### For Nginx (if available)

**Create /etc/nginx/sites-available/420andgames.shop.conf**

```nginx
server {
    listen 80;
    listen [::]:80;
    server_name 420andgames.shop www.420andgames.shop;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name 420andgames.shop www.420andgames.shop;
    
    # SSL certificates (auto-generated by cPanel)
    ssl_certificate /etc/ssl/certs/420andgames.shop.crt;
    ssl_certificate_key /etc/ssl/private/420andgames.shop.key;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript;
    
    # Root directory
    root /home/username/public_html/diagnostic-platform;
    
    # Frontend static files
    location / {
        try_files $uri /index.html;
    }
    
    # API backend
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
    
    # WebSocket support
    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
    
    # Static files caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Deny access to hidden files
    location ~ /\. {
        deny all;
    }
}
```

### For Apache (cPanel default)

**Create .htaccess in public_html root**

```apache
# Enable mod_rewrite
<IfModule mod_rewrite.c>
    RewriteEngine On
    
    # Redirect HTTP to HTTPS
    RewriteCond %{HTTPS} off
    RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
    
    # Proxy API requests to backend
    RewriteRule ^api/(.*)$ http://127.0.0.1:8000/api/$1 [P,L]
    
    # Frontend routing
    RewriteBase /
    RewriteRule ^index\.html$ - [L]
    RewriteCond %{REQUEST_FILENAME} !-f
    RewriteCond %{REQUEST_FILENAME} !-d
    RewriteRule . /index.html [L]
</IfModule>

# Security headers
<IfModule mod_headers.c>
    Header set X-Content-Type-Options "nosniff"
    Header set X-Frame-Options "SAMEORIGIN"
    Header set X-XSS-Protection "1; mode=block"
    Header set Strict-Transport-Security "max-age=31536000; includeSubDomains"
</IfModule>

# Compression
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/plain
    AddOutputFilterByType DEFLATE text/html
    AddOutputFilterByType DEFLATE text/xml
    AddOutputFilterByType DEFLATE text/css
    AddOutputFilterByType DEFLATE text/javascript
    AddOutputFilterByType DEFLATE application/xml
    AddOutputFilterByType DEFLATE application/xhtml+xml
    AddOutputFilterByType DEFLATE application/rss+xml
    AddOutputFilterByType DEFLATE application/javascript
    AddOutputFilterByType DEFLATE application/json
</IfModule>

# Caching
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 month"
    ExpiresByType image/jpeg "access plus 1 month"
    ExpiresByType image/gif "access plus 1 month"
    ExpiresByType image/png "access plus 1 month"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>
```

---

## Step 10: Set Up SSL Certificate

### Using cPanel AutoSSL

1. Log into cPanel
2. Go to **SSL/TLS Status**
3. Click **Manage SSL sites**
4. Select domain: **420andgames.shop**
5. Click **Install AutoSSL**

### Verify SSL

```bash
# Check certificate
openssl s_client -connect 420andgames.shop:443

# Or use curl
curl -I https://420andgames.shop
```

---

## Step 11: Create Systemd Service (For process management)

### Create /etc/systemd/system/diagnostic-platform.service

```ini
[Unit]
Description=Diagnostic Platform
After=network.target

[Service]
Type=notify
User=username
WorkingDirectory=/home/username/public_html/diagnostic-platform
Environment="PATH=/home/username/public_html/diagnostic-platform/.venv/bin"
ExecStart=/home/username/public_html/diagnostic-platform/.venv/bin/gunicorn \
    -w 4 \
    -b 127.0.0.1:8000 \
    --timeout 120 \
    --access-logfile /home/username/public_html/diagnostic-platform/logs/access.log \
    --error-logfile /home/username/public_html/diagnostic-platform/logs/error.log \
    wsgi:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Enable Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable diagnostic-platform
sudo systemctl start diagnostic-platform
sudo systemctl status diagnostic-platform
```

---

## Step 12: Deploy Frontend

### Build React/Vue

```bash
cd ~/public_html/diagnostic-platform/frontend

# Install dependencies
npm install

# Build for production
npm run build

# Output goes to: dist/ or build/
```

### Copy to Web Root

```bash
# Copy built files to public_html
cp -r dist/* ../public_html/

# Or create symbolic link
ln -s ~/public_html/diagnostic-platform/frontend/dist ~/public_html/app
```

---

## Step 13: Test Deployment

### Test Backend API

```bash
# Check API is running
curl -I https://420andgames.shop/api/health

# Expected output:
# HTTP/2 200
# Content-Type: application/json
```

### Test Health Endpoint

```bash
curl https://420andgames.shop/api/health

# Expected response:
# {"status":"healthy"}
```

### Test Database Connection

```bash
# SSH into server
ssh username@420andgames.shop

# Activate venv
source /home/username/public_html/diagnostic-platform/.venv/bin/activate

# Test connection
python -c "
import psycopg2
conn = psycopg2.connect(
    host='localhost',
    database='diagnostic_platform',
    user='diagnostic_user',
    password='your_password'
)
print('Database connection successful!')
conn.close()
"
```

### Test Frontend

```
Visit: https://420andgames.shop
Should load the React/Vue application
```

---

## Step 14: Set Up Monitoring & Logging

### Log Rotation

**Create /etc/logrotate.d/diagnostic-platform**

```
/home/username/public_html/diagnostic-platform/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 username username
}
```

### Monitor Application

```bash
# Check running processes
ps aux | grep gunicorn

# Monitor logs in real-time
tail -f ~/public_html/diagnostic-platform/logs/error.log
tail -f ~/public_html/diagnostic-platform/logs/access.log

# Check resource usage
htop
```

---

## Step 15: Backup Configuration

### Create Backup Script

```bash
cat > ~/backup-diagnostic.sh << 'EOF'
#!/bin/bash

BACKUP_DIR="$HOME/backups"
APP_DIR="$HOME/public_html/diagnostic-platform"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup application
tar -czf $BACKUP_DIR/diagnostic-platform_$DATE.tar.gz $APP_DIR

# Backup database
pg_dump diagnostic_platform > $BACKUP_DIR/diagnostic-platform_$DATE.sql

# Keep only last 7 days
find $BACKUP_DIR -name "diagnostic-platform_*.tar.gz" -mtime +7 -delete
find $BACKUP_DIR -name "diagnostic-platform_*.sql" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF

chmod +x ~/backup-diagnostic.sh
```

### Schedule Backup

```bash
# Add to crontab
crontab -e

# Add line (daily at 2 AM):
0 2 * * * /home/username/backup-diagnostic.sh
```

---

## Troubleshooting

### API Not responding

```bash
# Check if process is running
ps aux | grep gunicorn

# Check logs
tail -100 ~/public_html/diagnostic-platform/logs/error.log

# Restart service
systemctl restart diagnostic-platform
```

### Database Connection Error

```bash
# Test connection
psql -h localhost -U diagnostic_user -d diagnostic_platform -c "SELECT 1;"

# Check credentials in .env
cat ~/public_html/diagnostic-platform/.env | grep DB_

# Reset password if needed
sudo -u postgres psql -c "ALTER USER diagnostic_user WITH PASSWORD 'new_password';"
```

### SSL Certificate Issues

```bash
# Check certificate expiration
openssl x509 -enddate -noout -in /etc/ssl/certs/420andgames.shop.crt

# Force AutoSSL renewal in cPanel
# Go to SSL/TLS Status → Force SSL Certificate Update button
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process (if needed)
kill -9 <PID>

# Or change port in .env and nginx/apache config
```

---

## Post-Deployment Checklist

- [ ] SSL certificate (HTTPS) working
- [ ] API responding at `/api/health`
- [ ] Frontend loading at domain root
- [ ] Database connection established
- [ ] Environment variables configured (.env)
- [ ] Logs directory created with proper permissions
- [ ] Backups scheduled
- [ ] Error logging functional
- [ ] Security headers in place
- [ ] Rate limiting tested
- [ ] Database migrations applied

---

## Quick Start (Summary)

```bash
# 1. SSH into server
ssh username@420andgames.shop

# 2. Navigate to app directory
cd ~/public_html/diagnostic-platform

# 3. Set up environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 4. Configure .env
nano .env  # Add DB credentials and settings

# 5. Initialize database
python -m backend.app.database_manager --init

# 6. Start application
./run.sh

# 7. In another terminal, test:
curl -I https://420andgames.shop/api/health
```

---

## Support Resources

- **cPanel Documentation**: https://documentation.cpanel.net/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/
- **Gunicorn Documentation**: https://docs.gunicorn.org/
- **SSL Certificate Help**: https://support.cpanel.net/hc/en-us/articles/

---

**Deployment Status**: Ready for production
**Domain**: 420andgames.shop
**Date**: February 9, 2026
