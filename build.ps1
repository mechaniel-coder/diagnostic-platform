# Build and run the Free edition client

Write-Host "Building Diagnostic Platform - Free Edition..." -ForegroundColor Cyan
Write-Host ""

# Build the solution
dotnet build "src\Clients\DiagnosticPlatform.Client.Free\DiagnosticPlatform.Client.Free.csproj" --configuration Release

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Build successful!" -ForegroundColor Green
    Write-Host ""
    Write-Host "To run the application:" -ForegroundColor Yellow
    Write-Host "  cd src\Clients\DiagnosticPlatform.Client.Free\bin\Release\net8.0" -ForegroundColor White
    Write-Host "  .\DiagnosticFree.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "Or run directly:" -ForegroundColor Yellow
    Write-Host "  dotnet run --project src\Clients\DiagnosticPlatform.Client.Free\DiagnosticPlatform.Client.Free.csproj" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "Build failed! Check errors above." -ForegroundColor Red
    Write-Host ""
}
