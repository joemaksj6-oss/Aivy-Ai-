"""Lightweight 60 FPS 3D AI Core & Particle Splash Screen via st.components.v1.html."""

from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components


def render_splash_animation(lite_mode: bool = False) -> None:
    """Render cinematic particle-assembly splash into the Aivy chat-bubble voice-wave logo."""
    if lite_mode:
        st.markdown(
            """
            <div class="aivy-glass" style="text-align:center; padding:2.2rem;">
              <div style="font-size:2rem; font-weight:700; color:#FFFFFF;">aivy</div>
              <div style="color:#35C9E0; margin-top:0.35rem;">Initializing Neural Orchestrator...</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    html = """
    <div id="aivy-splash" style="position:relative;width:100%;height:310px;border-radius:20px;overflow:hidden;
         background:radial-gradient(circle at 50% 50%, rgba(43,80,240,0.28), #0A0F1F 72%);
         border:1px solid rgba(53,201,224,0.25);">
      <canvas id="splashCanvas" style="width:100%;height:100%;display:block;"></canvas>
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none;">
        <div id="logoWrap" style="opacity:0;transform:scale(0.84);transition:all 0.9s cubic-bezier(0.22,1,0.36,1);text-align:center;">
          <svg width="74" height="74" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"
               style="filter:drop-shadow(0 0 24px rgba(53,201,224,0.7));">
            <path d="M12 10C12 6.68629 14.6863 4 18 4H46C49.3137 4 52 6.68629 52 10V38C52 41.3137 49.3137 44 46 44H26L15 54V44H18C14.6863 44 12 41.3137 12 38V10Z" fill="#FFFFFF"/>
            <rect x="20" y="18" width="4.5" height="12" rx="2.25" fill="#2B50F0"/>
            <rect x="27.5" y="12" width="4.5" height="24" rx="2.25" fill="#2B50F0"/>
            <rect x="35" y="16" width="4.5" height="16" rx="2.25" fill="#2B50F0"/>
            <rect x="42.5" y="20" width="4.5" height="8" rx="2.25" fill="#2B50F0"/>
          </svg>
          <div style="font-family:'Outfit',sans-serif;font-size:34px;font-weight:700;color:#FFFFFF;letter-spacing:-0.03em;margin-top:6px;">aivy</div>
          <div style="font-family:'Outfit',sans-serif;font-size:13px;color:#35C9E0;letter-spacing:0.14em;text-transform:uppercase;margin-top:2px;">
            Intelligent Multi-Model OS
          </div>
        </div>
      </div>
    </div>
    <script>
      (function() {
        const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        const canvas = document.getElementById('splashCanvas');
        const ctx = canvas.getContext('2d');
        const logo = document.getElementById('logoWrap');
        const w = canvas.width = canvas.offsetWidth || 720;
        const h = canvas.height = canvas.offsetHeight || 310;
        const cx = w / 2, cy = h / 2;
        const count = reduced ? 18 : 110;
        const particles = Array.from({length: count}, (_, i) => {
          const ang = (i / count) * Math.PI * 2 + Math.random() * 0.5;
          const dist = 120 + Math.random() * 240;
          return {
            x: cx + Math.cos(ang) * dist,
            y: cy + Math.sin(ang) * dist,
            vx: 0, vy: 0,
            r: 1.4 + Math.random() * 2.1,
            c: i % 2 === 0 ? '#35C9E0' : '#2B50F0'
          };
        });
        let t = 0;
        setTimeout(() => { logo.style.opacity = '1'; logo.style.transform = 'scale(1)'; }, reduced ? 50 : 650);

        function tick() {
          t += 0.03;
          ctx.clearRect(0, 0, w, h);
          // Expanding energy wave rings
          for (let k = 0; k < 2; k++) {
            const rad = ((t * 48 + k * 75) % 190);
            const alpha = Math.max(0, 0.35 - rad / 520);
            ctx.beginPath();
            ctx.arc(cx, cy, rad, 0, Math.PI * 2);
            ctx.strokeStyle = k === 0 ? `rgba(53,201,224,${alpha})` : `rgba(43,80,240,${alpha})`;
            ctx.lineWidth = 1.6;
            ctx.stroke();
          }
          for (const p of particles) {
            p.x += (cx - p.x) * (reduced ? 0.15 : 0.045);
            p.y += (cy - p.y) * (reduced ? 0.15 : 0.045);
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.c;
            ctx.fill();
          }
          if (!reduced) requestAnimationFrame(tick);
        }
        tick();
      })();
    </script>
    """
    components.html(html, height=320)


def render_ai_core(
    state: str = "IDLE",
    height: int = 300,
    lite_mode: bool = False,
    subtitle: str = "",
) -> None:
    """Render the interactive 5-state 3D AI Core (IDLE, LISTENING, THINKING, PROCESSING, COMPLETED)."""
    clean_state = state.upper() if state else "IDLE"
    if lite_mode:
        color_map = {
            "IDLE": "#35C9E0",
            "LISTENING": "#795BFF",
            "THINKING": "#2B50F0",
            "PROCESSING": "#35C9E0",
            "COMPLETED": "#10B981",
        }
        col = color_map.get(clean_state, "#35C9E0")
        st.markdown(
            f"""
            <div class="aivy-glass" style="text-align:center; padding:1.5rem;">
              <div style="width:74px;height:74px;margin:0 auto;border-radius:50%;
                          background:radial-gradient(circle, {col}, #2B50F0 70%);
                          box-shadow:0 0 28px {col};border:2px solid rgba(255,255,255,0.45);"></div>
              <div style="margin-top:0.85rem;font-weight:600;letter-spacing:0.08em;color:{col};">
                AI CORE • {clean_state}
              </div>
              <div style="color:#94A3B8;font-size:0.85rem;margin-top:0.2rem;">{subtitle}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    html = f"""
    <div style="position:relative;width:100%;height:{height}px;border-radius:20px;overflow:hidden;
         background:radial-gradient(circle at 50% 48%, rgba(43,80,240,0.22), rgba(10,15,31,0.92) 72%);
         border:1px solid rgba(53,201,224,0.24);box-shadow:0 10px 34px rgba(0,0,0,0.35);">
      <canvas id="coreCanvas" style="width:100%;height:100%;display:block;"></canvas>
      <div style="position:absolute;bottom:14px;left:18px;right:18px;display:flex;justify-content:space-between;align-items:center;pointer-events:none;">
        <span style="font-family:'Outfit',sans-serif;font-size:12px;font-weight:600;letter-spacing:0.12em;
                     color:#35C9E0;background:rgba(10,15,31,0.72);padding:4px 12px;border-radius:999px;
                     border:1px solid rgba(53,201,224,0.35);">
          CORE STATE: {clean_state}
        </span>
        <span style="font-family:'Outfit',sans-serif;font-size:12px;color:#CBD5E1;">{subtitle}</span>
      </div>
    </div>
    <script>
      (function() {{
        const mode = "{clean_state}";
        const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        const canvas = document.getElementById('coreCanvas');
        const ctx = canvas.getContext('2d');
        const w = canvas.width = canvas.offsetWidth || 560;
        const h = canvas.height = canvas.offsetHeight || {height};
        const cx = w / 2, cy = h / 2 - 8;

        const cfg = {{
          IDLE:       {{ speed: 0.012, rings: 3, pulseAmp: 4,  pSpeed: 0.008, color: '#35C9E0', burst: false }},
          LISTENING:  {{ speed: 0.024, rings: 4, pulseAmp: 12, pSpeed: 0.018, color: '#795BFF', burst: false }},
          THINKING:   {{ speed: 0.055, rings: 5, pulseAmp: 7,  pSpeed: 0.042, color: '#2B50F0', burst: false }},
          PROCESSING: {{ speed: 0.042, rings: 4, pulseAmp: 9,  pSpeed: 0.036, color: '#35C9E0', burst: false }},
          COMPLETED:  {{ speed: 0.018, rings: 3, pulseAmp: 6,  pSpeed: 0.015, color: '#10B981', burst: true }}
        }}[mode] || {{ speed: 0.012, rings: 3, pulseAmp: 4, pSpeed: 0.008, color: '#35C9E0', burst: false }};

        const pCount = reduced ? 16 : 64;
        const particles = Array.from({{length: pCount}}, (_, i) => ({{
          angle: (i / pCount) * Math.PI * 2,
          orbit: 54 + (i % 5) * 18,
          size: 1.2 + (i % 3) * 0.7,
          dir: i % 2 === 0 ? 1 : -1
        }}));

        let t = 0;
        let mouseX = 0, mouseY = 0;
        canvas.addEventListener('mousemove', (e) => {{
          const rect = canvas.getBoundingClientRect();
          mouseX = ((e.clientX - rect.left) / rect.width - 0.5) * 14;
          mouseY = ((e.clientY - rect.top) / rect.height - 0.5) * 14;
        }});

        function draw() {{
          t += 1;
          ctx.clearRect(0, 0, w, h);
          const ox = cx + mouseX, oy = cy + mouseY;

          // Subtle outer aura
          const grad = ctx.createRadialGradient(ox, oy, 10, ox, oy, 118);
          grad.addColorStop(0, mode === 'COMPLETED' ? 'rgba(16,185,129,0.55)' : 'rgba(53,201,224,0.42)');
          grad.addColorStop(0.45, 'rgba(43,80,240,0.22)');
          grad.addColorStop(1, 'rgba(10,15,31,0)');
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(ox, oy, 118, 0, Math.PI * 2);
          ctx.fill();

          // Rotating 3D elliptical glass rings
          for (let r = 0; r < cfg.rings; r++) {{
            const rad = 54 + r * 17 + Math.sin(t * 0.05 + r) * cfg.pulseAmp * 0.35;
            const tilt = (r * 0.65) + t * cfg.speed * (r % 2 === 0 ? 1 : -1.2);
            ctx.save();
            ctx.translate(ox, oy);
            ctx.rotate(tilt);
            ctx.scale(1, 0.44 + (r % 2) * 0.18);
            ctx.beginPath();
            ctx.arc(0, 0, rad, 0, Math.PI * 2);
            ctx.strokeStyle = r % 2 === 0 ? 'rgba(53,201,224,0.65)' : 'rgba(121,91,255,0.52)';
            ctx.lineWidth = 1.8;
            ctx.stroke();

            // Orbiting light pulse on ring
            if (mode === 'PROCESSING' || mode === 'THINKING') {{
              const px = Math.cos(t * cfg.speed * 2.2 + r) * rad;
              const py = Math.sin(t * cfg.speed * 2.2 + r) * rad;
              ctx.beginPath();
              ctx.arc(px, py, 3.8, 0, Math.PI * 2);
              ctx.fillStyle = '#FFFFFF';
              ctx.fill();
            }}
            ctx.restore();
          }}

          // Listening voice-waveform bars inside core
          if (mode === 'LISTENING') {{
            for (let b = -3; b <= 3; b++) {{
              const bh = 8 + Math.abs(Math.sin(t * 0.16 + b * 0.8)) * 22;
              ctx.fillStyle = '#FFFFFF';
              ctx.fillRect(ox + b * 7 - 2, oy - bh / 2, 4, bh);
            }}
          }} else {{
            // Glowing spherical core
            const coreR = 26 + Math.sin(t * 0.06) * cfg.pulseAmp * 0.35;
            const cGrad = ctx.createRadialGradient(ox - 6, oy - 6, 4, ox, oy, coreR);
            cGrad.addColorStop(0, '#FFFFFF');
            cGrad.addColorStop(0.45, cfg.color);
            cGrad.addColorStop(1, '#2B50F0');
            ctx.beginPath();
            ctx.arc(ox, oy, coreR, 0, Math.PI * 2);
            ctx.fillStyle = cGrad;
            ctx.fill();
          }}

          // Completed burst wave
          if (cfg.burst) {{
            const bRad = (t * 2.4) % 130;
            const alpha = Math.max(0, 0.7 - bRad / 140);
            ctx.beginPath();
            ctx.arc(ox, oy, 26 + bRad, 0, Math.PI * 2);
            ctx.strokeStyle = `rgba(16,185,129,${{alpha}})`;
            ctx.lineWidth = 2.2;
            ctx.stroke();
          }}

          // Floating particles
          for (const p of particles) {{
            p.angle += cfg.pSpeed * p.dir;
            const px = ox + Math.cos(p.angle) * p.orbit;
            const py = oy + Math.sin(p.angle) * (p.orbit * 0.62);
            ctx.beginPath();
            ctx.arc(px, py, p.size, 0, Math.PI * 2);
            ctx.fillStyle = p.dir > 0 ? 'rgba(53,201,224,0.8)' : 'rgba(255,255,255,0.65)';
            ctx.fill();
          }}

          if (!reduced) requestAnimationFrame(draw);
        }}
        draw();
      }})();
    </script>
    """
    components.html(html, height=height + 10)
