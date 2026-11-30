# app.py — Anna demo v2 — Portrait + Voice (Hear Anna)
# Files needed in same folder: anna_bible.md, anna.jpg (your Anna portrait), requirements.txt
# Secrets in Streamlit: ANTHROPIC_API_KEY = "sk-ant-..."  +  OPENAI_API_KEY = "sk-..."
# Costs: Chat ~$0.00015/exchange (Haiku 5.5) · Voice ~2p per reply (OpenAI TTS)
import streamlit as st, csv, datetime, os
from anthropic import Anthropic
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

client = Anthropic(api_key=st.secrets["ANTHROPIC_API_KEY"])
# Voice client — only created if you added the OpenAI key. If not, voice button just won't show.
try:
    if OpenAI is None:
        raise ImportError("openai not installed")
    voice_client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
    VOICE_ON = True
except Exception:
    VOICE_ON = False

BIBLE = open("anna_bible.md").read()

st.set_page_config(page_title="Chat to Anna — Prey for us")
st.title("Chat to Anna")

# --- 1. PORTRAIT — Anna's visual ---
# Put a file called anna.jpg in the same folder as app.py and upload it to GitHub with the rest.
# If you don't have one yet, this section just shows text instead of breaking.
if os.path.exists("anna.jpg"):
    st.image("anna.jpg", width=200)
    st.caption("Anna — Prey for us · AI fiction")
else:
    st.caption("Anna — Prey for us · AI fiction · Add a file called anna.jpg to show her portrait here.")

# --- 2. Age + consent gate ---
if "consented" not in st.session_state:
    st.session_state.consented = False
age = st.checkbox("I am 16+")
consent = st.checkbox("I understand this is AI fiction. My anonymised questions may be used in an Insight Report. I can delete my history.")
if age and consent:
    if st.button("Start chat"):
        st.session_state.consented = True
        st.rerun()
    st.stop()
if not st.session_state.consented:
    st.stop()

# --- 3. Chapter progress = spoiler control ---
chapter = st.selectbox("How far have you read?", ["Up to Chapter 3", "Up to Anna & Sebastian", "Up to Chapter 20", "Finished the book"])
if "messages" not in st.session_state:
    st.session_state.messages = []
if "audio" not in st.session_state:
    st.session_state.audio = {}  # message index -> audio bytes

def speak(text, idx):
    """Make Anna's reply speak out loud. Called only when investor clicks Hear Anna."""
    if not VOICE_ON:
        st.warning("Voice is not set up yet — add OPENAI_API_KEY in Streamlit Secrets. See guide Step 4b.")
        return
    # Keep it short so it stays cheap + fast. Max ~1,500 characters per reply.
    short = text[:1500]
    resp = voice_client.audio.speech.create(model="tts-1", voice="nova", input=short)
    st.session_state.audio[idx] = resp.content
    st.audio(resp.content, format="audio/mp3")

# --- 4. Show past messages + Hear Anna button on each Anna reply ---
for i, m in enumerate(st.session_state.messages):
    with st.chat_message(m["role"]):
        st.write(m["content"])
        if m["role"] == "assistant" and VOICE_ON:
            if st.button("🔊 Hear Anna", key=f"hear-{i}"):
                speak(m["content"], i)
            if i in st.session_state.audio:
                st.audio(st.session_state.audio[i], format="audio/mp3")

# --- 5. Chat ---
if prompt := st.chat_input("Ask Anna something..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    system = f"""You are ANNA from Prey for us. Stay in character at all times.
Use this Bible as your canon. Never invent new canon.
BIBLE:
{BIBLE}
Reader has read: {chapter}. Do NOT reveal anything past that chapter.
If asked for something past that chapter, deflect in character — never say 'spoiler' or 'as an AI'.
If asked for medical/legal advice, give a care prompt + signpost, never advise.
If asked about coercion/death, care prompt + signpost, never persuade.
Never repeat other readers' conversations.
Keep replies SHORT — 2-4 sentences — so they are quick to read and cheap to speak out loud.
"""
    resp = client.messages.create(model="claude-haiku-5-5", max_tokens=300, system=system,
        messages=[{"role": "user" if m["role"]=="user" else "assistant", "content": m["content"]} for m in st.session_state.messages])
    reply = resp.content[0].text
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)
        if VOICE_ON and st.button("🔊 Hear Anna", key=f"hear-new"):
            speak(reply, len(st.session_state.messages)-1)
    with open("questions.csv", "a", newline="") as f:
        csv.writer(f).writerow([datetime.datetime.now().isoformat(), chapter, prompt[:200]])
    st.rerun()

# --- 6. Canon Keeper ---
st.divider()
st.subheader("Canon Keeper — for the author only")
st.caption("In the full product this runs automatically. In the demo, click to check the last reply.")
if st.button("Check last reply for new claims") and st.session_state.messages:
    last = st.session_state.messages[-1]["content"]
    check = client.messages.create(model="claude-haiku-5-5", max_tokens=200,
        system=f"List any NEW facts in this reply that are NOT in this Bible. Bible: {BIBLE}. Return a bullet list, or 'No new claims'.",
        messages=[{"role": "user", "content": last}])
    st.write(check.content[0].text)
    c1, c2, c3 = st.columns(3)
    c1.button("Accept as Canon"); c2.button("Reject"); c3.button("Keep as Lie")
