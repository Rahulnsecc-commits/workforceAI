# NVIDIA Nemotron API Setup Guide

## Quick Setup (2 minutes)

### Step 1: Get Your API Key

1. Go to **https://build.nvidia.com/nvidia/llama-3.1-nemotron-nano-8b-v1**
2. Click **"Get API Key"** button (top right)
3. Sign in with NVIDIA account (or create one - it's free)
4. Copy your API key (starts with `nvapi-`)

### Step 2: Configure Environment

```bash
# Copy the example file
cp .env.example .env

# Edit .env and paste your API key
nano .env
# Or use any text editor
```

Your `.env` should look like:
```bash
NEMOTRON_API_KEY=nvapi-b2NshTadV6QY2gtZu980ZEvMj35i5di13LPe
NEMOTRON_API_BASE=https://integrate.api.nvidia.com/v1
NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-nano-8b-v1
```

### Step 3: Restart Services

```bash
# Rebuild nemotron-agent with new settings
docker-compose build nemotron-agent

# Restart all services
docker-compose down
docker-compose up -d
```

## Test Nemotron Integration

### Test 1: Health Check
```bash
curl http://localhost:8004/health
# Should return: {"status":"healthy","service":"nemotron-agent"}
```

### Test 2: Simple Completion
```bash
curl -X POST http://localhost:8004/test-completion \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello, how are you?"}'
```

### Test 3: Policy Extraction (via UI)
1. Open http://localhost:8080
2. Go to **Rules** tab
3. Upload a policy file (or use demo files in `data/demo/policies/`)
4. Click **"Extract Rules (Nemotron)"**
5. Watch rules appear with citations!

## Available Models

### Recommended: Llama 3.1 Nemotron Nano 8B (Default)
- **Model ID**: `nvidia/llama-3.1-nemotron-nano-8b-v1`
- **Speed**: Very fast (~1-2s response)
- **Quality**: Excellent for structured outputs
- **Cost**: Free tier available

### Alternative: Llama 3.1 Nemotron 70B Instruct
- **Model ID**: `nvidia/llama-3.1-nemotron-70b-instruct`
- **Speed**: Slower (~5-10s)
- **Quality**: Best quality, more detailed
- **Usage**: Set in `.env`: `NEMOTRON_MODEL=nvidia/llama-3.1-nemotron-70b-instruct`

## Troubleshooting

### Error: "404 Not Found"
**Cause**: Wrong API base URL
**Fix**: Make sure `.env` has:
```
NEMOTRON_API_BASE=https://integrate.api.nvidia.com/v1
```
NOT: `https://api.nvidia.com/v1`

### Error: "401 Unauthorized"
**Cause**: Invalid or missing API key
**Fix**:
1. Check `.env` has valid API key
2. Verify key at https://build.nvidia.com
3. Rebuild: `docker-compose build nemotron-agent`

### Error: "Rate limit exceeded"
**Cause**: Too many requests
**Fix**: Wait a minute, or upgrade to paid tier at https://build.nvidia.com

### Service won't start
```bash
# Check logs
docker-compose logs nemotron-agent

# Rebuild from scratch
docker-compose build --no-cache nemotron-agent
docker-compose up -d
```

## What Nemotron Does in This Project

### 1. Policy Extraction
- **Input**: PDF policy documents
- **Output**: Structured JSON rules with citations
- **Endpoint**: POST `/extract-rules`

### 2. Preference Parsing
- **Input**: "I prefer not to work closing shifts"
- **Output**: Constraint object with priority
- **Endpoint**: POST `/parse-preferences`

### 3. Schedule Explanations
- **Input**: Shift assignment details
- **Output**: Natural language explanation with reasons
- **Endpoint**: POST `/explain`

### 4. Intelligent Relaxations
- **Input**: Infeasible schedule report
- **Output**: Ranked suggestions to fix the schedule
- **Endpoint**: POST `/suggest-relaxations`

## API Limits (Free Tier)

- **Rate Limit**: ~100 requests/minute
- **Token Limit**: 4096 tokens per request
- **Concurrent**: 5 simultaneous requests

For production use, consider NVIDIA AI Enterprise.

## Example: Testing Policy Extraction

```bash
curl -X POST http://localhost:8004/extract-rules \
  -H "Content-Type: application/json" \
  -d '{
    "policy_text": "Employees must take a 30-minute meal break after 6 hours of work.",
    "policy_doc_id": "test_policy",
    "scope": {"states": ["IL"]}
  }'
```

## Support

- **NVIDIA NIM Docs**: https://docs.nvidia.com/nim/
- **API Reference**: https://build.nvidia.com/docs
- **Community**: https://forums.developer.nvidia.com/

---

**Ready to go!** Once your API key is configured, all Nemotron features will work automatically. 🚀
