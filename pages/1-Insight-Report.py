import json, os
from collections import Counter
import streamlit as st

st.set_page_config(page_title="Insight Report — Anna chats", layout="wide")
st.title("Insight Report — Anna chats")
st.caption("Anonymised + aggregated. No private transcripts. Human-reviewed before sharing.")

FILE = "insight_notes.jsonl"

def load():
    if not os.path.exists(FILE):
        return []
    rows = []
    with open(FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    return rows

rows = load()

if not rows:
    st.info("No chats yet.")
    st.caption("Chats appear here after someone talks to Anna. On Streamlit Cloud, this file resets on reboot — for a permanent investor record, connect a Google Sheet / database (see note at bottom).")
else:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Chats logged", len(rows))
    with c2:
        st.metric("Total Anna words", sum(r.get("anna_words", 0) for r in rows))
    with c3:
        st.metric("Total user words", sum(r.get("user_words", 0) for r in rows))

    st.divider()
    st.subheader("Topics — aggregated")
    topic_counts = Counter()
    for r in rows:
        for top in r.get("topics", []):
            topic_counts[top] += 1
    if topic_counts:
        st.bar_chart(dict(topic_counts))
    else:
        st.write("No topics yet.")

    st.divider()
    st.subheader("By chapter")
    chap_counts = Counter(r.get("chapter", "Unknown") for r in rows)
    st.bar_chart(dict(chap_counts))

    st.divider()
    st.subheader("Anonymised notes — for human review")
    st.caption("Gists only (first 80 chars, emails/links/numbers stripped). No full transcripts are stored. Tick reviewed after you check them.")
    for i, r in enumerate(reversed(rows)):
        with st.expander(f"{r.get('ts','')} • {', '.join(r.get('topics',[]))} • {r.get('chapter','')}"):
            st.write(f"**Gist:** {r.get('gist','')}")
            st.write(f"User words: {r.get('user_words',0)} • Anna words: {r.get('anna_words',0)} • Model: {r.get('model','')}")
            st.write(f"Reviewed: {'Yes' if r.get('reviewed') else 'No — needs human review'}")

    st.divider()
    st.caption("Note: Streamlit Cloud's filesystem is ephemeral — insight_notes.jsonl resets when the app reboots/redeploys. For investor demos, export this page or move logging to a Google Sheet / Supabase table so notes survive reboots.")
