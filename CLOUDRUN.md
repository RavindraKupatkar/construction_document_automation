# Google Cloud Run Deployment Guide
# ASB Document Automation System

## 🎯 Quick Deploy (Automated)

Simply run the deployment script:
```powershell
.\deploy-cloudrun.ps1
```

The script will:
- ✅ Check prerequisites
- ✅ Enable required APIs
- ✅ Build and push container image
- ✅ Deploy to Cloud Run
- ✅ Configure environment variables
- ✅ Test the deployment

---

## 📋 Prerequisites

### 1. Install Google Cloud SDK

**Windows:**
```powershell
# Download and run installer
(New-Object Net.WebClient).DownloadFile('https://dl.google.com/dl/cloudsdk/channels/rapid/GoogleCloudSDKInstaller.exe', 'GoogleCloudSDKInstaller.exe')
.\GoogleCloudSDKInstaller.exe
```

**Or download manually:** https://cloud.google.com/sdk/docs/install

### 2. Login and Configure

```powershell
# Login to Google Cloud
gcloud auth login

# List your projects
gcloud projects list

# Set your project
gcloud config set project YOUR_PROJECT_ID
```

### 3. Create a Google Cloud Project (if needed)

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Click "Select a project" → "New Project"
3. Name it (e.g., "asb-doc-automation")
4. Note the Project ID

---

## 🚀 Manual Deployment Steps

### Step 1: Enable Required APIs

```powershell
# Set project
gcloud config set project YOUR_PROJECT_ID

# Enable APIs
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable vision.googleapis.com
```

### Step 2: Build Container Image

```powershell
cd asb_doc_automation

# Build and push to Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/asb-doc-automation
```

This command:
- Reads the `Dockerfile`
- Builds the container
- Pushes to Google Container Registry
- Takes 3-5 minutes

### Step 3: Deploy to Cloud Run

```powershell
gcloud run deploy asb-doc-automation \
  --image gcr.io/YOUR_PROJECT_ID/asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --set-env-vars "GROQ_API_KEY=your_groq_key,ENVIRONMENT=production,PORT=8080" \
  --max-instances 10 \
  --min-instances 0
```

### Step 4: Get Service URL

```powershell
gcloud run services describe asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --format="value(status.url)"
```

### Step 5: Test Deployment

```powershell
# Get the URL
$URL = gcloud run services describe asb-doc-automation --platform managed --region us-central1 --format="value(status.url)"

# Test health endpoint
Invoke-RestMethod -Uri "$URL/api/v1/health/ping"

# View API docs
Start-Process "$URL/docs"
```

---

## 🔐 Google Cloud Vision API Setup

### Option 1: Use Default Service Account (Recommended)

Cloud Run services run with a default service account. Grant it Vision API access:

```powershell
# Get project ID
$PROJECT_ID = gcloud config get-value project

# Grant Vision API permissions
gcloud projects add-iam-policy-binding $PROJECT_ID `
  --member="serviceAccount:$PROJECT_ID@appspot.gserviceaccount.com" `
  --role="roles/cloudvision.user"
```

### Option 2: Use Service Account Key (Alternative)

1. Create service account:
```powershell
gcloud iam service-accounts create asb-doc-automation \
  --display-name="ASB Document Automation"
```

2. Grant Vision API role:
```powershell
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:asb-doc-automation@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/cloudvision.user"
```

3. Create and download key:
```powershell
gcloud iam service-accounts keys create key.json \
  --iam-account=asb-doc-automation@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

4. Add as secret:
```powershell
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-secrets="GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json:latest"
```

---

## 🔧 Configuration

### Environment Variables

```powershell
# Update environment variables
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "GROQ_API_KEY=your_key,FRONTEND_URL=https://your-app.vercel.app,ENVIRONMENT=production"
```

### Memory and CPU

```powershell
# Increase resources if needed
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --memory 2Gi \
  --cpu 2
```

### Scaling

```powershell
# Configure auto-scaling
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --min-instances 0 \
  --max-instances 100
```

---

## 📊 Monitoring and Logs

### View Logs

```powershell
# Recent logs
gcloud run logs read asb-doc-automation --region us-central1 --limit 50

# Live tail
gcloud run logs tail asb-doc-automation --region us-central1

# Filter by severity
gcloud run logs read asb-doc-automation --region us-central1 --filter="severity>=ERROR"
```

### Service Details

```powershell
# Get service information
gcloud run services describe asb-doc-automation --region us-central1

# List all revisions
gcloud run revisions list --service asb-doc-automation --region us-central1
```

### Monitoring Dashboard

```powershell
# Open Cloud Console
Start-Process "https://console.cloud.google.com/run/detail/us-central1/asb-doc-automation"
```

---

## 💰 Free Tier Limits

Google Cloud Run offers generous free tier:

- **2 million requests** per month
- **360,000 GB-seconds** of memory
- **180,000 vCPU-seconds**
- **1 GB network egress** from North America

**Pricing after free tier:**
- $0.00002400 per request
- $0.00000250 per GB-second (memory)
- $0.00001000 per vCPU-second

**Example:** 100,000 requests/month with 512MB memory ≈ **$0-2/month**

---

## 🚀 Deploy Frontend to Vercel

### Step 1: Get Backend URL

```powershell
$BACKEND_URL = gcloud run services describe asb-doc-automation --platform managed --region us-central1 --format="value(status.url)"
Write-Host "Backend URL: $BACKEND_URL"
```

### Step 2: Deploy to Vercel

1. Go to [vercel.com](https://vercel.com)
2. Import your repository
3. Set root directory: `asb_doc_automation/nextjs-frontend`
4. Add environment variable:
   ```
   NEXT_PUBLIC_API_URL=$BACKEND_URL
   ```
5. Deploy!

### Step 3: Update Backend CORS

```powershell
# After Vercel deployment, update backend
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "FRONTEND_URL=https://your-app.vercel.app"
```

---

## 🔄 Update Deployment

### Update Code

```powershell
# Rebuild and redeploy
cd asb_doc_automation
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/asb-doc-automation
gcloud run deploy asb-doc-automation --image gcr.io/YOUR_PROJECT_ID/asb-doc-automation --region us-central1
```

### Rollback to Previous Version

```powershell
# List revisions
gcloud run revisions list --service asb-doc-automation --region us-central1

# Rollback
gcloud run services update-traffic asb-doc-automation \
  --region us-central1 \
  --to-revisions REVISION_NAME=100
```

---

## 🆘 Troubleshooting

### Build Fails

**Problem:** Container build fails

**Solution:**
```powershell
# Check build logs
gcloud builds log LAST_BUILD_ID

# Common fix: Clean build
cd asb_doc_automation
Remove-Item -Recurse -Force __pycache__, *.pyc, .pytest_cache
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/asb-doc-automation
```

### Service Won't Start

**Problem:** Service deployment succeeds but crashes

**Solution:**
```powershell
# Check logs
gcloud run logs read asb-doc-automation --region us-central1 --limit 100

# Common issues:
# 1. Missing environment variables
# 2. Port not set correctly (must be 8080)
# 3. Google credentials not configured
```

### Cold Starts

**Problem:** First request is slow (5-10 seconds)

**Solution:**
```powershell
# Set minimum instances to keep service warm
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --min-instances 1

# Note: Keeping 1 instance always running uses your free tier quota
```

### Out of Memory

**Problem:** Service crashes with out of memory errors

**Solution:**
```powershell
# Increase memory
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --memory 2Gi
```

### CORS Issues

**Problem:** Frontend can't connect to backend

**Solution:**
```powershell
# Ensure FRONTEND_URL is set correctly
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "FRONTEND_URL=https://your-exact-vercel-url.vercel.app"
```

---

## 🧹 Cleanup

### Delete Service

```powershell
gcloud run services delete asb-doc-automation --region us-central1
```

### Delete Container Images

```powershell
gcloud container images delete gcr.io/YOUR_PROJECT_ID/asb-doc-automation
```

### Delete Project (Complete cleanup)

```powershell
gcloud projects delete YOUR_PROJECT_ID
```

---

## 📞 Useful Links

- **Cloud Run Console:** https://console.cloud.google.com/run
- **Cloud Build History:** https://console.cloud.google.com/cloud-build
- **Container Registry:** https://console.cloud.google.com/gcr
- **Cloud Run Documentation:** https://cloud.google.com/run/docs
- **Pricing Calculator:** https://cloud.google.com/products/calculator

---

## ✅ Post-Deployment Checklist

- [ ] Backend deployed and health check passes
- [ ] Frontend deployed to Vercel
- [ ] FRONTEND_URL environment variable set on backend
- [ ] NEXT_PUBLIC_API_URL set on frontend
- [ ] Google Vision API credentials configured
- [ ] GROQ_API_KEY set
- [ ] Test document generation end-to-end
- [ ] Monitor logs for errors
- [ ] Set up billing alerts (optional)

---

**Need help?** Check the troubleshooting section or run:
```powershell
gcloud run services logs asb-doc-automation --region us-central1
```
