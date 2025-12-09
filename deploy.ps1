# Quick Deployment Script for ASB Document Automation (PowerShell)
# This script helps you deploy to various free platforms

Write-Host "🚀 ASB Document Automation - Deployment Helper" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Choose your deployment platform:"
Write-Host "1. Vercel (Frontend) + Render (Backend) - Recommended"
Write-Host "2. Railway.app (All-in-One)"
Write-Host "3. Fly.io"
Write-Host "4. Manual deployment"
Write-Host ""

$choice = Read-Host "Enter your choice (1-4)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "📦 Deploying to Vercel + Render" -ForegroundColor Cyan
        Write-Host "================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Step 1: Deploy Backend to Render" -ForegroundColor Yellow
        Write-Host "---------------------------------"
        Write-Host "1. Go to https://render.com"
        Write-Host "2. Sign up with GitHub"
        Write-Host "3. Click 'New +' → 'Web Service'"
        Write-Host "4. Connect this repository: construction_document_automation"
        Write-Host "5. Configure:"
        Write-Host "   - Branch: MVP-1"
        Write-Host "   - Root Directory: asb_doc_automation"
        Write-Host "   - Runtime: Python 3"
        Write-Host "   - Build Command: pip install -r requirements.txt"
        Write-Host "   - Start Command: uvicorn src.presentation.api.app:app --host 0.0.0.0 --port `$PORT"
        Write-Host ""
        Read-Host "Press Enter when backend is deployed..."
        Write-Host ""
        $backend_url = Read-Host "Enter your Render backend URL (e.g., https://your-app.onrender.com)"
        Write-Host ""
        Write-Host "Step 2: Deploy Frontend to Vercel" -ForegroundColor Yellow
        Write-Host "----------------------------------"
        Write-Host "1. Go to https://vercel.com"
        Write-Host "2. Sign up with GitHub"
        Write-Host "3. Click 'Add New Project'"
        Write-Host "4. Import this repository"
        Write-Host "5. Set Root Directory: asb_doc_automation/nextjs-frontend"
        Write-Host "6. Add environment variable:"
        Write-Host "   NEXT_PUBLIC_API_URL=$backend_url"
        Write-Host "7. Click 'Deploy'"
        Write-Host ""
        Read-Host "Press Enter when frontend is deployed..."
        Write-Host ""
        $frontend_url = Read-Host "Enter your Vercel frontend URL (e.g., https://your-app.vercel.app)"
        Write-Host ""
        Write-Host "Step 3: Update Backend CORS" -ForegroundColor Yellow
        Write-Host "---------------------------"
        Write-Host "Go back to Render dashboard and add environment variable:"
        Write-Host "   FRONTEND_URL=$frontend_url"
        Write-Host ""
        Write-Host "✅ Deployment complete!" -ForegroundColor Green
        Write-Host "📍 Frontend: $frontend_url"
        Write-Host "📍 Backend: $backend_url"
    }
    
    "2" {
        Write-Host ""
        Write-Host "🚂 Deploying to Railway.app" -ForegroundColor Cyan
        Write-Host "============================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "1. Go to https://railway.app"
        Write-Host "2. Sign up with GitHub"
        Write-Host "3. Click 'New Project' → 'Deploy from GitHub repo'"
        Write-Host "4. Select this repository"
        Write-Host "5. Railway will auto-detect the configuration"
        Write-Host "6. Add environment variables in dashboard:"
        Write-Host "   - GROQ_API_KEY=your_key"
        Write-Host "   - ENVIRONMENT=production"
        Write-Host ""
        Write-Host "7. For frontend, create a new service:"
        Write-Host "   - Click 'New Service'"
        Write-Host "   - Select same repository"
        Write-Host "   - Set root directory: asb_doc_automation/nextjs-frontend"
        Write-Host ""
        Write-Host "✅ Follow the Railway dashboard for deployment status" -ForegroundColor Green
    }
    
    "3" {
        Write-Host ""
        Write-Host "🪰 Deploying to Fly.io" -ForegroundColor Cyan
        Write-Host "=====================" -ForegroundColor Cyan
        Write-Host ""
        
        # Check if fly is installed
        if (!(Get-Command fly -ErrorAction SilentlyContinue)) {
            Write-Host "Installing Fly CLI..." -ForegroundColor Yellow
            iwr https://fly.io/install.ps1 -useb | iex
            Write-Host ""
            Write-Host "⚠️  Please restart your terminal and run this script again" -ForegroundColor Yellow
            exit
        }
        
        Write-Host "Fly CLI is installed!" -ForegroundColor Green
        Write-Host ""
        Read-Host "Press Enter to login to Fly.io..."
        fly auth login
        
        Write-Host ""
        Write-Host "Deploying backend..." -ForegroundColor Yellow
        Set-Location asb_doc_automation
        fly launch --no-deploy
        
        Write-Host ""
        $groq_key = Read-Host "Enter your GROQ_API_KEY"
        fly secrets set GROQ_API_KEY=$groq_key
        
        Write-Host ""
        Write-Host "Deploying..." -ForegroundColor Yellow
        fly deploy
        
        Write-Host ""
        Write-Host "✅ Backend deployed!" -ForegroundColor Green
        Write-Host "Now deploy the frontend to Vercel (see option 1)"
    }
    
    "4" {
        Write-Host ""
        Write-Host "📖 Manual Deployment" -ForegroundColor Cyan
        Write-Host "===================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Please refer to DEPLOYMENT.md for detailed instructions"
        Write-Host "Opening DEPLOYMENT.md..."
        Start-Process "DEPLOYMENT.md"
    }
    
    default {
        Write-Host "Invalid choice. Please run the script again." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "🎉 Deployment helper completed!" -ForegroundColor Green
Write-Host ""
Write-Host "📚 For troubleshooting, see DEPLOYMENT.md"
Write-Host "🔑 Don't forget to set your API keys as environment variables:"
Write-Host "   - GROQ_API_KEY"
Write-Host "   - GOOGLE_APPLICATION_CREDENTIALS (for Google Cloud Vision)"
Write-Host ""
