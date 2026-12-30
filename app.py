"""
Medora — AI Healthcare Assistant (Frontend UI Prototype).

Single-file Streamlit app using fictional mock data only:
- No backend, database, AI/LLM API, real STT, or Google Maps API.
- Location requests use browser geolocation only after explicit user action.
- Text & simulated Speech-to-Text input; text-only responses (no TTS).

Run with:
    streamlit run app.py
"""

import html
import time
from pathlib import Path
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Medora — AI Healthcare Assistant",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

GEOLOCATION_COMPONENT = components.declare_component(
    "medora_geolocation",
    path=str(Path(__file__).resolve().parent / "geolocation_component"),
)
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --navy-950: #071930;
    --navy-900: #0B2545;
    --navy-800: #0F2D59;
    --navy-700: #183E75;
    --teal-700: #0F766E;
    --teal-600: #0D9488;
    --teal-500: #14B8A6;
    --teal-100: #CCFBF1;
    --teal-50: #F0FDFA;
    --crimson-700: #B91C1C;
    --crimson-600: #DC2626;
    --crimson-200: #FECACA;
    --crimson-50: #FEF2F2;
    --amber-700: #B45309;
    --amber-200: #FDE68A;
    --amber-50: #FFFBEB;
    --emerald-700: #047857;
    --emerald-50: #ECFDF5;
    --slate-900: #0F172A;
    --slate-700: #334155;
    --slate-600: #475569;
    --slate-500: #64748B;
    --slate-400: #94A3B8;
    --slate-300: #CBD5E1;
    --slate-200: #E2E8F0;
    --slate-100: #F1F5F9;
    --bg-canvas: #F8FAFC;
    --card-border: rgba(15, 45, 89, 0.08);
    --shadow-sm: 0 2px 8px rgba(11, 37, 69, 0.04);
    --shadow-md: 0 8px 24px rgba(11, 37, 69, 0.065);
    --shadow-lg: 0 12px 36px rgba(11, 37, 69, 0.10);
}


html, body, .stApp {
    color-scheme: light !important;
    background:
        radial-gradient(ellipse 68% 42% at 8% -6%, rgba(15, 45, 89, 0.06), transparent 62%),
        radial-gradient(ellipse 60% 38% at 92% -4%, rgba(13, 148, 136, 0.08), transparent 60%),
        var(--bg-canvas) !important;
    color: var(--slate-900) !important;
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp button {
    font-family: 'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}


#MainMenu, footer, [data-testid="stAppDeployButton"],
section[data-testid="stSidebar"], [data-testid="collapsedControl"] {
    display: none !important;
    visibility: hidden !important;
}
header[data-testid="stHeader"] {
    display: none !important;
    height: 0 !important;
}

.block-container {
    max-width: 880px !important;
    padding-top: 1.15rem !important;
    padding-bottom: 7.75rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
}

.stApp p, .stApp li, .stApp label {
    color: var(--slate-800, #1E293B);
}
.stApp [data-testid="stCaptionContainer"] p {
    color: var(--slate-500) !important;
    font-size: 0.82rem !important;
}


.st-key-top_nav {
    background: rgba(255, 255, 255, 0.86) !important;
    backdrop-filter: blur(14px) !important;
    -webkit-backdrop-filter: blur(14px) !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 18px !important;
    padding: 0.55rem 0.75rem !important;
    box-shadow: 0 4px 20px rgba(11, 37, 69, 0.045) !important;
    margin-bottom: 1.15rem !important;
}

.medora-brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding-left: 2px;
    text-decoration: none;
}
.medora-logo-mark {
    width: 36px;
    height: 36px;
    border-radius: 11px;
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--teal-600) 100%);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(13, 148, 136, 0.25);
    flex-shrink: 0;
}
.medora-brand-text {
    display: flex;
    flex-direction: column;
    line-height: 1.12;
}
.medora-brand-name {
    font-size: 1.14rem;
    font-weight: 800;
    color: var(--navy-900) !important;
    letter-spacing: -0.028em;
}
.medora-brand-sub {
    font-size: 0.65rem;
    font-weight: 700;
    color: var(--teal-700) !important;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}


.stButton > button, [data-testid="stPopover"] > button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: 0.855rem !important;
    min-height: 40px !important;
    white-space: nowrap !important;
    transition: all 0.18s cubic-bezier(0.22, 1, 0.36, 1) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--navy-700) 100%) !important;
    border: 1px solid var(--navy-900) !important;
    color: #FFFFFF !important;
    box-shadow: 0 2px 8px rgba(11, 37, 69, 0.16) !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 16px rgba(11, 37, 69, 0.22) !important;
    background: linear-gradient(135deg, var(--navy-800) 0%, var(--teal-700) 100%) !important;
    border-color: var(--navy-800) !important;
}
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span,
.stButton > button[kind="primary"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}
.stButton > button[kind="secondary"], [data-testid="stPopover"] > button {
    background: #FFFFFF !important;
    border: 1px solid var(--slate-200) !important;
    color: var(--navy-900) !important;
    box-shadow: 0 1px 3px rgba(11, 37, 69, 0.03) !important;
}
.stButton > button[kind="secondary"]:hover, [data-testid="stPopover"] > button:hover {
    background: #F8FAFC !important;
    border-color: var(--slate-300) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 10px rgba(11, 37, 69, 0.06) !important;
}
.stButton > button[kind="secondary"] p,
[data-testid="stPopover"] > button p,
[data-testid="stPopover"] > button svg {
    color: var(--navy-900) !important;
    fill: var(--navy-900) !important;
}


.st-key-top_nav [data-testid="stPopover"] > button,
.st-key-top_nav .stButton > button {
    border-radius: 999px !important;
    min-height: 38px !important;
    padding: 0.35rem 0.9rem !important;
    font-size: 0.82rem !important;
}


.st-key-loc_pop_set [data-testid="stPopover"] > button {
    background: var(--teal-50) !important;
    border-color: #99F6E4 !important;
    color: var(--teal-700) !important;
}
.st-key-loc_pop_set [data-testid="stPopover"] > button p,
.st-key-loc_pop_set [data-testid="stPopover"] > button svg {
    color: var(--teal-700) !important;
    fill: var(--teal-700) !important;
}
.st-key-loc_pop_err [data-testid="stPopover"] > button {
    background: var(--amber-50) !important;
    border-color: var(--amber-200) !important;
    color: var(--amber-700) !important;
}
.st-key-loc_pop_err [data-testid="stPopover"] > button p,
.st-key-loc_pop_err [data-testid="stPopover"] > button svg {
    color: var(--amber-700) !important;
    fill: var(--amber-700) !important;
}


.st-key-er_pop [data-testid="stPopover"] > button {
    background: var(--crimson-50) !important;
    border-color: var(--crimson-200) !important;
    color: var(--crimson-700) !important;
}
.st-key-er_pop [data-testid="stPopover"] > button:hover {
    background: #FEE2E2 !important;
    border-color: #FCA5A5 !important;
}
.st-key-er_pop [data-testid="stPopover"] > button p,
.st-key-er_pop [data-testid="stPopover"] > button svg {
    color: var(--crimson-700) !important;
    fill: var(--crimson-700) !important;
}


.st-key-new_chat_wrap .stButton > button {
    background: transparent !important;
    border: 1px solid var(--slate-200) !important;
    box-shadow: none !important;
    color: var(--slate-700) !important;
}
.st-key-new_chat_wrap .stButton > button:hover {
    background: var(--slate-100) !important;
    color: var(--navy-900) !important;
    border-color: var(--slate-300) !important;
}


[data-testid="stPopoverBody"] {
    border-radius: 16px !important;
    border: 1px solid var(--card-border) !important;
    box-shadow: var(--shadow-lg) !important;
    background: #FFFFFF !important;
}


.stTextArea textarea, .stTextInput input {
    background: #F8FAFC !important;
    color: var(--slate-900) !important;
    -webkit-text-fill-color: var(--slate-900) !important;
    border: 1px solid var(--slate-300) !important;
    border-radius: 12px !important;
    transition: border-color 0.16s ease, box-shadow 0.16s ease !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--teal-600) !important;
    box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.12) !important;
    background: #FFFFFF !important;
}


.medora-welcome {
    text-align: center;
    padding: 3.1rem 1rem 2rem 1rem;
    animation: fadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}
.medora-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: var(--teal-50);
    border: 1px solid var(--teal-100);
    color: var(--teal-700);
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    margin-bottom: 18px;
}
.medora-pulse-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--teal-600);
    box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.55);
    animation: pulseRing 2.2s infinite;
}
@keyframes pulseRing {
    0% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.5); }
    70% { box-shadow: 0 0 0 7px rgba(13, 148, 136, 0); }
    100% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0); }
}
.medora-welcome h1 {
    color: var(--navy-900) !important;
    font-size: 2.4rem !important;
    font-weight: 800 !important;
    line-height: 1.12 !important;
    margin: 0 auto 12px auto !important;
    letter-spacing: -0.038em !important;
    max-width: 600px;
}
.medora-grad {
    background: linear-gradient(135deg, var(--navy-900) 10%, var(--teal-600) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.medora-welcome p {
    color: var(--slate-600) !important;
    font-size: 1rem !important;
    line-height: 1.6 !important;
    max-width: 500px;
    margin: 0 auto !important;
}


.st-key-starter_card_0,
.st-key-starter_card_1,
.st-key-starter_card_2 {
    background: #FFFFFF !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 18px !important;
    padding: 1.05rem 1.05rem 0.9rem 1.05rem !important;
    box-shadow: var(--shadow-sm) !important;
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.2s cubic-bezier(0.22, 1, 0.36, 1),
                border-color 0.2s ease !important;
    height: 100% !important;
}
.st-key-starter_card_0:hover,
.st-key-starter_card_1:hover {
    transform: translateY(-3px) !important;
    box-shadow: var(--shadow-md) !important;
    border-color: rgba(13, 148, 136, 0.36) !important;
}
.st-key-starter_card_2:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 10px 26px rgba(220, 38, 38, 0.10) !important;
    border-color: rgba(220, 38, 38, 0.35) !important;
}

.starter-icon-tile {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 11px;
}
.starter-icon-blue { background: #EFF6FF; color: #1D4ED8; }
.starter-icon-teal { background: #F0FDFA; color: #0F766E; }
.starter-icon-red  { background: #FEF2F2; color: #DC2626; }

.starter-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--navy-900);
    margin: 0 0 4px 0;
    letter-spacing: -0.012em;
}
.starter-desc {
    font-size: 0.81rem;
    color: var(--slate-500);
    line-height: 1.48;
    min-height: 38px;
    margin: 0 0 10px 0;
}
.st-key-starter_card_0 .stButton > button,
.st-key-starter_card_1 .stButton > button {
    background: #F8FAFC !important;
    border: 1px solid var(--slate-200) !important;
    border-radius: 10px !important;
    color: var(--navy-900) !important;
    font-size: 0.8rem !important;
    min-height: 34px !important;
    box-shadow: none !important;
}
.st-key-starter_card_0 .stButton > button:hover,
.st-key-starter_card_1 .stButton > button:hover {
    background: var(--teal-50) !important;
    border-color: #99F6E4 !important;
    color: var(--teal-700) !important;
    transform: none !important;
}
.st-key-starter_card_2 .stButton > button {
    background: var(--crimson-50) !important;
    border: 1px solid var(--crimson-200) !important;
    border-radius: 10px !important;
    color: var(--crimson-700) !important;
    font-size: 0.8rem !important;
    min-height: 34px !important;
    box-shadow: none !important;
}
.st-key-starter_card_2 .stButton > button:hover {
    background: #FEE2E2 !important;
    border-color: #FCA5A5 !important;
    transform: none !important;
}
.st-key-starter_card_2 .stButton > button p {
    color: var(--crimson-700) !important;
}

.medora-trust-strip {
    display: flex;
    justify-content: center;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px 22px;
    margin-top: 1.55rem;
    padding: 0 0.5rem;
}
.medora-trust-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.77rem;
    font-weight: 500;
    color: var(--slate-500);
}
.medora-trust-item svg {
    color: var(--teal-600);
    flex-shrink: 0;
}
[data-testid="stChatMessage"] {
    padding: 0 !important;
    margin-bottom: 1rem !important;
    background: transparent !important;
    border: none !important;
    animation: fadeUp 0.28s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}


[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    flex-direction: row-reverse !important;
    justify-content: flex-start !important;
    gap: 10px !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--navy-800) 100%) !important;
    color: #FFFFFF !important;
    border-radius: 18px 18px 4px 18px !important;
    padding: 0.78rem 1.05rem !important;
    max-width: min(560px, 84%) !important;
    flex: 0 1 auto !important;
    box-shadow: 0 4px 14px rgba(11, 37, 69, 0.14) !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] p,
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] span {
    color: #FFFFFF !important;
    font-size: 0.94rem !important;
    line-height: 1.52 !important;
    margin: 0 !important;
}
[data-testid="stChatMessageAvatarUser"] {
    background: #E2E8F0 !important;
    border-radius: 50% !important;
    color: var(--navy-900) !important;
}

[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    gap: 12px !important;
    align-items: flex-start !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageContent"] {
    background: #FFFFFF !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 6px 20px 20px 20px !important;
    padding: 1.15rem 1.25rem !important;
    box-shadow: var(--shadow-sm) !important;
}
[data-testid="stChatMessageAvatarAssistant"] {
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--teal-600) 100%) !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
    box-shadow: 0 4px 10px rgba(13, 148, 136, 0.22) !important;
}

.spec-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    margin-bottom: 10px;
}
.spec-pill-default { background: var(--teal-50); border: 1px solid var(--teal-100); color: var(--teal-700); }
.spec-pill-cardio  { background: var(--crimson-50); border: 1px solid var(--crimson-200); color: var(--crimson-700); }
.spec-pill-pulm    { background: #EFF6FF; border: 1px solid #BFDBFE; color: #1D4ED8; }
.spec-pill-derm    { background: #F5F3FF; border: 1px solid #DDD6FE; color: #6D28D9; }

.reply-headline {
    font-size: 1.02rem;
    font-weight: 700;
    color: var(--navy-900);
    line-height: 1.38;
    margin: 0 0 8px 0;
    letter-spacing: -0.014em;
}
.reply-summary {
    font-size: 0.92rem;
    color: var(--slate-700);
    line-height: 1.6;
    margin: 0 0 12px 0;
}
.advice-strip {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    background: #F0F9FF;
    border: 1px solid #BAE6FD;
    border-radius: 12px;
    padding: 10px 13px;
    margin: 0 0 10px 0;
}
.advice-strip-icon {
    color: #0369A1;
    margin-top: 2px;
    flex-shrink: 0;
}
.advice-strip-text {
    font-size: 0.87rem;
    color: #0C4A6E;
    line-height: 1.5;
}
.reply-disclaimer {
    font-size: 0.76rem;
    color: var(--slate-400);
    font-style: italic;
    margin: 0 0 14px 0;
}


.rag-card {
    background: linear-gradient(135deg, #F8FAFC 0%, #F0FDFA 100%);
    border: 1px solid #CBE7E4;
    border-left: 3.5px solid var(--teal-600);
    border-radius: 14px;
    padding: 13px 15px;
    margin: 6px 0 16px 0;
}
.rag-eyebrow {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.7rem;
    font-weight: 800;
    color: var(--teal-700);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
}
.rag-note {
    font-size: 0.885rem;
    color: var(--slate-900);
    line-height: 1.55;
    margin-bottom: 8px;
}
.rag-source {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.74rem;
    color: var(--slate-600);
    background: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(15, 45, 89, 0.08);
    border-radius: 999px;
    padding: 3px 10px;
}


.doc-section-hdr {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    margin: 4px 0 10px 0;
}
.doc-section-title {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--navy-900);
}
.doc-loc-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--slate-600);
    background: var(--slate-100);
    border-radius: 999px;
    padding: 3px 10px;
}

div[class*="st-key-doc_card_"] {
    background: #FFFFFF !important;
    border: 1px solid var(--slate-200) !important;
    border-radius: 14px !important;
    padding: 0.75rem 0.95rem !important;
    margin-bottom: 0.55rem !important;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, transform 0.16s ease !important;
}
div[class*="st-key-doc_card_"]:hover {
    border-color: rgba(13, 148, 136, 0.4) !important;
    box-shadow: 0 4px 14px rgba(11, 37, 69, 0.06) !important;
    transform: translateY(-1px) !important;
}
.doc-row {
    display: flex;
    align-items: flex-start;
    gap: 12px;
}
.doc-avatar {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--teal-600) 100%);
    color: #FFFFFF;
    font-size: 0.86rem;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    letter-spacing: 0.02em;
}
.doc-avatar-urgent {
    background: linear-gradient(135deg, #991B1B 0%, #DC2626 100%);
}
.doc-info {
    min-width: 0;
    flex: 1;
}
.doc-name-line {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 7px;
    margin-bottom: 2px;
}
.doc-name {
    font-size: 0.93rem;
    font-weight: 700;
    color: var(--navy-900);
}
.doc-status-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.69rem;
    font-weight: 700;
    border-radius: 999px;
    padding: 2px 8px;
}
.doc-status-ok {
    background: var(--emerald-50);
    color: var(--emerald-700);
    border: 1px solid #A7F3D0;
}
.doc-status-er {
    background: var(--crimson-50);
    color: var(--crimson-700);
    border: 1px solid var(--crimson-200);
}
.doc-status-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: currentColor;
}
.doc-hospital {
    font-size: 0.81rem;
    color: var(--slate-600);
    margin-bottom: 6px;
}
.doc-meta-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}
.doc-chip {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--slate-600);
    background: #F8FAFC;
    border: 1px solid var(--slate-200);
    border-radius: 7px;
    padding: 2px 8px;
}


.medora-er {
    background: linear-gradient(135deg, #FEF2F2 0%, #FFF5F5 100%);
    border: 1px solid var(--crimson-200);
    border-left: 4px solid var(--crimson-600);
    border-radius: 14px;
    padding: 14px 16px;
    margin: 2px 0 12px 0;
}
.medora-er-head {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 5px;
}
.medora-er-icon {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: #FEE2E2;
    color: var(--crimson-600);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.medora-er h4 {
    color: #991B1B !important;
    font-size: 0.98rem !important;
    font-weight: 800 !important;
    margin: 0 !important;
}
.medora-er p {
    color: #7F1D1D !important;
    font-size: 0.87rem !important;
    line-height: 1.5 !important;
    margin: 0 !important;
}

div[class*="st-key-er_call_"] .stButton > button[kind="primary"],
.st-key-triage_yes .stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #DC2626 0%, #B91C1C 100%) !important;
    border: 1px solid #B91C1C !important;
    box-shadow: 0 3px 12px rgba(220, 38, 38, 0.24) !important;
}
div[class*="st-key-er_call_"] .stButton > button[kind="primary"]:hover,
.st-key-triage_yes .stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #B91C1C 0%, #991B1B 100%) !important;
    box-shadow: 0 6px 18px rgba(220, 38, 38, 0.30) !important;
}

.er-hosp-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 8px;
}
.er-hosp-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    background: #FFFFFF;
    border: 1px solid var(--slate-200);
    border-radius: 12px;
    padding: 10px 13px;
}
.er-hosp-name {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--navy-900);
    margin-bottom: 2px;
}
.er-hosp-addr {
    font-size: 0.78rem;
    color: var(--slate-500);
}
.er-hosp-badges {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
}
.er-badge-dist {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--navy-900);
    background: var(--slate-100);
    border-radius: 999px;
    padding: 3px 9px;
}
.er-badge-icu {
    font-size: 0.71rem;
    font-weight: 700;
    color: var(--crimson-700);
    background: var(--crimson-50);
    border: 1px solid var(--crimson-200);
    border-radius: 999px;
    padding: 3px 9px;
}


.st-key-triage_card {
    background: #FFFFFF !important;
    border: 1px solid #FED7AA !important;
    border-top: 3.5px solid var(--crimson-600) !important;
    border-radius: 18px !important;
    padding: 1.1rem 1.2rem !important;
    box-shadow: var(--shadow-md) !important;
    margin: 0.75rem 0 1rem 0 !important;
    animation: fadeUp 0.25s ease;
}
.triage-head {
    display: flex;
    align-items: flex-start;
    gap: 11px;
    margin-bottom: 12px;
}
.triage-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: var(--crimson-50);
    border: 1px solid var(--crimson-200);
    color: var(--crimson-600);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.triage-title {
    font-size: 1rem;
    font-weight: 800;
    color: var(--navy-900);
    margin: 0 0 2px 0;
}
.triage-sub {
    font-size: 0.84rem;
    color: var(--slate-600);
    margin: 0;
}


.st-key-voice_panel {
    background: rgba(255, 255, 255, 0.96) !important;
    backdrop-filter: blur(14px) !important;
    border: 1px solid rgba(13, 148, 136, 0.25) !important;
    border-radius: 20px !important;
    padding: 1.05rem 1.2rem !important;
    box-shadow: var(--shadow-lg) !important;
    margin: 0.75rem 0 1rem 0 !important;
    animation: fadeUp 0.22s ease;
}
.voice-hdr {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 8px;
}
.voice-title {
    font-size: 0.93rem;
    font-weight: 700;
    color: var(--navy-900);
}
.voice-status {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.71rem;
    font-weight: 700;
    border-radius: 999px;
    padding: 3px 10px;
    background: var(--slate-100);
    color: var(--slate-600);
}
.voice-status.live {
    background: var(--crimson-50);
    color: var(--crimson-700);
    border: 1px solid var(--crimson-200);
}
.voice-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
}
.voice-status.live .voice-dot {
    animation: pulseRed 1.2s infinite;
}
@keyframes pulseRed {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.35; }
}
.medora-wave {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 5px;
    height: 36px;
    background: linear-gradient(135deg, #F8FAFC 0%, #F0FDFA 100%);
    border: 1px solid var(--teal-100);
    border-radius: 12px;
    margin: 8px 0 12px 0;
}
.medora-wave span {
    width: 4.5px;
    height: 8px;
    border-radius: 99px;
    background: #CBD5E1;
    transition: height 0.2s ease, background 0.2s ease;
}
.medora-wave.active span {
    background: linear-gradient(180deg, var(--teal-500) 0%, var(--navy-800) 100%);
    animation: mw 0.9s ease-in-out infinite;
    box-shadow: 0 0 8px rgba(13, 148, 136, 0.28);
}
.medora-wave.active span:nth-child(2) { animation-delay: 0.10s; }
.medora-wave.active span:nth-child(3) { animation-delay: 0.22s; }
.medora-wave.active span:nth-child(4) { animation-delay: 0.34s; }
.medora-wave.active span:nth-child(5) { animation-delay: 0.18s; }
.medora-wave.active span:nth-child(6) { animation-delay: 0.28s; }
.medora-wave.active span:nth-child(7) { animation-delay: 0.08s; }
@keyframes mw {
    0%, 100% { height: 7px; }
    50% { height: 26px; }
}


.st-key-geo_card, .st-key-loc_fallback {
    background: #FFFFFF !important;
    border: 1px solid var(--card-border) !important;
    border-radius: 14px !important;
    box-shadow: var(--shadow-sm) !important;
    margin-bottom: 0.85rem !important;
}


[data-testid="stForm"] {
    position: fixed !important;
    height: auto !important;
    min-height: 0 !important;
    bottom: 28px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    width: min(760px, calc(100% - 2rem)) !important;
    background: rgba(255, 255, 255, 0.95) !important;
    backdrop-filter: blur(18px) !important;
    -webkit-backdrop-filter: blur(18px) !important;
    border: 1px solid rgba(15, 45, 89, 0.13) !important;
    border-radius: 999px !important;
    padding: 6px 8px 6px 20px !important;
    box-shadow: 0 10px 32px rgba(11, 37, 69, 0.10), 0 2px 8px rgba(11, 37, 69, 0.04) !important;
    z-index: 999 !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
}
[data-testid="stForm"] > [data-testid="stVerticalBlock"] {
    height: auto !important;
}
[data-testid="stForm"]:focus-within {
    border-color: var(--teal-600) !important;
    box-shadow: 0 12px 36px rgba(13, 148, 136, 0.16), 0 0 0 3px rgba(13, 148, 136, 0.12) !important;
}
[data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}

[data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:nth-child(1) { order: 1 !important; flex: 1 1 auto !important; min-width: 0 !important; }
[data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:nth-child(2) { order: 3 !important; flex: 0 0 40px !important; }
[data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:nth-child(3) { order: 2 !important; flex: 0 0 40px !important; }
[data-testid="stForm"] .stTextInput {
    margin: 0 !important;
}
[data-testid="stForm"] .stTextInput input {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 8px 4px !important;
    font-size: 0.96rem !important;
    color: var(--slate-900) !important;
    -webkit-text-fill-color: var(--slate-900) !important;
}
[data-testid="stForm"] .stTextInput input::placeholder {
    color: var(--slate-400) !important;
    -webkit-text-fill-color: var(--slate-400) !important;
}
[data-testid="stForm"] .stTextInput input:focus {
    box-shadow: none !important;
    border: none !important;
    background: transparent !important;
}
[data-testid="stForm"] button {
    width: 40px !important;
    height: 40px !important;
    min-height: 40px !important;
    border-radius: 50% !important;
    padding: 0 !important;
    gap: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: all 0.16s ease !important;
}
[data-testid="stForm"] button p {
    display: none !important;
}
[data-testid="stForm"] button[kind="secondaryFormSubmit"],
[data-testid="stForm"] button[kind="tertiaryFormSubmit"] {
    background: transparent !important;
    border: none !important;
    color: var(--slate-600) !important;
    box-shadow: none !important;
}
[data-testid="stForm"] button[kind="secondaryFormSubmit"]:hover,
[data-testid="stForm"] button[kind="tertiaryFormSubmit"]:hover {
    background: var(--teal-50) !important;
    color: var(--teal-700) !important;
}
[data-testid="stForm"] button[kind="secondaryFormSubmit"] svg,
[data-testid="stForm"] button[kind="tertiaryFormSubmit"] svg {
    fill: currentColor !important;
    color: currentColor !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"] {
    background: linear-gradient(135deg, var(--navy-900) 0%, var(--teal-600) 100%) !important;
    border: none !important;
    color: #FFFFFF !important;
    box-shadow: 0 3px 10px rgba(13, 148, 136, 0.28) !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover {
    transform: scale(1.06) !important;
    box-shadow: 0 5px 14px rgba(13, 148, 136, 0.36) !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"] span,
[data-testid="stForm"] button[kind="primaryFormSubmit"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

.medora-bottom-fade {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    height: 98px;
    background: linear-gradient(180deg, rgba(248, 250, 252, 0) 0%, rgba(248, 250, 252, 0.92) 48%, #F8FAFC 100%);
    z-index: 997;
    pointer-events: none;
}
.medora-bottom-note {
    position: fixed;
    bottom: 7px;
    left: 50%;
    transform: translateX(-50%);
    width: min(760px, calc(100% - 2rem));
    text-align: center;
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--slate-500) !important;
    z-index: 998;
    pointer-events: none;
}


[data-testid="stAlert"] {
    border-radius: 12px !important;
}


@media (max-width: 640px) {
    .medora-welcome {
        padding: 2rem 0.5rem 1.4rem 0.5rem;
    }
    .medora-welcome h1 {
        font-size: 1.82rem !important;
    }
    .block-container {
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
    }
    [data-testid="stForm"] {
        width: calc(100% - 1.25rem) !important;
        padding: 5px 7px 5px 15px !important;
    }
    .starter-desc {
        min-height: auto;
    }
}
</style>
    """,
    unsafe_allow_html=True,
)


API_BASE_URL = "http://127.0.0.1:8000"


def fetch_nearby_doctors(
    latitude: float,
    longitude: float,
    specialty: str,
    radius_km: float = 10,
) -> list:
    response = requests.get(
        f"{API_BASE_URL}/doctors/nearby",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "radius_km": radius_km,
            "specialty": specialty,
        },
        timeout=15,
    )

    response.raise_for_status()

    payload = response.json()

    return payload["doctors"]
MOCK_DOCTORS = {
    "General Physician": [
        {
            "name": "Dr. Ananya Rao",
            "hospital": "Medora Partner Clinic, Indiranagar",
            "exp": "12 yrs",
            "fee": "₹600",
            "distance": "1.2 km",
            "status": "Available Today",
        },
        {
            "name": "Dr. Arjun Verma",
            "hospital": "Indiranagar Family Polyclinic",
            "exp": "8 yrs",
            "fee": "₹650",
            "distance": "2.1 km",
            "status": "Available Today",
        },
    ],
    "Pulmonologist": [
        {
            "name": "Dr. Meera Krishnan",
            "hospital": "ClearBreath Multispecialty Hospital",
            "exp": "11 yrs",
            "fee": "₹900",
            "distance": "3.4 km",
            "status": "Available Today · 24/7 ER",
        },
    ],
    "Dermatologist": [
        {
            "name": "Dr. Kavita Nair",
            "hospital": "CalmSkin Care Clinic, Indiranagar",
            "exp": "9 yrs",
            "fee": "₹750",
            "distance": "1.5 km",
            "status": "Available Today",
        },
    ],
    "Cardiologist": [
        {
            "name": "Dr. Vikram Deshmukh",
            "hospital": "Meridian Heart & Care Hospital",
            "exp": "16 yrs",
            "fee": "₹1,200",
            "distance": "1.8 km",
            "status": "24/7 Emergency Ready",
        },
    ],
}

EMERGENCY_HOSPITALS = [
    ("Meridian Heart & Care Hospital", "CMH Road, Indiranagar", "1.8 km", "24/7 · ICU Available"),
    ("Northstar Neuro & Trauma Center", "Old Airport Road, Domlur", "2.9 km", "24/7 · Trauma ICU"),
    ("ClearBreath Multispecialty Hospital", "Koramangala 4th Block", "3.4 km", "24/7 · Respiratory ICU"),
]

VOICE_SAMPLES = [
    "I have had a mild headache, fever, and tiredness since yesterday evening.",
    "I have had a dry cough for five days with slight throat irritation.",
    "I suddenly feel heavy pressure in my chest and shortness of breath.",
]

LOGO_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" '
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 5v14M5 12h14"/></svg>'
)
THERMO_SVG = (
    '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>'
)
WIND_SVG = (
    '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2"/></svg>'
)
HEART_PULSE_SVG = (
    '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M19.5 12.572l-7.5 7.428-7.5-7.428A5 5 0 1 1 12 6.006a5 5 0 1 1 7.5 6.572"/>'
    '<path d="M3 12h4l2-3 3 6 2-3h4"/></svg>'
)
SHIELD_SVG = (
    '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'
    '<path d="m9 12 2 2 4-4"/></svg>'
)
INFO_SVG = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'
)
ALERT_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>'
    '<path d="M12 9v4"/><path d="M12 17h.01"/></svg>'
)
PIN_SVG = (
    '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
)
MIC_MINI_SVG = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>'
    '<path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>'
)
STETH_SVG = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>'
    '<path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>'
)


def _initials(name: str) -> str:
    parts = [p for p in name.replace("Dr.", "").strip().split() if p]
    if not parts:
        return "DR"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _spec_pill_class(specialty: str) -> str:
    return {
        "Cardiologist": "spec-pill-cardio",
        "Pulmonologist": "spec-pill-pulm",
        "Dermatologist": "spec-pill-derm",
    }.get(specialty, "spec-pill-default")


def _render_hospital_cards(compact: bool = False) -> str:
    cards = []
    for name, addr, dist, info in EMERGENCY_HOSPITALS:
        pad = "padding:8px 10px;" if compact else ""
        cards.append(
            f'<div class="er-hosp-card" style="{pad}">'
            f'<div><div class="er-hosp-name">{html.escape(name)}</div>'
            f'<div class="er-hosp-addr">{html.escape(addr)}</div></div>'
            f'<div class="er-hosp-badges">'
            f'<span class="er-badge-dist">{html.escape(dist)}</span>'
            f'<span class="er-badge-icu">{html.escape(info)}</span>'
            f'</div></div>'
        )
    return f'<div class="er-hosp-list">{"".join(cards)}</div>'


def get_mock_reply(text: str) -> dict:
    """Deterministic mock response generator (no AI/LLM logic)."""
    t = text.lower()
    if any(w in t for w in ["chest", "heart", "breath", "sweat", "faint", "severe"]):
        return {
            "specialty": "Cardiologist",
            "summary": (
                "Chest discomfort or shortness of breath can have multiple causes, some requiring "
                "urgent evaluation. Sudden or severe symptoms take priority over routine scheduling."
            ),
            "advice": "If this feels severe, sudden, or worsening, seek emergency care immediately (112).",
            "source": "Preventive Cardiology Public Health Brief (Mock) · Appendix B, p. 19",
            "rag_note": "Heavy or squeezing chest pain paired with breathlessness or arm discomfort requires immediate emergency evaluation.",
        }
    if any(w in t for w in ["cough", "wheez", "throat", "lung"]):
        return {
            "specialty": "Pulmonologist",
            "summary": (
                "A persistent cough or throat irritation can relate to airway sensitivity or "
                "respiratory infections. A clinician can examine your lungs and guide next steps."
            ),
            "advice": "Rest, avoid smoke/dust, and track whether the cough worsens at night.",
            "source": "National Respiratory Care Triage Guide (Mock) · Section 2.5, p. 39",
            "rag_note": "Coughs lasting over a week or paired with wheezing benefit from clinical evaluation.",
        }
    if any(w in t for w in ["rash", "itch", "skin", "allergy"]):
        return {
            "specialty": "Dermatologist",
            "summary": (
                "Itchy or reddish skin rashes are commonly reviewed for contact irritation or "
                "mild allergic sensitivity during a visual dermatology exam."
            ),
            "advice": "Avoid scratching and pause any newly introduced soaps or detergents.",
            "source": "Clinical Dermatology Guidance Compendium (Mock) · Section 7.1, p. 142",
            "rag_note": "Seek urgent care if a rash comes with facial/lip swelling or trouble breathing.",
        }
    return {
        "specialty": "General Physician",
        "summary": (
            "Symptoms such as mild fever, headache, or fatigue are commonly evaluated first "
            "by a General Physician to check vital signs, hydration, and duration."
        ),
        "advice": "Rest, stay hydrated, monitor temperature, and seek care if symptoms last over 3 days.",
        "source": "WHO Primary Care Clinical Pocket Reference (Mock) · Section 4.2, p. 84",
        "rag_note": "Short-duration fever with fatigue warrants review if it persists past 72 hours or worsens.",
    }


defaults = {
    "messages": [],
    "pending_text": None,

    "show_voice": False,
    "voice_recording": False,
    "voice_transcript": "",
    "voice_idx": 0,

    "location": "Location not set",
    "loc_status": "unset",
    "loc_option": "Use My Current Location",
    "request_geo": False,
    "geo_request_id": 0,
    "er_notice": False,
    "gps_latitude": None,
    "gps_longitude": None,
}

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = list(v) if isinstance(v, list) else v

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = list(v) if isinstance(v, list) else v


def queue_symptom(symptom_text: str) -> None:
    cleaned = symptom_text.strip()

    if not cleaned:
        return

    st.session_state["messages"].append(
        {
            "role": "user",
            "content": cleaned
        }
    )

    st.session_state["pending_text"] = cleaned
    st.rerun()


with st.container(key="top_nav"):
    top_l, top_loc, top_er, top_new = st.columns([1.25, 1.55, 1.15, 0.9], vertical_alignment="center")
    with top_l:
        st.markdown(
            f'<div class="medora-brand">'
            f'<span class="medora-logo-mark">{LOGO_SVG}</span>'
            f'<div class="medora-brand-text">'
            f'<span class="medora-brand-name">Medora</span>'
            f'<span class="medora-brand-sub">AI Health</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
    with top_loc:
        loc_status = st.session_state["loc_status"]
        loc_key = (
            "loc_pop_set"
            if loc_status in ("granted", "manual")
            else ("loc_pop_err" if loc_status in ("denied", "unavailable") else "loc_pop_unset")
        )
        loc_label = st.session_state["location"]
        short_loc = loc_label if len(loc_label) <= 21 else loc_label[:19] + "…"
        with st.container(key=loc_key):
            with st.popover(short_loc, icon=":material/location_on:", use_container_width=True):
                if loc_status in ("granted", "manual"):
                    st.caption(f"Current: **{loc_label}** (update below)")
                elif loc_status == "denied":
                    st.warning("Location permission denied. Enter your location manually below.")
                elif loc_status == "unavailable":
                    st.warning("Could not detect location. Enter your location manually below.")

                loc_choice = st.radio(
                    "Choose location method",
                    options=["Use My Current Location", "Enter Location Manually"],
                    index=0 if st.session_state["loc_option"] == "Use My Current Location" else 1,
                    key="loc_method_radio",
                )
                st.session_state["loc_option"] = loc_choice

                if loc_choice == "Use My Current Location":
                    if st.button(
                        "Use My Current Location",
                        type="primary",
                        use_container_width=True,
                        icon=":material/my_location:",
                        key="hdr_use_current_loc",
                    ):
                        st.session_state["request_geo"] = True
                        st.session_state["geo_request_id"] += 1
                        st.rerun()
                    st.caption("Requests browser location permission when clicked.")
                else:
                    manual_loc = st.text_input(
                        "Area, city, or PIN code",
                        placeholder="e.g., Indiranagar, Bengaluru or 560038",
                        key="hdr_manual_loc_input",
                    )
                    if st.button(
                        "Set Location",
                        type="primary",
                        use_container_width=True,
                        key="hdr_set_loc_btn",
                    ):
                        if manual_loc.strip():
                            st.session_state["location"] = manual_loc.strip()
                            st.session_state["loc_status"] = "manual"
                            st.session_state["request_geo"] = False
                            st.rerun()
                        else:
                            st.warning("Please enter an area, city, or PIN code.")
    with top_er:
        with st.container(key="er_pop"):
            with st.popover("Emergency 112", icon=":material/emergency:", use_container_width=True):
                st.markdown(
                    f'<div class="medora-er">'
                    f'<div class="medora-er-head"><span class="medora-er-icon">{ALERT_SVG}</span>'
                    f'<h4>Possible Medical Emergency</h4></div>'
                    f'<p>For severe or sudden symptoms, call <strong>112</strong> directly. '
                    f'Medora never dispatches an ambulance.</p></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div style="font-size:0.78rem;font-weight:700;color:#475569;margin:8px 0 4px 0;'
                    'text-transform:uppercase;letter-spacing:0.04em;">Nearby 24/7 Hospitals (Mock)</div>'
                    + _render_hospital_cards(compact=True),
                    unsafe_allow_html=True,
                )
    with top_new:
        with st.container(key="new_chat_wrap"):
            if st.button("New chat", icon=":material/add:", use_container_width=True):
                st.session_state["messages"] = []
                st.session_state["pending_text"] = None
                st.session_state["er_notice"] = False
                st.rerun()

if st.session_state["request_geo"]:
    with st.container(key="geo_card", border=True):
        geo_result = GEOLOCATION_COMPONENT(
            request=True,
            height=48,
            default=None,
            key=f"location_geolocation_{st.session_state['geo_request_id']}",
        )
    if geo_result is not None:
        st.session_state["request_geo"] = False
        if isinstance(geo_result, dict) and "latitude" in geo_result and "longitude" in geo_result:
            try:
                lat_val = float(geo_result["latitude"])
                lon_val = float(geo_result["longitude"])
                if not (-90 <= lat_val <= 90 and -180 <= lon_val <= 180):
                    raise ValueError("Coordinates are outside valid ranges.")
            except (TypeError, ValueError):
                st.session_state["loc_status"] = "unavailable"
                st.session_state["location"] = "Location unavailable"
                st.session_state["gps_latitude"] = None
                st.session_state["gps_longitude"] = None
                st.session_state["loc_option"] = "Enter Location Manually"
            else:
                lat_dir = "N" if lat_val >= 0 else "S"
                lon_dir = "E" if lon_val >= 0 else "W"
                st.session_state["gps_latitude"] = lat_val
                st.session_state["gps_longitude"] = lon_val
                st.session_state["location"] = (
                    f"{abs(lat_val):.4f}° {lat_dir}, "
                    f"{abs(lon_val):.4f}° {lon_dir}"
                )
                st.session_state["loc_status"] = "granted"
                st.session_state["loc_option"] = "Use My Current Location"
        else:
            error_code = geo_result.get("errorCode") if isinstance(geo_result, dict) else None
            denied = error_code == 1
            st.session_state["loc_status"] = "denied" if denied else "unavailable"
            st.session_state["location"] = (
                "Location permission denied" if denied else "Location unavailable"
            )
            st.session_state["gps_latitude"] = None
            st.session_state["gps_longitude"] = None
            st.session_state["loc_option"] = "Enter Location Manually"
        st.rerun()

if st.session_state["loc_status"] in ("denied", "unavailable"):
    msg_txt = (
        "Location permission was denied. Please enter your area, city, or PIN code manually."
        if st.session_state["loc_status"] == "denied"
        else "Could not detect your location. Please enter your area, city, or PIN code manually."
    )
    with st.container(key="loc_fallback", border=True):
        st.warning(msg_txt)
        lc1, lc2 = st.columns([3, 1])
        with lc1:
            fb_area = st.text_input(
                "Area, city, or PIN code",
                placeholder="e.g., Indiranagar, Bengaluru or 560038",
                label_visibility="collapsed",
                key="fb_manual_loc",
            )
        with lc2:
            if st.button("Set Location", type="primary", use_container_width=True, key="fb_set_area"):
                if fb_area.strip():
                    st.session_state["location"] = fb_area.strip()
                    st.session_state["loc_status"] = "manual"
                    st.rerun()

if not st.session_state["messages"]:
    st.markdown(
        """
<div class="medora-welcome">
  <div class="medora-eyebrow"><span class="medora-pulse-dot"></span>Smart Symptom Guidance · Demo Preview</div>
  <h1>How can I help you <span class="medora-grad">today?</span></h1>
  <p>Describe your symptoms by typing or simulated voice input. Medora replies in text only.</p>
</div>
        """,
        unsafe_allow_html=True,
    )
    starters = [
        (
            "Headache & fever",
            "Mild fever, headache, or fatigue since yesterday",
            "I have a mild headache and fever since yesterday.",
            THERMO_SVG,
            "starter-icon-blue",
        ),
        (
            "Persistent cough",
            "Dry cough lasting five days or throat irritation",
            "I have had a dry cough for five days.",
            WIND_SVG,
            "starter-icon-teal",
        ),
        (
            "Chest pain (urgent demo)",
            "Sudden chest pressure & shortness of breath",
            "I am having sudden heavy chest pressure and shortness of breath.",
            HEART_PULSE_SVG,
            "starter-icon-red",
        ),
    ]
    cols = st.columns(3, gap="medium")
    for idx, (col, (label, desc, prompt_text, icon_svg, icon_cls)) in enumerate(zip(cols, starters)):
        with col:
            with st.container(key=f"starter_card_{idx}"):
                st.markdown(
                    f'<div class="starter-icon-tile {icon_cls}">{icon_svg}</div>'
                    f'<div class="starter-title">{html.escape(label)}</div>'
                    f'<div class="starter-desc">{html.escape(desc)}</div>',
                    unsafe_allow_html=True,
                )
                if st.button("Try prompt", icon=":material/arrow_forward:", key=f"starter_btn_{idx}", use_container_width=True):
                    queue_symptom(prompt_text)

    st.markdown(
        f"""
<div class="medora-trust-strip">
  <span class="medora-trust-item">{MIC_MINI_SVG} Text &amp; simulated voice</span>
  <span class="medora-trust-item">{SHIELD_SVG} Source-grounded notes (mock)</span>
  <span class="medora-trust-item">{STETH_SVG} Nearby doctors &amp; 24/7 ER info</span>
</div>
        """,
        unsafe_allow_html=True,
    )

for i, msg in enumerate(st.session_state["messages"]):
    avatar = ":material/medical_services:" if msg["role"] == "assistant" else ":material/person:"
    with st.chat_message(msg["role"], avatar=avatar):
        if msg.get("kind") == "emergency":
            st.markdown(
                f"""
<div class="medora-er">
  <div class="medora-er-head">
    <span class="medora-er-icon">{ALERT_SVG}</span>
    <h4>Possible Medical Emergency</h4>
  </div>
  <p>Please seek immediate medical help. Emergency guidance takes priority over routine doctor recommendations.</p>
</div>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key=f"er_call_{i}"):
                if st.button(
                    "Call Emergency Services (112)",
                    icon=":material/call:",
                    key=f"call112_{i}",
                    type="primary",
                ):
                    st.session_state["er_notice"] = True
            if st.session_state["er_notice"]:
                st.info("UI demo only: Dial **112** from your phone. No ambulance has been dispatched.")
            st.markdown(
                '<div class="doc-section-hdr" style="margin-top:14px;">'
                '<span class="doc-section-title">Nearby Emergency Hospitals (Mock)</span>'
                '<span class="er-badge-icu">24/7 Ready</span></div>'
                + _render_hospital_cards(compact=False),
                unsafe_allow_html=True,
            )
        elif msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            data = msg.get("data")
            if data:
                spec = data["specialty"]
                pill_cls = _spec_pill_class(spec)
                st.markdown(
                    f"""
<div class="spec-pill {pill_cls}">● Recommended Specialist · {html.escape(spec)}</div>
<div class="reply-headline">Your symptoms may be appropriate for assessment by a 1161{html.escape(spec)}.</div>
<div class="reply-summary">{html.escape(data["summary"])}</div>
<div class="advice-strip">
  <span class="advice-strip-icon">{INFO_SVG}</span>
  <div class="advice-strip-text"><strong>Care advice:</strong> {html.escape(data["advice"])}</div>
</div>
<div class="reply-disclaimer">This is general healthcare guidance, not a medical diagnosis.</div>
<div class="rag-card">
  <div class="rag-eyebrow">{SHIELD_SVG} Suggestion from Trusted Medical Document (Mock)</div>
  <div class="rag-note">{html.escape(data["rag_note"])}</div>
  <div class="rag-source"><strong>Source:</strong> {html.escape(data["source"])}</div>
</div>
<div class="doc-section-hdr">
  <span class="doc-section-title">Nearby {html.escape(spec)}s</span>
  <span class="doc-loc-chip">{PIN_SVG} {html.escape(st.session_state["location"])}</span>
</div>
                    """,
                    unsafe_allow_html=True,
                )
                doctors = []
                if (
               st.session_state.get("loc_status") == "granted"
               and st.session_state.get("gps_latitude") is not None
               and st.session_state.get("gps_longitude") is not None
                ):
                  try:
                          doctors = fetch_nearby_doctors(
                                latitude=st.session_state["gps_latitude"],
                                longitude=st.session_state["gps_longitude"],
                                specialty=spec,
                                radius_km=10,
                           )
                  except requests.RequestException as e:
                            st.warning("Unable to fetch doctors from Medora backend.")
                            print("Doctor API error:", e)
                st.write("GPS status:", st.session_state.get("loc_status"))
                st.write("GPS latitude:", st.session_state.get("gps_latitude"))
                st.write("GPS longitude:", st.session_state.get("gps_longitude"))
                st.write("Doctors received:", len(doctors))
                for j, doc in enumerate(doctors):
                    doctor_name = doc["doctor_name"]
                    specialty = doc["specialty"]
                    hospital_name = doc["hospital_name"]
                    qualification = doc["qualification"]
                    designation = doc["designation"]
                    distance = f'{doc["distance_km"]} km'

                    is_er_doc = False
                    av_cls = "doc-avatar"
                    st_cls = "doc-status-badge doc-status-ok"
                    with st.container(key=f"doc_card_{i}_{j}"):
                            d_left = st.columns()
                            st.markdown(
                             f'<div class="doc-row">'
                            f'<span class="{av_cls}">{_initials(doctor_name)}</span>'
                            f'<div class="doc-info">'
                            f'<div class="doc-name-line">'
                            f'<span class="doc-name">{html.escape(doctor_name)}</span>'
                            f'<span class="{st_cls}"><span class="doc-status-dot"></span>Availability not verified</span>'
                            f'</div>'
                            f'<div class="doc-hospital">{html.escape(hospital_name)}</div>'
                            f'<div class="doc-meta-chips">'
                            f'<span class="doc-chip">{html.escape(qualification)}</span>'
                            f'<span class="doc-chip">{html.escape(designation)}</span>'
                            f'<span class="doc-chip">{html.escape(distance)}</span>'
                            f'</div></div></div>',
                            unsafe_allow_html=True,
                    )


                st.markdown(msg["content"])
if st.session_state["pending_text"]:
    with st.container(key="triage_card"):
        st.markdown(
            f"""
<div class="triage-head">
  <span class="triage-icon">{ALERT_SVG}</span>
  <div>
    <div class="triage-title">Are you experiencing a medical emergency?</div>
    <p class="triage-sub">Are your symptoms severe, sudden, or rapidly worsening?</p>
  </div>
</div>
            """,
            unsafe_allow_html=True,
        )
        c_yes, c_no = st.columns(2)
        with c_yes:
            with st.container(key="triage_yes"):
                if st.button(
                    "Yes, I need emergency help",
                    icon=":material/emergency:",
                    type="primary",
                    use_container_width=True,
                ):
                    st.session_state["messages"].append({"role": "assistant", "kind": "emergency", "content": ""})
                    st.session_state["pending_text"] = None
                    st.rerun()
        with c_no:
            with st.container(key="triage_no"):
                if st.button(
                    "No, continue assessment",
                    icon=":material/arrow_forward:",
                    use_container_width=True,
                ):
                    reply = get_mock_reply(st.session_state["pending_text"])
                    body = (
                        f"**Your symptoms may be appropriate for assessment by a {reply['specialty']}.**\n\n"
                        f"{reply['summary']}\n\n"
                        f"**Care advice:** {reply['advice']}\n\n"
                        f"*This is general healthcare guidance, not a medical diagnosis.*"
                    )
                    st.session_state["messages"].append(
                        {"role": "assistant", "content": body, "data": reply}
                    )
                    st.session_state["pending_text"] = None
                    st.rerun()

if st.session_state["show_voice"]:
    with st.container(key="voice_panel"):
        rec = st.session_state["voice_recording"]
        status_cls = "voice-status live" if rec else "voice-status"
        status_txt = "Listening (simulated)..." if rec else "Ready to simulate"
        wave_cls = "active" if rec else ""
        st.markdown(
            f"""
<div class="voice-hdr">
  <span class="voice-title">Simulated Speech-to-Text (Mock)</span>
  <span class="{status_cls}"><span class="voice-dot"></span>{status_txt}</span>
</div>
<div class="medora-wave {wave_cls}">
  <span></span><span></span><span></span><span></span><span></span><span></span><span></span>
</div>
            """,
            unsafe_allow_html=True,
        )
        v1, v2 = st.columns(2)
        with v1:
            if st.button(
                "Stop & transcribe" if rec else "Start Speaking",
                icon=":material/stop_circle:" if rec else ":material/mic:",
                type="primary" if not rec else "secondary",
                use_container_width=True,
            ):
                if not rec:
                    st.session_state["voice_recording"] = True
                else:
                    st.session_state["voice_recording"] = False
                    st.session_state["voice_transcript"] = VOICE_SAMPLES[
                        st.session_state["voice_idx"] % len(VOICE_SAMPLES)
                    ]
                    st.session_state["voice_idx"] += 1
                st.rerun()
        with v2:
            if st.button("Close", icon=":material/close:", use_container_width=True):
                st.session_state["show_voice"] = False
                st.session_state["voice_recording"] = False
                st.rerun()

        if st.session_state["voice_transcript"]:
            edited = st.text_area(
                "Edit recognized text",
                value=st.session_state["voice_transcript"],
                height=78,
            )
            st.session_state["voice_transcript"] = edited
            if st.button("Send transcript", icon=":material/send:", type="primary"):
                queue_symptom(edited)

st.markdown(
    '<div class="medora-bottom-fade"></div>'
    '<div class="medora-bottom-note">General guidance only, not a medical diagnosis · Mock data · Text-only output</div>',
    unsafe_allow_html=True,
)
with st.form("chat_prompt_bar", clear_on_submit=True, border=False):
    c_input, c_send, c_mic = st.columns([10, 1, 1], vertical_alignment="center")
    with c_input:
        prompt = st.text_input(
            "Message Medora",
            placeholder="Describe how you're feeling (e.g., headache and fever)...",
            label_visibility="collapsed",
        )
    with c_send:
        send_clicked = st.form_submit_button(
            "",
            icon=":material/arrow_upward:",
            type="primary",
            help="Send message",
        )
    with c_mic:
        mic_clicked = st.form_submit_button(
            "\u200b",
            icon=":material/mic:",
            type="secondary",
            help="Speak symptoms (mock STT)",
        )

if mic_clicked:
    st.session_state["show_voice"] = not st.session_state["show_voice"]
    st.rerun()
if send_clicked and prompt.strip():
    queue_symptom(prompt)
