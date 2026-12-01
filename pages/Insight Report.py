import json, os, urllib.request, streamlit as st, pandas as pd
st.set_page_config(page_title="Insight report - reader questions", layout="wide")
# --- PASSWORD GATE: this page shows FULL transcripts, so it must NOT be public ---
# Set INSIGHT_PASSWORD in Streamlit Secrets (e.g. INSIGHT_PASSWORD = "your-chosen-password")
# Anyone without it sees only this password box - no charts, no questions, no replies.
_INSIGHT_PW = st.secrets.get("INSIGHT_PASSWORD","") if hasattr(st,"secrets") else ""
if _INSIGHT_PW:
    if not st.session_state.get("insight_unlocked"):
        st.title("Insight report - private")
        st.caption("This page shows full reader questions and character replies. Enter the password to view it.")
        _pw = st.text_input("Password", type="password", key="insight_pw")
        if st.button("Unlock report"):
            if _pw == _INSIGHT_PW:
                st.session_state.insight_unlocked = True
                st.rerun()
            else:
                st.error("Wrong password.")
        st.stop()
else:
    st.warning("No INSIGHT_PASSWORD set in Secrets - this report is currently visible to ANYONE with the app URL. Add INSIGHT_PASSWORD to Secrets, then Reboot.")
st.title("Insight report - reader questions")
st.caption("PRIVATE - full transcripts stored for now - full user question + full AI reply. Do NOT share this page. Human-reviewed before sharing anything externally.")
FILE="insight_notes.jsonl"
WEBAPP = st.secrets.get("INSIGHT_WEBAPP_URL","") if hasattr(st,"secrets") else ""
rows=[]
source="local file"
if WEBAPP:
    try:
        with urllib.request.urlopen(WEBAPP+"?action=read", timeout=10) as r:
            data=json.loads(r.read().decode())
            if isinstance(data, list) and data:
                rows=data; source="Google Sheet (permanent)"
    except Exception as e:
        st.caption(f"Sheet read failed ({e}) - showing local file instead.")
if not rows and os.path.exists(FILE):
    for line in open(FILE, encoding="utf-8"):
        line=line.strip()
        if line:
            try: rows.append(json.loads(line))
            except: pass
    source="local file (wipes on reboot)" if rows else source
if WEBAPP:
    st.success(f"Persistence on: {source} - chats from you AND other users are recorded.")
else:
    st.warning("Persistence NOT set up yet: this file lives on Streamlit Cloud and WIPES on every reboot/redeploy. Set INSIGHT_WEBAPP_URL in Secrets to make it survive.")
if not rows:
    st.info("No chats yet. Talk to a character on the Home / Chat pages first.")
else:
    df=pd.DataFrame(rows)
    if "ts" in df.columns and "date" not in df.columns: df=df.rename(columns={"ts":"date"})
    if "gist" in df.columns and "question" not in df.columns: df=df.rename(columns={"gist":"question"})
    c1,c2,c3=st.columns(3)
    c1.metric("Chats logged", len(df)); c2.metric("Total reader words", int(df["user_words"].sum())); c3.metric("Total character words", int(df["anna_words"].sum()))
    st.caption(f"Source: {source}")
    st.divider()
    a,b=st.columns(2)
    with a:
        st.subheader("By character"); st.bar_chart(df["character"].value_counts())
    with b:
        st.subheader("By chapter"); st.bar_chart(df["chapter"].value_counts().head(15))
    if "mode" in df.columns:
        st.subheader("By mode - text vs voice"); st.bar_chart(df["mode"].fillna("text").value_counts())
    st.caption("Full transcripts stored for now - full user question + full AI reply - so you can review exactly what was asked and answered.")
    st.divider(); st.subheader("Topics")
    from collections import Counter
    tc=Counter()
    for t in df["topics"]: tc.update(t if isinstance(t, list) else [])
    st.table([{"Topic":k,"Chats":v} for k,v in tc.most_common()])
    st.divider(); st.subheader("Chats - newest first (private - full text)")
    for _,r in df.iloc[::-1].iterrows():
        _topics=r.get("topics",[])
        _topics=", ".join(_topics) if isinstance(_topics, list) else str(_topics)
        with st.expander(f"{str(r.get('date', r.get('ts','')))[:16].replace('T',' ')} - {r.get('character','')} - {_topics} - {r.get('chapter','')}"):
            st.write(f"**Question:** {r.get('question', r.get('gist',''))}")
            _rt = r.get("reply_text", r.get("reply_gist",""))
            if _rt: st.write(f"**Reply:** {_rt}")
    st.divider()
    st.download_button("Download insight_notes.jsonl (backup before reboot)", data="\n".join([json.dumps(r) for r in rows]), file_name="insight_notes.jsonl", mime="application/json")
