/**
 * Chart components using Chart.js
 */

const Charts = {
    demandChart: null,
    
    /**
     * Create demand forecast chart
     */
    createDemandChart(canvasId, demandData) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;
        
        // Destroy existing chart
        if (this.demandChart) {
            this.demandChart.destroy();
        }
        
        // Prepare data - show full week by day and hour
        const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
        const labels = [];
        const frontdeskData = [];
        const rxData = [];
        
        // Group by day and hour
        const hourlyByDay = {};
        
        demandData.forEach(item => {
            const key = `${item.day}-${item.hour}`;
            if (!hourlyByDay[key]) {
                hourlyByDay[key] = { frontdesk: 0, rx: 0, count: 0 };
            }
            hourlyByDay[key].frontdesk += item.required_frontdesk || 0;
            hourlyByDay[key].rx += item.required_rx || 0;
            hourlyByDay[key].count += 1;
        });
        
        // Create labels for full week (just show peak hours)
        const peakHours = [9, 12, 17, 20];  // Morning, lunch, evening, close
        
        for (let day = 0; day < 7; day++) {
            for (const hour of peakHours) {
                const key = `${day}-${hour}`;
                const data = hourlyByDay[key];
                
                if (data) {
                    labels.push(`${dayNames[day]} ${hour}:00`);
                    frontdeskData.push((data.frontdesk / data.count).toFixed(1));
                    rxData.push((data.rx / data.count).toFixed(1));
                } else {
                    labels.push(`${dayNames[day]} ${hour}:00`);
                    frontdeskData.push(0);
                    rxData.push(0);
                }
            }
        }
        
        // Create chart
        this.demandChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Front Desk Staff Needed',
                        data: frontdeskData,
                        backgroundColor: 'rgba(118, 185, 0, 0.8)',
                        borderColor: '#76b900',
                        borderWidth: 1
                    },
                    {
                        label: 'Rx Staff Needed',
                        data: rxData,
                        backgroundColor: 'rgba(0, 212, 170, 0.8)',
                        borderColor: '#00d4aa',
                        borderWidth: 1
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#e0e0e0',
                            font: { size: 12 }
                        }
                    },
                    title: {
                        display: true,
                        text: 'Weekly Staffing Demand - Peak Hours',
                        color: '#e0e0e0',
                        font: { size: 16, weight: 'bold' }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { 
                            color: '#e0e0e0',
                            stepSize: 1
                        },
                        grid: { color: '#333' },
                        title: {
                            display: true,
                            text: 'Staff Required',
                            color: '#e0e0e0'
                        }
                    },
                    x: {
                        ticks: { 
                            color: '#e0e0e0',
                            maxRotation: 45,
                            minRotation: 45,
                            font: { size: 10 }
                        },
                        grid: { color: '#333' }
                    }
                }
            }
        });
    },
    
    /**
     * Update demand stats display
     */
    updateDemandStats(demandData) {
        const container = document.getElementById('demand-stats');
        if (!container) return;
        
        // Calculate stats
        let totalFD = 0, totalRx = 0, peakFD = 0, peakRx = 0;
        
        demandData.forEach(item => {
            totalFD += item.required_frontdesk;
            totalRx += item.required_rx;
            peakFD = Math.max(peakFD, item.required_frontdesk);
            peakRx = Math.max(peakRx, item.required_rx);
        });
        
        const avgFD = (totalFD / demandData.length).toFixed(1);
        const avgRx = (totalRx / demandData.length).toFixed(1);
        
        container.innerHTML = `
            <div class="stat-card">
                <div class="stat-value">${avgFD}</div>
                <div class="stat-label">Avg Front Desk</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${avgRx}</div>
                <div class="stat-label">Avg Rx</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${peakFD}</div>
                <div class="stat-label">Peak Front Desk</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">${peakRx}</div>
                <div class="stat-label">Peak Rx</div>
            </div>
        `;
    }
};
