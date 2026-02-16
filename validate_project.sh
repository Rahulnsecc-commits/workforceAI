#!/bin/bash

echo "🔍 Validating WorkforceAI Project Structure"
echo "=========================================="

# Check directories
echo -e "\n📁 Checking directories..."
dirs=(
    "web/assets/css"
    "web/assets/js/views"
    "web/assets/js/components"
    "web/assets/img"
    "services/api"
    "services/optimizer"
    "services/forecasting"
    "services/policy_rag"
    "services/nemotron_agent/agent/prompts"
    "services/nemotron_agent/agent/schemas"
    "data/demo/policies"
    "docs"
)

for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "✅ $dir"
    else
        echo "❌ Missing: $dir"
    fi
done

# Check critical files
echo -e "\n📄 Checking critical files..."
files=(
    "README.md"
    "docker-compose.yml"
    ".env.example"
    "web/index.html"
    "web/assets/js/api.js"
    "web/assets/js/state.js"
    "web/assets/js/components/charts.js"
    "web/assets/js/components/schedule_grid.js"
    "web/assets/js/components/modals.js"
    "web/assets/js/views/demand.js"
    "web/assets/js/views/schedule.js"
    "web/assets/js/views/rules.js"
    "web/assets/js/views/audit.js"
    "web/assets/css/base.css"
    "web/assets/css/layout.css"
    "web/assets/css/schedule.css"
    "web/assets/css/components.css"
    "web/assets/img/logo.svg"
    "services/nemotron_agent/agent/client.py"
    "services/nemotron_agent/agent/json_repair.py"
    "services/nemotron_agent/agent/schemas/rules_schema.py"
    "services/nemotron_agent/agent/prompts/policy_extract.py"
    "services/optimizer/optimizer/solve.py"
    "data/demo/employees_full.csv"
    "data/demo/availability_full.csv"
    "data/demo/demand_history.csv"
    "data/demo/policies/Illinois_Labor_Code_2024.txt"
    "data/demo/policies/Corporate_Scheduling_Policy_2024.txt"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file"
    else
        echo "❌ Missing: $file"
    fi
done

# Count files
echo -e "\n📊 Project Statistics:"
echo "Total files: $(find . -type f | wc -l)"
echo "Python files: $(find . -name "*.py" | wc -l)"
echo "JavaScript files: $(find . -name "*.js" | wc -l)"
echo "CSS files: $(find . -name "*.css" | wc -l)"
echo "Documentation files: $(find . -name "*.md" | wc -l)"

echo -e "\n📦 Data files:"
echo "Employees: $(wc -l < data/demo/employees_full.csv) records"
echo "Availability: $(wc -l < data/demo/availability_full.csv) records"
echo "Demand history: $(wc -l < data/demo/demand_history.csv) records"

echo -e "\n✅ Validation complete!"
