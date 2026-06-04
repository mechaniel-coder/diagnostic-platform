# Quick Start Deployment Checklist for 420andgames.shop

## Pre-Deployment (Before SSH)
- [ ] cPanel credentials ready (username, password, domain)
- [ ] SSH client installed (PuTTY, Terminal, or Git Bash)
- [ ] Code files prepared locally
- [ ] Database backup created
- [ ] SSL certificate plan confirmed (AutoSSL on cPanel)

## Step 1: SSH Access & Directories (5 minutes)
- [ ] SSH into server: `ssh username@420andgames.shop`
- [ ] Navigate to home: `cd ~`
- [ ] Create app directory: `mkdir -p public_html/diagnostic-platform`
- [ ] Change into directory: `cd public_html/diagnostic-platform`
- [ ] Create subdirectories: `mkdir -p {backend,frontend,config,logs,tmp}`

## Step 2: Upload Code (10 minutes)
Choose ONE method:

### Option A: Git Clone (Fastest if repo is public)
- [ ] `git clone https://github.com/your-repo/diagnostic-platform .`
- [ ] Verify all files present: `ls -la`

### Option B: cPanel File Manager (Easy)
- [ ] Open cPanel → File Manager
- [ ] Navigate to public_html/diagnostic-platform
- [ ] Upload all files as .zip archive
- [ ] Extract: `unzip diagnostic-platform.zip`

### Option C: FTP Upload
- [ ] Connect via FTP client
- [ ] Upload all project files
- [ ] Verify file permissions: `chmod 755` for directories

## Step 3: Python Setup (10 minutes)
- [ ] Check Python version: `python3 --version` (need 3.9+)
- [ ] Create virtual environment: `python3 -m venv .venv`
- [ ] Activate environment: `source .venv/bin/activate`
- [ ] Upgrade pip: `pip install --upgrade pip`
- [ ] Install dependencies: `pip install -r requirements.txt`

## Step 4: Environment Configuration (5 minutes)
- [ ] Copy template: `cp .env.example .env`
- [ ] Edit .env file: `nano .env`
- [ ] Update these values:
  - [ ] `DB_HOST=` (usually localhost)
  - [ ] `DB_USER=` (your database user)
  - [ ] `DB_PASSWORD=` (your database password)
  - [ ] `DB_NAME=diagnostic_platform`
  - [ ] `SECRET_KEY=` (generate: `openssl rand -hex 32`)
  - [ ] `JWT_SECRET=` (generate: `openssl rand -hex 32`)
  - [ ] `API_URL=https://420andgames.shop/api`
  - [ ] `FRONTEND_URL=https://420andgames.shop`
- [ ] Secure .env: `chmod 600 .env`

## Step 5: Database Setup (5 minutes)
- [ ] Open cPanel → MySQL/PostgreSQL Database Manager
- [ ] Create database: `diagnostic_platform`
- [ ] Create user: `diagnostic_user`
- [ ] Assign user to database with ALL privileges
- [ ] Test connection locally:
  ```bash
  psql -h localhost -U diagnostic_user -d diagnostic_platform -c "SELECT 1;"
  ```

## Step 6: Initialize Database Schema (2 minutes)
- [ ] Make sure virtual environment is activated
- [ ] Run migrations:
  ```bash
  python -m backend.app.database_manager --init
  ```
- [ ] Verify tables created: `psql ... -c "\dt"`
- [ ] Check for errors in output

## Step 7: Web Server Configuration (10 minutes)
Choose Apache OR Nginx:

### Apache (.htaccess method - recommended for shared hosting)
- [ ] Verify mod_rewrite enabled: `a2enmod rewrite headers`
- [ ] Copy .htaccess to public_html:
  ```bash
  cp config/apache.htaccess ../.htaccess
  ```
- [ ] Test configuration: `apache2ctl configtest`

### Nginx (if available on cPanel)
- [ ] Copy nginx config: `nano /etc/nginx/sites-available/420andgames.shop`
- [ ] Paste configuration from CPANEL_DEPLOYMENT_GUIDE.md
- [ ] Test: `nginx -t`
- [ ] Reload: `systemctl reload nginx`

## Step 8: SSL Certificate (3 minutes)
- [ ] In cPanel → AutoSSL or Let's Encrypt
- [ ] Select domain: 420andgames.shop
- [ ] Enable auto-renewal
- [ ] Verify certificate after activation:
  ```bash
  curl -I https://420andgames.shop
  ```

## Step 9: Create Startup Script (2 minutes)
- [ ] Create run.sh:
  ```bash
  cat > run.sh << 'EOF'
  #!/bin/bash
  source .venv/bin/activate
  gunicorn -w 4 -b 0.0.0.0:8000 --timeout 120 wsgi:app
  EOF
  ```
- [ ] Make executable: `chmod +x run.sh`

## Step 10: Test Backend (5 minutes)
- [ ] Start application: `./run.sh` or `python -m backend.app.main`
- [ ] In another SSH session, test API:
  ```bash
  curl http://localhost:8000/api/health
  ```
- [ ] Should see: `{"status":"healthy"}`
- [ ] Stop with: Ctrl+C

## Step 11: Setup Process Manager (5 minutes)
### Option A: Systemd service (recommended)
- [ ] Create service file:
  ```bash
  sudo nano /etc/systemd/system/diagnostic-platform.service
  ```
- [ ] Add content from CPANEL_DEPLOYMENT_GUIDE.md
- [ ] Enable: `sudo systemctl enable diagnostic-platform`
- [ ] Start: `sudo systemctl start diagnostic-platform`
- [ ] Check status: `sudo systemctl status diagnostic-platform`

### Option B: cPanel CronJob
- [ ] In cPanel → Cron Jobs
- [ ] Add new: `* * * * * cd /home/user/public_html/diagnostic-platform && ./run.sh`

## Step 12: Deploy Frontend (5 minutes)
- [ ] Navigate to frontend directory: `cd frontend`
- [ ] Build: `npm run build` (if using React/Vue)
- [ ] Copy build to public_html:
  ```bash
  cp -r build/* ../public_html/
  ```
- [ ] Or copy dist for Vue:
  ```bash
  cp -r dist/* ../
  ```

## Step 13: Verify Deployment (10 minutes)
- [ ] Test health endpoint:
  ```bash
  curl -k https://420andgames.shop/api/health
  ```
- [ ] Check API response (should show status and timestamp)
- [ ] Visit domain in browser: https://420andgames.shop
- [ ] Frontend should load
- [ ] Check browser console for errors (F12)
- [ ] Test login page
- [ ] Monitor application logs:
  ```bash
  tail -f logs/app.log
  ```

## Step 14: Setup Monitoring & Logging (5 minutes)
- [ ] Create log rotation script:
  ```bash
  mkdir -p scripts
  nano scripts/rotate_logs.sh
  ```
- [ ] Add log rotation configuration
- [ ] Add to cron: `0 0 * * * cd /path/to/app && bash scripts/rotate_logs.sh`
- [ ] Test: `./scripts/rotate_logs.sh`

## Step 15: Backup Configuration (3 minutes)
- [ ] Create backup script:
  ```bash
  nano scripts/backup.sh
  ```
- [ ] Add backup commands for database and files
- [ ] Make executable: `chmod +x scripts/backup.sh`
- [ ] Add to cron: `0 2 * * * cd /path/to/app && bash scripts/backup.sh`
- [ ] Test backup: `./scripts/backup.sh`

## Post-Deployment Testing
- [ ] [ ] API Health Check
  ```bash
  curl -k https://420andgames.shop/api/health
  ```

- [ ] [ ] Database Connection
  ```bash
  curl -k https://420andgames.shop/api/db-health
  ```

- [ ] [ ] Authentication Test
  ```bash
  curl -k -X POST https://420andgames.shop/api/auth/login \
    -H "Content-Type: application/json" \
    -d '{"username":"admin","password":"admin"}'
  ```

- [ ] [ ] Feature Endpoints
  - [ ] `/api/enterprise/clients` - List clients
  - [ ] `/api/enterprise/reports` - Reporting engine
  - [ ] `/api/enterprise/assets` - Asset manager
  - [ ] `/api/enterprise/billing` - Billing integration

- [ ] [ ] Frontend Loading
  - [ ] Homepage loads
  - [ ] Navigation works
  - [ ] Responsive design (test mobile view)
  - [ ] Assets load (CSS, JS, images)

- [ ] [ ] SSL Certificate
  - [ ] HTTPS works: `https://420andgames.shop`
  - [ ] Certificate valid (check padlock icon)
  - [ ] No mixed content warnings

- [ ] [ ] Error Handling
  - [ ] Test invalid endpoint: `/api/invalid`
  - [ ] Test missing parameters: `/api/clients` without auth
  - [ ] Check error messages are helpful

## Troubleshooting Quick Reference

### Issue: "ModuleNotFoundError: No module named 'backend'"
**Solution**: Make sure you're in the correct directory and virtual environment is activated

### Issue: "Database connection refused"
**Solution**: Check DB_HOST, DB_USER, DB_PASSWORD in .env file

### Issue: "Permission denied" on .env
**Solution**: Run `chmod 600 .env` to secure file

### Issue: "502 Bad Gateway" from web server
**Solution**: Check backend is running: `ps aux | grep gunicorn`

### Issue: "SSL Certificate not found"
**Solution**: Enable AutoSSL in cPanel or check certificate installation

### Issue: "CORS error in browser console"
**Solution**: Check CORS_ORIGINS in .env matches your domain

### Issue: "403 Forbidden" on frontend
**Solution**: Check .htaccess or nginx configuration, may need to add index.html rewrite rule

## Performance Optimization Checklist
- [ ] Enable gzip compression in web server
- [ ] Set cache headers for static files (1 year for versioned assets)
- [ ] Enable browser caching
- [ ] Configure database connection pooling
- [ ] Setup CDN for static assets (optional)
- [ ] Monitor CPU and memory usage
- [ ] Check database query performance
- [ ] Configure rate limiting

## Security Hardening Checklist
- [ ] Change default passwords
- [ ] Enable 2FA for cPanel
- [ ] Remove unnecessary services
- [ ] Configure firewall rules
- [ ] Set file permissions (755 for dirs, 644 for files)
- [ ] Disable directory listing
- [ ] Remove debug information from errors
- [ ] Setup WAF (Web Application Firewall)
- [ ] Enable email notifications for alerts
- [ ] Regular security updates

## Maintenance Schedule
- [ ] **Daily**: Monitor logs, check for errors
- [ ] **Weekly**: Backup database and files
- [ ] **Monthly**: Review security logs, update dependencies
- [ ] **Quarterly**: Full security audit, penetration testing
- [ ] **Yearly**: SSL certificate renewal check

## Estimated Total Time
- **First deployment**: 60-90 minutes
- **Subsequent deployments**: 15-20 minutes
- **Troubleshooting**: 15-45 minutes (depends on issues)

## Support Resources
- CPANEL_DEPLOYMENT_GUIDE.md - Detailed step-by-step guide
- .env.example - Configuration template with all options
- deploy.sh - Automated deployment script
- README.md - General project information
- GitHub Issues - For platform bugs and features

## Final Verification
After completing all steps, verify:
1. ✅ Domain loads via HTTPS
2. ✅ API responds to requests
3. ✅ Frontend renders correctly
4. ✅ Database is connected
5. ✅ Logs are being written
6. ✅ SSL certificate is valid
7. ✅ Backups are scheduled
8. ✅ Monitoring is active

## Deployment Complete!
Your diagnostic platform is now live at https://420andgames.shop

**Next Steps**:
1. Monitor for 24 hours for any issues
2. Collect user feedback
3. Fix any critical bugs
4. Plan feature rollout
5. Setup customer onboarding
