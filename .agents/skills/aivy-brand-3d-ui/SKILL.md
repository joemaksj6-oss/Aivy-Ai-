---
name: aivy-brand-3d-ui
description: >-
  Build the Aivy visual design system, Outfit typography, white chat-bubble voice-wave logo,
  particle splash screen, 5-state 3D AI Core, and Live Agent Pipeline UI inside lightweight Streamlit.
  Use when implementing or styling any Aivy UI screen, 3D visualization, or motion transition.
---

# Aivy Brand & Lightweight 3D UI Skill

Use this skill to give the Streamlit app a futuristic AI operating-system aesthetic without sacrificing 60 FPS performance or mobile responsiveness.

## Steps
1. **Load Design Tokens**: Review [design-tokens.md](./references/design-tokens.md) for exact hex colors, glassmorphism CSS, and state transitions.
2. **Inject Global Theme (`ui/theme.py`)**:
   - Load Google Font `Outfit` (`300;400;500;600;700`).
   - Apply deep navy background `#0A0F1F` with subtle 3D perspective grid and soft radial `#2B50F0` / `#35C9E0` ambient glows.
   - Hide noisy default Streamlit menu/footer chrome while keeping sidebar navigation sleek and glassmorphic.
   - Render the inline SVG **Aivy Logo**: white rounded chat bubble containing 4 rounded vertical voice-waveform bars (`#2B50F0` cutouts) + lowercase `aivy` wordmark.
3. **Build Lightweight 3D AI Core & Splash (`ui/components/three_core.py`)**:
   - Render via `st.components.v1.html(..., height=...)` using lightweight Canvas2D/Three.js CDN with automatic fallback.
   - Support all 5 AI Core states via Python parameter: `IDLE`, `LISTENING`, `THINKING`, `PROCESSING`, `COMPLETED`.
   - Respect `lite_mode` (Settings toggle) and `window.matchMedia('(prefers-reduced-motion: reduce)')` by lowering particle count and switching to clean CSS pulse rings.
4. **Build Live Agent Pipeline (`ui/components/pipeline_viz.py`)**:
   - Render the 6 pipeline nodes (`Intent Classifier` → `Model Router` → `Selected AI Provider` → `Response Processor` → `Quality Evaluator` → `Final Response`).
   - Color nodes dynamically from real pipeline events: inactive (translucent slate), active (glowing `#2B50F0`/`#35C9E0`), completed (green/cyan `#22D3EE`/`#10B981`), error (`#EF4444`).
5. **Render Floating Provider Pills (Landing Hero)**:
   - Display `OpenAI`, `Claude`, `Gemini`, `Perplexity`, `Runway`, `ElevenLabs` as clean glassmorphism text labels around the 3D AI Core (text labels only).

## Validation
- Run `streamlit run app.py` and verify the splash transitions cleanly, the 3D AI Core animates smoothly in all 5 states, and toggling **Lite Mode** immediately reduces animation load.
