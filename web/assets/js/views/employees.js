/**
 * Employees view - manage employee data
 */

const EmployeesView = {
    async init() {
        console.log('Employees view initialized');
        
        // Load employees
        await this.loadEmployees();
        
        // Listen to state changes
        AppState.on('employeesUpdated', (employees) => {
            this.renderEmployees(employees);
        });
        
        AppState.on('storeChanged', () => {
            this.loadEmployees();
        });
    },
    
    async loadEmployees() {
        try {
            const response = await API.call('/employees', {
                query: {
                    store_id: AppState.currentStore,
                    status: 'active'
                }
            });
            
            if (response.employees) {
                AppState.setEmployees(response.employees);
            }
        } catch (error) {
            console.error('Failed to load employees:', error);
        }
    },
    
    renderEmployees(employees) {
        const container = document.getElementById('employees-list');
        if (!container) return;
        
        if (!employees || employees.length === 0) {
            container.innerHTML = '<p>No employees found for this store.</p>';
            return;
        }
        
        container.innerHTML = employees.map(emp => `
            <div class="employee-card">
                <div class="employee-header">
                    <h4>${emp.name}</h4>
                    <span class="badge ${emp.employment_type}">${emp.employment_type}</span>
                </div>
                <div class="employee-details">
                    <div class="detail-row">
                        <span class="label">Role:</span>
                        <span>${emp.role_primary}</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Skills:</span>
                        <span>${emp.skills.join(', ')}</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Hours:</span>
                        <span>${emp.min_hours_week}-${emp.max_hours_week} hrs/week</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Wage:</span>
                        <span>$${emp.wage}/hr</span>
                    </div>
                    <div class="detail-row">
                        <span class="label">Seniority:</span>
                        <span>${emp.seniority} years</span>
                    </div>
                </div>
            </div>
        `).join('');
    }
};
