# Free Deployment Guide for ASB Document Automation

This guide provides step-by-step instructions for deploying the ASB Document Automation System using **completely free** resources.

## 📋 Table of Contents

- [Deployment Options](#deployment-options)
- [Option 1: Vercel + Render (Recommended)](#option-1-vercel--render-recommended)
- [Option 2: Railway.app (All-in-One)](#option-2-railwayapp-all-in-one)
- [Option 3: Fly.io](#option-3-flyio)
- [Option 4: Google Cloud Run (Free Tier)](#option-4-google-cloud-run-free-tier)
- [Environment Variables Setup](#environment-variables-setup)
- [Post-Deployment Steps](#post-deployment-steps)

---

## 🎯 Deployment Options

| Platform | Frontend | Backend | Database | Free Tier Limits |
|----------|----------|---------|----------|------------------|
| **Vercel + Render** | ✅ Vercel | ✅ Render | SQLite on disk | Best for production |
| **Railway.app** | ✅ Railway | ✅ Railway | SQLite | 500 hrs/month, $5 credit |
| **Fly.io** | ✅ Fly.io | ✅ Fly.io | SQLite | 3 VMs, 160GB bandwidth |
| **Google Cloud Run** | ❌ | ✅ GCR | SQLite | 2M requests/month |

---

## Option 1: Vercel + Render (Recommended) ⭐

### Why This Option?
- ✅ **Best performance** for Next.js frontend
- ✅ **Generous free tiers**
- ✅ **Easy to set up**
- ✅ **Automatic HTTPS**
- ✅ **Good for production use**

### A. Deploy Frontend to Vercel

#### 1. Prerequisites
```bash
# Install Vercel CLI (optional)
npm i -g vercel
```

#### 2. Prepare Frontend for Deployment

Create `vercel.json` in `asb_doc_automation/nextjs-frontend/`:
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "devCommand": "npm run dev",
  "installCommand": "npm install",
  "framework": "nextjs",
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://your-backend-url.onrender.com/api/:path*"
    }
  ]
}
```

#### 3. Deploy to Vercel

**Method 1: Using Vercel Dashboard (Easiest)**
1. Go to [vercel.com](https://vercel.com)
2. Sign up with GitHub
3. Click "Add New Project"
4. Import your GitHub repository
5. Set root directory to `asb_doc_automation/nextjs-frontend`
6. Vercel auto-detects Next.js
7. Add environment variables:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.onrender.com
   ```
8. Click "Deploy"

**Method 2: Using CLI**
```bash
cd asb_doc_automation/nextjs-frontend
vercel login
vercel --prod
```

#### 4. Update API Client

Update `asb_doc_automation/nextjs-frontend/src/lib/api-client.ts`:
```typescript
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
```

### B. Deploy Backend to Render

#### 1. Create `render.yaml` in project root

```yaml
services:
  - type: web
    name: asb-doc-automation-api
    env: python
    region: oregon
    plan: free
    branch: MVP-1
    buildCommand: pip install -r asb_doc_automation/requirements.txt
    startCommand: cd asb_doc_automation && uvicorn src.presentation.api.app:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: GROQ_API_KEY
        sync: false
      - key: GOOGLE_APPLICATION_CREDENTIALS
        value: /etc/secrets/google_credentials.json
      - key: ENVIRONMENT
        value: production
      - key: FRONTEND_URL
        sync: false
    healthCheckPath: /api/v1/health/ping
```

#### 2. Deploy to Render

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name**: `asb-doc-automation-api`
   - **Branch**: `MVP-1`
   - **Root Directory**: `asb_doc_automation`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn src.presentation.api.app:app --host 0.0.0.0 --port $PORT`

6. Add Environment Variables:
   ```
   GROQ_API_KEY=your_groq_api_key
   ENVIRONMENT=production
   FRONTEND_URL=https://your-app.vercel.app
   ```

7. For Google Cloud credentials:
   - Go to "Environment" → "Secret Files"
   - Add file: `/etc/secrets/google_credentials.json`
   - Paste your Google Cloud credentials JSON

8. Click "Create Web Service"

#### 3. Update CORS Settings

The backend will automatically allow your Vercel frontend URL once you set `FRONTEND_URL`.

---

## Option 2: Railway.app (All-in-One) 🚂

### Why Railway?
- ✅ Deploy both frontend and backend together
- ✅ $5 free credit monthly
- ✅ ~500 hours of runtime
- ✅ Easy database management

### Deployment Steps

#### 1. Create `railway.json` in project root

```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "cd asb_doc_automation && python main.py start",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

#### 2. Create `Procfile` in project root

```
web: cd asb_doc_automation && uvicorn src.presentation.api.app:app --host 0.0.0.0 --port $PORT
```

#### 3. Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway auto-detects Python and Node.js
6. Add environment variables in Railway dashboard:
   ```
   GROQ_API_KEY=your_key
   ENVIRONMENT=production
   PORT=8000
   ```

7. For frontend, create a new service:
   - Click "New Service"
   - Select same repository
   - Set root directory: `asb_doc_automation/nextjs-frontend`
   - Railway auto-detects Next.js

8. Connect services using Railway's internal networking

---

## Option 3: Fly.io 🪰

### Why Fly.io?
- ✅ 3 shared VMs free
- ✅ 160GB bandwidth/month
- ✅ Persistent volumes
- ✅ Great for Python apps

### Deployment Steps

#### 1. Install Fly CLI

```bash
# Windows
powershell -Command "iwr https://fly.io/install.ps1 -useb | iex"

# Verify installation
fly version
```

#### 2. Login and Initialize

```bash
fly auth login
cd asb_doc_automation
fly launch --no-deploy
```

#### 3. Create `fly.toml` in `asb_doc_automation/`

```toml
app = "asb-doc-automation"
primary_region = "ord"

[build]
  builder = "paketobuildpacks/builder:base"

[env]
  PORT = "8000"
  ENVIRONMENT = "production"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]

[[services]]
  protocol = "tcp"
  internal_port = 8000

  [[services.ports]]
    port = 80
    handlers = ["http"]

  [[services.ports]]
    port = 443
    handlers = ["tls", "http"]

[mounts]
  source = "asb_data"
  destination = "/data"
```

#### 4. Set Secrets

```bash
fly secrets set GROQ_API_KEY=your_groq_api_key
fly secrets set GOOGLE_APPLICATION_CREDENTIALS="$(cat ../google_cloud_credentials.json)"
```

#### 5. Deploy

```bash
fly deploy
```

#### 6. Deploy Frontend

```bash
cd nextjs-frontend
fly launch --name asb-doc-automation-frontend
fly deploy
```

---

## Option 4: Google Cloud Run (Free Tier) ☁️

### Why Google Cloud Run?
- ✅ 2 million requests/month free
- ✅ 360,000 GB-seconds memory
- ✅ Scales to zero (no cost when idle)
- ✅ Integrated with Google Cloud Vision

### Prerequisites

```bash
# Install Google Cloud SDK
# Download from: https://cloud.google.com/sdk/docs/install
```

### Deployment Steps

#### 1. Create `Dockerfile` in `asb_doc_automation/`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8080

# Set environment
ENV PORT=8080
ENV ENVIRONMENT=production

# Run application
CMD uvicorn src.presentation.api.app:app --host 0.0.0.0 --port $PORT
```

#### 2. Build and Deploy

```bash
# Login to Google Cloud
gcloud auth login

# Set project
gcloud config set project YOUR_PROJECT_ID

# Build container
cd asb_doc_automation
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/asb-doc-automation

# Deploy to Cloud Run
gcloud run deploy asb-doc-automation \
  --image gcr.io/YOUR_PROJECT_ID/asb-doc-automation \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GROQ_API_KEY=your_key \
  --set-env-vars ENVIRONMENT=production
```

#### 3. Deploy Frontend to Vercel

Use the Vercel deployment steps from Option 1, pointing to your Cloud Run backend URL.

---

## 🔐 Environment Variables Setup

### Required Environment Variables

#### Backend (.env)
```bash
# Application
APP_NAME=ASB Document Automation
APP_VERSION=0.1.0
ENVIRONMENT=production
DEBUG=false

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Frontend URL (set after frontend deployment)
FRONTEND_URL=https://your-app.vercel.app

# CORS Origins
CORS_ORIGINS=["https://your-app.vercel.app"]

# External Services
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.1-70b-versatile
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json

# File Storage (adjust for deployment platform)
INPUT_DIR=./input
OUTPUT_DIR=./output
TEMPLATES_DIR=./templates
LOGS_DIR=./logs

# Logging
LOG_LEVEL=INFO
```

#### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=https://your-backend-url.onrender.com
```

### Getting API Keys (Free)

#### 1. Groq API Key
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up (free)
3. Go to API Keys section
4. Create new API key
5. Copy the key

#### 2. Google Cloud Vision API
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project
3. Enable Cloud Vision API (free tier: 1,000 requests/month)
4. Create service account:
   - IAM & Admin → Service Accounts
   - Create Service Account
   - Grant role: Cloud Vision API User
5. Create JSON key and download

---

## 📦 Pre-Deployment Checklist

### 1. Update Settings for Production

Create `asb_doc_automation/config/production.py`:
```python
from .settings import Settings

class ProductionSettings(Settings):
    ENVIRONMENT: str = "production"
    DEBUG: bool = False
    
    # Use environment-specific paths
    INPUT_DIR: str = "/tmp/input"
    OUTPUT_DIR: str = "/tmp/output"
    LOGS_DIR: str = "/tmp/logs"
    
    # Increase security
    API_WORKERS: int = 4
```

### 2. Update main.py for Production

Add to `asb_doc_automation/main.py`:
```python
import os

if os.getenv("ENVIRONMENT") == "production":
    from config.production import ProductionSettings
    settings = ProductionSettings()
```

### 3. Create directories on startup

Add to `asb_doc_automation/src/presentation/api/app.py`:
```python
@app.on_event("startup")
async def create_directories():
    """Create necessary directories on startup."""
    import os
    from config.settings import settings
    
    os.makedirs(settings.INPUT_DIR, exist_ok=True)
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    os.makedirs(settings.LOGS_DIR, exist_ok=True)
    os.makedirs(settings.TEMPLATES_DIR, exist_ok=True)
```

---

## 🚀 Post-Deployment Steps

### 1. Test Health Endpoints

```bash
# Backend health check
curl https://your-backend-url.onrender.com/api/v1/health/ping

# Expected response: {"status": "healthy"}
```

### 2. Test Frontend

1. Navigate to your Vercel URL
2. Try uploading a test document
3. Check if API calls are working

### 3. Monitor Logs

#### Render
- Dashboard → Your Service → Logs

#### Vercel
- Dashboard → Your Project → Deployments → View Logs

#### Railway
- Dashboard → Your Project → Logs tab

#### Fly.io
```bash
fly logs
```

### 4. Set Up Custom Domain (Optional but Free)

#### Vercel
1. Dashboard → Your Project → Settings → Domains
2. Add your domain
3. Update DNS records

#### Render
1. Dashboard → Your Service → Settings → Custom Domain
2. Add domain and update DNS

---

## 💡 Tips for Free Tier Optimization

### 1. Reduce Cold Starts
```python
# Add this to keep services warm (Render)
@app.get("/api/v1/health/warmup")
async def warmup():
    return {"status": "warm"}
```

### 2. Optimize Bundle Size (Frontend)
```javascript
// next.config.js
module.exports = {
  output: 'standalone',
  compress: true,
  poweredByHeader: false,
}
```

### 3. Use External Storage (if needed)
- **Cloudinary** (Free tier: 25GB storage) for images
- **Supabase** (Free tier: 500MB) for database

### 4. Implement Caching
Already implemented in the project with file-hash caching!

---

## 🆘 Troubleshooting

### Issue: Build Fails on Render
**Solution**: Ensure `requirements.txt` includes all dependencies
```bash
pip freeze > requirements.txt
```

### Issue: Vercel Frontend Can't Connect to Backend
**Solution**: Check CORS settings in backend
```python
# In app.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Issue: Google Vision API Not Working
**Solution**: Ensure credentials are properly set
1. Check secret file is uploaded
2. Verify GOOGLE_APPLICATION_CREDENTIALS path
3. Test API key validity

### Issue: Database Not Persisting
**Solution**: Use persistent storage
- **Render**: Add disk volume in dashboard
- **Fly.io**: Use volumes (see fly.toml)
- **Railway**: Enable persistent storage

---

## 📊 Cost Comparison

| Platform | Free Tier | Limits | Best For |
|----------|-----------|--------|----------|
| **Vercel** | ✅ Unlimited | 100GB bandwidth | Frontend |
| **Render** | ✅ 750 hrs/month | Sleeps after 15min inactive | Backend |
| **Railway** | ✅ $5 credit | ~500 hrs | Both |
| **Fly.io** | ✅ 3 VMs | 160GB bandwidth | Backend |
| **Google Cloud Run** | ✅ 2M requests | Scales to zero | Backend |

---

## 🎯 Recommended Setup (100% Free)

**Best Free Deployment Strategy:**

1. **Frontend**: Vercel (unlimited)
2. **Backend**: Render (750 hrs/month)
3. **Storage**: SQLite on Render disk
4. **Total Cost**: $0/month

This setup provides:
- Professional performance
- Automatic HTTPS
- Global CDN
- Sufficient for moderate traffic

---

## 📞 Support

If you encounter issues:
1. Check platform-specific logs
2. Review environment variables
3. Test API endpoints individually
4. Check GitHub Issues for similar problems

---

**Ready to Deploy?** Start with Option 1 (Vercel + Render) for the easiest setup! 🚀
