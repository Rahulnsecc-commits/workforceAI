# Complete Nemotron Setup & Troubleshooting Guide

## 🔥 Quick Fix for Current Errors

### Issue 1: CORS Errors (CRITICAL)
**Error:** `Access-Control-Allow-Origin header is present on the requested resource`

**Root Cause:** API server not running or misconfigured

**Fix:**
```bash
# Check if API service is running
docker-compose ps

# Restart API service
docker-compose restart api

# Check logs
docker-compose logs api
```

### Issue 2: Nemotron Timeout (2 minutes)
**Error:** `httpcore.ReadTimeout` after 120 seconds

**Root Cause:** No NEMOTRON_API_KEY configured

**Two Options:**

#### Option A: Add API Key (RECOMMENDED for production)
```bash
# 1. Get your FREE API key
# Go to: https://build.nvidia.com/nvidia/llama-3.1-nemotron-nano-8b-v1
# Click "Get API Key"
# Copy the key (starts with nvapi-)

# 2. Edit .env file
nano .env

# 3. Add this line:
NEMOTRON_API_KEY=nvapi-YOUR-ACTUAL-KEY-HERE

# 4. Rebuild nemotron service
docker-compose build nemotron-agent
docker-compose restart nemotron-agent

# 5. Verify
docker-compose logs nemotron-agent | grep "Nemotron client initialized"
```

#### Option B: Use Demo Mode (INSTANT - No API key needed)
The system now has instant fallback to demo data. Just wait ~5 seconds and demo rules will load automatically.

### Issue 3: Wrong Model Name
**Error:** Trying to use `nemotron-nano-12b-v2-vl` (doesn't exist)

**Available Models:**
- ✅ `nvidia/llama-3.1-nemotron-nano-8b-v1` (Text - FAST)
- ✅ `nvidia/llama-3.1-nemotron-70b-instruct` (Text - POWERFUL)
- ❌ `nvidia/nemotron-nano-12b-v2-vl` (DOES NOT EXIST)

## 🎯 How to Use Nemotron Effectively

### For Policy Extraction (Text Only)

#### Best Model: llama-3.1-nemotron-nano-8b-v1
```python
# This is configured in .env
NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-nano-8b-v1
```

**Strengths:**
- ⚡ Very fast (1-2 seconds)
- 🎯 Excellent at structured outputs
- 💰 Free tier available
- ✅ Perfect for JSON extraction

**Best For:**
- Extracting rules from PDF text
- Converting policies to structured JSON
- Parsing employee preferences
- Schedule explanations

### Settings for Different Tasks

#### Task 1: Extract Rules from PDF
```python
temperature = 0.1  # Low = more consistent
max_tokens = 4000
```

#### Task 2: Explain Schedule Decision
```python
temperature = 0.3  # Slightly creative
max_tokens = 1000
```

#### Task 3: Suggest Relaxations
```python
temperature = 0.6  # More creative
max_tokens = 2000
```

## 📊 Complete Working Example

### Step-by-Step Demo

```bash
# 1. Start services
docker-compose up -d

# 2. Wait 30 seconds for services to start
sleep 30

# 3. Check all services are healthy
docker-compose ps

# Expected output:
# NAME                  STATUS
# api-1                 Up
# web-1                 Up
# nemotron-agent-1      Up
# optimizer-1           Up
# forecasting-1         Up
# policy-rag-1          Up

# 4. Open browser
# http://localhost:8080

# 5. Test Rules Extraction
# - Go to Rules tab
# - Upload: data/demo/California_Meal_Break_Requirements.pdf
# - Click "Extract Rules (Nemotron)"
# - Should complete in 1-2 seconds (with API key) or instantly show demo (without)
```

## 🔧 Troubleshooting Each Error

### Error: "Failed to fetch"
```bash
# Check if API is accessible
curl http://localhost:8000/health

# Should return: {"status":"healthy"}

# If not, restart API
docker-compose restart api
```

### Error: "ReadTimeout" (2 minutes wait)
```bash
# Check if API key is set
docker-compose exec nemotron-agent printenv | grep NEMOTRON

# Should show:
# NEMOTRON_API_KEY=nvapi-xxxxx (if configured)
# or nothing (demo mode)

# If you added API key but still timing out:
docker-compose build nemotron-agent
docker-compose up -d nemotron-agent
```

### Error: "500 Internal Server Error"
```bash
# Check nemotron logs
docker-compose logs nemotron-agent --tail=50

# Common causes:
# 1. Invalid API key → Add valid key to .env
# 2. Rate limit exceeded → Wait 1 minute
# 3. Model not found → Use correct model name
```

## 🚀 Performance Optimization

### For Maximum Speed:
```env
# In .env file
NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-nano-8b-v1
NEMOTRON_TIMEOUT=30  # Reduce from 120
```

### For Best Quality:
```env
# In .env file
NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-70b-instruct
NEMOTRON_TIMEOUT=60
```

## 📝 API Key Setup (Detailed)

### Get Your FREE API Key

1. **Visit:** https://build.nvidia.com/nvidia/llama-3.1-nemotron-nano-8b-v1

2. **Click:** "Get API Key" button (top right)

3. **Sign In:** Use NVIDIA account (or create free account)

4. **Copy Key:** Starts with `nvapi-`
   ```
   Example: nvapi-b2NshTadV6QY2gtZu980ZEvMj35i5di13LPe
   ```

5. **Add to .env:**
   ```bash
   cd workforceai-nemotron-gcp
   nano .env
   
   # Add this line:
   NEMOTRON_API_KEY=nvapi-YOUR-KEY-HERE
   ```

6. **Restart:**
   ```bash
   docker-compose restart nemotron-agent
   ```

7. **Verify:**
   ```bash
   docker-compose logs nemotron-agent | grep "initialized"
   
   # Should see:
   # ✅ Nemotron client initialized with model: nvidia/llama-3.1-nemotron-nano-8b-v1
   ```

## 🎯 What Each Service Does

### nemotron-agent (Port 8004)
- Extracts rules from PDFs
- Generates schedule explanations
- Parses employee preferences
- Suggests constraint relaxations

### api (Port 8000)
- Main API gateway
- Routes requests to services
- Handles CORS
- Manages authentication

### optimizer (Port 8001)
- Generates optimal schedules
- Uses OR-Tools CP-SAT solver
- Applies hard/soft constraints

### forecasting (Port 8002)
- Predicts demand
- Time series forecasting

### policy-rag (Port 8003)
- Stores policy documents
- Vector search for citations

### web (Port 8080)
- Frontend UI
- Serves static files

## 🔍 Testing Nemotron Directly

```bash
# Test if Nemotron service is working
curl -X POST http://localhost:8004/health

# Test policy extraction (without file upload)
curl -X POST http://localhost:8004/extract-rules \
  -H "Content-Type: application/json" \
  -d '{
    "policy_text": "Employees must take a 30-minute break after 6 hours",
    "policy_doc_id": "test",
    "scope": {"states": ["CA"]}
  }'

# Should return immediately with demo data if no API key
# Or actual extraction if API key configured
```

## 📈 Expected Performance

### With API Key:
- Rule extraction: 1-2 seconds
- Schedule explanation: 1-3 seconds
- Preference parsing: 1 second

### Without API Key (Demo Mode):
- Rule extraction: <1 second (instant demo)
- Schedule explanation: <1 second (instant demo)
- Preference parsing: <1 second (instant demo)

## ⚠️ Common Mistakes

1. ❌ **Forgetting to rebuild after changing .env**
   ```bash
   # Always rebuild after .env changes
   docker-compose build nemotron-agent
   docker-compose up -d
   ```

2. ❌ **Using wrong model name**
   ```bash
   # WRONG:
   NEMOTRON_MODEL=nemotron-nano-12b-v2-vl
   
   # CORRECT:
   NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-nano-8b-v1
   ```

3. ❌ **Not waiting for services to start**
   ```bash
   # After docker-compose up -d, wait 30 seconds
   sleep 30
   # Then test
   ```

## 🎉 Success Checklist

- [ ] API server responds: `curl http://localhost:8000/health`
- [ ] Nemotron service responds: `curl http://localhost:8004/health`
- [ ] Web UI loads: http://localhost:8080
- [ ] Employees tab shows data
- [ ] Rules extraction completes quickly (<5 seconds)
- [ ] No CORS errors in browser console
- [ ] No timeout errors in logs

## 📞 Still Having Issues?

Check logs for all services:
```bash
docker-compose logs --tail=100
```

Focus on these keywords:
- ❌ `ERROR` - Something failed
- ❌ `CORS` - Browser access blocked
- ❌ `ReadTimeout` - API key issue
- ❌ `404` - Endpoint missing
- ✅ `initialized` - Service started
- ✅ `200 OK` - Request succeeded
