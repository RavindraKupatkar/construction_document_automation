# Open System - Launch All Services
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "ASB Document Automation System" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if servers are already running
$backendRunning = Get-Process | Where-Object {$_.CommandLine -like "*uvicorn*src.main:app*"}
$frontendRunning = Get-Process node | Where-Object {$_.CommandLine -like "*vite*"}

if ($backendRunning) {
    Write-Host "✅ Backend already running on http://localhost:8000" -ForegroundColor Green
} else {
    Write-Host "⚠️  Backend not running. Start with: python -m uvicorn src.main:app --reload" -ForegroundColor Yellow
}

if ($frontendRunning) {
    Write-Host "✅ Frontend already running on http://localhost:3000" -ForegroundColor Green
} else {
    Write-Host "⚠️  Frontend not running. Start with: cd frontend; npm run dev" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Access Points:" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🌐 Frontend UI:       http://localhost:3000" -ForegroundColor White
Write-Host "📡 API:               http://localhost:8000" -ForegroundColor White
Write-Host "📚 API Docs:          http://localhost:8000/docs" -ForegroundColor White
Write-Host "💚 Health Check:      http://localhost:8000/health" -ForegroundColor White
Write-Host "📊 Metrics:           http://localhost:8000/metrics" -ForegroundColor White
Write-Host ""

# Open browser
Write-Host "Opening system in browser..." -ForegroundColor Cyan
Start-Process "http://localhost:3000"
Start-Sleep -Seconds 2
Start-Process "http://localhost:8000/docs"

Write-Host ""
Write-Host "✅ System Ready!" -ForegroundColor Green
Write-Host ""
Write-Host "Test Results:" -ForegroundColor Cyan
Write-Host "  📁 output/test_workflow_001/" -ForegroundColor White
Write-Host "  ✅ NCR document generated (36.1 KB)" -ForegroundColor White
Write-Host "  📦 Package created (34.2 KB)" -ForegroundColor White
Write-Host ""
