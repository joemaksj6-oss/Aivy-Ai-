"""Base provider contract and shared sandbox media asset generators."""

from __future__ import annotations

import math
import struct
import time
import wave
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

from PIL import Image, ImageDraw

from core.config import STORAGE_DIR, ensure_directories, estimate_cost


@dataclass
class ProviderResult:
    provider: str
    model_name: str
    content: str
    modality: str = "text"  # text | image | video | audio
    media_path: Optional[str] = None
    sources: list[dict[str, str]] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    status: str = "success"
    error_message: Optional[str] = None
    mode: str = "sandbox"  # live | sandbox


class BaseProvider(ABC):
    name: str
    default_model: str

    @abstractmethod
    def execute(
        self,
        prompt: str,
        intent_label: str,
        attachment_path: Optional[str] = None,
        progress_cb: Optional[Callable[[int, str], None]] = None,
    ) -> ProviderResult:
        """Execute the prompt against live API or sandbox fallback."""


def generate_sandbox_image(prompt: str, tag: str = "aivy") -> str:
    """Create a sleek futuristic AI core/abstract PNG under storage/images/."""
    ensure_directories()
    out_path = STORAGE_DIR / "images" / f"{tag}_{int(time.time() * 1000)}.png"
    w, h = 768, 432
    img = Image.new("RGB", (w, h), (10, 15, 31))
    draw = ImageDraw.Draw(img)

    # Subtle grid
    for x in range(0, w, 32):
        draw.line([(x, 0), (x, h)], fill=(22, 36, 72), width=1)
    for y in range(0, h, 32):
        draw.line([(0, y), (w, y)], fill=(22, 36, 72), width=1)

    cx, cy = w // 2, h // 2
    for idx, r in enumerate((150, 118, 86, 54)):
        color = (43, 80, 240) if idx % 2 == 0 else (53, 201, 224)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=3)

    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(53, 201, 224))
    draw.text((24, 22), f"AIVY VISUAL SYNTHESIS // {prompt[:48]}", fill=(210, 232, 255))
    img.save(out_path, format="PNG")
    return str(out_path)


def generate_sandbox_audio(prompt: str, tag: str = "voice") -> str:
    """Create a clean playable harmonic WAV audio clip under storage/audio/."""
    ensure_directories()
    out_path = STORAGE_DIR / "audio" / f"{tag}_{int(time.time() * 1000)}.wav"
    sample_rate = 22050
    duration_sec = 2.4
    n_samples = int(sample_rate * duration_sec)
    freqs = [261.63, 329.63, 392.0, 523.25]

    with wave.open(str(out_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            seg = min(len(freqs) - 1, int(t / (duration_sec / len(freqs))))
            f = freqs[seg]
            env = math.sin(math.pi * min(1.0, (t % 0.6) / 0.6))
            val = int(9500 * env * (0.65 * math.sin(2 * math.pi * f * t) + 0.35 * math.sin(2 * math.pi * (f * 1.5) * t)))
            frames.extend(struct.pack("<h", max(-32767, min(32767, val))))
        wf.writeframes(bytes(frames))
    return str(out_path)


def generate_sandbox_video_gif(prompt: str, tag: str = "runway") -> str:
    """Create an animated orbital GIF preview under storage/videos/."""
    ensure_directories()
    out_path = STORAGE_DIR / "videos" / f"{tag}_{int(time.time() * 1000)}.gif"
    w, h = 512, 288
    frames: list[Image.Image] = []
    for frame_idx in range(24):
        im = Image.new("RGB", (w, h), (10, 15, 31))
        d = ImageDraw.Draw(im)
        for x in range(0, w, 32):
            d.line([(x, 0), (x, h)], fill=(18, 30, 62), width=1)
        for y in range(0, h, 32):
            d.line([(0, y), (w, y)], fill=(18, 30, 62), width=1)
        angle = (frame_idx / 24.0) * 2 * math.pi
        cx, cy = w // 2, h // 2
        for ring_r, speed, col in ((96, 1, (43, 80, 240)), (68, -2, (53, 201, 224)), (40, 3, (121, 91, 255))):
            d.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r], outline=col, width=2)
            px = cx + int(ring_r * math.cos(angle * speed))
            py = cy + int(ring_r * math.sin(angle * speed))
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 255, 255))
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(53, 201, 224))
        d.text((16, 14), f"RUNWAY GEN3 // {prompt[:40]}", fill=(225, 240, 255))
        frames.append(im)
    frames[0].save(out_path, save_all=True, append_images=frames[1:], duration=65, loop=0)
    return str(out_path)


def finalize_metrics(
    provider: str,
    model_name: str,
    prompt: str,
    content: str,
    t0: float,
    is_media: bool = False,
) -> tuple[int, int, float, float]:
    """Compute token estimates, latency_ms, and USD cost."""
    in_tok = max(24, int(len(prompt.split()) * 1.6))
    out_tok = 0 if is_media else max(60, int(len(content.split()) * 1.45))
    latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    cost_usd = estimate_cost(provider, in_tok, out_tok, is_media=is_media)
    return in_tok, out_tok, latency_ms, cost_usd
