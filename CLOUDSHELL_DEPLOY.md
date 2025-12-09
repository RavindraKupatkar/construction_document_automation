# Google Cloud Shell Deployment Guide
## Deploy ASB Document Automation in 5 Minutes!

Google Cloud Shell is a browser-based terminal with `gcloud` pre-installed. No local installation needed!

---

## 🚀 Step-by-Step Deployment

### Step 1: Open Google Cloud Shell

1. Go to: **https://console.cloud.google.com**
2. Login with your Google account
3. Click the **Cloud Shell icon** (⌨️) in the top-right corner
4. A terminal will open at the bottom of the page

### Step 2: Clone Your Repository

In the Cloud Shell terminal, run:

```bash
# Clone your repository
git clone https://github.com/RavindraKupatkar/construction_document_automation.git

# Navigate to project
cd construction_document_automation/asb_doc_automation
```

### Step 3: Set Up Google Cloud Project

```bash
# View current project
gcloud config get-value project

# If you need to create a new project:
gcloud projects create YOUR-PROJECT-ID --name="ASB Document Automation"

# Set the project
gcloud config set project YOUR-PROJECT-ID
```

### Step 4: Enable Required APIs

```bash
# Enable all required APIs at once
gcloud services enable \
  run.googleapis.com \
  containerregistry.googleapis.com \
  cloudbuild.googleapis.com \
  vision.googleapis.com
```

This takes about 1-2 minutes.

### Step 5: Set Environment Variables

```bash
# Set your Groq API key (get from console.groq.com)
export GROQ_API_KEY="your_groq_api_key_here"

# Get your project ID
export PROJECT_ID=$(gcloud config get-value project)
```

### Step 6: Build and Deploy!

```bash
# Build the container image (takes 3-5 minutes)
gcloud builds submit --tag gcr.io/$PROJECT_ID/asb-doc-automation

# Deploy to Cloud Run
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
  --min-instances 0
```

### Step 7: Get Your Backend URL

```bash
# Get the deployed service URL
gcloud run services describe asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --format="value(status.url)"
```

**Copy this URL!** You'll need it for the frontend.

### Step 8: Test Your Backend

```bash
# Get the URL
SERVICE_URL=$(gcloud run services describe asb-doc-automation --platform managed --region us-central1 --format="value(status.url)")

# Test health endpoint
curl $SERVICE_URL/api/v1/health/ping

# Should return: {"status":"healthy"}
```

### Step 9: View API Documentation

```bash
echo "API Docs: $SERVICE_URL/docs"
echo "API Alternative: $SERVICE_URL/redoc"
```

Copy the URL and open it in your browser to see the API documentation!

---

## 🎯 Deploy Frontend to Vercel

### Step 1: Go to Vercel

1. Open: **https://vercel.com**
2. Sign up with GitHub
3. Click **"Add New Project"**

### Step 2: Import Repository

1. Select: `construction_document_automation`
2. Set **Root Directory**: `asb_doc_automation/nextjs-frontend`
3. Vercel auto-detects Next.js settings

### Step 3: Add Environment Variable

In the environment variables section:

```
NEXT_PUBLIC_API_URL=YOUR_CLOUD_RUN_URL_FROM_STEP_7
```

(Paste the URL from Step 7 above)

### Step 4: Deploy!

Click **"Deploy"** and wait 2-3 minutes.

### Step 5: Update Backend CORS

Back in Google Cloud Shell, update the backend with your Vercel URL:

```bash
# Replace with your Vercel URL
FRONTEND_URL="https://your-app.vercel.app"

gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "FRONTEND_URL=$FRONTEND_URL,GROQ_API_KEY=$GROQ_API_KEY,ENVIRONMENT=production,PORT=8080"
```

---

## ✅ Verification

### Test Complete Flow

1. **Open your Vercel frontend URL**
2. **Upload test files:**
   - BOQ file (Excel/Word)
   - Project details (Word)
   - WIR image (PNG/JPG)
3. **Select document type** (Method Statement, NCR, or RFI)
4. **Click Generate**
5. **Download generated document**

---

## 📊 Monitoring

### View Logs

```bash
# Recent logs
gcloud run logs read asb-doc-automation --region us-central1 --limit 50

# Live logs (tail)
gcloud run logs tail asb-doc-automation --region us-central1

# Filter errors only
gcloud run logs read asb-doc-automation \
  --region us-central1 \
  --filter="severity>=ERROR"
```

### View Service Details

```bash
gcloud run services describe asb-doc-automation --region us-central1
```

### Open Cloud Console

```bash
echo "https://console.cloud.google.com/run/detail/us-central1/asb-doc-automation/metrics?project=$PROJECT_ID"
```

---

## 🔧 Common Commands

### Update Environment Variables

```bash
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "KEY=VALUE"
```

### Redeploy After Code Changes

```bash
# Pull latest code
cd ~/construction_document_automation/asb_doc_automation
git pull origin MVP-1

# Rebuild and deploy
gcloud builds submit --tag gcr.io/$PROJECT_ID/asb-doc-automation
gcloud run deploy asb-doc-automation \
  --image gcr.io/$PROJECT_ID/asb-doc-automation \
  --region us-central1
```

### Scale Resources

```bash
# Increase memory and CPU
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --memory 2Gi \
  --cpu 2
```

### Delete Service

```bash
gcloud run services delete asb-doc-automation --region us-central1
```

---

## 🆘 Troubleshooting

### Build Fails

**Check build logs:**
```bash
gcloud builds list --limit=5
gcloud builds log LAST_BUILD_ID
```

**Common fixes:**
- Ensure you're in the `asb_doc_automation` directory
- Check `Dockerfile` exists
- Verify `requirements.txt` is present

### Service Won't Start

**Check container logs:**
```bash
gcloud run logs read asb-doc-automation --region us-central1 --limit 100
```

**Common issues:**
- Missing `GROQ_API_KEY` environment variable
- Port not set to 8080
- Python dependencies missing

### Frontend Can't Connect

**Check CORS settings:**
```bash
# Verify FRONTEND_URL is set
gcloud run services describe asb-doc-automation \
  --region us-central1 \
  --format="value(spec.template.spec.containers[0].env)"
```

**Update if needed:**
```bash
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --set-env-vars "FRONTEND_URL=https://your-vercel-url.vercel.app"
```

### Out of Memory

```bash
# Increase memory to 2GB
gcloud run services update asb-doc-automation \
  --region us-central1 \
  --memory 2Gi
```

---

## 💰 Free Tier Limits

Your deployment uses:
- ✅ **Cloud Run**: 2M requests/month free
- ✅ **Container Registry**: 0.5GB storage free
- ✅ **Cloud Build**: 120 build-minutes/day free
- ✅ **Vision API**: 1,000 requests/month free

**Estimated cost with moderate usage:** $0-2/month

---

## 🎉 Success!

You now have:
- ✅ Backend running on Google Cloud Run
- ✅ Frontend deployed on Vercel
- ✅ Automatic HTTPS
- ✅ Global CDN
- ✅ Auto-scaling
- ✅ Zero cost for low traffic

### Your URLs:
- **Frontend**: `https://your-app.vercel.app`
- **Backend**: `https://asb-doc-automation-xxx-uc.a.run.app`
- **API Docs**: `https://asb-doc-automation-xxx-uc.a.run.app/docs`

---

## 📞 Need Help?

Run in Cloud Shell:
```bash
# Check service status
gcloud run services describe asb-doc-automation --region us-central1

# View recent logs
gcloud run logs read asb-doc-automation --region us-central1 --limit 50
```

**Documentation:**
- Cloud Run: https://cloud.google.com/run/docs
- Cloud Shell: https://cloud.google.com/shell/docs

---

**Happy Deploying! 🚀**
