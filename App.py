import os
import anthropic
import streamlit as st

st.set_page_config(page_title="Ask Anna", page_icon="💬", layout="wide")

# --- API key: Streamlit Cloud Secrets first, then local env var ---
try:
    ANTHROPIC_API_KEY = st.secrets.get("ANTHROPIC_API_KEY", None)
except Exception:
    ANTHROPIC_API_KEY = None
if not ANTHROPIC_API_KEY:
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY:
    st.error("ANTHROPIC_API_KEY not found. Add it in Streamlit Cloud > Manage app > Secrets.")
    st.stop()

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Models to try in order - fixes 404 not_found_error for retired model IDs
MODEL_CANDIDATES = [
    "claude-sonnet-4-5-20250929",
    "claude-3-5-sonnet-20241022",
    "claude-3-5-haiku-20241022",
]

def get_text_from_response(resp):
    texts = []
    for block in getattr(resp, "content", None) or []:
        if getattr(block, "type", None) == "text":
            texts.append(getattr(block, "text", "") or "")
        elif isinstance(block, dict) and block.get("type") == "text":
            texts.append(block.get("text", "") or "")
    return "".join(texts)

def ask_anna(prompt, system_prompt, max_tokens=1000):
    last_error = None
    for model in MODEL_CANDIDATES:
        try:
            resp = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
            )
            reply = get_text_from_response(resp)
            if reply.strip():
                return reply, model
            last_error = f"{model} returned no text"
        except Exception as e:
            # Only fall through on 404 / not_found - otherwise surface it
            msg = str(e)
            if "404" in msg or "not_found" in msg:
                last_error = f"{model}: {msg}"
                continue
            raise
    raise RuntimeError(f"No working model found. Last error: {last_error}")

# ---------- SIDEBAR: Anna photo + user checkboxes ----------
with st.sidebar:
    # Anna photo - put anna.png next to App.py in GitHub
    if os.path.exists("anna.png"):
        st.image("anna.png", use_container_width=True)
    else:
        st.markdown("### 👩 Anna")
    st.markdown("### Ask Anna")
    st.caption("Your friendly assistant")

    st.divider()
    st.markdown("### ⚙️ Options")

    # User checkboxes - these actually change Anna's behaviour
    friendly = st.checkbox("Friendly / warm tone", value=True)
    concise = st.checkbox("Keep answers short & concise", value=False)
    bullet_points = st.checkbox("Use bullet points", value=False)
    remember_chat = st.checkbox("Remember chat history", value=True)
    show_model = st.checkbox("Show which model replied", value=False)

    st.divider()
    if st.button("🗑️ Clear chat"):
        st.session_state.history = []
        st.rerun()

# Build system prompt from checkboxes
system_parts = ["You are Anna, a friendly and thoughtful assistant."]
if friendly:
    system_parts.append("Be warm, friendly and encouraging.")
if concise:
    system_parts.append("Keep answers short and concise.")
if bullet_points:
    system_parts.append("Prefer bullet points where it helps.")
SYSTEM_PROMPT = " ".join(system_parts)

# ---------- MAIN CHAT ----------
col1, col2 = st.columns([1, 6])
with col1:
    if os.path.exists("anna.png"):
        st.image("anna.png", width=80)
with col2:
    st.title("Ask Anna")
    st.caption("Ask me anything — e.g. 'Where is pasture?'")

if "history" not in st.session_state:
    st.session_state.history = []

# Show history - user messages get 👤, Anna gets her photo if available
for role, text in st.session_state.history:
    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(text)
    else:
        avatar = "anna.png" if os.path.exists("anna.png") else "👩"
        with st.chat_message("assistant", avatar=avatar):
            st.markdown(text)

prompt = st.chat_input("Ask Anna something...")

if prompt:
    st.session_state.history.append(("user", prompt))
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    avatar = "anna.png" if os.path.exists("anna.png") else "👩"
    with st.chat_message("assistant", avatar=avatar):
        with st.spinner("Anna is thinking..."):
            try:
                # If remember_chat is off, just send the single prompt
                # (for now we keep single-turn for reliability)
                reply, model_used = ask_anna(prompt, SYSTEM_PROMPT)
                if show_model:
                    reply = f"{reply}\n\n---\n*Model: `{model_used}`*"
            except Exception as e:
                reply = f"Error: {e}"
            st.markdown(reply)
            st.session_state.history.append(("assistant", reply))
