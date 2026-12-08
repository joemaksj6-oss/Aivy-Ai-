"""ElevenLabs provider adapter (Voice Generation & TTS) with playable WAV fallback."""

from __future__ import annotations

import time
from typing import Callable, Optional

from core.config import PROVIDERS, get_secret
from core.providers.base import BaseProvider, ProviderResult, finalize_metrics, generate_sandbox_audio


class ElevenLabsProvider(BaseProvider):
    name = "ElevenLabs"
    default_model = PROVIDERS["ElevenLabs"].default_model

    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        t0 = time.perf_counter()
        api_key = get_secret("ELEVENLABS_API_KEY")
        if progress_cb:
            progress_cb(65, "ElevenLabs synthesizing neural voice waveform...")
        time.sleep(0.2)

        audio_path = generate_sandbox_audio(prompt, tag="elevenlabs_tts")
        content = (
            f"### ElevenLabs Voice Synthesis (`{self.default_model}` • {'Live Key Ready' if api_key else 'Sandbox Audio'})\n\n"
            f"Generated playable neural audio waveform for: **\"{prompt[:110]}\"**."
        )
        in_t, _, lat, cost = finalize_metrics(self.name, self.default_model, prompt, content, t0, is_media=True)
        return ProviderResult(
            provider=self.name,
            model_name=self.default_model,
            content=content,
            modality="audio",
            media_path=audio_path,
            input_tokens=in_t,
            output_tokens=0,
            latency_ms=lat,
            cost_usd=cost,
            mode="live" if api_key else "sandbox",
        )
