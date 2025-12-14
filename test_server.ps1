# Test script to verify Streamlit server is running
Write-Host "Testing SuryaVerify AI Server..." -ForegroundColor Cyan
Write-Host ""

$url = "http://localhost:8501"
$maxRetries = 5
$retryCount = 0
$success = $false

while ($retryCount -lt $maxRetries -and -not $success) {
    $retryCount++
    Write-Host "Attempt $retryCount of $maxRetries..." -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri $url -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
        Write-Host "✅ Server is running!" -ForegroundColor Green
        Write-Host "   Status Code: $($response.StatusCode)" -ForegroundColor Green
        Write-Host "   URL: $url" -ForegroundColor Green
        Write-Host ""
        Write-Host "You can now open your browser and navigate to:" -ForegroundColor Cyan
        Write-Host "   $url" -ForegroundColor White
        $success = $true
    } catch {
        if ($retryCount -lt $maxRetries) {
            Write-Host "   Waiting for server to start..." -ForegroundColor Yellow
            Start-Sleep -Seconds 2
        } else {
            Write-Host "❌ Server is not responding" -ForegroundColor Red
            Write-Host "   Error: $($_.Exception.Message)" -ForegroundColor Red
            Write-Host ""
            Write-Host "Please check:" -ForegroundColor Yellow
            Write-Host "   1. Is the server running? (run start_ui.bat or run_ui.bat)" -ForegroundColor White
            Write-Host "   2. Check for errors in the server console" -ForegroundColor White
            Write-Host "   3. Try restarting the server" -ForegroundColor White
        }
    }
}

if ($success) {
    Write-Host ""
    Write-Host "Opening browser..." -ForegroundColor Cyan
    Start-Process $url
}
