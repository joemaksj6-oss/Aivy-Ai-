---
description: Architectural guardrails for Aivy routing, security, and dynamic dataset analytics.
---

# Aivy Architectural Rules

## 1. Routing & Orchestration Contract
- Default model mode MUST be `Auto`.
- When `Auto` is selected, `Intent Classifier` classifies input into:
  - `TEXT` (general, coding, reasoning, multimodal/image): routed by `AI Model Router` across `OpenAI`, `Claude`, or `Gemini` based on capability, cost, and latency policy.
  - `RESEARCH` (real-time web lookup, citations, fact-checking): routed directly to `Perplexity`.
  - `MEDIA` → `VIDEO` (video generation / image-to-video): routed to `Runway` with staged progress updates.
  - `MEDIA` → `AUDIO` (voice synthesis / text-to-speech): routed to `ElevenLabs`.
- When the user manually pins a provider, bypass auto-selection but still run `Intent Classifier`, `Response Processor`, and `Quality Evaluator` so telemetry remains uniform.

## 2. Historical + New Data Analytics Invariant
- Never hardcode static chart numbers in UI components.
- Every chart on **Cost & Usage Dashboard** and **Admin Monitoring** must query the `AnalyticsService` backed by SQLite + Pandas.
- Uploading a new CSV/JSON dataset or completing a chat turn must immediately trigger cache invalidation (`st.cache_data.clear()` or versioned query key) so all analytics refresh on the next render.

## 3. UI & Accessibility Guardrails
- Always support two rendering tiers:
  - **Full Motion**: 3D AI Core + Pipeline WebGL/Canvas + particle grid.
  - **Lite / Reduced Motion**: Lightweight CSS/SVG pulse & step indicators when `prefers-reduced-motion: reduce` is active or the user enables Lite Mode in Settings.
- Never block core chat or analytics usability behind splash screens; provide an instant "Skip Intro" / auto-complete splash transition.
