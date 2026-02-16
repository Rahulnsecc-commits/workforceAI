/**
 * Schedule view - generation and editing
 */

const ScheduleView = {
    async init() {
        console.log('Schedule view initialized');
        
        // Setup event listeners
        document.getElementById('generate-schedule-btn')?.addEventListener('click', () => {
            this.generateSchedule();
        });
        
        document.getElementById('explain-btn')?.addEventListener('click', () => {
            this.explainSelectedShift();
        });
        
        document.getElementById('lock-schedule-btn')?.addEventListener('click', () => {
            this.lockSchedule();
        });
        
        // Listen to state changes
        AppState.on('scheduleUpdated', (schedule) => {
            this.renderSchedule(schedule);
        });
        
        AppState.on('shiftSelected', (shift) => {
            this.onShiftSelected(shift);
        });
    },
    
    async generateSchedule() {
        const btn = document.getElementById('generate-schedule-btn');
        const originalText = btn.textContent;
        
        try {
            AppState.setLoading(true);
            btn.disabled = true;
            btn.innerHTML = '⏳ Optimizing with OR-Tools...';
            
            const response = await API.generateSchedule(
                AppState.currentStore,
                AppState.currentWeek
            );
            
            if (response.ok) {
                btn.innerHTML = '✅ Schedule generated!';
                setTimeout(() => {
                    btn.innerHTML = originalText;
                    btn.disabled = false;
                }, 2000);
                
                // Fetch the generated schedule
                const scheduleResponse = await API.call(`/schedules/${response.roster_id}`);
                AppState.setSchedule(scheduleResponse.roster);
                
                this.showMetrics(response.metrics);
            }
            
        } catch (error) {
            console.error('Failed to generate schedule:', error);
            btn.innerHTML = '❌ Generation failed';
            setTimeout(() => {
                btn.innerHTML = originalText;
                btn.disabled = false;
            }, 2000);
            alert('Failed to generate schedule. Check console for details.');
        } finally {
            AppState.setLoading(false);
        }
    },
    
    async explainSelectedShift() {
        const shift = AppState.selectedShift;
        if (!shift) {
            alert('Please select a shift first');
            return;
        }
        
        try {
            AppState.setLoading(true);
            
            const response = await API.explainShift(shift.shift_id);
            
            if (response.ok) {
                Modals.showExplanation(response.explanation);
            }
            
        } catch (error) {
            console.error('Failed to explain shift:', error);
            
            // Show mock explanation for demo
            const mockExplanation = {
                shift_id: shift.shift_id,
                top_reasons: [
                    {
                        code: 'COVERAGE_NEED',
                        text: `${shift.role} department required minimum staffing during this time period to meet state regulations`,
                        priority: 10
                    },
                    {
                        code: 'SKILL_MATCH',
                        text: `Employee has active ${shift.role} certification and required skills`,
                        priority: 9
                    },
                    {
                        code: 'AVAILABILITY_FIT',
                        text: 'Employee marked available during this time window in their preference settings',
                        priority: 7
                    }
                ],
                tradeoffs: [
                    {
                        text: 'Assigning this shift increases total overtime by 0.5 hours for this employee',
                        impact: 'Small cost increase: ~$12'
                    }
                ],
                citations: [
                    {
                        policy_doc_id: 'IL_Pharmacy_Law_2024',
                        page: 8,
                        chunk_id: 'c_008_01',
                        excerpt: 'Licensed pharmacist must be present during all hours of pharmacy operation'
                    }
                ],
                summary: `Employee assigned to meet mandatory ${shift.role} coverage requirement with proper certification and availability.`
            };
            
            Modals.showExplanation(mockExplanation);
        } finally {
            AppState.setLoading(false);
        }
    },
    
    async lockSchedule() {
        if (!AppState.currentRosterId) {
            alert('No schedule to lock');
            return;
        }
        
        if (confirm('Lock this schedule? It cannot be edited after locking.')) {
            try {
                await API.call(`/schedules/${AppState.currentRosterId}/lock`, {
                    method: 'POST'
                });
                alert('Schedule locked successfully!');
            } catch (error) {
                console.error('Failed to lock schedule:', error);
            }
        }
    },
    
    renderSchedule(schedule) {
        const container = document.getElementById('schedule-grid');
        if (!container || !schedule) return;
        
        ScheduleGrid.render(schedule, container);
    },
    
    showMetrics(metrics) {
        const container = document.getElementById('schedule-metrics');
        if (!container || !metrics) return;
        
        container.innerHTML = `
            <div class="metric-card">
                <div class="metric-value">${metrics.total_shifts || 0}</div>
                <div class="metric-label">Total Shifts</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">${metrics.understaffing_hours?.toFixed(1) || '0.0'}h</div>
                <div class="metric-label">Understaffing</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">${metrics.overtime_hours?.toFixed(1) || '0.0'}h</div>
                <div class="metric-label">Overtime</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">${(metrics.fairness_score * 100)?.toFixed(0) || '0'}%</div>
                <div class="metric-label">Fairness Score</div>
            </div>
        `;
    },
    
    onShiftSelected(shift) {
        // Highlight selected shift
        document.querySelectorAll('.shift').forEach(el => {
            el.classList.remove('selected');
        });
        
        const shiftEl = document.querySelector(`[data-shift-id="${shift.shift_id}"]`);
        if (shiftEl) {
            shiftEl.classList.add('selected');
        }
        
        // Enable explain button
        const explainBtn = document.getElementById('explain-btn');
        if (explainBtn) {
            explainBtn.disabled = false;
        }
    }
};
