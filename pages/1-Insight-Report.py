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

def horizontal_bars(counter, max_width=100):
    """Readable horizontal bars — no vertical labels, no huge chart. Returns HTML."""
    if not counter:
        return "<p>No data yet.</p>"
    max_val = max(counter.values()) or 1
    rows_html = ""
    for label, val in counter.most_common():
        pct = int(val / max_val * 100)
        rows_html += f"""
        <div style="display:flex;align-items:center;gap:12px;margin:6px 0;font-family:sans-serif;">
          <div style="width:180px;text-align:right;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{label}</div>
          <div style="flex:1;background:#e8e8e8;border-radius:6px;height:22px;overflow:hidden;">
            <div style="width:{pct}%;background:#2b6cb0;height:22px;border-radius:6px;"></div>
          </div>
          <div style="width:36px;font-size:14px;font-weight:600;">{val}</div>
        </div>"""
    return f"<div style='max-width:720px;'>{rows_html}</div>"

rows = load()

if not rows:
    st.info("No chats yet.")
    st.caption("Chats appear here after someone talks to Anna. On Streamlit Cloud, this file resets on reboot — for a permanent investor record, connect a Google Sheet / database.")
else:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Chats logged", len(rows))
    with c2:
        st.metric("Total Anna words", sum(r.get("anna_words", 0) for r in rows))
    with c3:
        st.metric("Total user words", sum(r.get("user_words", 0) for r in rows))

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Topics")
        topic_counts = Counter()
        for r in rows:
            for top in r.get("topics", []):
                topic_counts[top] += 1
        st.markdown(horizontal_bars(topic_counts), unsafe_allow_html=True)
        # Also a plain table for copy/paste into investor deck
        st.caption("Table version")
        st.table([{"Topic": k, "Chats": v} for k, v in topic_counts.most_common()])

    with col_b:
        st.subheader("By chapter")
        chap_counts = Counter(r.get("chapter", "Unknown") for r in rows)
        st.markdown(horizontal_bars(chap_counts), unsafe_allow_html=True)
        st.caption("Table version")
        st.table([{"Chapter": k, "Chats": v} for k, v in chap_counts.most_common()])

    st.divider()
    st.subheader("Anonymised notes — for human review")
    st.caption("Gists only (first 80 chars, emails/links/numbers stripped). No full transcripts are stored.")
    for r in reversed(rows):
        with st.expander(f"{r.get('ts','')[:16].replace('T',' ')}  •  {', '.join(r.get('topics',[]))}  •  {r.get('chapter','')}"):
            st.write(f"**Gist:** {r.get('gist','')}")
            st.write(f"User words: {r.get('user_words',0)} • Anna words: {r.get('anna_words',0)} • Model: {r.get('model','')}")
            st.write(f"Reviewed: {'Yes' if r.get('reviewed') else 'No — needs human review'}")

    st.divider()
    st.caption("Note: Streamlit Cloud's filesystem is ephemeral — insight_notes.jsonl resets when the app reboots/redeploys. For investor demos, export this page or move logging to a Google Sheet / Supabase table so notes survive reboots.")
