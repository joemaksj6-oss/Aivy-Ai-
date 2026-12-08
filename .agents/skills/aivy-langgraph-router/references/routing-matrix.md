# Aivy Routing Decision Matrix & Event Contract

## Routing Flow
`User Question` → `Intent Classifier` → `Task Category`:
1. **`TEXT`** → `AI Model Router`:
   - `OpenAI`: General AI, structured output, image generation (`gpt-4o-mini` / `gpt-4o` / `dall-e-3`)
   - `Claude`: Deep reasoning, architecture, coding (`claude-3-5-sonnet` / `claude-3-5-haiku`)
   - `Gemini`: Multimodal analysis, fast synthesis, image tasks (`gemini-2.5-flash` / `gemini-2.5-pro`)
2. **`RESEARCH`** → `Perplexity` (real-time web search & cited answers)
3. **`MEDIA` → `VIDEO`** → `Runway` (text-to-video / image-to-video, staged progress updates)
4. **`MEDIA` → `AUDIO`** → `ElevenLabs` (voice generation / text-to-speech)

All paths converge to:
`Response Processor` → `Quality Evaluator` → `Final Response`

## Policy Tie-Breakers (`TEXT` Category when `Auto` is active)
- `balanced`: Coding/Reasoning → `Claude`; Multimodal/Long Context → `Gemini`; General/Creative/Image → `OpenAI`
- `lowest_cost`: Prefer `Gemini` (Flash tier) or `OpenAI` (mini tier)
- `lowest_latency`: Prefer `Gemini` (Flash tier)
- `highest_quality`: Coding/Reasoning → `Claude`; General/Complex → `OpenAI`

## Pipeline Event Payload
```json
{
  "stage": "Intent Classifier | Model Router | Provider Execution | Response Processor | Quality Evaluator | Final Response",
  "status": "active | completed | error",
  "provider": "Claude",
  "task_category": "TEXT",
  "progress_pct": 60,
  "latency_ms": 420,
  "message": "Routed coding query to Claude (policy: balanced)"
}
```
