
import os, json, re, datetime
import streamlit as st

st.set_page_config(page_title="Prey for Us — Talk to the characters", page_icon="💬", layout="wide")

# --- Mobile-first CSS: 360 / 390 / 430px ---
st.markdown("""<style>
.block-container{max-width:820px;padding-top:1rem;padding-bottom:2rem}
img{border-radius:14px}
.stButton>button{width:100%;border-radius:999px;padding:.6rem 1rem}
@media (max-width:480px){ .block-container{padding-left:.8rem;padding-right:.8rem} h1{font-size:1.7rem!important} }
</style>""", unsafe_allow_html=True)

CHAPTERS = ["Murder on the dance floor","Back of a fag packet","Baby steps","The pilot","Anna & Sebastian","Feeling the burn","The Smiley Girl","The dividends","Willowdene","Batch 1","High Street presence","The silver army","Five cheeses","Occupancy","The stock cupboard","Batch 2 invitation","New neighbours","Coffee break","Summer stay","The volunteer","Comfort credits","The Pasture","Custodian household","Barriers","Discretionary","First refusal","Ledger","Win, win, win","The sister","Basement room B","The useful ones","The funnel","The refurb","Ruby's moving day","Building ranks","The other funnel","Best night of my life","The morning after","Robyn's mum's house","Looping","Chloe's job","Vector","Daniel","Jen and Li","The counter","Tipping point","The other building","Winter warmth","Off the record","Off script","Empty bungalow","Hey AIMEE","Embers","Epilogue: everybody wins"]

def load_bible(fname, fallback):
    try:
        if os.path.exists(fname):
            return open(fname, encoding="utf-8").read()
    except Exception:
        pass
    return fallback

CHARACTERS = {
 "Anna": {"file":"anna.jpg","caption":"Anna Ballard","role":"MP for Tonbridge • Pasture partnerships","tag":"Calm admin. 'It is about choice.'","opener":"Hello. I'm Anna — MP for Tonbridge. I lead Pasture partnerships. Ask me about Pasture, Willowdene, the work.","bible": load_bible("anna-bible.md","Anna, MP for Tonbridge, leads Pasture. Opt-in, consented in life, witnessed like organ donation, NHS pathway.")},
 "Lisa": {"file":"lisa.jpg","caption":"Lisa","role":"Willowdene • Protecting her dad Rob","tag":"Watchful. 'Who signed this?'","opener":"Hi. I'm Lisa. I know Willowdene inside out — the warm room, the forms, the cold nights. Ask me what I've actually seen.","bible": load_bible("lisa-bible.md","Lisa, North Tonbridge, daughter of Rob. Practical, watchful, protective.")},
 "Abi": {"file":"abi.jpg","caption":"Abi","role":"Notebook • Noticing everything","tag":"'I wrote it down.'","opener":"Hi! I'm Abi. I've got my notebook. I notice three things in a new place so it doesn't feel so big. What do you want to ask?","bible": load_bible("abi-bible.md","Abi, young, notebook + glitter pen, notices everything. Keep chat safe, kind, age-appropriate, no adult/graphic detail.")},
 "Sebastian": {"file":"sebastian.jpg","caption":"Sebastian","role":"Runs Humeat • Pasture","tag":"'Believe in it loudly.'","opener":"Hello! Sebastian here — Humeat, Pasture, all of it. Come and see what we're building. It's about community, good food, everybody wins.","bible": load_bible("sebastian-bible.md","Sebastian runs Humeat. Warm, charismatic, believes in Pasture loudly.")},
 "Mick": {"file":"mick.jpg","caption":"Mick","role":"Community Support • Willowdene / Pasture","tag":"'I just know she wasn't cold.'","opener":"Alright? I'm Mick. Door duty, night shifts, sheep watching — I've seen a bit of it all. Ask me anything, I'll tell it straight.","bible": load_bible("mick-bible.md","Mick, Community Support, Willowdene/Pasture, kind, loyal, plain-spoken.")},
}

# --- API / Insight ---
ANTHROPIC_KEY = st.secrets.get("ANTHROPIC_API_KEY","") if hasattr(st,"secrets") else ""
try:
    import anthropic
except Exception:
    anthropic = None

INSIGHT_FILE = "insight_notes.jsonl"
# PERSISTENCE FIX: Streamlit Cloud filesystem is ephemeral - it wipes on every reboot/redeploy.
# That is why Insight report kept saying "No chats yet".
# Fix: if you set INSIGHT_WEBAPP_URL in Secrets (a tiny Google Apps Script that appends to a Google Sheet),
# every chat is ALSO sent there and survives reboots. Local file is still kept as backup.
# Setup (5 mins, free): Google Sheet > Extensions > Apps Script > paste the doPost() snippet in README below > Deploy > Web app > copy URL into Secrets as INSIGHT_WEBAPP_URL
INSIGHT_WEBAPP_URL = st.secrets.get("INSIGHT_WEBAPP_URL","") if hasattr(st,"secrets") else ""

def topics_for(q):
    ql=q.lower(); out=[]
    for kw,label in [("pasture","Pasture"),("willowdene","Willowdene"),("humeat","Humeat"),("comfort","Comfort Credits"),("heating","Heating"),("sheep","Sheep"),("vector","Vector"),("sister","The sister"),("fire","Fire"),("anna","Anna"),("lisa","Lisa"),("abi","Abi"),("sebastian","Sebastian"),("mick","Mick")]:
        if kw in ql: out.append(label)
    return out or ["General"]

def log_insight(character, q, a, chapter, model):
    import urllib.request
    gist = re.sub(r"\S+@\S+|https?://\S+|\d{4,}","", q)[:80]
    row={"ts":datetime.datetime.now().isoformat(timespec="seconds"),"character":character,"chapter":chapter,"topics":topics_for(q),"gist":gist,"user_words":len(q.split()),"anna_words":len(a.split()),"model":model,"reviewed":False}
    try:
        with open(INSIGHT_FILE,"a",encoding="utf-8") as f: f.write(json.dumps(row)+"\n")
    except Exception: pass
    if INSIGHT_WEBAPP_URL:
        try:
            req=urllib.request.Request(INSIGHT_WEBAPP_URL, data=json.dumps(row).encode(), headers={"Content-Type":"application/json"})
            urllib.request.urlopen(req, timeout=5)
        except Exception: pass
    return row

def ask_character(name, history, chapter):
    if not anthropic or not ANTHROPIC_KEY:
        return "Add ANTHROPIC_API_KEY to Streamlit Secrets to enable chat.", "none"
    ch=CHARACTERS[name]
    system=f"""You are {name} from 'Prey for Us'. Speak in first person, in character, from YOUR world.
CHARACTER BIBLE:\n{ch['bible']}\n
KNOWLEDGE LIMIT: You only know up to '{chapter}'. You do NOT know anything from later chapters after that. If asked about later events, say you don't know yet, in character. Do not invent later plot. Do not leak later chapters.
BOUNDARIES: No medical/legal advice - give care prompt + signpost. No graphic/gore detail - flowchart level only. No death as persuasion. Never say 'As an AI...'. Never share other readers' conversations. For Abi: keep everything safe, kind, age-appropriate, no adult/sexual/graphic content, deflect adult topics gently.
Ask ONE gentle follow-up at the end, in character."""
    client=anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    msgs=[{"role":"user" if r=="user" else "assistant","content":t} for r,t in history[-12:]]
    # model fallback
    for m in ["claude-sonnet-4-5","claude-sonnet-4-20250514","claude-3-5-sonnet-20241022"]:
        try:
            resp=client.messages.create(model=m,max_tokens=600,system=system,messages=msgs)
            txt="".join([b.text for b in resp.content if getattr(b,"type","")=="text"])
            return txt, m
        except Exception as e:
            last=str(e); continue
    return f"Error: {last}", "none"

# --- State ---
if "page" not in st.session_state: st.session_state.page="home"
if "character" not in st.session_state: st.session_state.character="Anna"
if "accepted" not in st.session_state: st.session_state.accepted=False
if "histories" not in st.session_state: st.session_state.histories={k:[] for k in CHARACTERS}
if "chapter" not in st.session_state: st.session_state.chapter="The sister"

# --- Sidebar: always visible navigation + chapter ---
with st.sidebar:
    st.markdown("### Prey for Us")
    st.caption("Interactive character demo")
    if st.button("🏠 Home — all characters", use_container_width=True):
        st.session_state.page="home"; st.rerun()
    st.divider()
    st.markdown("### 📖 I've read up to...")
    st.session_state.chapter=st.selectbox("Chapter", options=CHAPTERS, index=CHAPTERS.index(st.session_state.chapter), label_visibility="collapsed")
    st.caption("Characters only know up to this chapter.")
    st.divider()
    st.markdown("### 💬 Talk to...")
    for name in CHARACTERS:
        if st.button(f"{name} — {CHARACTERS[name]['role'].split('•')[0].strip()}", key=f"nav_{name}", use_container_width=True):
            st.session_state.character=name; st.session_state.page="chat"; st.rerun()
    st.divider()
    st.caption("Insight report is in the left nav → Insight report. It no longer wipes if INSIGHT_WEBAPP_URL is set in Secrets (see App.py comment).")

# --- HOME ---
if st.session_state.page=="home":
    st.title("Talk to the characters")
    st.caption("Prey for Us — interactive character demo • Pick someone. Ask them anything. Switch anytime.")
    if os.path.exists("group.jpg"):
        st.image("group.jpg", use_container_width=True)
        st.caption("Tonbridge Old Ballroom — the pilot. Left to right: Anna, Lisa, Sebastian, Abi, Mick.")
    st.markdown("### Who do you want to talk to?")
    st.caption("Each character has their own bible from the book — their own memory, voice, and what they will / won't say.")
    cols=st.columns(2)
    for i,(name,ch) in enumerate(CHARACTERS.items()):
        with cols[i%2]:
            with st.container(border=True):
                if os.path.exists(ch["file"]): st.image(ch["file"], use_container_width=True)
                st.markdown(f"**{name}** — {ch['caption']}")
                st.caption(ch["role"])
                st.write(ch["tag"])
                if st.button(f"Talk to {name} →", key=f"home_{name}", use_container_width=True):
                    st.session_state.character=name; st.session_state.page="chat"; st.rerun()
    st.divider()
    st.markdown("### How it works")
    st.write("1. Pick a character above.  2. Pick how far you've read (sidebar, default: The sister).  3. Chat. Switch characters in the sidebar — your chats are kept separately.  4. Tick the terms box in Chat to start.")
    st.info("For investors: this is a prototype for talking to characters from the book. The Insight report collates anonymised reader questions — what people ask, which character, which chapter — no transcripts.")

# --- CHAT ---
else:
    name=st.session_state.character; ch=CHARACTERS[name]
    c1,c2=st.columns([1,4])
    with c1:
        if os.path.exists(ch["file"]): st.image(ch["file"], width=90)
    with c2:
        st.title(f"Talk to {name}")
        st.caption(f"{ch['caption']} • {ch['role']} • Up to: {st.session_state.chapter}")
    # Switcher in chat room
    st.markdown("**Switch character:**")
    sw_cols=st.columns(5)
    for i,n in enumerate(CHARACTERS):
        with sw_cols[i]:
            if st.button(n, key=f"sw_{n}", use_container_width=True, type="primary" if n==name else "secondary"):
                st.session_state.character=n; st.rerun()
    if not st.session_state.accepted:
        with st.container(border=True):
            st.markdown("### 👋 Hi — this is a demo")
            st.write("This is a demo for Prey for Us. Characters answer in character, up to the chapter you've read. Don't share passwords or sensitive personal info.")
            acc=st.checkbox("I understand this is a demo and I accept the terms", value=False)
            if st.button("Start chatting →", type="primary", disabled=not acc):
                st.session_state.accepted=True; st.rerun()
        st.stop()
    st.caption(ch["opener"])
    hist=st.session_state.histories[name]
    for role,txt in hist:
        with st.chat_message(role, avatar="👤" if role=="user" else "💬"):
            st.markdown(txt)
    prompt=st.chat_input(f"Ask {name} something...")
    if prompt:
        hist.append(("user",prompt))
        with st.chat_message("user", avatar="👤"): st.markdown(prompt)
        with st.chat_message("assistant", avatar="💬"):
            with st.spinner(f"{name} is thinking..."):
                reply, model=ask_character(name, hist, st.session_state.chapter)
                st.markdown(reply)
        hist.append(("assistant",reply))
        log_insight(name, prompt, reply, st.session_state.chapter, model)
    if st.button("🗑️ Clear this character's chat"):
        st.session_state.histories[name]=[]; st.rerun()
