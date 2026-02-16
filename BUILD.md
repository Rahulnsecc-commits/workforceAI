# Build and Deployment Guide

## Local Development Build

### Quick Start
```bash
# Install dependencies
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

### Individual Services

#### Nemotron Agent
```bash
cd services/nemotron_agent
pip install -r requirements.txt
python main.py
```

#### Optimizer
```bash
cd services/optimizer
pip install -r requirements.txt
uvicorn main:app --port 8001
```

## Production Build (GCP Cloud Run)

### Prerequisites
- GCP project with billing enabled
- `gcloud` CLI installed and authenticated
- Docker installed locally

### 1. Build and Push Images

```bash
# Set variables
export PROJECT_ID=your-gcp-project
export REGION=us-central1

# Build and push Nemotron Agent
cd services/nemotron_agent
docker build -t gcr.io/$PROJECT_ID/nemotron-agent:latest .
docker push gcr.io/$PROJECT_ID/nemotron-agent:latest

# Build and push Optimizer
cd ../optimizer
docker build -t gcr.io/$PROJECT_ID/optimizer:latest .
docker push gcr.io/$PROJECT_ID/optimizer:latest

# Repeat for other services...
```

### 2. Deploy to Cloud Run

```bash
# Deploy Nemotron Agent
gcloud run deploy nemotron-agent \
  --image gcr.io/$PROJECT_ID/nemotron-agent:latest \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars NEMOTRON_API_KEY=$NEMOTRON_API_KEY

# Deploy Optimizer
gcloud run deploy optimizer \
  --image gcr.io/$PROJECT_ID/optimizer:latest \
  --region $REGION \
  --platform managed \
  --cpu 2 \
  --memory 4Gi

# Deploy API Gateway
gcloud run deploy api-gateway \
  --image gcr.io/$PROJECT_ID/api-gateway:latest \
  --region $REGION \
  --set-env-vars NEMOTRON_API_BASE=https://nemotron-agent-xxx.run.app \
  --set-env-vars OPTIMIZER_API_BASE=https://optimizer-xxx.run.app
```

### 3. Deploy Frontend

```bash
# Upload to Cloud Storage
gsutil -m cp -r web/* gs://$PROJECT_ID-workforceai-web/

# Configure as website
gsutil web set -m index.html gs://$PROJECT_ID-workforceai-web

# Make public
gsutil iam ch allUsers:objectViewer gs://$PROJECT_ID-workforceai-web
```

### 4. Setup Load Balancing (Optional)

See `infra/gcp/load-balancer-config.yaml`

## Performance Optimization

### Nemotron Agent
- Use Cloud Run concurrency: 10-20
- Set min instances: 1 (avoid cold starts)
- Enable HTTP/2

### Optimizer
- CPU: 2-4 cores
- Memory: 4-8 GB
- Timeout: 300s (for large problems)

### Caching
- Redis for demand forecasts
- Memorystore for rule caching

## Monitoring

```bash
# View Cloud Run logs
gcloud logging read "resource.type=cloud_run_revision" --limit 50

# Monitor metrics
gcloud monitoring dashboards create --config-from-file monitoring.yaml
```

## Cost Optimization

- Use Cloud Run min instances: 0 for dev
- Set max instances: 10
- Enable autoscaling based on CPU
- Use Committed Use Discounts for production
