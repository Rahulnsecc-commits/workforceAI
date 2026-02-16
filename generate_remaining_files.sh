#!/bin/bash

# Generate all remaining project files

# Web frontend - index.html
cat > web/index.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WorkforceAI - Nemotron-Powered Scheduling</title>
    <link rel="stylesheet" href="assets/css/base.css">
    <link rel="stylesheet" href="assets/css/layout.css">
    <link rel="stylesheet" href="assets/css/schedule.css">
    <link rel="stylesheet" href="assets/css/components.css">
</head>
<body>
    <div class="app-container">
        <header class="app-header">
            <h1>🤖 WorkforceAI</h1>
            <p class="subtitle">Nemotron-Powered Workforce Scheduling</p>
        </header>

        <nav class="main-nav">
            <button class="nav-btn active" data-view="demand">📊 Demand</button>
            <button class="nav-btn" data-view="employees">👥 Employees</button>
            <button class="nav-btn" data-view="rules">📋 Rules</button>
            <button class="nav-btn" data-view="schedule">📅 Schedule</button>
            <button class="nav-btn" data-view="audit">🔍 Audit</button>
        </nav>

        <main class="main-content">
            <!-- Demand View -->
            <div id="demand-view" class="view active">
                <h2>Demand Forecast</h2>
                <div class="controls">
                    <select id="store-select">
                        <option value="store_101">Downtown Main</option>
                        <option value="store_102">Suburban Plaza</option>
                        <option value="store_103">Airport Terminal</option>
                    </select>
                    <button id="forecast-btn" class="btn-primary">Generate Forecast</button>
                </div>
                <canvas id="demand-chart"></canvas>
                <div id="demand-stats" class="stats-grid"></div>
            </div>

            <!-- Schedule View -->
            <div id="schedule-view" class="view">
                <h2>Weekly Schedule</h2>
                <div class="controls">
                    <button id="generate-schedule-btn" class="btn-primary">🚀 Generate Schedule</button>
                    <button id="explain-btn" class="btn-secondary">💡 Explain</button>
                    <button id="lock-schedule-btn" class="btn-success">🔒 Lock Schedule</button>
                </div>
                <div id="schedule-grid-container">
                    <div id="schedule-grid"></div>
                </div>
                <div id="schedule-metrics" class="metrics-panel"></div>
            </div>

            <!-- Rules View -->
            <div id="rules-view" class="view">
                <h2>Policy Rules</h2>
                <div class="controls">
                    <input type="file" id="policy-upload" accept=".pdf" />
                    <button id="extract-rules-btn" class="btn-primary">🧠 Extract Rules (Nemotron)</button>
                </div>
                <div id="rules-list" class="rules-container"></div>
            </div>

            <!-- Audit View -->
            <div id="audit-view" class="view">
                <h2>Audit Trail</h2>
                <div id="audit-timeline" class="timeline"></div>
            </div>
        </main>

        <footer class="app-footer">
            <p>Powered by NVIDIA Nemotron + OR-Tools | GTC Golden Ticket Challenge 2026</p>
        </footer>
    </div>

    <!-- Modals -->
    <div id="explain-modal" class="modal hidden">
        <div class="modal-content">
            <span class="modal-close">&times;</span>
            <h3>Shift Explanation</h3>
            <div id="explanation-content"></div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <script src="assets/js/api.js"></script>
    <script src="assets/js/state.js"></script>
    <script src="assets/js/components/charts.js"></script>
    <script src="assets/js/components/schedule_grid.js"></script>
    <script src="assets/js/components/modals.js"></script>
    <script src="assets/js/views/demand.js"></script>
    <script src="assets/js/views/schedule.js"></script>
    <script src="assets/js/views/rules.js"></script>
    <script src="assets/js/views/audit.js"></script>
    <script src="assets/js/app.js"></script>
</body>
</html>
EOF

# Web CSS - base styles
cat > web/assets/css/base.css << 'EOF'
:root {
    --primary: #76b900;
    --secondary: #1a1a1a;
    --accent: #00d4aa;
    --bg: #0f0f0f;
    --card-bg: #1a1a1a;
    --text: #e0e0e0;
    --border: #333;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
}

.btn-primary {
    background: var(--primary);
    color: #000;
    border: none;
    padding: 10px 20px;
    border-radius: 5px;
    cursor: pointer;
    font-weight: 600;
}

.btn-secondary {
    background: var(--accent);
    color: #000;
    border: none;
    padding: 10px 20px;
    border-radius: 5px;
    cursor: pointer;
}

.btn-success {
    background: #28a745;
    color: white;
}

.hidden {
    display: none !important;
}
EOF

# Web JS - API client
cat > web/assets/js/api.js << 'EOF'
const API_BASE = 'http://localhost:8000/api/v1';

const API = {
    async call(endpoint, options = {}) {
        const url = `${API_BASE}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };
        
        const response = await fetch(url, config);
        if (!response.ok) {
            throw new Error(`API error: ${response.statusText}`);
        }
        return response.json();
    },
    
    async generateSchedule(storeId, weekId) {
        return this.call('/schedules/generate', {
            method: 'POST',
            body: JSON.stringify({
                store_id: storeId,
                week_id: weekId,
                ruleset_id: 'demo-ruleset-v1',
                objective_weights: {
                    understaffing: 1000,
                    overtime: 50,
                    preferences: 10,
                    fairness: 5
                }
            })
        });
    },
    
    async explainShift(shiftId) {
        return this.call(`/schedules/explain`, {
            method: 'POST',
            body: JSON.stringify({ shift_id: shiftId })
        });
    },
    
    async extractRules(policyDocId, policyText) {
        return this.call(`/policies/${policyDocId}/extract_rules`, {
            method: 'POST',
            body: JSON.stringify({ policy_text: policyText })
        });
    }
};
EOF

# Web JS - app.js
cat > web/assets/js/app.js << 'EOF'
document.addEventListener('DOMContentLoaded', () => {
    console.log('WorkforceAI initialized');
    
    // Navigation
    const navBtns = document.querySelectorAll('.nav-btn');
    const views = document.querySelectorAll('.view');
    
    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const viewName = btn.dataset.view;
            
            navBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            views.forEach(v => v.classList.remove('active'));
            document.getElementById(`${viewName}-view`).classList.add('active');
        });
    });
});
EOF

cat > web/assets/css/layout.css << 'EOF'
.app-container {
    display: flex;
    flex-direction: column;
    min-height: 100vh;
}

.app-header {
    background: var(--secondary);
    padding: 20px;
    border-bottom: 3px solid var(--primary);
    text-align: center;
}

.app-header h1 {
    font-size: 2rem;
    color: var(--primary);
}

.main-nav {
    display: flex;
    background: var(--card-bg);
    padding: 10px;
    gap: 10px;
}

.nav-btn {
    padding: 10px 20px;
    background: transparent;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 5px;
    cursor: pointer;
}

.nav-btn.active {
    background: var(--primary);
    color: #000;
    border-color: var(--primary);
}

.main-content {
    flex: 1;
    padding: 20px;
}

.view {
    display: none;
}

.view.active {
    display: block;
}
EOF

echo "Web files created"

# Dockerfiles
cat > services/nemotron_agent/Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
EOF

cat > services/optimizer/Dockerfile << 'EOF'
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
EOF

echo "Dockerfiles created"

# Demo data
cat > data/demo/stores.csv << 'EOF'
store_id,district_id,state,timezone,name,frontdesk_open,frontdesk_close,rx_open,rx_close
store_101,dist_07,IL,America/Chicago,Downtown Main,08:00,22:00,09:00,19:00
store_102,dist_07,IL,America/Chicago,Suburban Plaza,09:00,21:00,09:00,18:00
store_103,dist_07,IL,America/Chicago,Airport Terminal,00:00,23:59,06:00,22:00
EOF

cat > data/demo/employees.csv << 'EOF'
emp_id,store_id,name,role_primary,skills,employment_type,min_hours_week,max_hours_week,max_hours_day
emp_01,store_101,Alex Chen,rx,"rx_certified,customer_service",FT,30,40,10
emp_02,store_101,Jordan Smith,frontdesk,"cashier,customer_service",FT,32,40,8
emp_03,store_101,Taylor Johnson,frontdesk,"cashier,stock",PT,10,28,6
emp_04,store_102,Morgan Davis,rx,"rx_certified",FT,30,40,10
emp_05,store_102,Casey Wilson,frontdesk,"cashier,customer_service",PT,15,25,8
EOF

cat > data/demo/README.md << 'EOF'
# Demo Data

This directory contains synthetic demo data for WorkforceAI.

## Data Files

- **stores.csv**: 3 pharmacy stores with varying hours
- **employees.csv**: 15 employees with diverse skills and preferences
- **policies/**: Sample policy PDFs for Nemotron extraction

## Usage

Run the seed script to load demo data:

```bash
python infra/scripts/seed_demo_data.py
```
EOF

echo "Demo data created"

