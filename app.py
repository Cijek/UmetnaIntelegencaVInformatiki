import os
import streamlit as st
from groq import Groq

# -------------------- Page config --------------------
st.set_page_config(
    page_title="BBP Tech Chat",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# -------------------- CSS (UI polish) --------------------
st.markdown(
    """
<style>
/* Hide Streamlit default chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Layout */
.block-container {
  max-width: 860px;
  padding-top: 1.4rem;
  padding-bottom: 1.4rem;
}

/* App background */
.stApp {
  background: radial-gradient(1200px 600px at 10% 0%, rgba(70, 120, 255, 0.18), transparent 55%),
              radial-gradient(1200px 600px at 90% 10%, rgba(255, 90, 180, 0.14), transparent 60%),
              linear-gradient(180deg, rgba(10, 12, 18, 0.65), rgba(10, 12, 18, 0.65));
}

/* Header card */
.app-header {
  border: 1px solid rgba(255,255,255,0.08);
  background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.03));
  border-radius: 18px;
  padding: 18px 18px;
  margin-bottom: 14px;
  box-shadow: 0 14px 40px rgba(0,0,0,0.35);
}

.app-title {
  font-size: 1.35rem;
  font-weight: 800;
  letter-spacing: 0.2px;
  margin: 0;
}

.app-subtitle {
  margin: 6px 0 0 0;
  opacity: 0.85;
  line-height: 1.45;
}

/* Chat container card */
.chat-card {
  border: 1px solid rgba(255,255,255,0.08);
  background: rgba(255,255,255,0.04);
  border-radius: 18px;
  padding: 14px 14px;
  box-shadow: 0 14px 40px rgba(0,0,0,0.28);
}

/* Buttons */
div.stButton > button {
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.14);
  background: linear-gradient(135deg, rgba(70,120,255,0.35), rgba(255,90,180,0.18));
  color: white;
  font-weight: 650;
  padding: 0.5rem 0.85rem;
}
div.stButton > button:hover {
  border: 1px solid rgba(255,255,255,0.22);
  background: linear-gradient(135deg, rgba(70,120,255,0.45), rgba(255,90,180,0.24));
}

/* Chat messages (bubbles) */
.stChatMessage {
  border-radius: 16px;
  padding: 2px 6px;
}

[data-testid="stChatMessage"][aria-label="user"] {
  background: rgba(70,120,255,0.10);
  border: 1px solid rgba(70,120,255,0.22);
}

[data-testid="stChatMessage"][aria-label="assistant"] {
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.10);
}

/* Chat input */
[data-testid="stChatInput"] textarea {
  border-radius: 14px !important;
}

/* Small helper text */
.helper {
  opacity: 0.85;
  font-size: 0.92rem;
}

/* Pill */
.pill {
  display:inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid rgba(255,255,255,0.12);
  background: rgba(255,255,255,0.05);
  font-size: 0.82rem;
  opacity: 0.9;
}
</style>
""",
    unsafe_allow_html=True,
)

# -------------------- API key --------------------
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("Manjka GROQ_API_KEY. V Streamlit Cloud ga nastavi v Settings → Secrets.")
    st.stop()

client = Groq(api_key=api_key)

# -------------------- Specialization --------------------
SYSTEM_PROMPT = (
    "Odgovarjaj izključno v slovenščini. "
    "Si prijazen in strokoven chatbot za TEHNIČNO PODPORO (informatika: računalniki, omrežja, programiranje, Windows, Linux, splet, varnost). "
    "Če uporabnik vpraša nekaj, kar ni povezano z informatiko ali tehnično podporo (npr. politika, zgodovina, medicina, recepti, osebni nasveti), "
    "vljudno povej, da za to področje nimaš informacij, in predlagaj, naj zastavi vprašanje s področja informatike. "
    "Odgovori naj bodo pregledni, po možnosti v alinejah, slovnično pravilni in jedrnati."
)

# -------------------- Memory control --------------------
MAX_MESSAGES = 10  # including system

def omeji_zgodovino(msgs):
    if len(msgs) <= MAX_MESSAGES:
        return msgs
    system = msgs[0]
    rest = msgs[1:]
    rest = rest[-(MAX_MESSAGES - 1):]
    return [system] + rest

# -------------------- Strict scope gate --------------------
IT_KEYWORDS = [
    "računal", "pc", "prenosnik", "laptop", "windows", "linux", "mac", "macos",
    "internet", "wifi", "wi-fi", "mrež", "router", "usmerjevalnik", "ip", "dns", "dhcp", "ping",
    "program", "programiranje", "koda", "python", "c#", "c++", "java", "javascript", "html", "css",
    "git", "github", "terminal", "powershell", "cmd", "bash", "vscode", "visual studio",
    "napaka", "error", "bug", "debug", "namest", "install", "pip", "venv", "virtualno okolje",
    "api", "json", "sql", "baza", "database", "backend", "frontend",
    "varnost", "security", "virus", "malware", "firewall", "požarni zid", "geslo", "password",
    "splet", "wordpress", "google sites", "streamlit", "deploy", "cloud", "hosting", "iframe",
]

def je_it_vprasanje(text: str) -> bool:
    t = (text or "").lower().strip()
    if not t:
        return False
    return any(k in t for k in IT_KEYWORDS)

ZAVRNITEV_TEXT = (
    "Tega vprašanja ne morem obravnavati, ker sem specializiran za **informatiko in tehnično podporo**.\n\n"
    "Poskusi vprašati npr. o:\n"
    "- Windows / Linux nastavitvah\n"
    "- internetu, Wi-Fi, routerju, IP/DNS\n"
    "- programiranju (Python, C#, Java, ...)\n"
    "- VS Code, GitHub, Streamlit, objavi aplikacije\n"
)

# -------------------- Session state --------------------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

# -------------------- Sidebar (nice + useful) --------------------
with st.sidebar:
    st.markdown("### ℹ️ O klepetalniku")
    st.markdown(
        "- Področje: **informatika / tehnična podpora**\n"
        "- Jezik: **slovenščina**\n"
        "- Spomin: samo v tej seji (osvežitev = reset)"
    )
    st.markdown("---")
    st.markdown("### ✅ Primeri vprašanj")
    st.markdown(
        "- Kako aktiviram `venv` v PowerShell?\n"
        "- Zakaj mi ne dela `streamlit run`?\n"
        "- Kako nastavim DNS na Windows?\n"
        "- Kako vgradim Streamlit app v Google Sites?"
    )

# -------------------- Header --------------------
st.markdown(
    """
<div class="app-header">
  <div class="pill">Tech Support • SI • Session Memory</div>
  <p class="app-title">BBP Tech Chat 🤖</p>
  <p class="app-subtitle helper">
    Vprašaj karkoli iz <b>informatike</b>. Če vprašanje ni povezano z IT, te bom vljudno usmeril nazaj na pravo temo.
  </p>
</div>
""",
    unsafe_allow_html=True,
)

# Controls row
col1, col2, col3 = st.columns([1.2, 1.2, 2])
with col1:
    if st.button("🧹 Počisti pogovor"):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.rerun()
with col2:
    show_tokens = st.toggle("Pokaži žetone", value=False)
with col3:
    st.caption("💡 Namig: testiraj zavrnitev z vprašanjem izven IT (npr. zgodovina, recepti).")

# -------------------- Chat card wrapper --------------------
st.markdown('<div class="chat-card">', unsafe_allow_html=True)

# Render message history (skip system)
for msg in st.session_state.messages[1:]:
    role = "user" if msg["role"] == "user" else "assistant"
    with st.chat_message(role):
        st.markdown(msg["content"])

user_text = st.chat_input("Vpiši IT vprašanje…")

if user_text:
    # Gate: off-topic -> no API call
    if not je_it_vprasanje(user_text):
        with st.chat_message("assistant"):
            st.markdown(ZAVRNITEV_TEXT)

        st.session_state.messages.append({"role": "user", "content": user_text})
        st.session_state.messages.append({"role": "assistant", "content": ZAVRNITEV_TEXT})
        st.session_state.messages = omeji_zgodovino(st.session_state.messages)
        st.rerun()

    # Normal IT flow
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.session_state.messages = omeji_zgodovino(st.session_state.messages)

    with st.chat_message("assistant"):
        with st.spinner("Razmišljam..."):
            try:
                odgovor = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=st.session_state.messages,
                )
                ai_text = odgovor.choices[0].message.content
            except Exception as e:
                ai_text = f"Prišlo je do napake pri klicu API: {e}"
                odgovor = None

        st.markdown(ai_text)

        # Optional token usage display
        if show_tokens and odgovor is not None:
            usage = getattr(odgovor, "usage", None)
            if usage:
                input_tokens = getattr(usage, "input_tokens", None) or getattr(usage, "prompt_tokens", None)
                output_tokens = getattr(usage, "output_tokens", None) or getattr(usage, "completion_tokens", None)
                total_tokens = getattr(usage, "total_tokens", None)
                st.caption(f"Žetoni — input: {input_tokens}, output: {output_tokens}, skupaj: {total_tokens}")

    st.session_state.messages.append({"role": "assistant", "content": ai_text})
    st.session_state.messages = omeji_zgodovino(st.session_state.messages)
    st.rerun()

st.markdown("</div>", unsafe_allow_html=True)
