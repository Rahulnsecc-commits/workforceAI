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
