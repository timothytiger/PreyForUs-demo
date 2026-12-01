import json, os, urllib.request, streamlit as st, pandas as pd
st.set_page_config(page_title="Insight report - reader questions", layout="wide")
st.title("Insight report - reader questions")
st.caption("Anonymised + aggregated. No private transcripts. Human-reviewed before sharing.")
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
    c1,c2,c3=st.columns(3)
    c1.metric("Chats logged", len(df)); c2.metric("Total reader words", int(df["user_words"].sum())); c3.metric("Total character words", int(df["anna_words"].sum()))
    st.caption(f"Source: {source}")
    st.divider()
    a,b=st.columns(2)
    with a:
        st.subheader("By character"); st.bar_chart(df["character"].value_counts())
    with b:
        st.subheader("By chapter"); st.bar_chart(df["chapter"].value_counts().head(15))
    st.divider(); st.subheader("Topics")
    from collections import Counter
    tc=Counter()
    for t in df["topics"]: tc.update(t if isinstance(t, list) else [])
    st.table([{"Topic":k,"Chats":v} for k,v in tc.most_common()])
    st.divider(); st.subheader("Anonymised notes")
    for _,r in df.iloc[::-1].iterrows():
        _topics=r.get("topics",[])
        _topics=", ".join(_topics) if isinstance(_topics, list) else str(_topics)
        with st.expander(f"{str(r.get('ts',''))[:16].replace('T',' ')} - {r.get('character','')} - {_topics} - {r.get('chapter','')}"):
            st.write(f"**Gist:** {r.get('gist','')}")
    st.divider()
    st.download_button("Download insight_notes.jsonl (backup before reboot)", data="\n".join([json.dumps(r) for r in rows]), file_name="insight_notes.jsonl", mime="application/json")
