/**
 * Schedule grid component with drag-and-drop
 */

const ScheduleGrid = {
    /**
     * Render schedule grid
     */
    render(schedule, container) {
        if (!container) return;
        
        const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
        const hours = Array.from({length: 14}, (_, i) => i + 8); // 8am to 10pm
        
        let html = '<div class="schedule-grid">';
        
        // Header row
        html += '<div class="grid-header">Time</div>';
        days.forEach(day => {
            html += `<div class="grid-header">${day}</div>`;
        });
        
        // Time rows
        hours.forEach(hour => {
            html += `<div class="grid-cell time-cell">${hour}:00</div>`;
            
            days.forEach((day, dayIndex) => {
                const shifts = this.getShiftsForCell(schedule.shifts, dayIndex, hour);
                html += `<div class="grid-cell" data-day="${dayIndex}" data-hour="${hour}">`;
                
                shifts.forEach(shift => {
                    const source = shift.source || 'ai';
                    html += `
                        <div class="shift ${source}-generated" data-shift-id="${shift.shift_id}">
                            <div class="shift-employee">${shift.emp_id}</div>
                            <div class="shift-time">${this.formatTime(shift.start)} - ${this.formatTime(shift.end)}</div>
                            <div class="shift-role">${shift.role}</div>
                        </div>
                    `;
                });
                
                html += '</div>';
            });
        });
        
        html += '</div>';
        container.innerHTML = html;
        
        // Attach event listeners
        this.attachEventListeners(container);
    },
    
    /**
     * Get shifts for a specific grid cell
     */
    getShiftsForCell(shifts, dayIndex, hour) {
        if (!shifts) return [];
        
        return shifts.filter(shift => {
            const startDate = new Date(shift.start);
            const endDate = new Date(shift.end);
            const shiftDay = startDate.getDay(); // 0 = Sunday
            const adjustedDay = shiftDay === 0 ? 6 : shiftDay - 1; // Convert to 0 = Monday
            const shiftHour = startDate.getHours();
            
            return adjustedDay === dayIndex && shiftHour === hour;
        });
    },
    
    /**
     * Format time from ISO string
     */
    formatTime(isoString) {
        const date = new Date(isoString);
        const hours = date.getHours();
        const minutes = date.getMinutes();
        const ampm = hours >= 12 ? 'PM' : 'AM';
        const displayHours = hours % 12 || 12;
        return `${displayHours}:${minutes.toString().padStart(2, '0')} ${ampm}`;
    },
    
    /**
     * Attach event listeners to shifts
     */
    attachEventListeners(container) {
        const shifts = container.querySelectorAll('.shift');
        shifts.forEach(shift => {
            shift.addEventListener('click', (e) => {
                e.stopPropagation();
                const shiftId = shift.dataset.shiftId;
                this.onShiftClick(shiftId);
            });
            
            // Drag and drop (simplified)
            shift.draggable = true;
            shift.addEventListener('dragstart', (e) => {
                e.dataTransfer.setData('shiftId', shift.dataset.shiftId);
                shift.classList.add('dragging');
            });
            
            shift.addEventListener('dragend', () => {
                shift.classList.remove('dragging');
            });
        });
        
        // Drop zones
        const cells = container.querySelectorAll('.grid-cell:not(.time-cell)');
        cells.forEach(cell => {
            cell.addEventListener('dragover', (e) => {
                e.preventDefault();
                cell.classList.add('drag-over');
            });
            
            cell.addEventListener('dragleave', () => {
                cell.classList.remove('drag-over');
            });
            
            cell.addEventListener('drop', (e) => {
                e.preventDefault();
                cell.classList.remove('drag-over');
                const shiftId = e.dataTransfer.getData('shiftId');
                const day = cell.dataset.day;
                const hour = cell.dataset.hour;
                this.onShiftDrop(shiftId, day, hour);
            });
        });
    },
    
    /**
     * Handle shift click
     */
    onShiftClick(shiftId) {
        const shift = AppState.schedule?.shifts?.find(s => s.shift_id === shiftId);
        if (shift) {
            AppState.selectShift(shift);
        }
    },
    
    /**
     * Handle shift drop
     */
    onShiftDrop(shiftId, day, hour) {
        console.log(`Shift ${shiftId} dropped on day ${day}, hour ${hour}`);
        // TODO: Validate and update shift
        // This would call the API to validate the new time
        alert('Shift editing will validate compliance in real-time!');
    }
};
