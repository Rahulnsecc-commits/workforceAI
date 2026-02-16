/**
 * Rules view - policy upload and rule extraction
 */

const RulesView = {
    async init() {
        console.log('Rules view initialized');
        
        // Setup event listeners
        document.getElementById('extract-rules-btn')?.addEventListener('click', () => {
            this.extractRules();
        });
        
        document.getElementById('policy-upload')?.addEventListener('change', (e) => {
            this.handleFileUpload(e);
        });
        
        // Listen to state changes
        AppState.on('rulesUpdated', (rules) => {
            this.renderRules(rules);
        });
        
        // Load existing rules
        this.loadRules();
    },
    
    async loadRules() {
        try {
            const response = await API.call('/rulesets?status=approved');
            if (response.rulesets && response.rulesets.length > 0) {
                const rules = response.rulesets[0].rules;
                AppState.setRules(rules);
            }
        } catch (error) {
            console.error('Failed to load rules:', error);
            
            // Load demo rules
            this.loadDemoRules();
        }
    },
    
    loadDemoRules() {
        const demoRules = [
            {
                rule_id: 'meal_break_il',
                name: 'Illinois Meal Break Law',
                description: 'Employees working 6+ hour shifts must receive a 30-minute meal break within 2-5 hours of shift start',
                hard: true,
                priority: 100,
                constraint: {
                    constraint_type: 'MEAL_BREAK',
                    hard: true,
                    priority: 100,
                    params: {
                        min_shift_minutes: 360,
                        meal_break_minutes: 30,
                        break_window_start_minute: 120,
                        break_window_end_minute: 300
                    }
                },
                source: {
                    type: 'state_law',
                    policy_doc_id: 'IL_Labor_Code_2024',
                    citations: [{
                        policy_doc_id: 'IL_Labor_Code_2024',
                        page: 4,
                        chunk_id: 'c_004_02',
                        excerpt: 'Meal period of at least 20 minutes for every 7.5 hours worked'
                    }]
                }
            },
            {
                rule_id: 'max_hours_ft',
                name: 'Full-Time Max Hours',
                description: 'Full-time employees limited to 40 hours per week',
                hard: true,
                priority: 95,
                constraint: {
                    constraint_type: 'MAX_HOURS_PER_WEEK',
                    hard: true,
                    priority: 95,
                    params: { max_hours: 40 }
                },
                source: { type: 'corporate' }
            },
            {
                rule_id: 'max_hours_pt',
                name: 'Part-Time Max Hours',
                description: 'Part-time employees limited to 28 hours per week',
                hard: true,
                priority: 95,
                constraint: {
                    constraint_type: 'MAX_HOURS_PER_WEEK',
                    hard: true,
                    priority: 95,
                    params: { max_hours: 28 }
                },
                source: { type: 'corporate' }
            },
            {
                rule_id: 'min_rest',
                name: 'Minimum Rest Between Shifts',
                description: 'Employees must have at least 10 hours rest between shifts',
                hard: true,
                priority: 90,
                constraint: {
                    constraint_type: 'MIN_REST_HOURS_BETWEEN_SHIFTS',
                    hard: true,
                    priority: 90,
                    params: { min_rest_hours: 10 }
                },
                source: { type: 'state_law' }
            },
            {
                rule_id: 'rx_certification',
                name: 'Rx Certification Required',
                description: 'Rx roles require active pharmacist certification',
                hard: true,
                priority: 100,
                constraint: {
                    constraint_type: 'REQUIRES_SKILL',
                    hard: true,
                    priority: 100,
                    params: { skill: 'rx_certified' }
                },
                source: { type: 'state_law' }
            },
            {
                rule_id: 'fair_closing',
                name: 'Fair Closing Distribution',
                description: 'Closing shifts should be distributed fairly among employees',
                hard: false,
                priority: 40,
                constraint: {
                    constraint_type: 'FAIR_DISTRIBUTION',
                    hard: false,
                    priority: 40,
                    params: {
                        target: 'closing_shifts',
                        group_by: 'employee',
                        method: 'balanced'
                    }
                },
                source: { type: 'corporate' }
            }
        ];
        
        AppState.setRules(demoRules);
    },
    
    handleFileUpload(event) {
        const file = event.target.files[0];
        if (!file) return;
        
        console.log('File selected:', file.name);
        this.currentFile = file;
    },
    
    async extractRules() {
        if (!this.currentFile) {
            alert('Please select a PDF file first');
            return;
        }
        
        const btn = document.getElementById('extract-rules-btn');
        const originalText = btn.textContent;
        
        try {
            AppState.setLoading(true);
            btn.disabled = true;
            btn.innerHTML = '⏳ Extracting rules with Nemotron...';
            
            // Read file as text (simplified for demo)
            const reader = new FileReader();
            reader.onload = async (e) => {
                const policyText = `Sample policy text from ${this.currentFile.name}...
                
Meal Break Policy:
Employees working shifts of 6 hours or more must take a 30-minute meal break. 
The break must occur between the 2nd and 5th hour of the shift.

Maximum Hours:
- Full-time employees: 40 hours per week maximum
- Part-time employees: 28 hours per week maximum

Rest Between Shifts:
All employees must have at least 10 hours of rest between the end of one shift and the start of the next.

Rx Staffing:
Pharmacy department must have a licensed pharmacist present during all operating hours.`;
                
                // Call Nemotron to extract rules
                const response = await fetch('http://localhost:8004/extract-rules', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        policy_text: policyText,
                        policy_doc_id: this.currentFile.name.replace('.pdf', ''),
                        scope: { states: ['IL'], corporate: true }
                    })
                });
                
                if (response.ok) {
                    const result = await response.json();
                    AppState.setRules(result.ruleset.rules);
                    btn.innerHTML = '✅ Rules extracted successfully!';
                    setTimeout(() => {
                        btn.innerHTML = originalText;
                        btn.disabled = false;
                    }, 2000);
                } else {
                    throw new Error('Extraction failed');
                }
            };
            
            reader.readAsText(this.currentFile);
            
        } catch (error) {
            console.error('Failed to extract rules:', error);
            btn.innerHTML = '⚠️ Using demo rules';
            setTimeout(() => {
                btn.innerHTML = originalText;
                btn.disabled = false;
            }, 2000);
            this.loadDemoRules();
        } finally {
            AppState.setLoading(false);
        }
    },
    
    renderRules(rules) {
        const container = document.getElementById('rules-list');
        if (!container) return;
        
        if (!rules || rules.length === 0) {
            container.innerHTML = '<p>No rules loaded. Upload a policy PDF to extract rules.</p>';
            return;
        }
        
        container.innerHTML = rules.map(rule => {
            // Handle both formats: full ruleset format and demo format
            const isHard = rule.hard !== undefined ? rule.hard : 
                          (rule.constraint_type === 'hard' || rule.constraint?.hard);
            const constraintType = rule.constraint?.constraint_type || rule.constraint_type || rule.category || 'unknown';
            const priority = rule.priority || 50;
            const name = rule.name || rule.description?.substring(0, 50) || 'Rule';
            const description = rule.description || '';
            
            // Citations handling
            let citationHtml = '';
            if (rule.source?.citations && rule.source.citations.length > 0) {
                const citation = rule.source.citations[0];
                citationHtml = `<br>📄 ${rule.source.policy_doc_id} - Page ${citation.page}`;
            } else if (rule.citations && rule.citations.length > 0) {
                const citation = rule.citations[0];
                citationHtml = `<br>📄 ${citation.policy_doc_id || 'Policy'} - Page ${citation.page || 'N/A'}`;
            }
            
            return `
                <div class="rule-card ${isHard ? 'hard' : 'soft'}">
                    <div class="rule-header">
                        <div>
                            <h4>${name}</h4>
                            <span class="rule-badge ${isHard ? 'hard' : 'soft'}">
                                ${isHard ? 'HARD' : 'SOFT'}
                            </span>
                            <span style="margin-left: 10px; color: #999;">
                                Priority: ${priority}/100
                            </span>
                        </div>
                    </div>
                    <p>${description}</p>
                    <div style="margin-top: 10px; font-size: 0.9rem; color: #999;">
                        Category: <code>${constraintType}</code>
                        ${citationHtml}
                    </div>
                </div>
            `;
        }).join('');
    }
};
