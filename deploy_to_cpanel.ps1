# DiagnosticPlatform - Deploy to cPanel Script
# Domain: 420andgames.shop
# Username: dpneislj

Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║   Diagnostic Platform - cPanel Deployment                     ║" -ForegroundColor Cyan
Write-Host "║   Domain: 420andgames.shop                                     ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Configuration
$SSH_USER = "dpneislj"
$SSH_HOST = "420andgames.shop"
$SSH_KEY_PATH = "$env:USERPROFILE\.ssh\MAINSSHKEY"
$PROJECT_DIR = Get-Location
$REMOTE_DIR = "~/public_html/DiagnosticPlatform"

Write-Host "[INFO] Project Directory: $PROJECT_DIR" -ForegroundColor Yellow
Write-Host "[INFO] Remote User: $SSH_USER" -ForegroundColor Yellow
Write-Host "[INFO] Remote Host: $SSH_HOST" -ForegroundColor Yellow
Write-Host ""

# Step 1: Check if SSH key exists
Write-Host "[1/6] Checking SSH key..." -ForegroundColor Yellow
if (Test-Path $SSH_KEY_PATH) {
    Write-Host "SSH key found at: $SSH_KEY_PATH" -ForegroundColor Green
}
else {
    Write-Host "SSH key not found at default location" -ForegroundColor Red
    Write-Host "Looking for SSH keys..." -ForegroundColor Yellow
    
    # Check common locations
    $possibleKeys = @(
        "$env:USERPROFILE\.ssh\id_rsa",
        "$env:USERPROFILE\.ssh\id_ed25519",
        "$env:USERPROFILE\Downloads\*.pem",
        "C:\Users\Jenni\OneDrive\Desktop\SSH\*.pem",
        "C:\Users\Jenni\OneDrive\Desktop\SSH\*.key"
    )
    
    foreach ($key in $possibleKeys) {
        if (Test-Path $key -PathType Leaf) {
            $SSH_KEY_PATH = $key
            Write-Host "✓ Found key: $SSH_KEY_PATH" -ForegroundColor Green
            break
        }
    }
    
    if (-not (Test-Path $SSH_KEY_PATH)) {
        Write-Host "✗ No SSH key found. Please specify the path:" -ForegroundColor Red
        $SSH_KEY_PATH = Read-Host "Enter full path to SSH private key"
    }
}

# Step 2: Test SSH connection
Write-Host ""
Write-Host "[2/6] Testing SSH connection..." -ForegroundColor Yellow
Write-Host "Testing connection to $SSH_USER@$SSH_HOST" -ForegroundColor Cyan

$testConnection = "exit"
$sshTest = "echo '$testConnection' | ssh -i `"$SSH_KEY_PATH`" -o ConnectTimeout=10 -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST 2>&1"

try {
    $result = Invoke-Expression $sshTest
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ SSH connection successful!" -ForegroundColor Green
    } else {
        Write-Host "⚠ SSH connection test returned exit code: $LASTEXITCODE" -ForegroundColor Yellow
        Write-Host "Continuing anyway..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ SSH test encountered an issue, but we'll try to continue" -ForegroundColor Yellow
}

# Step 3: Create project archive
Write-Host ""
Write-Host "[3/6] Creating project archive..." -ForegroundColor Yellow

$archiveName = "DiagnosticPlatform_$(Get-Date -Format 'yyyyMMdd_HHmmss').zip"
$archivePath = "$env:TEMP\$archiveName"

# Items to exclude from archive
$excludePatterns = @(
    ".git",
    ".venv",
    "__pycache__",
    "*.pyc",
    ".pytest_cache",
    ".mypy_cache",
    "node_modules",
    "app.db",
    "test_*.json",
    "license_*.json",
    "*.log"
)

Write-Host "Creating zip archive (excluding .git, .venv, cache folders)..." -ForegroundColor Cyan

# Create a temporary directory for clean files
$tempDir = "$env:TEMP\DiagnosticPlatform_Clean_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null

# Copy files excluding patterns
Write-Host "Preparing files for upload..." -ForegroundColor Cyan
Get-ChildItem -Path $PROJECT_DIR -Recurse | Where-Object {
    $item = $_
    $shouldExclude = $false
    foreach ($pattern in $excludePatterns) {
        if ($item.FullName -like "*$pattern*") {
            $shouldExclude = $true
            break
        }
    }
    -not $shouldExclude
} | ForEach-Object {
    $targetPath = $_.FullName.Replace($PROJECT_DIR, $tempDir)
    if ($_.PSIsContainer) {
        New-Item -ItemType Directory -Path $targetPath -Force | Out-Null
    } else {
        $targetDir = Split-Path -Parent $targetPath
        if (-not (Test-Path $targetDir)) {
            New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
        }
        Copy-Item -Path $_.FullName -Destination $targetPath -Force
    }
}

# Create zip from temp directory
Compress-Archive -Path "$tempDir\*" -DestinationPath $archivePath -Force
Remove-Item -Path $tempDir -Recurse -Force

$archiveSize = (Get-Item $archivePath).Length / 1MB
Write-Host "✓ Archive created: $archivePath" -ForegroundColor Green
Write-Host "  Size: $([math]::Round($archiveSize, 2)) MB" -ForegroundColor Cyan

# Step 4: Upload archive to server
Write-Host ""
Write-Host "[4/6] Uploading to server..." -ForegroundColor Yellow
Write-Host "This may take a few minutes depending on your connection..." -ForegroundColor Cyan

$remoteTempPath = "~/DiagnosticPlatform_upload.zip"
$scpCommand = "scp -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no `"$archivePath`" $SSH_USER@${SSH_HOST}:$remoteTempPath"

Write-Host "Executing: scp $archiveName to $SSH_USER@$SSH_HOST" -ForegroundColor Cyan
try {
    Invoke-Expression $scpCommand
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Upload successful!" -ForegroundColor Green
    } else {
        Write-Host "✗ Upload failed with exit code: $LASTEXITCODE" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "✗ Upload error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Step 5: Extract and setup on server
Write-Host ""
Write-Host "[5/6] Setting up on server..." -ForegroundColor Yellow

$setupCommands = @"
# Navigate to home directory
cd ~

# Create application directory if it doesn't exist
mkdir -p public_html/DiagnosticPlatform

# Extract archive
echo 'Extracting archive...'
unzip -o DiagnosticPlatform_upload.zip -d public_html/DiagnosticPlatform/

# Navigate to app directory
cd public_html/DiagnosticPlatform

# Make scripts executable
chmod +x deploy.sh 2>/dev/null || true
chmod +x validate_deployment.sh 2>/dev/null || true

# List files to confirm
echo ''
echo 'Files uploaded successfully:'
ls -lh | head -20

# Clean up
cd ~
rm -f DiagnosticPlatform_upload.zip

echo ''
echo '✓ Setup complete!'
"@

$sshCommand = "ssh -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST `"$setupCommands`""

Write-Host "Executing setup commands on server..." -ForegroundColor Cyan
try {
    Invoke-Expression $sshCommand
    Write-Host "✓ Server setup complete!" -ForegroundColor Green
} catch {
    Write-Host "⚠ Setup warning: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Step 6: Run deployment script
Write-Host ""
Write-Host "[6/6] Running automated deployment..." -ForegroundColor Yellow

$deployCommands = @"
cd ~/public_html/DiagnosticPlatform
bash deploy.sh
"@

Write-Host "This will set up Python environment and install dependencies..." -ForegroundColor Cyan
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$sshDeployCommand = "ssh -i `"$SSH_KEY_PATH`" -o StrictHostKeyChecking=no $SSH_USER@$SSH_HOST `"$deployCommands`""
Invoke-Expression $sshDeployCommand

# Cleanup local archive
Write-Host ""
Write-Host "Cleaning up local files..." -ForegroundColor Yellow
Remove-Item -Path $archivePath -Force
Write-Host "✓ Local cleanup complete" -ForegroundColor Green

# Final instructions
Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║   Deployment Complete!                                         ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. SSH into your server to configure:" -ForegroundColor Yellow
Write-Host "   ssh -i `"$SSH_KEY_PATH`" $SSH_USER@$SSH_HOST" -ForegroundColor White
Write-Host ""
Write-Host "2. Edit the .env file with your database credentials:" -ForegroundColor Yellow
Write-Host "   cd ~/public_html/DiagnosticPlatform" -ForegroundColor White
Write-Host "   nano .env" -ForegroundColor White
Write-Host ""
Write-Host "3. Create database in cPanel:" -ForegroundColor Yellow
Write-Host "   - Database name: diagnostic_platform" -ForegroundColor White
Write-Host "   - Username: diagnostic_user" -ForegroundColor White
Write-Host ""
Write-Host "4. Initialize database:" -ForegroundColor Yellow
Write-Host "   source .venv/bin/activate" -ForegroundColor White
Write-Host "   python -m backend.app.database_manager --init" -ForegroundColor White
Write-Host ""
Write-Host "5. Test the application:" -ForegroundColor Yellow
Write-Host "   ./run.sh" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""
Write-Host "Would you like to SSH into the server now? (y/n): " -ForegroundColor Yellow -NoNewline
$response = Read-Host

if ($response -eq 'y' -or $response -eq 'Y') {
    Write-Host ""
    Write-Host "Connecting to $SSH_USER@$SSH_HOST..." -ForegroundColor Cyan
    Write-Host ""
    ssh -i "$SSH_KEY_PATH" $SSH_USER@$SSH_HOST
}
