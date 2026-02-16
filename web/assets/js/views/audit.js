/**
 * Audit view - provenance timeline
 */

const AuditView = {
    async init() {
        console.log('Audit view initialized');
        
        // Listen to state changes
        AppState.on('auditUpdated', (events) => {
            this.renderTimeline(events);
        });
        
        // Load audit events
        this.loadAuditEvents();
    },
    
    async loadAuditEvents() {
        try {
            const response = await API.call('/audit', {
                method: 'GET',
                query: {
                    store_id: AppState.currentStore,
                    week_id: AppState.currentWeek
                }
            });
            
            if (response.events) {
                AppState.setAuditEvents(response.events);
            }
        } catch (error) {
            console.error('Failed to load audit events:', error);
            
            // Load demo events
            this.loadDemoEvents();
        }
    },
    
    loadDemoEvents() {
        const demoEvents = [
            {
                event_id: 'evt_001',
                timestamp: '2026-02-14T09:00:00-06:00',
                actor_type: 'ai',
                action: 'generate',
                details: 'AI generated baseline schedule for week 2026-W07',
                result: {
                    compliance_ok: true,
                    shifts_created: 45
                }
            },
            {
                event_id: 'evt_002',
                timestamp: '2026-02-14T09:15:23-06:00',
                actor_type: 'manager',
                actor_id: 'manager_jane',
                action: 'edit_shift',
                details: 'Manager edited shift for emp_01 on Monday',
                result: {
                    compliance_ok: false,
                    violations: ['MEAL_BREAK_WINDOW_VIOLATION']
                }
            },
            {
                event_id: 'evt_003',
                timestamp: '2026-02-14T09:16:45-06:00',
                actor_type: 'manager',
                actor_id: 'manager_jane',
                action: 'edit_shift',
                details: 'Manager accepted suggested fix for meal break violation',
                result: {
                    compliance_ok: true
                }
            },
            {
                event_id: 'evt_004',
                timestamp: '2026-02-14T10:30:12-06:00',
                actor_type: 'ai',
                action: 'explain',
                details: 'Generated explanation for shift assignment emp_03 Tuesday 2pm',
                result: {
                    top_reasons: ['COVERAGE_NEED', 'SKILL_MATCH']
                }
            },
            {
                event_id: 'evt_005',
                timestamp: '2026-02-14T14:22:00-06:00',
                actor_type: 'manager',
                actor_id: 'manager_jane',
                action: 'lock',
                details: 'Schedule locked and approved for week 2026-W07',
                result: {
                    compliance_ok: true,
                    final_metrics: {
                        total_shifts: 45,
                        overtime_hours: 6.5,
                        fairness_score: 0.84
                    }
                }
            }
        ];
        
        AppState.setAuditEvents(demoEvents);
    },
    
    renderTimeline(events) {
        const container = document.getElementById('audit-timeline');
        if (!container) return;
        
        if (!events || events.length === 0) {
            container.innerHTML = '<p>No audit events yet. Generate a schedule to see the audit trail.</p>';
            return;
        }
        
        container.innerHTML = events.map(event => {
            const time = new Date(event.timestamp).toLocaleString();
            const isAI = event.actor_type === 'ai';
            const statusClass = event.result?.compliance_ok === false ? 'violation' : 'success';
            
            return `
                <div class="timeline-item">
                    <div class="timeline-dot ${isAI ? 'ai' : 'manager'}"></div>
                    <div class="timeline-content">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                            <strong>${event.action.toUpperCase()}</strong>
                            <span style="font-size: 0.85rem; color: #999;">${time}</span>
                        </div>
                        <div style="margin-bottom: 8px;">
                            <span class="rule-badge ${isAI ? 'soft' : 'hard'}">
                                ${isAI ? '🤖 AI' : '👤 Manager'}
                            </span>
                            ${event.actor_id ? ` <span style="color: #999;">by ${event.actor_id}</span>` : ''}
                        </div>
                        <p>${event.details}</p>
                        ${event.result?.violations ? 
                            `<div style="margin-top: 8px; padding: 8px; background: rgba(220, 53, 69, 0.1); border-left: 3px solid #dc3545; border-radius: 3px;">
                                ⚠️ Violations: ${event.result.violations.join(', ')}
                            </div>` 
                            : ''}
                        ${event.result?.compliance_ok === true ? 
                            `<div style="margin-top: 8px; color: #76b900;">✅ Compliant</div>` 
                            : ''}
                    </div>
                </div>
            `;
        }).join('');
    }
};
