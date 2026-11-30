import os
import anthropic
import streamlit as st

# --- API key: Streamlit Cloud uses Secrets, local dev uses .env ---
# Try Streamlit secrets first (works on Streamlit Cloud),
# then fall back to env var (works locally).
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


def get_text_from_response(resp):
    """Safely extract all text from a Claude response.

    Claude can return multiple content blocks, e.g. text, tool_use,
    thinking, etc. Only text blocks have a .text attribute, so we
    filter for those instead of assuming content[0].text.
    """
    texts = []
    content = getattr(resp, "content", None) or []
    for block in content:
        if getattr(block, "type", None) == "text":
            texts.append(getattr(block, "text", "") or "")
        elif isinstance(block, dict) and block.get("type") == "text":
            texts.append(block.get("text", "") or "")
    return "".join(texts)


def ask_anna(prompt):
    resp = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system="You are Anna, a friendly and thoughtful assistant.",
        messages=[{"role": "user", "content": prompt}],
    )
    reply = get_text_from_response(resp)
    if not reply.strip():
        stop_reason = getattr(resp, "stop_reason", "unknown")
        content_types = [
            getattr(b, "type", type(b).__name__)
            for b in (getattr(resp, "content", None) or [])
        ]
        return f"[Anna returned no text - stop_reason={stop_reason}, blocks={content_types}]"
    return reply


st.title("Ask Anna")

if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    with st.chat_message(role):
        st.markdown(text)

prompt = st.chat_input("Ask Anna something...")

if prompt:
    st.session_state.history.append(("user", prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Anna is thinking..."):
            try:
                reply = ask_anna(prompt)
            except Exception as e:
                reply = f"Error: {e}"
            st.markdown(reply)
            st.session_state.history.append(("assistant", reply))
