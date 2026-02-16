document.addEventListener('DOMContentLoaded', () => {
    console.log('WorkforceAI initialized');
    
    // Initialize modals
    Modals.init();
    
    // Initialize views
    DemandView.init();
    EmployeesView.init();
    ScheduleView.init();
    RulesView.init();
    AuditView.init();
    
    // Navigation
    const navBtns = document.querySelectorAll('.nav-btn');
    const views = document.querySelectorAll('.view');
    
    navBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const viewName = btn.dataset.view;
            
            navBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            views.forEach(v => v.classList.remove('active'));
            const targetView = document.getElementById(`${viewName}-view`);
            if (targetView) {
                targetView.classList.add('active');
            }
        });
    });
});
