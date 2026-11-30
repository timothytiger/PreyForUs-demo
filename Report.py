# pages/report.py — Insight Report — anonymised, aggregated
import streamlit as st, csv, collections
st.title("Insight Report — Anna chats")
st.caption("Anonymised + aggregated. No private transcripts. Human-reviewed before sharing.")
try:
    rows = list(csv.reader(open("questions.csv")))
except Exception:
    st.write("No chats yet."); st.stop()
st.metric("Total questions logged", len(rows))
st.metric("Unique days (approx. sessions)", len(set(r[0][:10] for r in rows)))
qs = collections.Counter([" ".join(r[2].split()[:5]) for r in rows])
st.subheader("Top question openings")
st.bar_chart(dict(qs.most_common(10)))
def bucket(q):
    q=q.lower()
    if "alan" in q: return "Alan / what Alan knows"
    if "brian" in q or "coerc" in q: return "Brian / coercion"
    if "sebastian" in q: return "Sebastian"
    if "shane" in q: return "Shane"
    if "pasture" in q or "humeat" in q: return "Pasture / Humeat"
    return "Other"
st.subheader("What they asked about")
st.bar_chart(dict(collections.Counter([bucket(r[2]) for r in rows])))
st.subheader("Chapter progress of readers")
st.bar_chart(dict(collections.Counter([r[1] for r in rows])))
st.caption("Next step in full product: human reviews this report, checks anonymisation, then it goes to the author. No raw chat is ever shared.")
