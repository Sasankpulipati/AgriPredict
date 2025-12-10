Write-Host "Checking dependencies..."

# ML Service Setup
Write-Host "1. Setting up ML Service..."
Set-Location "ml_service"
pip install -r requirements.txt
Write-Host "Training initial models..."
python train.py
Set-Location ..

# Backend Setup
Write-Host "2. Setting up Backend..."
Set-Location "server"
npm install
Set-Location ..

Write-Host "3. Starting Services in separate windows..."

# Start ML Service
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd ml_service; uvicorn app:app --reload --port 8000"

# Start Backend Server
# Note: Assumes MongoDB is running at mongodb://localhost:27017/agripredict
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd server; $env:ML_SERVICE_URL='http://localhost:8000'; $env:MONGO_URI='mongodb://localhost:27017/agripredict'; $env:JWT_SECRET='localdevsecret123'; npm run dev"

# Start Frontend Client
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd client; python -m http.server 3000"

Write-Host "------------------------------------------------"
Write-Host "AgriPredict is starting!"
Write-Host "Frontend: http://localhost:3000"
Write-Host "Backend: http://localhost:5000"
Write-Host "ML Service: http://localhost:8000"
Write-Host "------------------------------------------------"
Write-Host "Ensure you have a local MongoDB instance running."
