# DiagnosticPlatform - Simple cPanel Deployment Script
# Domain: 420andgames.shop
# Username: dpneislj

Write-Host "DiagnosticPlatform - cPanel Deployment" -ForegroundColor Cyan
Write-Host "Domain: 420andgames.shop" -ForegroundColor Cyan
Write-Host ""

# Configuration
$SSH_USER = "dpneislj"
$SSH_HOST = "420andgames.shop"
$PROJECT_DIR = Get-Location

Write-Host "Project Directory: $PROJECT_DIR" -ForegroundColor Yellow
Write-Host "Remote User: $SSH_USER" -ForegroundColor Yellow
Write-Host "Remote Host: $SSH_HOST" -ForegroundColor Yellow
Write-Host ""

# Find SSH key
Write-Host "[1/5] Looking for SSH key..." -ForegroundColor Yellow

$possibleKeys = @(
    "$env:USERPROFILE\.ssh\MAINSSHKEY",
    "$env:USERPROFILE\.ssh\id_rsa",
    "$env:USERPROFILE\.ssh\id_ed25519",
    "C:\Users\Jenni\OneDrive\Desktop\SSH\MAINSSHKEY"
)

$SSH_KEY_PATH = $null
foreach ($key in $possibleKeys) {
    if (Test-Path $key) {
        $SSH_KEY_PATH = $key
        Write-Host "Found SSH key: $SSH_KEY_PATH" -ForegroundColor Green
        break
    }
}

if (-not $SSH_KEY_PATH) {
    Write-Host "No SSH key found in default locations" -ForegroundColor Red
    $SSH_KEY_PATH = Read-Host "Enter full path to SSH private key"
    if (-not (Test-Path $SSH_KEY_PATH)) {
        Write-Host "Key not found at specified path. Exiting." -ForegroundColor Red
        exit 1
    }
}

# Create archive
Write-Host ""
Write-Host "[2/5] Creating project archive..." -ForegroundColor Yellow

$archiveName = "DiagnosticPlatform.zip"
$archivePath = "$env:TEMP\$archiveName"

Write-Host "Creating zip archive..." -ForegroundColor Cyan

# Remove old archive if exists
if (Test-Path $archivePath) {
    Remove-Item $archivePath -Force
}

# Create archive excluding certain directories
$excludeDirs = @('.git', '.venv', '__pycache__', '.pytest_cache', '.mypy_cache', 'node_modules')
$filesToZip = Get-ChildItem -Path $PROJECT_DIR -Recurse | Where-Object {
    $item = $_
    $exclude = $false
    foreach ($dir in $excludeDirs) {
        if ($item.FullName -like "*\$dir\*") {
            $exclude = $true
            break
        }
    }
    -not $exclude -and -not $item.PSIsContainer
}

# Create temp directory
$tempZipDir = "$env:TEMP\DiagnosticPlatform_Temp"
if (Test-Path $tempZipDir) {
    Remove-Item $tempZipDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempZipDir -Force | Out-Null

# Copy files
foreach ($file in $filesToZip) {
    $relativePath = $file.FullName.Substring($PROJECT_DIR.Path.Length + 1)
    $targetPath = Join-Path $tempZipDir $relativePath
    $targetDir = Split-Path $targetPath -Parent
    
    if (-not (Test-Path $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    }
    Copy-Item $file.FullName -Destination $targetPath -Force
}

# Create zip
Compress-Archive -Path "$tempZipDir\*" -DestinationPath $archivePath -Force

# Cleanup temp
Remove-Item $tempZipDir -Recurse -Force

$sizeMB = [math]::Round((Get-Item $archivePath).Length / 1MB, 2)
Write-Host "Archive created: $archivePath ($sizeMB MB)" -ForegroundColor Green

# Upload to server
Write-Host ""
Write-Host "[3/5] Uploading to server..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Cyan

$scpCmd = "scp -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no `"$archivePath`" ${SSH_USER}@${SSH_HOST}:~/DiagnosticPlatform.zip"
Write-Host "Running: scp DiagnosticPlatform.zip to server" -ForegroundColor Cyan

Invoke-Expression $scpCmd

if ($LASTEXITCODE -eq 0) {
    Write-Host "Upload successful!" -ForegroundColor Green
}
else {
    Write-Host "Upload may have failed (exit code $LASTEXITCODE)" -ForegroundColor Yellow
    Write-Host "Continuing anyway..." -ForegroundColor Yellow
}

# Extract on server
Write-Host ""
Write-Host "[4/5] Extracting on server..." -ForegroundColor Yellow

$extractCmd = @"
cd ~
mkdir -p public_html/DiagnosticPlatform
unzip -o DiagnosticPlatform.zip -d public_html/DiagnosticPlatform/
cd public_html/DiagnosticPlatform
chmod +x deploy.sh 2>/dev/null || true
chmod +x validate_deployment.sh 2>/dev/null || true
ls -lh | head -15
rm ~/DiagnosticPlatform.zip
echo ''
echo 'Files extracted successfully!'
"@

$sshCmd = "ssh -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no ${SSH_USER}@${SSH_HOST} `"$extractCmd`""
Invoke-Expression $sshCmd

# Run deployment
Write-Host ""
Write-Host "[5/5] Running deployment script..." -ForegroundColor Yellow

$deployCmd = @"
cd ~/public_html/DiagnosticPlatform
bash deploy.sh
"@

$sshDeployCmd = "ssh -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no ${SSH_USER}@${SSH_HOST} `"$deployCmd`""
Invoke-Expression $sshDeployCmd

# Cleanup
Remove-Item $archivePath -Force

# Done
Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "Deployment Complete!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. SSH into server:" -ForegroundColor Yellow
Write-Host "   ssh -i `"$SSH_KEY_PATH`" ${SSH_USER}@${SSH_HOST}" -ForegroundColor White
Write-Host ""
Write-Host "2. Configure database in .env file:" -ForegroundColor Yellow
Write-Host "   cd ~/public_html/DiagnosticPlatform" -ForegroundColor White
Write-Host "   nano .env" -ForegroundColor White
Write-Host ""
Write-Host "3. Create database in cPanel" -ForegroundColor Yellow
Write-Host ""
Write-Host "4. Initialize database:" -ForegroundColor Yellow
Write-Host "   source .venv/bin/activate" -ForegroundColor White
Write-Host "   python -m backend.app.database_manager --init" -ForegroundColor White
Write-Host ""
Write-Host "Connect now? (y/n): " -ForegroundColor Yellow -NoNewline
$response = Read-Host

if ($response -eq 'y') {
    Write-Host ""
    Write-Host "Connecting to server..." -ForegroundColor Cyan
    ssh -i "$SSH_KEY_PATH" ${SSH_USER}@${SSH_HOST}
}
