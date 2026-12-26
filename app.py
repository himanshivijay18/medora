"""
Medora — Simple ChatGPT-style AI Healthcare Assistant (Frontend UI Prototype).

Single-file Streamlit app using fictional mock data only:
- No backend, database, AI/LLM API, real STT, GPS, or Google Maps API.
- Text & simulated Speech-to-Text input; text-only responses (no TTS).

Run with:
    streamlit run app.py
"""

import time
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Medora",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Minimal ChatGPT-like light CSS (enforces readable dark text everywhere)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
html, body, .stApp {
    color-scheme: light !important;
    background-color: #FFFFFF !important;
    color: #1E293B !important;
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
    max-width: 840px;
    padding-top: 1.5rem;
    padding-bottom: 6.5rem;
}
.stApp p, .stApp span, .stApp li, .stApp label {
    color: #1E293B;
}
.stApp [data-testid="stCaptionContainer"] p {
    color: #64748B !important;
}
.stButton > button, [data-testid="stPopover"] > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    white-space: nowrap !important;
}
.stButton > button[kind="primary"] {
    background: #0F2D59 !important;
    border-color: #0F2D59 !important;
    color: #FFFFFF !important;
}
.stButton > button[kind="primary"] p {
    color: #FFFFFF !important;
}
.stButton > button[kind="secondary"], [data-testid="stPopover"] > button {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    color: #0F2D59 !important;
}
.stButton > button[kind="secondary"] p,
[data-testid="stPopover"] > button p,
[data-testid="stPopover"] > button svg {
    color: #0F2D59 !important;
    fill: #0F2D59 !important;
}
.stTextArea textarea, .stTextInput input {
    background: #F8FAFC !important;
    color: #1E293B !important;
    -webkit-text-fill-color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}
[data-testid="stChatInput"] textarea {
    color: #1E293B !important;
    -webkit-text-fill-color: #1E293B !important;
}
.medora-brand {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 1.2rem;
    font-weight: 800;
    color: #0F2D59 !important;
    letter-spacing: -0.02em;
}
.medora-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #0D9488;
    display: inline-block;
}
.medora-welcome {
    text-align: center;
    padding: 3.2rem 1rem 1.8rem 1rem;
}
.medora-welcome h1 {
    color: #0F2D59 !important;
    font-size: 2rem;
    font-weight: 700;
    margin: 0 0 8px 0;
    letter-spacing: -0.025em;
}
.medora-welcome p {
    color: #64748B !important;
    font-size: 0.96rem;
    margin: 0;
}
.medora-er {
    background: #FEF2F2;
    border: 1px solid #FECACA;
    border-left: 4px solid #DC2626;
    border-radius: 12px;
    padding: 14px 16px;
    margin: 8px 0 12px 0;
}
.medora-er h4 {
    color: #991B1B !important;
    margin: 0 0 4px 0;
}
.medora-er p {
    color: #7F1D1D !important;
    font-size: 0.9rem;
    margin: 0;
}
.medora-wave {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 4px;
    height: 24px;
    margin: 8px 0;
}
.medora-wave span {
    width: 4px;
    height: 7px;
    border-radius: 4px;
    background: #94A3B8;
}
.medora-wave.active span {
    background: #0D9488;
    animation: mw 0.9s ease-in-out infinite;
}
.medora-wave.active span:nth-child(2) { animation-delay: 0.12s; }
.medora-wave.active span:nth-child(3) { animation-delay: 0.24s; }
.medora-wave.active span:nth-child(4) { animation-delay: 0.16s; }
.medora-wave.active span:nth-child(5) { animation-delay: 0.28s; }
@keyframes mw {
    0%, 100% { height: 7px; }
    50% { height: 22px; }
}

/* ChatGPT-style fixed bottom pill prompt bar with inline mic + send icons */
[data-testid="stForm"] {
    position: fixed !important;
    bottom: 26px !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    width: min(740px, calc(100% - 2rem)) !important;
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 28px !important;
    padding: 5px 8px 5px 18px !important;
    box-shadow: 0 6px 24px rgba(15, 45, 89, 0.08) !important;
    z-index: 999 !important;
}
[data-testid="stForm"]:focus-within {
    border-color: #0D9488 !important;
    box-shadow: 0 6px 24px rgba(13, 148, 136, 0.14) !important;
}
[data-testid="stForm"] [data-testid="stHorizontalBlock"] {
    display: flex !important;
    align-items: center !important;
    gap: 6px !important;
}
/* Visual order: input (1) -> mic icon (2) -> send arrow (3), while Enter triggers send */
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
}
[data-testid="stForm"] .stTextInput input:focus {
    box-shadow: none !important;
    border: none !important;
}
[data-testid="stForm"] button {
    width: 38px !important;
    height: 38px !important;
    min-height: 38px !important;
    border-radius: 50% !important;
    padding: 0 !important;
    gap: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}
[data-testid="stForm"] button p {
    display: none !important;
}
[data-testid="stForm"] button[kind="secondaryFormSubmit"],
[data-testid="stForm"] button[kind="tertiaryFormSubmit"] {
    background: transparent !important;
    border: none !important;
    color: #475569 !important;
}
[data-testid="stForm"] button[kind="secondaryFormSubmit"]:hover,
[data-testid="stForm"] button[kind="tertiaryFormSubmit"]:hover {
    background: #F1F5F9 !important;
    color: #0F2D59 !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"] {
    background: #0F2D59 !important;
    border: 1px solid #0F2D59 !important;
    color: #FFFFFF !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover {
    background: #183E75 !important;
}
[data-testid="stForm"] button[kind="primaryFormSubmit"] span,
[data-testid="stForm"] button[kind="primaryFormSubmit"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}
.medora-bottom-note {
    position: fixed;
    bottom: 6px;
    left: 50%;
    transform: translateX(-50%);
    width: min(740px, calc(100% - 2rem));
    text-align: center;
    font-size: 0.72rem;
    color: #64748B !important;
    background: #FFFFFF;
    z-index: 998;
    pointer-events: none;
}
.medora-bottom-fade {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    height: 82px;
    background: linear-gradient(180deg, rgba(255,255,255,0) 0%, #FFFFFF 35%);
    z-index: 997;
    pointer-events: none;
}
</style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Fictional Mock Data (easy to swap with FastAPI later)
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Session State
# ---------------------------------------------------------------------------
defaults = {
    "messages": [],          # list of dicts: role, content, meta/cards
    "pending_text": None,    # holds symptom awaiting emergency confirmation
    "show_voice": False,
    "voice_recording": False,
    "voice_transcript": "",
    "voice_idx": 0,
    "location": "Location not set",
    "loc_status": "unset",   # unset | granted | denied | unavailable | manual
    "loc_option": "Use My Current Location",
    "request_geo": False,
    "er_notice": False,
    "booked_doc": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = list(v) if isinstance(v, list) else v

# Read browser geolocation result passed back via URL query params
qp = st.query_params
if "lat" in qp and "lon" in qp:
    try:
        lat_val = float(qp["lat"])
        lon_val = float(qp["lon"])
        lat_dir = "N" if lat_val >= 0 else "S"
        lon_dir = "E" if lon_val >= 0 else "W"
        st.session_state["location"] = f"{abs(lat_val):.4f}° {lat_dir}, {abs(lon_val):.4f}° {lon_dir}"
        st.session_state["loc_status"] = "granted"
    except ValueError:
        st.session_state["loc_status"] = "unavailable"
    st.session_state["request_geo"] = False
    st.query_params.clear()
elif "loc_err" in qp:
    st.session_state["loc_status"] = "denied" if qp["loc_err"] == "denied" else "unavailable"
    st.session_state["location"] = (
        "Location permission denied" if qp["loc_err"] == "denied" else "Location unavailable"
    )
    st.session_state["loc_option"] = "Enter Location Manually"
    st.session_state["request_geo"] = False
    st.query_params.clear()


def queue_symptom(symptom_text: str) -> None:
    cleaned = symptom_text.strip()
    if not cleaned:
        return
    st.session_state["messages"].append({"role": "user", "content": cleaned})
    with st.spinner("Analyzing your symptoms..."):
        time.sleep(0.55)
    st.session_state["pending_text"] = cleaned
    st.session_state["show_voice"] = False
    st.session_state["voice_recording"] = False
    st.session_state["voice_transcript"] = ""
    st.rerun()


# ---------------------------------------------------------------------------
# Minimal Top Bar
# ---------------------------------------------------------------------------
top_l, top_loc, top_er, top_new = st.columns([1.15, 1.55, 1.2, 0.85], vertical_alignment="center")
with top_l:
    st.markdown(
        '<div class="medora-brand"><span class="medora-dot"></span>Medora</div>',
        unsafe_allow_html=True,
    )
with top_loc:
    loc_label = st.session_state["location"]
    short_loc = loc_label if len(loc_label) <= 22 else loc_label[:20] + "…"
    with st.popover(f"📍 {short_loc}", use_container_width=True):
        if st.session_state["loc_status"] in ("granted", "manual"):
            st.caption(f"Current: **{loc_label}** (click below to change)")
        elif st.session_state["loc_status"] == "denied":
            st.warning("Location permission denied. Enter your location manually below.")
        elif st.session_state["loc_status"] == "unavailable":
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
                key="hdr_use_current_loc",
            ):
                st.session_state["request_geo"] = True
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
    with st.popover("Emergency 112", use_container_width=True):
        st.markdown(
            '<div class="medora-er"><h4>Possible Medical Emergency</h4>'
            '<p>For severe or sudden symptoms, call <strong>112</strong> directly. '
            'Medora never dispatches an ambulance.</p></div>',
            unsafe_allow_html=True,
        )
        for name, addr, dist, info in EMERGENCY_HOSPITALS:
            st.caption(f"**{name}** — {addr} ({dist}) · {info}")
with top_new:
    if st.button("New chat", use_container_width=True):
        st.session_state["messages"] = []
        st.session_state["pending_text"] = None
        st.session_state["er_notice"] = False
        st.session_state["booked_doc"] = None
        st.rerun()

st.markdown("<hr style='margin:0.4rem 0 1rem 0;border:none;border-top:1px solid #E2E8F0;'/>", unsafe_allow_html=True)

# Only request browser geolocation when the user explicitly clicks
# "Use My Current Location" — never automatically on page load.
if st.session_state["request_geo"]:
    with st.container(border=True):
        components.html(
            """
<style>
@keyframes medSpin { to { transform: rotate(360deg); } }
.spin {
  width: 15px; height: 15px; border: 2.5px solid #CBD5E1;
  border-top-color: #0F2D59; border-radius: 50%;
  animation: medSpin 0.8s linear infinite; display: inline-block; flex-shrink: 0;
}
</style>
<div style="font-family:Inter,system-ui,sans-serif;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:2px 0;">
  <div style="display:flex;align-items:center;gap:9px;">
    <span class="spin" id="spinner"></span>
    <span id="status" style="font-size:13px;color:#0F2D59;font-weight:500;">
      Detecting your location...
    </span>
  </div>
  <button id="geoBtn" onclick="askGeo()" style="background:#0F2D59;color:#fff;border:none;border-radius:8px;padding:6px 13px;font-weight:600;font-size:12.5px;cursor:pointer;">
    Retry Permission
  </button>
</div>
<script>
function sendToParent(query) {
  try {
    const base = window.parent.location.origin + window.parent.location.pathname;
    window.parent.location.href = base + query;
  } catch (e) {
    document.getElementById("spinner").style.display = "none";
    document.getElementById("status").textContent = "Unable to detect location automatically. Choose 'Enter Location Manually' in the header.";
  }
}
function askGeo() {
  const geo = (window.parent && window.parent.navigator && window.parent.navigator.geolocation) || navigator.geolocation;
  const el = document.getElementById("status");
  if (!geo) {
    document.getElementById("spinner").style.display = "none";
    sendToParent("?loc_err=unavailable");
    return;
  }
  el.textContent = "Detecting your location — click Allow in the browser popup...";
  geo.getCurrentPosition(
    function(pos) {
      el.textContent = "Location detected! Updating header...";
      sendToParent("?lat=" + encodeURIComponent(pos.coords.latitude) + "&lon=" + encodeURIComponent(pos.coords.longitude));
    },
    function(err) {
      document.getElementById("spinner").style.display = "none";
      if (err && err.code === 1) {
        sendToParent("?loc_err=denied");
      } else {
        sendToParent("?loc_err=unavailable");
      }
    },
    { enableHighAccuracy: false, timeout: 10000 }
  );
}
askGeo();
</script>
            """,
            height=48,
        )
    st.session_state["request_geo"] = False

if st.session_state["loc_status"] in ("denied", "unavailable"):
    msg_txt = (
        "Location permission was denied. Please enter your area, city, or PIN code manually."
        if st.session_state["loc_status"] == "denied"
        else "Could not detect your location. Please enter your area, city, or PIN code manually."
    )
    with st.container(border=True):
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

# ---------------------------------------------------------------------------
# Welcome State (when chat is empty)
# ---------------------------------------------------------------------------
if not st.session_state["messages"]:
    st.markdown(
        """
<div class="medora-welcome">
<h1>How can I help you today?</h1>
<p>Describe your symptoms by typing or simulated voice input. Medora replies in text only.</p>
</div>
        """,
        unsafe_allow_html=True,
    )
    s1, s2, s3 = st.columns(3)
    starters = [
        ("Headache & fever", "I have a mild headache and fever since yesterday."),
        ("Persistent cough", "I have had a dry cough for five days."),
        ("Chest pain (urgent demo)", "I am having sudden heavy chest pressure and shortness of breath."),
    ]
    for col, (label, prompt_text) in zip([s1, s2, s3], starters):
        with col:
            if st.button(label, use_container_width=True):
                queue_symptom(prompt_text)

# ---------------------------------------------------------------------------
# Chat History
# ---------------------------------------------------------------------------
for i, msg in enumerate(st.session_state["messages"]):
    with st.chat_message(msg["role"]):
        if msg.get("kind") == "emergency":
            st.markdown(
                """
<div class="medora-er">
<h4>Possible Medical Emergency</h4>
<p>Please seek immediate medical help. Emergency guidance takes priority over routine doctor recommendations.</p>
</div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("Call Emergency Services (112)", key=f"call112_{i}", type="primary"):
                st.session_state["er_notice"] = True
            if st.session_state["er_notice"]:
                st.info("UI demo only: Dial **112** from your phone. No ambulance has been dispatched.")
            st.markdown("**Nearby Emergency Hospitals (Mock)**")
            for name, addr, dist, info in EMERGENCY_HOSPITALS:
                st.write(f"- **{name}** — {addr} · {dist} · `{info}`")
        else:
            st.markdown(msg["content"])
            data = msg.get("data")
            if data:
                spec = data["specialty"]
                st.markdown(
                    f"""
<div style="background:#F4F8FC;border:1px solid #DCE7F2;border-left:3px solid #0D9488;border-radius:10px;padding:12px 14px;margin:10px 0 12px 0;">
<div style="font-size:0.74rem;font-weight:700;color:#0F766E;text-transform:uppercase;letter-spacing:0.04em;margin-bottom:4px;">
Suggestion from Trusted Medical Document (Mock)
</div>
<div style="font-size:0.9rem;color:#1E293B;line-height:1.5;margin-bottom:6px;">
{data["rag_note"]}
</div>
<div style="font-size:0.78rem;color:#64748B;">
<strong>Source:</strong> {data["source"]}
</div>
</div>
                    """,
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Nearby {spec}s (Mock · {st.session_state['location']})**")
                for doc in MOCK_DOCTORS.get(spec, MOCK_DOCTORS["General Physician"]):
                    with st.container(border=True):
                        d_left, d_right = st.columns([3, 1.2], vertical_alignment="center")
                        with d_left:
                            st.markdown(
                                f"**{doc['name']}**  \n"
                                f"<span style='font-size:0.86rem;color:#475569;'>{doc['hospital']} · "
                                f"{doc['exp']} exp · {doc['fee']} · {doc['distance']} · "
                                f"<strong style='color:#0F766E;'>{doc['status']}</strong></span>",
                                unsafe_allow_html=True,
                            )
                        with d_right:
                            if st.button("Book (UI)", key=f"bk_{i}_{doc['name']}", use_container_width=True):
                                st.session_state["booked_doc"] = doc["name"]
                if st.session_state["booked_doc"]:
                    st.success(
                        f"Mock booking preview for {st.session_state['booked_doc']} (no real reservation made)."
                    )

# ---------------------------------------------------------------------------
# Emergency Confirmation Prompt (shown right after submitting symptoms)
# ---------------------------------------------------------------------------
if st.session_state["pending_text"]:
    with st.container(border=True):
        st.markdown("**Are you experiencing a medical emergency?**")
        st.caption("Are your symptoms severe, sudden, or rapidly worsening?")
        c_yes, c_no = st.columns(2)
        with c_yes:
            if st.button("Yes, I need emergency help", type="primary", use_container_width=True):
                st.session_state["messages"].append({"role": "assistant", "kind": "emergency", "content": ""})
                st.session_state["pending_text"] = None
                st.rerun()
        with c_no:
            if st.button("No, continue assessment", use_container_width=True):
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

# ---------------------------------------------------------------------------
# Voice Input Helper (Mock STT — no real microphone or TTS)
# ---------------------------------------------------------------------------
if st.session_state["show_voice"]:
    with st.container(border=True):
        rec = st.session_state["voice_recording"]
        st.markdown("**Simulated Speech-to-Text (Mock)**")
        wave_cls = "active" if rec else ""
        st.markdown(
            f'<div class="medora-wave {wave_cls}">'
            "<span></span><span></span><span></span><span></span><span></span></div>",
            unsafe_allow_html=True,
        )
        v1, v2 = st.columns(2)
        with v1:
            if st.button("Stop & transcribe" if rec else "Start Speaking", use_container_width=True):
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
            if st.button("Close", use_container_width=True):
                st.session_state["show_voice"] = False
                st.session_state["voice_recording"] = False
                st.rerun()

        if st.session_state["voice_transcript"]:
            edited = st.text_area(
                "Edit recognized text",
                value=st.session_state["voice_transcript"],
                height=75,
            )
            st.session_state["voice_transcript"] = edited
            if st.button("Send transcript", type="primary"):
                queue_symptom(edited)

# ChatGPT-style fixed bottom pill prompt bar with inline mic icon + send arrow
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
