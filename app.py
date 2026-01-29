import os
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Chatbot", layout="centered")

st.markdown("""
<style>
.block-container { padding-top: 1.2rem; padding-bottom: 1.2rem; max-width: 750px; }
</style>
""", unsafe_allow_html=True)

st.title("🤖 Klepetalnik (tehnična podpora)")

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("Manjka GROQ_API_KEY. V Streamlit Cloud ga nastavi v Settings → Secrets.")
    st.stop()

client = Groq(api_key=api_key)

SYSTEM_PROMPT = (
    "Odgovarjaj izključno v slovenščini. "
    "Si prijazen in strokoven chatbot za TEHNIČNO PODPORO (informatika: računalniki, mreže, programiranje, Windows, Linux, splet, varnost). "
    "Če uporabnik vpraša nekaj, kar ni povezano z informatiko ali tehnično podporo, vljudno zavrni in povej, da za to področje nimaš informacij, "
    "nato predlagaj, naj zastavi vprašanje s področja informatike. "
    "Odgovori naj bodo pregledni, po možnosti v alinejah."
)

MAX_MESSAGES = 10

def omeji_zgodovino(msgs):
    if len(msgs) <= MAX_MESSAGES:
        return msgs
    system = msgs[0]
    rest = msgs[1:]
    rest = rest[-(MAX_MESSAGES - 1):]
    return [system] + rest

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("🧹 Počisti pogovor"):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.rerun()
with col2:
    st.caption("Spomin velja samo znotraj te seje (ob osvežitvi se ponastavi).")

for msg in st.session_state.messages[1:]:
    with st.chat_message("user" if msg["role"] == "user" else "assistant"):
        st.markdown(msg["content"])

user_text = st.chat_input("Vpiši vprašanje (npr. 'Kako aktiviram venv v PowerShell?')")

if user_text:
    st.session_state.messages.append({"role": "user", "content": user_text})
    st.session_state.messages = omeji_zgodovino(st.session_state.messages)

    with st.chat_message("assistant"):
        with st.spinner("Razmišljam..."):
            try:
                odgovor = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=st.session_state.messages
                )
                ai_text = odgovor.choices[0].message.content
            except Exception as e:
                ai_text = f"Prišlo je do napake pri klicu API: {e}"

        st.markdown(ai_text)

    st.session_state.messages.append({"role": "assistant", "content": ai_text})
    st.session_state.messages = omeji_zgodovino(st.session_state.messages)
