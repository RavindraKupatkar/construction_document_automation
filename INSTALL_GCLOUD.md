# Google Cloud SDK Installation and Setup

## Quick Install (Recommended)

Open PowerShell as Administrator and run:

```powershell
# Download installer
(New-Object Net.WebClient).DownloadFile('https://dl.google.com/dl/cloudsdk/channels/rapid/GoogleCloudSDKInstaller.exe', "$env:TEMP\GoogleCloudSDKInstaller.exe")

# Run installer
Start-Process -FilePath "$env:TEMP\GoogleCloudSDKInstaller.exe" -Wait
```

**Or download manually:** https://dl.google.com/dl/cloudsdk/channels/rapid/GoogleCloudSDKInstaller.exe

## After Installation

1. **Restart your terminal** (important!)

2. **Initialize gcloud:**
```powershell
gcloud init
```

This will:
- Login to your Google account
- Select or create a project
- Set default region

3. **Verify installation:**
```powershell
gcloud --version
```

## Then Deploy

After installation and setup, run:

```powershell
.\deploy-cloudrun.ps1
```

---

## Alternative: Use Google Cloud Shell

If you don't want to install locally, use Google Cloud Shell (browser-based):

1. Go to https://console.cloud.google.com
2. Click the Cloud Shell icon (top right)
3. Clone your repository:
```bash
git clone https://github.com/RavindraKupatkar/construction_document_automation.git
cd construction_document_automation
```

4. Run deployment commands from CLOUDRUN.md

---

## Next Steps After SDK Installation

1. Open a **new** PowerShell window
2. Navigate back to this directory
3. Run: `.\deploy-cloudrun.ps1`
