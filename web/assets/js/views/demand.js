/**
 * Demand view - forecast visualization
 */

const DemandView = {
    async init() {
        console.log('Demand view initialized');
        
        // Load stores
        await this.loadStores();
        
        // Setup event listeners
        document.getElementById('forecast-btn')?.addEventListener('click', () => {
            this.generateForecast();
        });
        
        document.getElementById('store-select')?.addEventListener('change', (e) => {
            AppState.setStore(e.target.value);
        });
        
        // Listen to state changes
        AppState.on('demandUpdated', (demand) => {
            this.renderDemand(demand);
        });
    },
    
    async loadStores() {
        try {
            const response = await API.call('/stores');
            AppState.setStores(response.stores);
            this.renderStoreSelect();
        } catch (error) {
            console.error('Failed to load stores:', error);
        }
    },
    
    renderStoreSelect() {
        const select = document.getElementById('store-select');
        if (!select) return;
        
        select.innerHTML = AppState.stores.map(store => `
            <option value="${store.store_id}" ${store.store_id === AppState.currentStore ? 'selected' : ''}>
                ${store.name || store.store_id}
            </option>
        `).join('');
    },
    
    async generateForecast() {
        try {
            AppState.setLoading(true);
            
            const response = await API.call('/forecast/predict', {
                method: 'POST',
                body: JSON.stringify({
                    store_id: AppState.currentStore,
                    week_id: AppState.currentWeek,
                    interval_minutes: 30
                })
            });
            
            AppState.setDemand(response.forecast);
            
        } catch (error) {
            console.error('Failed to generate forecast:', error);
            alert('Failed to generate forecast. Check console for details.');
        } finally {
            AppState.setLoading(false);
        }
    },
    
    renderDemand(demand) {
        if (!demand || demand.length === 0) {
            console.warn('No demand data to render');
            return;
        }
        
        // Create chart
        Charts.createDemandChart('demand-chart', demand);
        
        // Update stats
        Charts.updateDemandStats(demand);
    }
};
