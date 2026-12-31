"""Responsive, accessible CSS theme for the NED AI Admission Assistant."""

from __future__ import annotations

APP_CSS = """
<style>
    @font-face {
        font-family: 'Futura Bk';
        src: local('Futura-Book'), local('Futura Bk BT'), local('Futura'), local('Century Gothic');
    }

    html, body, [data-testid="stAppViewContainer"], .stApp {
        background-color: #FEF9EB !important;
        font-family: 'Futura Bk', 'Futura', 'Century Gothic', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: #1F364D !important;
    }

    p, span, div, label, li, h1, h2, h3, h4, h5, h6 {
        color: #1F364D !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    .main .block-container {
        padding-top: 1.4rem !important;
        padding-bottom: 7.5rem !important;
        max-width: 920px !important;
        margin: 0 auto !important;
    }

    /* Accessible skip-to-content link & keyboard focus ring */
    .ned-skip-link {
        position: absolute;
        left: -9999px;
        top: 0;
        background: #304D6D;
        color: #FFFFFF !important;
        padding: 8px 14px;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 700;
        z-index: 9999;
        text-decoration: none;
    }

    .ned-skip-link:focus {
        left: 12px;
        top: 12px;
    }

    button:focus-visible, textarea:focus-visible, input:focus-visible, a:focus-visible {
        outline: 3px solid #304D6D !important;
        outline-offset: 2px !important;
    }

    .ned-header {
        text-align: center;
        margin-bottom: 1rem;
        padding: 0.75rem 1rem;
        border-bottom: 1.5px solid rgba(48, 77, 109, 0.16);
    }

    .ned-title {
        font-size: 1.65rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #1F364D !important;
        margin: 0 0 0.35rem 0;
    }

    .ned-subtitle {
        font-size: 0.9rem;
        color: #304D6D !important;
        margin: 0;
    }

    .ned-badge-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 8px;
        margin-top: 0.55rem;
    }

    .ned-badge {
        display: inline-block;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        background: #E8F0F7;
        border: 1px solid #A6BED4;
        color: #1F364D !important;
    }

    .ned-disclaimer {
        background: #FFF6DF;
        border: 1px solid #D9B86C;
        border-left: 4px solid #304D6D;
        border-radius: 12px;
        padding: 0.65rem 0.95rem;
        font-size: 0.82rem;
        line-height: 1.45;
        margin: 0.5rem 0 1.1rem 0;
        color: #1F364D !important;
    }

    footer {visibility: hidden;}
    [data-testid="stBottom"], [data-testid="stBottom"] > div {
        background-color: #FEF9EB !important;
        border-top: none !important;
    }

    [data-testid="stSidebar"] {
        background-color: #FAF4E3 !important;
        border-right: 1.5px solid rgba(48, 77, 109, 0.16) !important;
    }

    .stChatMessage {
        background: transparent !important;
        border: none !important;
        padding: 0.4rem 0 !important;
    }

    [data-testid="stChatMessageContent"] {
        background-color: #DCE8F2 !important;
        border: 1.5px solid rgba(48, 77, 109, 0.22) !important;
        border-radius: 20px !important;
        padding: 1rem 1.35rem !important;
        box-shadow: 0 3px 10px rgba(48, 77, 109, 0.08) !important;
    }

    [data-testid="stChatMessageContent"] p {
        font-size: 0.96rem !important;
        line-height: 1.6 !important;
        margin-bottom: 0.45rem !important;
    }

    [data-testid="stChatInput"] {
        border-radius: 26px !important;
        border: 2px solid #304D6D !important;
        background-color: #304D6D !important;
        box-shadow: 0 6px 18px rgba(48, 77, 109, 0.25) !important;
        padding: 5px 12px !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #FFFFFF !important;
        font-size: 0.96rem !important;
        background-color: transparent !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(255, 255, 255, 0.78) !important;
    }

    [data-testid="stChatInput"] button {
        background-color: #A6BED4 !important;
        color: #1F364D !important;
        border-radius: 50% !important;
    }

    .citation-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 10px;
        margin-top: 0.65rem;
    }

    .citation-card {
        background: #FFFFFF;
        border: 1px solid #A6BED4;
        border-left: 4px solid #304D6D;
        border-radius: 12px;
        padding: 0.65rem 0.85rem;
        font-size: 0.82rem;
    }

    .citation-card-header {
        font-weight: 700;
        color: #1F364D !important;
        margin-bottom: 0.3rem;
    }

    .citation-card-excerpt {
        color: #304D6D !important;
        line-height: 1.4;
        font-size: 0.79rem;
    }

    .organic-loader {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 16px;
        background: #DCE8F2;
        border: 1px solid #A6BED4;
        border-radius: 18px;
        color: #1F364D !important;
        font-size: 0.86rem;
        font-weight: 600;
        margin: 6px 0;
    }

    .pulse-dot {
        width: 8px;
        height: 8px;
        background-color: #304D6D;
        border-radius: 50%;
        animation: organicPulse 1.4s infinite ease-in-out;
    }

    .pulse-dot:nth-child(2) { animation-delay: 0.2s; opacity: 0.7; }
    .pulse-dot:nth-child(3) { animation-delay: 0.4s; }

    @keyframes organicPulse {
        0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
        40% { transform: scale(1.15); opacity: 1; }
    }

    .stButton > button {
        background-color: #FFFFFF !important;
        color: #1F364D !important;
        border: 1.5px solid #A6BED4 !important;
        border-radius: 14px !important;
        padding: 0.55rem 0.85rem !important;
        font-size: 0.84rem !important;
        font-weight: 600 !important;
        text-align: left !important;
        width: 100% !important;
        transition: background-color 0.18s ease, border-color 0.18s ease !important;
    }

    .stButton > button:hover {
        background-color: #DCE8F2 !important;
        border-color: #304D6D !important;
    }

    /* Mobile responsiveness */
    @media (max-width: 768px) {
        html, body, [data-testid="stAppViewContainer"], .stApp {
            overflow-x: hidden !important;
        }
        .main .block-container, [data-testid="stMainBlockContainer"] {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 0.9rem !important;
            padding-bottom: 6.5rem !important;
            max-width: 100vw !important;
            box-sizing: border-box !important;
        }
        .ned-header, .ned-disclaimer {
            max-width: 100% !important;
            box-sizing: border-box !important;
            overflow-wrap: break-word !important;
            word-wrap: break-word !important;
        }
        .ned-title {
            font-size: 1.2rem !important;
            letter-spacing: 0.03em !important;
        }
        .ned-subtitle {
            font-size: 0.8rem !important;
        }
        .ned-badge {
            font-size: 0.7rem !important;
            padding: 2px 8px !important;
        }
        [data-testid="stChatMessageContent"] {
            padding: 0.8rem 1rem !important;
            border-radius: 16px !important;
        }
        .citation-grid {
            grid-template-columns: 1fr !important;
        }
    }
</style>
"""
