"""Aivy brand design system: Outfit font, SVG logo, glassmorphism CSS, and subtle 3D grid."""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "primary_blue": "#2B50F0",
    "deep_navy": "#0A0F1F",
    "neon_cyan": "#35C9E0",
    "pure_white": "#FFFFFF",
    "secondary_purple": "#795BFF",
    "glass_bg": "rgba(16, 25, 52, 0.58)",
    "glass_border": "rgba(53, 201, 224, 0.22)",
    "muted_text": "#94A3B8",
}


def get_aivy_logo_svg(size: int = 44, show_wordmark: bool = True, wordmark_size: int = 28) -> str:
    """Return the official Aivy SVG logo: white rounded chat bubble + 4 voice-wave bars + lowercase 'aivy'."""
    bubble = f"""
    <svg width="{size}" height="{size}" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg"
         style="filter: drop-shadow(0 0 14px rgba(53, 201, 224, 0.35)); flex-shrink:0;">
      <path d="M12 10C12 6.68629 14.6863 4 18 4H46C49.3137 4 52 6.68629 52 10V38C52 41.3137 49.3137 44 46 44H26L15 54V44H18C14.6863 44 12 41.3137 12 38V10Z" fill="#FFFFFF"/>
      <rect x="20" y="18" width="4.5" height="12" rx="2.25" fill="#2B50F0"/>
      <rect x="27.5" y="12" width="4.5" height="24" rx="2.25" fill="#2B50F0"/>
      <rect x="35" y="16" width="4.5" height="16" rx="2.25" fill="#2B50F0"/>
      <rect x="42.5" y="20" width="4.5" height="8" rx="2.25" fill="#2B50F0"/>
    </svg>
    """
    if not show_wordmark:
        return bubble
    return f"""
    <div style="display:inline-flex; align-items:center; gap:12px;">
      {bubble}
      <span style="font-family:'Outfit', sans-serif; font-weight:700; font-size:{wordmark_size}px;
                   letter-spacing:-0.03em; color:#FFFFFF; line-height:1;">aivy</span>
    </div>
    """


def inject_aivy_theme(reduce_motion: bool = False) -> None:
    """Inject Outfit font, dark-navy glassmorphism, 3D perspective grid, and animation styles."""
    motion_css = (
        """
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
        """
        if reduce_motion
        else ""
    )

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

        :root {{
            --aivy-blue: #2B50F0;
            --aivy-navy: #0A0F1F;
            --aivy-cyan: #35C9E0;
            --aivy-purple: #795BFF;
            --aivy-white: #FFFFFF;
        }}

        html, body, [class*="css"], .stApp {{
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif !important;
            background-color: #0A0F1F !important;
            color: #FFFFFF !important;
        }}

        /* Subtle 3D perspective grid + ambient radial lighting */
        .stApp {{
            background-image:
                radial-gradient(circle at 18% 15%, rgba(43, 80, 240, 0.22), transparent 42%),
                radial-gradient(circle at 82% 20%, rgba(53, 201, 224, 0.14), transparent 38%),
                radial-gradient(circle at 50% 88%, rgba(121, 91, 255, 0.14), transparent 45%),
                linear-gradient(rgba(53, 201, 224, 0.045) 1px, transparent 1px),
                linear-gradient(90deg, rgba(53, 201, 224, 0.045) 1px, transparent 1px);
            background-size: 100% 100%, 100% 100%, 100% 100%, 48px 48px, 48px 48px;
            background-attachment: fixed;
        }}

        /* Clean up stock Streamlit chrome without hiding sidebar toggle */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header[data-testid="stHeader"] {{
            background: rgba(10, 15, 31, 0.55) !important;
            backdrop-filter: blur(12px);
            border-bottom: 1px solid rgba(53, 201, 224, 0.10);
        }}

        /* Sidebar glassmorphism */
        section[data-testid="stSidebar"] {{
            background: rgba(10, 15, 31, 0.86) !important;
            backdrop-filter: blur(18px);
            border-right: 1px solid rgba(53, 201, 224, 0.18);
        }}

        /* Glassmorphism cards */
        .aivy-glass {{
            background: rgba(16, 25, 52, 0.58);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(53, 201, 224, 0.22);
            border-radius: 18px;
            padding: 1.25rem 1.4rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
        }}
        .aivy-glass:hover {{
            transform: translateY(-2px);
            border-color: rgba(53, 201, 224, 0.48);
            box-shadow: 0 12px 36px rgba(43, 80, 240, 0.22), 0 0 18px rgba(53, 201, 224, 0.16);
        }}

        /* Cinematic hero title */
        .aivy-hero-title {{
            font-family: 'Outfit', sans-serif;
            font-size: clamp(2.5rem, 5vw, 4.1rem);
            font-weight: 700;
            line-height: 1.04;
            letter-spacing: -0.03em;
            background: linear-gradient(135deg, #FFFFFF 0%, #D8E6FF 45%, #35C9E0 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0.4rem 0 0.8rem 0;
            animation: aivyFadeUp 0.7s ease-out both;
        }}

        .aivy-hero-sub {{
            font-size: 1.12rem;
            color: #B4C4E0;
            font-weight: 400;
            line-height: 1.55;
            max-width: 600px;
            animation: aivyFadeUp 0.9s ease-out both;
        }}

        @keyframes aivyFadeUp {{
            from {{ opacity: 0; transform: translateY(14px); filter: blur(4px); }}
            to {{ opacity: 1; transform: translateY(0); filter: blur(0); }}
        }}

        /* Provider floating glass pills */
        .aivy-provider-pill {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 0.55rem 1.1rem;
            border-radius: 999px;
            background: rgba(18, 29, 60, 0.62);
            border: 1px solid rgba(53, 201, 224, 0.28);
            color: #FFFFFF;
            font-weight: 500;
            font-size: 0.92rem;
            letter-spacing: 0.02em;
            box-shadow: 0 0 16px rgba(43, 80, 240, 0.18);
            backdrop-filter: blur(12px);
            transition: all 0.25s ease;
        }}
        .aivy-provider-pill:hover {{
            border-color: #35C9E0;
            box-shadow: 0 0 22px rgba(53, 201, 224, 0.42);
            transform: translateY(-2px) scale(1.03);
        }}

        /* Badges */
        .aivy-badge {{
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }}
        .aivy-badge-cyan {{
            background: rgba(53, 201, 224, 0.15);
            color: #35C9E0;
            border: 1px solid rgba(53, 201, 224, 0.35);
        }}
        .aivy-badge-purple {{
            background: rgba(121, 91, 255, 0.18);
            color: #B7A6FF;
            border: 1px solid rgba(121, 91, 255, 0.4);
        }}
        .aivy-badge-blue {{
            background: rgba(43, 80, 240, 0.25);
            color: #8FB2FF;
            border: 1px solid rgba(43, 80, 240, 0.5);
        }}

        /* Primary buttons */
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #2B50F0 0%, #35C9E0 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            padding: 0.6rem 1.35rem !important;
            box-shadow: 0 6px 24px rgba(43, 80, 240, 0.42) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            transform: translateY(-1px) scale(1.02) !important;
            box-shadow: 0 8px 30px rgba(53, 201, 224, 0.52) !important;
        }}
        .stButton > button:not([kind="primary"]) {{
            background: rgba(16, 25, 52, 0.65) !important;
            color: #E2E8F0 !important;
            border: 1px solid rgba(53, 201, 224, 0.25) !important;
            border-radius: 12px !important;
        }}
        .stButton > button:not([kind="primary"]):hover {{
            border-color: #35C9E0 !important;
            color: #FFFFFF !important;
        }}

        /* Metric cards */
        div[data-testid="stMetric"] {{
            background: rgba(16, 25, 52, 0.58);
            border: 1px solid rgba(53, 201, 224, 0.20);
            border-radius: 16px;
            padding: 1rem 1.15rem;
            backdrop-filter: blur(14px);
        }}
        div[data-testid="stMetricLabel"] {{
            color: #94A3B8 !important;
            font-size: 0.85rem !important;
        }}
        div[data-testid="stMetricValue"] {{
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}

        /* Inputs */
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {{
            background: rgba(13, 20, 44, 0.82) !important;
            border: 1px solid rgba(53, 201, 224, 0.24) !important;
            border-radius: 12px !important;
            color: #FFFFFF !important;
        }}

        /* Chat bubbles */
        .aivy-msg-user {{
            background: linear-gradient(135deg, rgba(43, 80, 240, 0.35), rgba(121, 91, 255, 0.25));
            border: 1px solid rgba(43, 80, 240, 0.45);
            border-radius: 16px 16px 4px 16px;
            padding: 0.9rem 1.15rem;
            margin: 0.5rem 0;
            animation: aivyFadeUp 0.35s ease-out both;
        }}
        .aivy-msg-assistant {{
            background: rgba(16, 25, 52, 0.68);
            border: 1px solid rgba(53, 201, 224, 0.26);
            border-radius: 16px 16px 16px 4px;
            padding: 1rem 1.25rem;
            margin: 0.5rem 0;
            animation: aivyFadeUp 0.4s ease-out both;
        }}

        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                transition-duration: 0.01ms !important;
            }}
        }}
        {motion_css}
        </style>
        """,
        unsafe_allow_html=True,
    )
