# Run this script in PowerShell to create venv, install dependencies, and run services.
# Usage: Right-click -> Run with PowerShell or `.
un_local.ps1`

$venvPath = "$PSScriptRoot\.venv"
if (-Not (Test-Path $venvPath)) {
    python -m venv $venvPath
}

# Activate venv for the current session
& "$venvPath\Scripts\Activate.ps1"

# Upgrade pip and install requirements
python -m pip install --upgrade pip
pip install -r "$PSScriptRoot\requirements.txt"

Write-Host "Starting Flask API (background)..."
Start-Process -FilePath python -ArgumentList ".\app\model_api.py" -NoNewWindow

Start-Sleep -Seconds 2
Write-Host "You can now run Streamlit with: streamlit run .\app\streamlit_app.py"
Write-Host "Or open the extension and use the popup to send requests to http://localhost:5000/predict"
