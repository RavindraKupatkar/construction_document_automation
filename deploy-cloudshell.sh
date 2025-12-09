#!/bin/bash
# One-Command Cloud Shell Deployment Script
# Run this in Google Cloud Shell

set -e  # Exit on error

echo "🚀 ASB Document Automation - Cloud Shell Deployment"
echo "===================================================="
echo ""

# Get project ID
PROJECT_ID=$(gcloud config get-value project)

if [ -z "$PROJECT_ID" ]; then
    echo "❌ No project selected. Please run: gcloud config set project YOUR-PROJECT-ID"
    exit 1
fi

echo "📍 Project: $PROJECT_ID"
echo ""

# Prompt for Groq API key if not set
if [ -z "$GROQ_API_KEY" ]; then
    echo "Please enter your Groq API key (from console.groq.com):"
    read -r GROQ_API_KEY
    export GROQ_API_KEY
fi

echo ""
echo "Step 1/5: Enabling required APIs..."
gcloud services enable \
  run.googleapis.com \
  containerregistry.googleapis.com \
  cloudbuild.googleapis.com \
  vision.googleapis.com \
  --quiet

echo "✅ APIs enabled"
echo ""

echo "Step 2/5: Building container image..."
echo "This will take 3-5 minutes..."
gcloud builds submit --tag gcr.io/$PROJECT_ID/asb-doc-automation --quiet

echo "✅ Container built"
echo ""

echo "Step 3/5: Deploying to Cloud Run..."
gcloud run deploy asb-doc-automation \
  --image gcr.io/$PROJECT_ID/asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --set-env-vars "GROQ_API_KEY=$GROQ_API_KEY,ENVIRONMENT=production,PORT=8080" \
  --max-instances 10 \
  --min-instances 0 \
  --quiet

echo "✅ Deployed to Cloud Run"
echo ""

echo "Step 4/5: Getting service URL..."
SERVICE_URL=$(gcloud run services describe asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --format="value(status.url)")

echo "✅ Service URL: $SERVICE_URL"
echo ""

echo "Step 5/5: Testing deployment..."
if curl -s "$SERVICE_URL/api/v1/health/ping" | grep -q "healthy"; then
    echo "✅ Health check passed!"
else
    echo "⚠️  Health check failed. Check logs:"
    echo "   gcloud run logs read asb-doc-automation --region us-central1 --limit 50"
fi

echo ""
echo "======================================"
echo "🎉 DEPLOYMENT SUCCESSFUL!"
echo "======================================"
echo ""
echo "📍 Backend URL: $SERVICE_URL"
echo "📚 API Docs: $SERVICE_URL/docs"
echo ""
echo "Next Steps:"
echo "1. Test API: curl $SERVICE_URL/api/v1/health/ping"
echo "2. Deploy frontend to Vercel with this backend URL"
echo "3. Update backend with frontend URL:"
echo "   gcloud run services update asb-doc-automation --region us-central1 \\"
echo "     --set-env-vars \"FRONTEND_URL=https://your-app.vercel.app\""
echo ""
echo "View logs: gcloud run logs read asb-doc-automation --region us-central1 --limit 50"
echo ""
