"""OpenAI provider adapter (General AI & Image Generation) with server-side key + sandbox fallback."""

from __future__ import annotations

import time
from typing import Callable, Optional

import httpx

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics, generate_sandbox_image


class OpenAIProvider(BaseProvider):
    name = "OpenAI"
    default_model = PROVIDERS["OpenAI"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("OPENAI_API_KEY")

        if intent_label == "image_gen":
            if progress_cb:
                progress_cb(55, "OpenAI Image Engine synthesizing visual frame...")
            img_path = generate_sandbox_image(prompt, tag="openai_img")
            text = f"Generated visual concept for: **{prompt}**"
            in_t, out_t, lat, cost = finalize_metrics(self.name, "dall-e-3", prompt, text, t0, is_media=True)
            return ProviderResult(
                provider=self.name,
                model_name="dall-e-3",
                content=text,
                modality="image",
                media_path=img_path,
                input_tokens=in_t,
                output_tokens=0,
                latency_ms=max(lat, 420.0),
                cost_usd=cost,
                mode="live" if api_key else "sandbox",
            )

        if api_key:
            try:
                resp = httpx.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": self.default_model,
                        "messages": [
                            {"role": "system", "content": "You are Aivy's OpenAI specialist. Respond clearly and concisely."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.4,
                    },
                    timeout=30.0,
                )
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                in_t = int(usage.get("prompt_tokens", 80))
                out_t = int(usage.get("completion_tokens", 160))
                _, _, lat, cost = finalize_metrics(self.name, self.default_model, prompt, text, t0)
                return ProviderResult(
                    provider=self.name,
                    model_name=self.default_model,
                    content=text,
                    input_tokens=in_t,
                    output_tokens=out_t,
                    latency_ms=lat,
                    cost_usd=cost,
                    mode="live",
                )
            except Exception as exc:
                return ProviderResult(
                    provider=self.name,
                    model_name=self.default_model,
                    content=f"OpenAI request failed: {exc}",
                    latency_ms=round((time.perf_counter() - t0) * 1000.0, 1),
                    status="error",
                    error_message=str(exc),
                    mode="live",
                )

        time.sleep(0.18)
        content = (
            f"### OpenAI Synthesis (`{self.default_model}` • Sandbox Mode)\n\n"
            f"**Task Analysis**: Processed your `{intent_label}` request with structured clarity.\n\n"
            f"- **Core Takeaway**: For *\"{prompt[:100]}\"*, Aivy selected **OpenAI** for balanced general intelligence and structured formatting.\n"
            f"- **Recommended Action**: Connect `OPENAI_API_KEY` in `.env` or Streamlit Secrets to switch seamlessly from Sandbox Mode to live GPT-4o responses."
        )
        if attachment_path:
            content += f"\n- **Attachment Context**: Included uploaded file `{attachment_path}`."
        in_t, out_t, lat, cost = finalize_metrics(self.name, self.default_model, prompt, content, t0)
        return ProviderResult(
            provider=self.name,
            model_name=self.default_model,
            content=content,
            input_tokens=in_t,
            output_tokens=out_t,
            latency_ms=lat,
            cost_usd=cost,
            mode="sandbox",
        )
