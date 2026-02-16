# WorkforceAI Web Frontend

Pure HTML/CSS/Vanilla JavaScript frontend for WorkforceAI.

## Files

### HTML
- `index.html` - Main application shell

### CSS (assets/css/)
- `base.css` - Variables, resets, core styles
- `layout.css` - Page layout, navigation
- `schedule.css` - Schedule grid styling
- `components.css` - Modals, cards, timeline, etc.

### JavaScript (assets/js/)

**Core:**
- `app.js` - Main application entry point
- `api.js` - API client for backend communication
- `state.js` - Global state management

**Components:**
- `components/charts.js` - Chart.js demand visualization
- `components/schedule_grid.js` - Schedule grid with drag-and-drop
- `components/modals.js` - Modal dialogs (explanations, etc.)

**Views:**
- `views/demand.js` - Demand forecast view
- `views/schedule.js` - Schedule generation and editing
- `views/rules.js` - Policy upload and rule extraction
- `views/audit.js` - Audit timeline view

### Images (assets/img/)
- `logo.svg` - WorkforceAI logo

## Running Locally

### Option 1: Python HTTP Server
```bash
cd web
python3 -m http.server 8080
# Open http://localhost:8080
```

### Option 2: With Docker Compose
```bash
# From project root
docker-compose up -d
# Open http://localhost:8080
```

## API Configuration

Edit `assets/js/api.js` to change API base URL:
```javascript
const API_BASE = 'http://localhost:8000/api/v1';
```

## Browser Compatibility

Tested on:
- Chrome 120+
- Firefox 120+
- Safari 17+
- Edge 120+

Requires:
- ES6 support
- Fetch API
- LocalStorage
- Drag and Drop API

## Features

✅ Demand forecast visualization
✅ Schedule grid with drag-and-drop editing
✅ Policy rule extraction using Nemotron
✅ Natural language shift explanations
✅ Full audit trail with AI vs Manager provenance
✅ Real-time compliance validation
✅ Responsive design (mobile-friendly)

## No Build Step Required

This frontend uses vanilla JavaScript - no webpack, babel, or npm required!
Just serve the files and go.
