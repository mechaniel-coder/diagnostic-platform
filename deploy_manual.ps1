# Alternative cPanel Deployment - Using cPanel File Manager
# Since SSH port 22 is timing out, here are alternatives:

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "cPanel Deployment - Alternative Methods" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

$PROJECT_DIR = Get-Location
$archivePath = "$env:TEMP\DiagnosticPlatform_ForUpload.zip"

# Create the archive
Write-Host "[1/3] Creating upload package..." -ForegroundColor Yellow

if (Test-Path $archivePath) {
    Remove-Item $archivePath -Force
}

$excludeDirs = @('.git', '.venv', '__pycache__', '.pytest_cache', '.mypy_cache', 'node_modules', 'bin', 'obj')

Write-Host "Preparing files..." -ForegroundColor Cyan

$tempDir = "$env:TEMP\DiagnosticPlatform_Package"
if (Test-Path $tempDir) {
    Remove-Item $tempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $tempDir -Force | Out-Null

# Copy essential files
$filesToCopy = Get-ChildItem -Path $PROJECT_DIR -Recurse | Where-Object {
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

foreach ($file in $filesToCopy) {
    $relativePath = $file.FullName.Substring($PROJECT_DIR.Path.Length + 1)
    $targetPath = Join-Path $tempDir $relativePath
    $targetDir = Split-Path $targetPath -Parent
    
    if (-not (Test-Path $targetDir)) {
        New-Item -ItemType Directory -Path $targetDir -Force | Out-Null
    }
    Copy-Item $file.FullName -Destination $targetPath -Force
}

Compress-Archive -Path "$tempDir\*" -DestinationPath $archivePath -Force
Remove-Item $tempDir -Recurse -Force

$sizeMB = [math]::Round((Get-Item $archivePath).Length / 1MB, 2)
Write-Host "Package created: $archivePath ($sizeMB MB)" -ForegroundColor Green

# Open file location
Write-Host ""
Write-Host "[2/3] Opening file location..." -ForegroundColor Yellow
explorer.exe "/select,`"$archivePath`""

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "MANUAL DEPLOYMENT INSTRUCTIONS" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Option 1: cPanel File Manager (Easiest)" -ForegroundColor Green
Write-Host "=======================================" -ForegroundColor Green
Write-Host ""
Write-Host "1. LOGIN TO CPANEL:" -ForegroundColor Yellow
Write-Host "   - Go to: https://420andgames.shop:2083" -ForegroundColor White
Write-Host "   - Or: https://cpanel.420andgames.shop" -ForegroundColor White
Write-Host "   - Username: dpneislj" -ForegroundColor White
Write-Host ""
Write-Host "2. OPEN FILE MANAGER:" -ForegroundColor Yellow
Write-Host "   - Find 'File Manager' in cPanel" -ForegroundColor White
Write-Host "   - Click to open" -ForegroundColor White
Write-Host ""
Write-Host "3. NAVIGATE TO public_html:" -ForegroundColor Yellow
Write-Host "   - Click on 'public_html' folder" -ForegroundColor White
Write-Host ""
Write-Host "4. UPLOAD THE ZIP FILE:" -ForegroundColor Yellow
Write-Host "   - Click 'Upload' button at the top" -ForegroundColor White
Write-Host "   - Select: $archivePath" -ForegroundColor White
Write-Host "   - Wait for upload to complete (may take 2-5 minutes)" -ForegroundColor White
Write-Host ""
Write-Host "5. EXTRACT THE ZIP:" -ForegroundColor Yellow
Write-Host "   - Go back to File Manager" -ForegroundColor White
Write-Host "   - Right-click on 'DiagnosticPlatform_ForUpload.zip'" -ForegroundColor White
Write-Host "   - Click 'Extract'" -ForegroundColor White
Write-Host "   - Select 'public_html/DiagnosticPlatform' as destination" -ForegroundColor White
Write-Host ""
Write-Host "6. DELETE THE ZIP FILE:" -ForegroundColor Yellow
Write-Host "   - Right-click the zip file" -ForegroundColor White
Write-Host "   - Click 'Delete'" -ForegroundColor White
Write-Host ""

Write-Host ""
Write-Host "Option 2: Try SSH on Port 2222" -ForegroundColor Green
Write-Host "=======================================" -ForegroundColor Green
Write-Host ""
Write-Host "1. ENABLE SSH IN CPANEL (if not enabled):" -ForegroundColor Yellow
Write-Host "   - Login to cPanel" -ForegroundColor White
Write-Host "   - Security section > SSH Access" -ForegroundColor White
Write-Host "   - Click 'Manage SSH Keys'" -ForegroundColor White
Write-Host "   - Import or generate a key" -ForegroundColor White
Write-Host "   - Authorize the key" -ForegroundColor White
Write-Host ""
Write-Host "2. CONNECT VIA SSH:" -ForegroundColor Yellow
Write-Host "   Try these commands in PowerShell:" -ForegroundColor White
Write-Host ""
Write-Host "   # Try port 2222:" -ForegroundColor Cyan
Write-Host "   ssh -p 2222 dpneislj@420andgames.shop" -ForegroundColor White
Write-Host ""  
Write-Host "   # Or try with IP:" -ForegroundColor Cyan
Write-Host "   ssh -p 2222 dpneislj@126.0.39" -ForegroundColor White
Write-Host ""

Write-Host ""
Write-Host "Option 3: Use FTP (If SSH still fails)" -ForegroundColor Green
Write-Host "=======================================" -ForegroundColor Green
Write-Host ""
Write-Host "1. DOWNLOAD FileZilla (free FTP client):" -ForegroundColor Yellow
Write-Host "   - https://filezilla-project.org/download.php" -ForegroundColor White
Write-Host ""
Write-Host "2. CONNECT TO FTP:" -ForegroundColor Yellow
Write-Host "   - Host: 420andgames.shop" -ForegroundColor White
Write-Host "   - Username: dpneislj" -ForegroundColor White
Write-Host "   - Password: (your cPanel password)" -ForegroundColor White
Write-Host "   - Port: 21" -ForegroundColor White
Write-Host ""
Write-Host "3. UPLOAD FILES:" -ForegroundColor Yellow
Write-Host "   - Navigate to /public_html/DiagnosticPlatform/" -ForegroundColor White
Write-Host "   - Upload all files from: $PROJECT_DIR" -ForegroundColor White
Write-Host ""

Write-Host ""
Write-Host "[3/3] AFTER UPLOAD - Run These Commands:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Once files are uploaded (via any method above), use cPanel Terminal:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Find 'Terminal' in cPanel and click it" -ForegroundColor White
Write-Host "2. Run these commands:" -ForegroundColor White
Write-Host ""
Write-Host "   cd ~/public_html/DiagnosticPlatform" -ForegroundColor Green
Write-Host "   chmod +x deploy.sh" -ForegroundColor Green
Write-Host "   bash deploy.sh" -ForegroundColor Green
Write-Host ""
Write-Host "This will:" -ForegroundColor Cyan
Write-Host "  - Set up Python virtual environment" -ForegroundColor White
Write-Host "  - Install all dependencies" -ForegroundColor White
Write-Host "  - Create .env configuration file" -ForegroundColor White
Write-Host "  - Create startup scripts" -ForegroundColor White
Write-Host ""

Write-Host ""
Write-Host "====================================" -ForegroundColor Cyan
Write-Host "QUICK START CHECKLIST" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "[ ] 1. Login to cPanel (https://420andgames.shop:2083)" -ForegroundColor Yellow
Write-Host "[ ] 2. Open File Manager" -ForegroundColor Yellow
Write-Host "[ ] 3. Upload DiagnosticPlatform_ForUpload.zip" -ForegroundColor Yellow
Write-Host "[ ] 4. Extract to public_html/DiagnosticPlatform" -ForegroundColor Yellow
Write-Host "[ ] 5. Open Terminal in cPanel" -ForegroundColor Yellow
Write-Host "[ ] 6. Run: bash deploy.sh" -ForegroundColor Yellow
Write-Host "[ ] 7. Edit .env file with database credentials" -ForegroundColor Yellow
Write-Host "[ ] 8. Create database in cPanel MySQL" -ForegroundColor Yellow
Write-Host "[ ] 9. Initialize database schema" -ForegroundColor Yellow
Write-Host "[ ] 10. Test: ./run.sh" -ForegroundColor Yellow
Write-Host ""

Write-Host "Archive is ready at: $archivePath" -ForegroundColor Green
Write-Host ""
Write-Host "Press Enter to open cPanel in browser..." -ForegroundColor Yellow
Read-Host

Start-Process "https://420andgames.shop:2083"
