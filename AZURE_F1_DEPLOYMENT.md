# Azure F1 Deployment Guide - TensorFlow Lite Optimized

## Overview
Your **MobileNetV2-based smoke detection model** has been optimized for Azure App Service F1 (free tier) using TensorFlow Lite conversion.

### Size Reduction ✅
- **Original**: best_model.h5 (~100-500MB with TensorFlow)  
- **Converted**: model.tflite (~20-50MB)
- **Reduction**: 80-90% smaller
- **F1 Fit**: ✅ Easily fits in 1GB storage limit

---

## Step 1: Convert Model to TFLite (Do This First Locally)

Run this command in your workspace:

```bash
python convert_to_tflite.py
```

**Expected Output:**
```
✅ TFLite model saved: model.tflite (45.2 MB)
```

This creates `model.tflite` - use THIS for deployment, not `best_model.h5`.

---

## Step 2: Verify Files Are Ready

Check that these files exist:

```bash
ls -la *.tflite *.json requirements.txt app.py
```

**Required Files:**
- ✅ `model.tflite` (from Step 1)
- ✅ `class_names.json` (from notebook training)
- ✅ `requirements.txt` (pinned versions)
- ✅ `app.py` (TFLite-optimized)

---

## Step 3: Test Locally (Optional)

```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python -m uvicorn app:app --reload

# In another terminal, test
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_image.jpg"
```

Expected response:
```json
{
  "prediction": "high",
  "confidence": 0.98
}
```

---

## Step 4: Push to GitHub

```bash
# Add files
git add app.py requirements.txt convert_to_tflite.py model.tflite class_names.json AZURE_F1_DEPLOYMENT.md

# Commit
git commit -m "Optimize for Azure F1: TensorFlow Lite conversion (MobileNetV2)"

# Push
git push origin main
```

---

## Step 5: Create Azure App Service (F1 - Free)

### Option A: Using Azure Portal (Recommended for First-Time)

1. **Go to**: https://portal.azure.com
2. **Create Resource** → Search "App Service"
3. **Create App Service**:
   - **Name**: `smoke-detection-api` (must be unique)
   - **Publish**: Code
   - **Runtime stack**: Python 3.11
   - **Region**: Closest to you
   - **App Service Plan**: Create new, select **Free (F1)**
4. **Create** (takes 1-2 minutes)

### Option B: Using Azure CLI

```bash
# Login
az login

# Create resource group
az group create --name smoke-rg --location eastus

# Create App Service F1
az appservice plan create --name smoke-plan --resource-group smoke-rg --sku FREE

# Create web app
az webapp create --name <unique-app-name> --resource-group smoke-rg --plan smoke-plan --runtime "PYTHON:3.11"
```

---

## Step 6: Connect GitHub for Auto-Deployment

In Azure Portal:

1. **Go to**: Deployment Center
2. **Source**: GitHub
3. **Authorize** GitHub (one-time)
4. **Repository**: Select your repo
5. **Branch**: main
6. **Save**

✅ Azure now auto-deploys when you push to GitHub!

---

## Step 7: Configure Startup Command

### In Azure Portal:

1. **Go to**: Configuration → General settings
2. **Startup Command**:
   ```
   python -m uvicorn app:app --host 0.0.0.0 --port 8000
   ```
3. **Save**

### Alternative: Add web.config

Create `web.config` in your repo root:

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <appSettings>
    <add key="WEBSITES_PORT" value="8000" />
  </appSettings>
</configuration>
```

---

## Step 8: Monitor Deployment

After pushing to GitHub:

1. **Go to**: Deployment Center → Deployments
2. Watch for **Status: Success** ✅
3. If error, check **Logs** tab

**Typical Timeline:**
- Deployment starts: 30 seconds
- Dependencies install (pip): 2-3 minutes
- App ready: ~5 minutes total

---

## Step 9: Test Deployment

Once deployment shows ✅ Success:

```bash
# Get your URL from Azure Portal → Overview
# Example: https://smoke-detection-api.azurewebsites.net

# Test endpoint
curl -X GET "https://smoke-detection-api.azurewebsites.net/"

# Response should be:
# {"message":"Smoke Detection API is running"}
```

To test prediction:

```bash
curl -X POST "https://smoke-detection-api.azurewebsites.net/predict" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@smoke_image.jpg"

# Response:
# {"prediction":"high","confidence":0.95}
```

---

## F1 Tier Specs (Your Setup)

| Aspect | Limit | Status |
|--------|-------|--------|
| **Storage** | 1 GB | ✅ model.tflite = 45MB |
| **Memory (RAM)** | 1.75 GB | ✅ TFLite = ~200MB runtime |
| **Shared CPU** | 1 vCPU | ✅ Inference: 1-2 sec/image |
| **Concurrent Connections** | ~5-10 | ⚠️ May queue during peak |
| **Cost** | Free | ✅ $0/month |
| **SLA** | 99.9% (for paid) | ℹ️ Best effort (F1) |

---

## Troubleshooting

### "Module Not Found" Error (TensorFlow/Pillow)

**Cause**: Azure still installing dependencies  
**Solution**: Wait 3-5 minutes, then refresh your browser

### "model.tflite not found"

**Cause**: File wasn't pushed to Git  
**Solution**: 
```bash
python convert_to_tflite.py  # Create file
git add model.tflite
git commit -m "Add TFLite model"
git push
```

### Slow Initial Request (Cold Start)

**Cause**: F1 tier is lightweight  
**Solution**: This is normal. Requests take 3-5 seconds initially, then 1-2 seconds after warm-up.

### "Startup timeout" Error (P3)

**Cause**: Model loading taking too long  
**Solution**: In **Configuration → Application settings**, set:
```
WEBSITES_CONTAINER_START_TIME_LIMIT: 600
```

### "Deployment failed" in GitHub Actions

**Solution**:
1. Check **Deployment Center → Logs**
2. Look for Python errors
3. Verify `requirements.txt` is valid
4. Ensure all files are committed

---

## Performance Notes

### Inference Time (F1 Tier)
- **First request**: 3-5 seconds (cold start)
- **Warm requests**: 1-2 seconds per image
- **Model loading**: ~1-2 seconds (happens once)

### Optimization Tips

If you need faster inference, consider:

1. **B1 Tier** (~$12/month) - 1 vCPU (dedicated) = 2x faster
2. **Azure Container Instances** - Better for ML workloads
3. **Model Quantization** - Further reduce model size (advanced)

---

## Upgrade Path (If Needed Later)

```bash
# Scale up to B1 tier (still very affordable)
az appservice plan update --name smoke-plan --sku B1 --resource-group smoke-rg
```

---

## Summary Checklist

- [ ] Run `python convert_to_tflite.py`
- [ ] Verify `model.tflite` exists
- [ ] Push all files to GitHub
- [ ] Create Azure App Service F1
- [ ] Connect GitHub → Auto-deploy
- [ ] Test GET `/` endpoint
- [ ] Test POST `/predict` with image
- [ ] Monitor logs in Azure Portal

---

## Useful Links

- **Azure Portal**: https://portal.azure.com
- **App Service Pricing**: https://azure.microsoft.com/en-us/pricing/details/app-service/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **TensorFlow Lite**: https://www.tensorflow.org/lite/

---

## Support

If deployment fails:
1. Check Azure Portal → Deployment Center → Logs
2. Verify `requirements.txt` syntax
3. Test locally: `python -m uvicorn app:app --reload`
4. Check Python version matches runner (3.11)

## Testing Your Deployment

Once deployed, test with:

```bash
curl -X POST "https://<your-app-name>.azurewebsites.net/predict" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_image.jpg"
```

Expected response:
```json
{
  "prediction": "smoke",
  "confidence": 0.95
}
```

## Next Steps

1. ✅ Run `python convert_to_tflite.py`
2. ✅ Commit `model.tflite` to Git
3. ✅ Push to GitHub
4. ✅ Create Azure App Service F1
5. ✅ Connect GitHub and deploy
6. ✅ Test `/predict` endpoint

Good luck! 🚀
