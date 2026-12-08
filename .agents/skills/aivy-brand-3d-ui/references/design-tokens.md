# Aivy Design Tokens & Animation Spec

## Color Palette
- **Deep Navy Background**: `#0A0F1F`
- **Elevated Glass Surface**: `rgba(16, 25, 52, 0.58)`
- **Glass Border**: `rgba(53, 201, 224, 0.22)`
- **Primary Blue**: `#2B50F0`
- **Neon Cyan**: `#35C9E0`
- **Secondary Purple**: `#795BFF`
- **Pure White**: `#FFFFFF`
- **Muted Text**: `#94A3B8`
- **Success Cyan-Green**: `#10B981`
- **Error Coral**: `#F43F5E`

## Typography
- **Font Family**: `'Outfit', sans-serif`
- **Hero Headline**: `"One Mind.\nMany Models."` (`clamp(2.4rem, 5vw, 4.2rem)`, weight `700`, tight tracking `-0.03em`)
- **Hero Subtitle**: `"One intelligent workspace. Multiple AI models. Infinite possibilities."`

## 3D AI Core State Map
| State | Visual Behavior | Trigger |
| :--- | :--- | :--- |
| `IDLE` | Slow breathing sphere + drifting ambient particles | Default / resting state |
| `LISTENING` | Concentric cyan voice-wave rings pulsing rhythmically | Voice input / audio upload active |
| `THINKING` | Fast counter-rotating rings + accelerated particle orbit | `Intent Classifier` & `Model Router` running |
| `PROCESSING` | Focused cyan/purple light pulses traveling along orbit paths | Selected provider executing / video polling |
| `COMPLETED` | Soft cyan radial energy burst settling smoothly back to `IDLE` | `Quality Evaluator` finished |

## Performance & Accessibility Rules
- Particle count: `120` (Desktop Full), `45` (Mobile / Compact), `0` (Lite Mode / `prefers-reduced-motion`).
- Always provide a `"Skip Intro"` button on the splash screen and store `splash_seen = True` in `st.session_state`.
