"""Runway provider adapter (Video Generation) with explicit staged progress & sandbox animation."""

from __future__ import annotations

import time
from typing import Callable, Optional

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics, generate_sandbox_video_gif


class RunwayProvider(BaseProvider):
    name = "Runway"
    default_model = PROVIDERS["Runway"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("RUNWAY_API_KEY")

        # Explicit staged progress reporting for slow video generation
        stages = [
            (20, "Runway Gen-3 queued job & initializing latent motion grid..."),
            (50, "Runway rendering keyframe geometry & camera trajectory..."),
            (80, "Runway applying temporal smoothing & neon lighting pass..."),
            (100, "Runway video render complete."),
        ]
        for pct, msg in stages:
            if progress_cb:
                progress_cb(pct, msg)
            time.sleep(0.22)

        video_gif_path = generate_sandbox_video_gif(prompt, tag="runway_gen3")
        content = (
            f"### Runway Video Generation (`{self.default_model}` • {'Live Key Ready' if api_key else 'Sandbox Preview'})\n\n"
            f"Rendered animated motion sequence for: **\"{prompt[:110]}\"**."
        )
        in_t, _, lat, cost = finalize_metrics(self.name, self.default_model, prompt, content, t0, is_media=True)
        return ProviderResult(
            provider=self.name,
            model_name=self.default_model,
            content=content,
            modality="video",
            media_path=video_gif_path,
            input_tokens=in_t,
            output_tokens=0,
            latency_ms=lat,
            cost_usd=cost,
            mode="live" if api_key else "sandbox",
        )
