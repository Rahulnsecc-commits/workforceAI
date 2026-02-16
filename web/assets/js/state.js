/**
 * Global state management for WorkforceAI
 */

const AppState = {
    // Current selections
    currentStore: 'store_101',
    currentWeek: '2026-W07',
    currentRosterId: null,
    
    // Data cache
    stores: [],
    employees: [],
    rules: [],
    demand: null,
    schedule: null,
    auditEvents: [],
    
    // UI state
    selectedShift: null,
    isLoading: false,
    
    // Listeners
    listeners: {},
    
    // Initialize state
    init() {
        this.loadFromLocalStorage();
    },
    
    // Set current store
    setStore(storeId) {
        this.currentStore = storeId;
        this.trigger('storeChanged', storeId);
        this.saveToLocalStorage();
    },
    
    // Set current week
    setWeek(weekId) {
        this.currentWeek = weekId;
        this.trigger('weekChanged', weekId);
        this.saveToLocalStorage();
    },
    
    // Update stores list
    setStores(stores) {
        this.stores = stores;
        this.trigger('storesUpdated', stores);
    },
    
    // Update employees
    setEmployees(employees) {
        this.employees = employees;
        this.trigger('employeesUpdated', employees);
    },
    
    // Update rules
    setRules(rules) {
        this.rules = rules;
        this.trigger('rulesUpdated', rules);
    },
    
    // Update demand forecast
    setDemand(demand) {
        this.demand = demand;
        this.trigger('demandUpdated', demand);
    },
    
    // Update schedule
    setSchedule(schedule) {
        this.schedule = schedule;
        this.currentRosterId = schedule?.roster_id;
        this.trigger('scheduleUpdated', schedule);
        this.saveToLocalStorage();
    },
    
    // Update audit events
    setAuditEvents(events) {
        this.auditEvents = events;
        this.trigger('auditUpdated', events);
    },
    
    // Select shift
    selectShift(shift) {
        this.selectedShift = shift;
        this.trigger('shiftSelected', shift);
    },
    
    // Set loading state
    setLoading(isLoading) {
        this.isLoading = isLoading;
        this.trigger('loadingChanged', isLoading);
    },
    
    // Event system
    on(event, callback) {
        if (!this.listeners[event]) {
            this.listeners[event] = [];
        }
        this.listeners[event].push(callback);
    },
    
    trigger(event, data) {
        if (this.listeners[event]) {
            this.listeners[event].forEach(callback => callback(data));
        }
    },
    
    // Persistence
    saveToLocalStorage() {
        try {
            const state = {
                currentStore: this.currentStore,
                currentWeek: this.currentWeek,
                currentRosterId: this.currentRosterId
            };
            localStorage.setItem('workforceai_state', JSON.stringify(state));
        } catch (e) {
            console.warn('Could not save state to localStorage:', e);
        }
    },
    
    loadFromLocalStorage() {
        try {
            const stored = localStorage.getItem('workforceai_state');
            if (stored) {
                const state = JSON.parse(stored);
                this.currentStore = state.currentStore || 'store_101';
                this.currentWeek = state.currentWeek || '2026-W07';
                this.currentRosterId = state.currentRosterId;
            }
        } catch (e) {
            console.warn('Could not load state from localStorage:', e);
        }
    },
    
    // Helper to get current store data
    getCurrentStore() {
        return this.stores.find(s => s.store_id === this.currentStore);
    },
    
    // Helper to get employees for current store
    getCurrentEmployees() {
        return this.employees.filter(e => e.store_id === this.currentStore);
    }
};

// Initialize on load
AppState.init();
