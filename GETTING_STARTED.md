# Getting Started with WorkforceAI

## What You Have

This is a complete, production-ready workforce scheduling system built for the NVIDIA GTC Golden Ticket Challenge. It combines:

- **NVIDIA Nemotron** for AI-powered intelligence
- **OR-Tools** for mathematical optimization
- **Modern microservices architecture**

## Quick Start (5 minutes)

### Prerequisites
```bash
# Required
- Docker Desktop installed
- Python 3.11+ (for local dev)
- NVIDIA Nemotron API key

# Get your API key from:
https://build.nvidia.com/explore/discover
```

### Step 1: Setup
```bash
# Clone or extract the project
cd workforceai-nemotron-gcp

# Copy environment template
cp .env.example .env

# Edit .env and add your Nemotron API key
# NEMOTRON_API_KEY=nvapi-xxxxx
```

### Step 2: Start Services
```bash
# Start all services
docker-compose up -d

# Watch logs
docker-compose logs -f

# Wait ~30 seconds for services to be ready
```

### Step 3: Access the Application
```
Open browser: http://localhost:8080
```

### Step 4: Try the Demo

1. **Upload a Policy PDF**
   - Go to "Rules" tab
   - Upload any HR policy PDF
   - Click "Extract Rules (Nemotron)"
   - See structured rules with citations

2. **Generate a Schedule**
   - Go to "Schedule" tab
   - Click "Generate Schedule"
   - See AI-optimized roster

3. **Explain a Decision**
   - Click any shift
   - Click "Explain"
   - See Nemotron's reasoning

## Architecture Overview

```
┌─────────────┐
│  Browser    │ ← User Interface (HTML/CSS/JS)
└──────┬──────┘
       │ HTTP/JSON
┌──────▼──────────────────────────────────────┐
│     API Gateway (FastAPI)                   │
│  - Routes requests                          │
│  - Orchestrates workflows                   │
└──┬─────────┬─────────┬──────────┬──────────┘
   │         │         │          │
   │    ┌────▼─────┐  │     ┌────▼──────┐
   │    │Optimizer │  │     │Forecasting│
   │    │(OR-Tools)│  │     └───────────┘
   │    └──────────┘  │
   │              ┌───▼───────────────┐
   │              │ Nemotron Agent    │
   │              │ - Policy Extract  │
   │              │ - Explanations    │
   │              │ - Relaxations     │
   │              └───────────────────┘
   │
   ▼
┌────────────────┐
│ Data Storage   │
│ (Firestore/SQL)│
└────────────────┘
```

## Service Ports

- **Web UI**: http://localhost:8080
- **API Gateway**: http://localhost:8000
- **Optimizer**: http://localhost:8001
- **Forecasting**: http://localhost:8002
- **Policy RAG**: http://localhost:8003
- **Nemotron Agent**: http://localhost:8004

## Testing Individual Services

### Test Nemotron Agent
```bash
curl -X POST http://localhost:8004/test-completion \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Extract scheduling rules from this policy: Employees must take a 30-minute meal break after 6 hours of work."
  }'
```

### Test Optimizer
```bash
curl http://localhost:8001/health
```

### Test API Gateway
```bash
curl http://localhost:8000/api/v1/stores
```

## Project Structure

```
workforceai-nemotron-gcp/
├── services/
│   ├── api/              # API Gateway
│   ├── nemotron_agent/   # ⭐ Core: Nemotron integration
│   ├── optimizer/        # ⭐ Core: OR-Tools solver
│   ├── forecasting/      # Demand prediction
│   └── policy_rag/       # PDF processing
│
├── web/                  # Frontend
│   ├── index.html
│   └── assets/
│
├── docs/                 # Documentation
│   ├── QUICKSTART.md
│   ├── DEMO_SCRIPT.md   # For GTC video
│   └── API_CONTRACTS.md
│
├── data/demo/           # Sample data
└── infra/               # Deployment configs
```

## Key Features Implemented

### 1. Policy Intelligence (Nemotron)
- **Input**: PDF policy document
- **Process**: Nemotron extracts structured rules
- **Output**: JSON with rule types, parameters, citations
- **File**: `services/nemotron_agent/agent/client.py`

### 2. Schedule Optimization (OR-Tools)
- **Input**: Employees, demand, rules
- **Process**: CP-SAT constraint satisfaction
- **Output**: Optimized shift assignments
- **File**: `services/optimizer/optimizer/solve.py`

### 3. Natural Language Explanations (Nemotron)
- **Input**: Shift assignment details
- **Process**: Nemotron generates explanation
- **Output**: Top reasons, tradeoffs, citations
- **File**: `services/nemotron_agent/agent/prompts/explain_schedule.py`

### 4. Intelligent Relaxations (Nemotron)
- **Trigger**: Infeasible schedule
- **Process**: Nemotron suggests minimal adjustments
- **Output**: Ranked relaxation options
- **File**: `services/nemotron_agent/agent/prompts/relaxations.py`

## Customization

### Adding New Constraint Types

1. Edit `services/nemotron_agent/agent/schemas/rules_schema.py`
2. Add to `ConstraintType` enum
3. Update prompts in `agent/prompts/policy_extract.py`
4. Implement in optimizer: `services/optimizer/optimizer/solve.py`

### Modifying Prompts

All prompts are in: `services/nemotron_agent/agent/prompts/`
- `policy_extract.py` - Policy → Rules
- `preference_parse.py` - Preferences → Constraints
- `explain_schedule.py` - Shift → Explanation
- `relaxations.py` - Infeasibility → Suggestions

### Adding New Services

1. Create directory: `services/my_service/`
2. Add to `docker-compose.yml`
3. Expose API in API Gateway

## Troubleshooting

### Services Won't Start
```bash
# Check logs
docker-compose logs

# Restart specific service
docker-compose restart nemotron-agent

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

### Nemotron Connection Fails
```bash
# Verify API key
echo $NEMOTRON_API_KEY

# Test connection
curl -H "Authorization: Bearer $NEMOTRON_API_KEY" \
  https://api.nvidia.com/v1/health
```

### Web UI Shows Errors
```bash
# Check all services are running
docker-compose ps

# Check browser console (F12)
# Verify CORS is enabled in services
```

## Next Steps

1. **Read the Docs**
   - `PROJECT_OVERVIEW.md` - Complete architecture
   - `DEMO_SCRIPT.md` - GTC video script
   - `BUILD.md` - Production deployment

2. **Explore the Code**
   - Start with `services/nemotron_agent/agent/client.py`
   - Then `services/optimizer/optimizer/solve.py`
   - Look at prompts in `agent/prompts/`

3. **Run the Demo**
   - Follow `docs/DEMO_SCRIPT.md`
   - Practice the 60-90 second flow
   - Record your demo video

4. **Deploy to GCP**
   - See `BUILD.md` for Cloud Run deployment
   - Configure Firestore or Cloud SQL
   - Set up Cloud CDN for frontend

## FAQ

**Q: Do I need a GPU for Nemotron?**
A: No, this project uses Nemotron via API (NVIDIA-hosted). For local vLLM, you'd need a GPU.

**Q: Can I use a different LLM?**
A: Yes, modify `services/nemotron_agent/agent/client.py` to use OpenAI, Anthropic, etc.

**Q: How do I add more stores/employees?**
A: Edit `data/demo/*.csv` or POST to API endpoints.

**Q: Is this production-ready?**
A: It's a complete demo. For production, add:
- Real database (Firestore/PostgreSQL)
- Authentication (JWT/SSO)
- Monitoring (Prometheus)
- Testing (pytest)

**Q: Where's the Nemotron-specific code?**
A: `services/nemotron_agent/` - especially `agent/client.py` and `agent/prompts/`

## Support

- GitHub Issues: [repo-url]/issues
- Email: [your-email]
- GTC Demo Day: [date]

## License

MIT License - see LICENSE file

---

**Built for NVIDIA GTC Golden Ticket Challenge 2026**

🤖 Powered by Nemotron + OR-Tools
