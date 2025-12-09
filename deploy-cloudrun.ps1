#!/usr/bin/env pwsh
# Google Cloud Run Deployment Script for ASB Document Automation

Write-Host "☁️  Google Cloud Run Deployment" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$PROJECT_ID = ""
$SERVICE_NAME = "asb-doc-automation"
$REGION = "us-central1"
$IMAGE_NAME = "gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Check if gcloud is installed
Write-Host "Checking Google Cloud SDK..." -ForegroundColor Yellow
if (!(Get-Command gcloud -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Google Cloud SDK not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Google Cloud SDK:"
    Write-Host "https://cloud.google.com/sdk/docs/install"
    Write-Host ""
    Write-Host "Or use the quick installer:"
    Write-Host "powershell -Command `"(New-Object Net.WebClient).DownloadFile('https://dl.google.com/dl/cloudsdk/channels/rapid/GoogleCloudSDKInstaller.exe', 'GoogleCloudSDKInstaller.exe'); .\GoogleCloudSDKInstaller.exe`""
    exit 1
}

Write-Host "✅ Google Cloud SDK found" -ForegroundColor Green
Write-Host ""

# Get or prompt for project ID
Write-Host "Step 1: Google Cloud Project Setup" -ForegroundColor Cyan
Write-Host "-----------------------------------" -ForegroundColor Cyan

$current_project = (gcloud config get-value project 2>$null)
if ($current_project) {
    Write-Host "Current project: $current_project"
    $use_current = Read-Host "Use this project? (Y/n)"
    if ($use_current -eq "" -or $use_current -eq "Y" -or $use_current -eq "y") {
        $PROJECT_ID = $current_project
    }
}

if (!$PROJECT_ID) {
    Write-Host ""
    Write-Host "Available projects:"
    gcloud projects list
    Write-Host ""
    $PROJECT_ID = Read-Host "Enter your Google Cloud Project ID"
}

Write-Host ""
Write-Host "Setting project to: $PROJECT_ID" -ForegroundColor Yellow
gcloud config set project $PROJECT_ID

# Update image name with actual project ID
$IMAGE_NAME = "gcr.io/$PROJECT_ID/$SERVICE_NAME"

Write-Host ""
Write-Host "Step 2: Enable Required APIs" -ForegroundColor Cyan
Write-Host "-----------------------------" -ForegroundColor Cyan

Write-Host "Enabling Cloud Run API..."
gcloud services enable run.googleapis.com

Write-Host "Enabling Container Registry API..."
gcloud services enable containerregistry.googleapis.com

Write-Host "Enabling Cloud Build API..."
gcloud services enable cloudbuild.googleapis.com

Write-Host "Enabling Cloud Vision API (if not already enabled)..."
gcloud services enable vision.googleapis.com

Write-Host "✅ APIs enabled" -ForegroundColor Green
Write-Host ""

# Get environment variables
Write-Host "Step 3: Environment Variables" -ForegroundColor Cyan
Write-Host "------------------------------" -ForegroundColor Cyan

$GROQ_API_KEY = Read-Host "Enter your GROQ_API_KEY"

Write-Host ""
Write-Host "For Google Cloud credentials:"
Write-Host "Since you're deploying on Google Cloud, Cloud Run can use"
Write-Host "the default service account with Vision API permissions."
Write-Host ""

$use_default_sa = Read-Host "Use default service account for Google Vision API? (Y/n)"

Write-Host ""
Write-Host "Step 4: Building Container Image" -ForegroundColor Cyan
Write-Host "---------------------------------" -ForegroundColor Cyan

Write-Host "Building and pushing container image to Google Container Registry..."
Write-Host "This may take a few minutes..."
Write-Host ""

Set-Location asb_doc_automation

# Submit build to Cloud Build
gcloud builds submit --tag $IMAGE_NAME

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Container image built and pushed" -ForegroundColor Green
Write-Host ""

Write-Host "Step 5: Deploying to Cloud Run" -ForegroundColor Cyan
Write-Host "-------------------------------" -ForegroundColor Cyan

Write-Host "Deploying service..."
Write-Host ""

# Deploy to Cloud Run
if ($use_default_sa -eq "" -or $use_default_sa -eq "Y" -or $use_default_sa -eq "y") {
    # Grant Vision API permissions to default service account
    $default_sa = "$PROJECT_ID@appspot.gserviceaccount.com"
    
    Write-Host "Granting Vision API permissions to service account..."
    gcloud projects add-iam-policy-binding $PROJECT_ID `
        --member="serviceAccount:$default_sa" `
        --role="roles/cloudvision.user" 2>$null
    
    # Deploy with default service account
    gcloud run deploy $SERVICE_NAME `
        --image $IMAGE_NAME `
        --platform managed `
        --region $REGION `
        --allow-unauthenticated `
        --memory 1Gi `
        --cpu 1 `
        --timeout 300 `
        --set-env-vars "GROQ_API_KEY=$GROQ_API_KEY,ENVIRONMENT=production,PORT=8080" `
        --max-instances 10 `
        --min-instances 0
} else {
    # Deploy without Google credentials (user will upload manually)
    gcloud run deploy $SERVICE_NAME `
        --image $IMAGE_NAME `
        --platform managed `
        --region $REGION `
        --allow-unauthenticated `
        --memory 1Gi `
        --cpu 1 `
        --timeout 300 `
        --set-env-vars "GROQ_API_KEY=$GROQ_API_KEY,ENVIRONMENT=production,PORT=8080" `
        --max-instances 10 `
        --min-instances 0
    
    Write-Host ""
    Write-Host "⚠️  You'll need to add GOOGLE_APPLICATION_CREDENTIALS manually" -ForegroundColor Yellow
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Deployment failed!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✅ Backend deployed successfully!" -ForegroundColor Green
Write-Host ""

# Get the service URL
$SERVICE_URL = gcloud run services describe $SERVICE_NAME --platform managed --region $REGION --format="value(status.url)"

Write-Host "=====================================" -ForegroundColor Green
Write-Host "🎉 DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Backend URL: $SERVICE_URL" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Test your backend: $SERVICE_URL/api/v1/health/ping"
Write-Host "2. Deploy frontend to Vercel with this backend URL"
Write-Host "3. Update Cloud Run service with frontend URL:"
Write-Host "   gcloud run services update $SERVICE_NAME --region $REGION --set-env-vars `"FRONTEND_URL=https://your-app.vercel.app`""
Write-Host ""
Write-Host "📚 API Documentation: $SERVICE_URL/docs" -ForegroundColor Cyan
Write-Host ""

# Test the health endpoint
Write-Host "Testing health endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$SERVICE_URL/api/v1/health/ping" -Method Get
    Write-Host "✅ Health check passed!" -ForegroundColor Green
    Write-Host "Response: $($response | ConvertTo-Json)" -ForegroundColor Gray
} catch {
    Write-Host "⚠️  Health check failed. Please check logs:" -ForegroundColor Yellow
    Write-Host "   gcloud run logs read $SERVICE_NAME --region $REGION --limit 50"
}

Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Cyan
Write-Host "  View logs:    gcloud run logs read $SERVICE_NAME --region $REGION --limit 50"
Write-Host "  View service: gcloud run services describe $SERVICE_NAME --region $REGION"
Write-Host "  Update env:   gcloud run services update $SERVICE_NAME --region $REGION --set-env-vars `"KEY=VALUE`""
Write-Host "  Delete:       gcloud run services delete $SERVICE_NAME --region $REGION"
Write-Host ""
