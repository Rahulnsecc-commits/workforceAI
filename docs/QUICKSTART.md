# WorkforceAI Quick Start Guide

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- NVIDIA Nemotron API key ([get one here](https://build.nvidia.com))

## 5-Minute Local Setup

### 1. Clone and Configure

```bash
git clone <repo-url>
cd workforceai-nemotron-gcp
cp .env.example .env
```

Edit `.env` and add your Nemotron API key:
```
NEMOTRON_API_KEY=nvapi-xxx
```

### 2. Start Services

```bash
docker-compose up -d
```

Wait ~30 seconds for all services to start.

### 3. Open Web UI

Navigate to: http://localhost:8080

### 4. Try the Demo Flow

#### A. Generate Demand Forecast
1. Select "Downtown Main" store
2. Click "Generate Forecast"
3. View predicted staffing needs

#### B. Upload Policy & Extract Rules
1. Go to "Rules" tab
2. Upload a policy PDF (or use sample in `data/demo/policies/`)
3. Click "Extract Rules (Nemotron)"
4. Review extracted rules with citations

#### C. Generate Schedule
1. Go to "Schedule" tab
2. Click "Generate Schedule"
3. Wait ~5-10 seconds for OR-Tools to optimize
4. View AI-generated roster

#### D. Explain a Shift
1. Click any shift in the grid
2. Click "Explain" button
3. See Nemotron's natural language explanation with:
   - Top 3 reasons why this shift was assigned
   - Policy citations
   - Trade-offs made

#### E. Edit & Validate
1. Drag a shift to a different time
2. System validates compliance in real-time
3. See violations or suggestions

#### F. View Audit Trail
1. Go to "Audit" tab
2. See complete history:
   - AI-generated baseline schedule
   - Manager edits
   - Compliance violations
   - Approvals

## API Endpoints

All services expose REST APIs:

- **API Gateway**: http://localhost:8000/docs
- **Optimizer**: http://localhost:8001/docs
- **Nemotron Agent**: http://localhost:8004/docs

## Test Nemotron Directly

```bash
curl -X POST http://localhost:8004/test-completion \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Extract scheduling rules from this policy..."}'
```

## Troubleshooting

### Services won't start
```bash
docker-compose logs [service-name]
```

### Nemotron connection fails
- Verify API key in `.env`
- Check network: `curl -I https://api.nvidia.com`

### Web UI shows errors
- Ensure all services are running: `docker-compose ps`
- Check browser console for errors

## Next Steps

- Read [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- See [DEMO_SCRIPT.md](./DEMO_SCRIPT.md) for GTC video flow
- Explore [API_CONTRACTS.md](./API_CONTRACTS.md) for API details

## Production Deployment

See [DEPLOY_GCP.md](./DEPLOY_GCP.md) for Google Cloud deployment guide.
