#!/bin/bash
# Quick Deployment Script for ASB Document Automation
# This script helps you deploy to various free platforms

echo "🚀 ASB Document Automation - Deployment Helper"
echo "================================================"
echo ""
echo "Choose your deployment platform:"
echo "1. Vercel (Frontend) + Render (Backend) - Recommended"
echo "2. Railway.app (All-in-One)"
echo "3. Fly.io"
echo "4. Manual deployment"
echo ""
read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "📦 Deploying to Vercel + Render"
        echo "================================"
        echo ""
        echo "Step 1: Deploy Backend to Render"
        echo "---------------------------------"
        echo "1. Go to https://render.com"
        echo "2. Sign up with GitHub"
        echo "3. Click 'New +' → 'Web Service'"
        echo "4. Connect this repository: construction_document_automation"
        echo "5. Configure:"
        echo "   - Branch: MVP-1"
        echo "   - Root Directory: asb_doc_automation"
        echo "   - Runtime: Python 3"
        echo "   - Build Command: pip install -r requirements.txt"
        echo "   - Start Command: uvicorn src.presentation.api.app:app --host 0.0.0.0 --port \$PORT"
        echo ""
        read -p "Press Enter when backend is deployed..."
        echo ""
        read -p "Enter your Render backend URL (e.g., https://your-app.onrender.com): " backend_url
        echo ""
        echo "Step 2: Deploy Frontend to Vercel"
        echo "----------------------------------"
        echo "1. Go to https://vercel.com"
        echo "2. Sign up with GitHub"
        echo "3. Click 'Add New Project'"
        echo "4. Import this repository"
        echo "5. Set Root Directory: asb_doc_automation/nextjs-frontend"
        echo "6. Add environment variable:"
        echo "   NEXT_PUBLIC_API_URL=$backend_url"
        echo "7. Click 'Deploy'"
        echo ""
        read -p "Press Enter when frontend is deployed..."
        echo ""
        read -p "Enter your Vercel frontend URL (e.g., https://your-app.vercel.app): " frontend_url
        echo ""
        echo "Step 3: Update Backend CORS"
        echo "---------------------------"
        echo "Go back to Render dashboard and add environment variable:"
        echo "   FRONTEND_URL=$frontend_url"
        echo ""
        echo "✅ Deployment complete!"
        echo "📍 Frontend: $frontend_url"
        echo "📍 Backend: $backend_url"
        ;;
    
    2)
        echo ""
        echo "🚂 Deploying to Railway.app"
        echo "============================"
        echo ""
        echo "1. Go to https://railway.app"
        echo "2. Sign up with GitHub"
        echo "3. Click 'New Project' → 'Deploy from GitHub repo'"
        echo "4. Select this repository"
        echo "5. Railway will auto-detect the configuration"
        echo "6. Add environment variables in dashboard:"
        echo "   - GROQ_API_KEY=your_key"
        echo "   - ENVIRONMENT=production"
        echo ""
        echo "7. For frontend, create a new service:"
        echo "   - Click 'New Service'"
        echo "   - Select same repository"
        echo "   - Set root directory: asb_doc_automation/nextjs-frontend"
        echo ""
        echo "✅ Follow the Railway dashboard for deployment status"
        ;;
    
    3)
        echo ""
        echo "🪰 Deploying to Fly.io"
        echo "====================="
        echo ""
        echo "Installing Fly CLI..."
        
        # Check if fly is installed
        if ! command -v fly &> /dev/null; then
            echo "Installing Fly CLI..."
            curl -L https://fly.io/install.sh | sh
            echo ""
            echo "⚠️  Please restart your terminal and run this script again"
            exit 0
        fi
        
        echo "Fly CLI is installed!"
        echo ""
        read -p "Press Enter to login to Fly.io..."
        fly auth login
        
        echo ""
        echo "Deploying backend..."
        cd asb_doc_automation
        fly launch --no-deploy
        
        echo ""
        read -p "Enter your GROQ_API_KEY: " groq_key
        fly secrets set GROQ_API_KEY=$groq_key
        
        echo ""
        echo "Deploying..."
        fly deploy
        
        echo ""
        echo "✅ Backend deployed!"
        echo "Now deploy the frontend to Vercel (see option 1)"
        ;;
    
    4)
        echo ""
        echo "📖 Manual Deployment"
        echo "==================="
        echo ""
        echo "Please refer to DEPLOYMENT.md for detailed instructions"
        echo "Opening DEPLOYMENT.md..."
        
        if [[ "$OSTYPE" == "darwin"* ]]; then
            open DEPLOYMENT.md
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            xdg-open DEPLOYMENT.md
        else
            echo "Please manually open DEPLOYMENT.md"
        fi
        ;;
    
    *)
        echo "Invalid choice. Please run the script again."
        exit 1
        ;;
esac

echo ""
echo "🎉 Deployment helper completed!"
echo ""
echo "📚 For troubleshooting, see DEPLOYMENT.md"
echo "🔑 Don't forget to set your API keys as environment variables:"
echo "   - GROQ_API_KEY"
echo "   - GOOGLE_APPLICATION_CREDENTIALS (for Google Cloud Vision)"
echo ""
