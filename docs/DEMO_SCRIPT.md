# GTC Demo Script (60-90 seconds)

## Setup
- Open browser to http://localhost:8080
- Have sample policy PDF ready
- Pre-seed demo data

## Scene-by-Scene Script

### Scene 1: Hook (0-8s)
**Visual**: Title card → Dashboard homepage
**Voiceover**: 
> "Manual pharmacy scheduling: dozens of employees, state labor laws, union rules, customer demand peaks, meal breaks, fairness... mistakes cost money and risk compliance."

### Scene 2: Policy Intelligence (8-25s)
**Actions**:
1. Click "Rules" tab
2. Drag and drop `CA_Labor_Code_2024.pdf`
3. Click "Extract Rules (Nemotron)"
4. Rules appear in ~2 seconds

**Visual Callouts**:
- Show rule: "Meal break required after 6 hours"
- Show citation: "Page 4, Section 3.2.1"

**Voiceover**:
> "Nemotron reads policy PDFs—state laws, corporate handbooks—and extracts structured scheduling rules with exact page citations. No manual data entry."

### Scene 3: Demand Forecast (25-35s)
**Actions**:
1. Click "Demand" tab
2. Click "Generate Forecast"
3. Chart appears showing Front Desk vs Rx staffing curves

**Visual**: Animated chart with:
- Morning rush spike (1.8x)
- Lunch peak (2.0x)
- Evening rush (1.6x)

**Voiceover**:
> "The forecasting service predicts staffing needs per 30-minute interval, accounting for rush hours and role-specific demand."

### Scene 4: Generate Schedule (35-50s)
**Actions**:
1. Click "Schedule" tab
2. Click "Generate Schedule"
3. Progress indicator for 3 seconds
4. Grid fills with color-coded shifts

**Visual**: Metrics bar shows:
- Understaffing: 0 hours ✓
- Overtime: 4 hours
- Fairness: 0.82

**Voiceover**:
> "OR-Tools optimizes the roster in under 5 seconds: hard constraints guaranteed, soft rules balanced. Every employee gets fair treatment."

### Scene 5: Explain Decision (50-65s)
**Actions**:
1. Click a shift (Tuesday 2pm, Employee: Alex Chen, Role: Rx)
2. Click "Explain" button
3. Modal appears with explanation

**Visual**: Show explanation:
- ✓ Rx coverage required 1 certified staff
- ✓ Alex has rx_certified skill (expires 2027-03)
- ✓ Employee available and preference-aligned
- Citation: IL Pharmacy Law, Page 8

**Voiceover**:
> "Why this shift? Click Explain. Nemotron tells you: coverage need, skill match, policy compliance—all with citations."

### Scene 6: Manager Edit + Validation (65-80s)
**Actions**:
1. Drag shift to different time (violates meal break window)
2. Red warning appears: "Meal break window violation"
3. System suggests: "Move break to 1:30pm"

**Visual**: Real-time validation with:
- ⚠️ Violation warning
- 💡 Suggested fix
- Timeline showing edit provenance

**Voiceover**:
> "Managers can override—but the system validates compliance instantly. It even suggests fixes."

### Scene 7: Provenance & Close (80-90s)
**Actions**:
1. Click "Audit" tab
2. Timeline shows:
   - 9:00am - AI generated baseline (source: ai)
   - 9:15am - Manager edited shift (source: manager)
   - 9:16am - Violation detected
   - 9:17am - Manager accepted fix

**Visual**: Clean timeline with icons

**Voiceover**:
> "Every change tracked: AI versus manager. Full audit trail for compliance. Built on Nemotron and OR-Tools."

**End card**:
> WorkforceAI
> NVIDIA Nemotron + OR-Tools
> github.com/your-repo

## Key Talking Points

- **Nemotron Role**: Policy extraction, explanations, intelligent relaxations
- **OR-Tools Role**: Deterministic optimization, compliance enforcement
- **Hybrid Approach**: LLM reasoning + mathematical optimization
- **Real-World Ready**: Audit trail, multi-role support, scale to 100+ employees

## Demo Tips

1. **Keep it moving**: No pauses, smooth transitions
2. **Show real numbers**: "4 hours overtime", "0.82 fairness score"
3. **Highlight Nemotron**: "powered by Nemotron" on explanation modal
4. **Visual contrast**: AI shifts (green) vs Manager edits (blue)
5. **End strong**: "40% reduction in infeasible schedules"
