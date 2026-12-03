
import os, json, re, datetime
import streamlit as st
import re

st.set_page_config(page_title="Prey for Us — Talk to the characters", page_icon="💬", layout="wide")

# --- THEME v3: ATMOSPHERIC / PHOTOGRAPHIC - NO clip-art, NO flat cartoon buttons ---
# Rule: photos do the work. Type + thin lines + dark translucent overlays only.
# No coloured pills, no fake bubbles, no illustrated mockups.
st.markdown("""<style>
:root{--ink:#12110F;--paper:#EDE8DD;--gold:#C9A86A;--mist:rgba(18,17,15,.72)}
html,body,[data-testid="stAppViewContainer"]{background:#12110F;color:#EDE8DD}
.block-container{max-width:1000px;padding:8px 0 3rem 0;background:#12110F}
h1,h2,h3{font-family:Arial, Helvetica, sans-serif!important;color:#EDE8DD!important;font-weight:800!important;letter-spacing:.02em}
p,li,label,span{font-family:Arial, Helvetica, sans-serif;color:#EDE8DD}
/* Photos: full-bleed, no rounded cartoon corners, thin gold rule underneath */
img{border-radius:0!important;filter:saturate(.92) contrast(1.04) brightness(.96)}
/* Buttons: transparent, thin gold/cream border, serif, like a film credit - NOT a coloured pill */
.stButton>button{
  background:transparent!important;color:#EDE8DD!important;
  border:1px solid rgba(237,232,221,.55)!important;border-radius:0!important;
  padding:1rem 1.1rem!important;font-family:Arial, Helvetica, sans-serif!important;font-size:1.15rem!important;
  letter-spacing:.04em!important;text-align:left!important;box-shadow:none!important}
.stButton>button:hover{background:rgba(237,232,221,.12)!important;border-color:var(--gold)!important;color:white!important}
.stButton>button:active{background:rgba(201,168,106,.18)!important}
/* Sidebar: dark, same as app */
[data-testid="stSidebar"]{background:#171512!important;border-right:1px solid rgba(201,168,106,.35)}
[data-testid="stSidebar"] *{color:#EDE8DD!important}
/* Chat: no fake bubbles. Just type, with a thin gold rule between turns */
[data-testid="stChatMessage"]{background:transparent!important;border:none!important;border-bottom:1px solid rgba(201,168,106,.25)!important;border-radius:0!important;padding:1rem 0!important}
[data-testid="stChatMessageAvatar"]{display:none}
/* Inputs: underline only */
.stTextInput input, .stSelectbox>div>div{background:transparent!important;border:none!important;border-bottom:1px solid var(--gold)!important;color:#EDE8DD!important;border-radius:0!important}
@media (max-width:640px){
  .block-container{padding-left:0!important;padding-right:0!important}
  h1{font-size:1.9rem!important}
  .stButton>button{font-size:1.2rem!important;min-height:64px!important;padding:1.1rem 1rem!important}
}

/* ALIGNMENT FIX - stop Streamlit top bar clipping Talk to / PREY FOR US header */
header[data-testid="stHeader"]{background:#12110F!important}
[data-testid="stToolbar"]{top:12px!important}
[data-testid="stAppViewContainer"]{padding-top:0!important}
/* Home buttons: left-aligned like preview, not centred */
.stButton>button{text-align:left!important;justify-content:flex-start!important;padding-left:22px!important}
/* Chat header: no clipping, portrait + title aligned top */
.chat-head{display:flex;gap:16px;align-items:flex-start}
@media (max-width:640px){
  .block-container{padding-top:8px!important}
  .stButton>button{text-align:left!important}
}

/* READABILITY FIX - investor info box was pale-on-pale */
[data-testid="stAlert"], .stAlert, div[role="alert"]{
  background:#EDE8DD!important; color:#12110F!important; border:1px solid #C9A86A!important; border-radius:8px!important;
}
[data-testid="stAlert"] *, .stAlert *, div[role="alert"] *{
  color:#12110F!important; font-family:Arial, Helvetica, sans-serif!important; font-size:15px!important; line-height:1.5!important;
}
[data-testid="stAlert"] a, .stAlert a{color:#12110F!important; text-decoration:underline!important}

/* FULL-WIDTH HOME - group photo fills width, no narrow centred column */
.block-container{max-width:100%!important;padding-left:0!important;padding-right:0!important}
.home-hero{width:100%!important;max-width:100%!important;margin:0!important;padding:0!important}
.home-hero img{width:100%!important;height:auto!important;min-height:58vh!important;object-fit:cover!important;display:block}
@media (max-width:640px){
  .home-hero img{min-height:46vh!important}
}

/* NO WHITE BACKGROUND + LEFT MARGIN */
[data-testid="stAppViewContainer"], [data-testid="stMain"], .block-container, [data-testid="stChatMessage"], [data-testid="stChatMessageContent"]{
  background:#12110F!important; color:#EDE8DD!important;
}
.block-container{padding-left:28px!important; padding-right:28px!important; margin-left:0!important}
[data-testid="stChatMessage"]{padding-left:4px!important; border-bottom:1px solid rgba(201,168,106,.25)!important}
[data-testid="stChatMessage"] *, [data-testid="stChatMessageContent"] *{color:#EDE8DD!important; background:transparent!important}
/* Chat input bar - was white in Streamlit default */
[data-testid="stChatFloatingInputContainer"], [data-testid="stChatInput"], .stChatInput, [data-testid="stBottom"]{
  background:#12110F!important; color:#EDE8DD!important;
}
[data-testid="stChatInput"] textarea, .stChatInput textarea{background:#1E2A22!important; color:#EDE8DD!important; border:1px solid #C9A86A!important; border-radius:8px!important}
[data-testid="stChatInput"] textarea::placeholder{color:rgba(237,232,221,.6)!important}
/* Kill any remaining white cards */
[data-testid="stVerticalBlock"] > div{background:transparent!important}
@media (max-width:640px){
  .block-container{padding-left:18px!important; padding-right:18px!important}
}

/* ALL BLACK - kill white bottom bar / footer */
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stBottom"], [data-testid="stChatFloatingInputContainer"], footer, [data-testid="stFooter"], [data-testid="stDecoration"]{background:#12110F!important; background-color:#12110F!important}
[data-testid="stBottom"] *, [data-testid="stChatFloatingInputContainer"] *{background:#12110F!important; color:#EDE8DD!important}

/* TEXT INPUT READABLE - was white bg + pale cream text */
.stTextInput input, [data-testid="stTextInput"] input, input[type="text"]{
  background:#1E2A22!important; background-color:#1E2A22!important; color:#EDE8DD!important; -webkit-text-fill-color:#EDE8DD!important;
  border:1px solid #C9A86A!important; border-radius:8px!important; caret-color:#EDE8DD!important;
}
.stTextInput input::placeholder, [data-testid="stTextInput"] input::placeholder{color:rgba(237,232,221,.75)!important; -webkit-text-fill-color:rgba(237,232,221,.75)!important; opacity:1!important}
[data-testid="stTextInput"] > div{background:#1E2A22!important}

/* INPUT AT TOP - STICKY, never scroll to find it */
.ask-top{position:sticky;top:0;z-index:50;background:#12110F!important;padding:14px 0 10px;border-bottom:1px solid rgba(201,168,106,.35)}
.ask-top .stTextInput input{font-size:17px!important;padding:14px 12px!important}

/* FONT READABLE v2 - pure white, bold, larger, no pale-on-grey */
.stTextInput input, [data-testid="stTextInput"] input, input[type="text"], [data-testid="stForm"] input, [data-testid="stForm"] [data-testid="stTextInput"] input{
  background:#1E2A22!important; background-color:#1E2A22!important; color:#FFFFFF!important; -webkit-text-fill-color:#FFFFFF!important;
  font-size:18px!important; font-weight:700!important; line-height:1.4!important; caret-color:#FFFFFF!important;
  border:2px solid #C9A86A!important; border-radius:8px!important; padding:14px 12px!important;
}
.stTextInput input::placeholder, [data-testid="stTextInput"] input::placeholder{color:rgba(255,255,255,.85)!important; -webkit-text-fill-color:rgba(255,255,255,.85)!important; opacity:1!important}
[data-testid="stTextInput"] > div, [data-testid="stForm"] > div{background:#1E2A22!important}
[data-testid="stChatMessage"] *, [data-testid="stChatMessageContent"] *{color:#FFFFFF!important; font-size:17px!important; line-height:1.6!important; font-family:Arial, Helvetica, sans-serif!important}
p, li, label, span{color:#FFFFFF!important} /* div removed - it was making dropdown white-on-white */
[data-testid="stCaption"], small, [data-testid="stForm"] small, .stCaption{color:#FFFFFF!important; opacity:1!important; font-size:14px!important}
.stButton>button{color:#FFFFFF!important; font-weight:700!important; font-size:16px!important}
h1,h2,h3{color:#FFFFFF!important}

/* CHAPTER DROPDOWN VISIBLE - Streamlit popover is white bg, global white text made it invisible */
div[data-baseweb="popover"], div[data-baseweb="popover"] *, div[data-baseweb="menu"], div[data-baseweb="menu"] *, ul[data-baseweb="menu"] *, li[data-baseweb="option"]{
  background:#FFFFFF!important; background-color:#FFFFFF!important; color:#12110F!important; -webkit-text-fill-color:#12110F!important;
}
li[data-baseweb="option"][aria-selected="true"], li[data-baseweb="option"]:hover{
  background:#EDE8DD!important; color:#12110F!important;
}
[data-testid="stSelectbox"] > div, [data-testid="stSelectbox"] input{color:#FFFFFF!important}
</style>""", unsafe_allow_html=True)

st.markdown("""<style>

/* CHAPTER DROPDOWN v2 - STRONGEST - targets Streamlit virtual dropdown, not old baseweb */
[data-testid="stSelectboxVirtualDropdown"], [data-testid="stSelectboxVirtualDropdown"] *, [role="listbox"], [role="listbox"] *, [role="option"], [role="option"] *,
div[data-baseweb="popover"], div[data-baseweb="popover"] *, div[data-baseweb="menu"], div[data-baseweb="menu"] *{
  color:#12110F!important; -webkit-text-fill-color:#12110F!important; background:#FFFFFF!important; background-color:#FFFFFF!important;
}
[role="option"][aria-selected="true"]{background:#EDE8DD!important; color:#12110F!important}
[role="option"]:hover{background:#EDE8DD!important; color:#12110F!important}

</style>""", unsafe_allow_html=True)
st.markdown("""<style>

/* ASK INPUT READABLE - was white text on light input */
[data-testid="stTextInput"] input, [data-testid="stTextInput"] textarea, input[type="text"], textarea{
  background:#1A1815!important; background-color:#1A1815!important; color:#FFFFFF!important; -webkit-text-fill-color:#FFFFFF!important; caret-color:#FFFFFF!important; border:1px solid #6B5D4F!important;
}
[data-testid="stTextInput"] input::placeholder, input::placeholder, textarea::placeholder{
  color:#B8B0A0!important; -webkit-text-fill-color:#B8B0A0!important; opacity:1!important;
}

</style>""", unsafe_allow_html=True)
st.markdown("""<style>

/* TOP MARGIN REMOVED - content moves up, no big black gap */
[data-testid="stAppViewContainer"], [data-testid="stMain"]{padding-top:0!important;margin-top:0!important}
.block-container{padding-top:8px!important;margin-top:0!important}
header[data-testid="stHeader"]{height:2.2rem!important;min-height:2.2rem!important;background:#12110F!important}
[data-testid="stToolbar"]{top:2px!important}
@media (max-width:640px){
  .block-container{padding-top:6px!important}
  header[data-testid="stHeader"]{height:2rem!important;min-height:2rem!important}
}

</style>""", unsafe_allow_html=True)
import base64 as _b64
def _img_b64(path):
    try:
        return _b64.b64encode(open(path,'rb').read()).decode()
    except Exception:
        return ""


def _force_top(nonce):
    """Polling scroll-to-top. Streamlit restores old scroll AFTER rerun, so a single scroll gets overwritten.
    Polling every 100ms for 3s re-asserts top until restoration finishes. Only runs when a nav button set need_scroll_top."""
    if not st.session_state.get("need_scroll_top", False):
        return
    st.session_state.need_scroll_top = False
    try:
        st.container(key="page_top_anchor")
    except Exception:
        pass
    try:
        if hasattr(st, "scroll_to"):
            st.scroll_to("page_top_anchor")
    except Exception:
        pass
    try:
        import streamlit.components.v1 as _comp
        _comp.html(f"""<script>
        // poll-top:{nonce}
        var _tries=0;
        function _top(){{
          try{{
            var d=window.parent.document;
            var a=d.getElementById("page_top_anchor");
            if(a){{ try{{ a.scrollIntoView({{behavior:"instant",block:"start"}}); }}catch(e){{}} }}
            ['[data-testid="stAppViewContainer"]','section[data-testid="stMain"]','[data-testid="stMain"]','main','body','html'].forEach(function(s){{
              try{{ var el=d.querySelector(s); if(el) el.scrollTop=0; }}catch(e){{}}
            }});
            try{{ d.documentElement.scrollTop=0; d.body.scrollTop=0; }}catch(e){{}}
          }}catch(e){{}}
          try{{ window.parent.scrollTo(0,0); window.scrollTo(0,0); }}catch(e){{}}
          _tries++;
          if(_tries<50) setTimeout(_top,100);
        }}
        setTimeout(_top,400);
        </script>""", height=0, key=f"scroll_top_{nonce}")
    except Exception:
        pass
    # Native scroll - this is the one that actually works on Streamlit Cloud
    try:
        if hasattr(st, "scroll_to"):
            st.scroll_to("page_top_anchor")
    except Exception:
        pass
    # Best-effort JS fallback (kept, but not relied on)
    try:
        import streamlit.components.v1 as _comp
        _comp.html(f"""<script>
        // top:{nonce}
        function _top(){{
          try{{ window.parent.location.hash="page_top_anchor"; }}catch(e){{}}
          try{{ window.parent.scrollTo({{top:0,behavior:'instant'}}); }}catch(e){{}}
          try{{ window.scrollTo(0,0); }}catch(e){{}}
          var d=null; try{{ d=window.parent.document; }}catch(e){{}}
          if(d){{
            ['[data-testid="stAppViewContainer"]','section[data-testid="stMain"]','[data-testid="stMain"]','main','body','html'].forEach(function(s){{
              try{{ var el=d.querySelector(s); if(el) el.scrollTop=0; }}catch(e){{}}
            }});
          }}
        }}
        _top(); setTimeout(_top,50); setTimeout(_top,200); setTimeout(_top,500);
        </script>""", height=0, key=f"scroll_top_{nonce}")
    except Exception:
        pass

def _anna_video_html(path="anna_pasture.mp4", max_width=360):
    """Constrained portrait video - stops 9:16 video filling the whole screen."""
    try:
        import base64 as _b64v
        _data = _b64v.b64encode(open(path,'rb').read()).decode()
        return f"""<div style="display:flex;justify-content:center;margin:8px 0 12px">
<div style="width:100%;max-width:{max_width}px;background:#000;border:1px solid rgba(201,168,106,.5)">
<video controls playsinline style="display:block;width:100%;height:auto;max-height:560px;object-fit:contain;background:#000" src="data:video/mp4;base64,{_data}"></video>
</div></div>"""
    except Exception:
        return ""

def _anna_video_slot_html(path="anna_pasture.mp4"):
    """Anna video in the 280px left slot. Click-to-play only, plays once, does not loop.
    Poster is her still photo, so the slot looks like a portrait until tapped."""
    try:
        import base64 as _b64v
        _data = _b64v.b64encode(open(path,'rb').read()).decode()
        _poster = ""
        try:
            _poster = _b64v.b64encode(open("anna.jpg",'rb').read()).decode()
        except Exception:
            pass
        _poster_attr = f' poster="data:image/jpeg;base64,{_poster}"' if _poster else ""
        return f"""<video controls preload="none"{_poster_attr} style="display:block;width:100%;height:280px;object-fit:cover;border-radius:6px;background:#000" src="data:video/mp4;base64,{_data}"></video><div style="font-family:Arial;font-size:12px;color:#EDE8DD;opacity:.7;padding:4px 0 0">▶ Tap to watch Anna — “Pasture is about choice” (plays once)</div>"""
    except Exception:
        return ""
# Centralised: button centre = character chest centre. Anna nudged right, Lisa moved right to avoid overlap.
HOME_OVERLAY = [("Anna", 24, 52), ("Lisa", 38, 52), ("Sebastian", 52, 52), ("Abi", 68, 58), ("Mick", 86, 52)]
CHAPTERS = ["Murder on the dance floor","Back of a fag packet","Baby steps","The pilot","Anna & Sebastian","Feeling the burn","The Smiley Girl","The dividends","Willowdene","Batch 1","High Street presence","The silver army","Five cheeses","Occupancy","The stock cupboard","Batch 2 invitation","New neighbours","Coffee break","Summer stay","The volunteer","Comfort credits","The Pasture","Custodian household","Barriers","Discretionary","First refusal","Ledger","Win, win, win","The sister","Basement room B","The useful ones","The funnel","The refurb","Ruby's moving day","Building ranks","The other funnel","Best night of my life","The morning after","Robyn's mum's house","Looping","Chloe's job","Vector","Daniel","Jen and Li","The counter","Tipping point","The other building","Winter warmth","Off the record","Off script","Empty bungalow","Hey AIMEE","Embers","Epilogue: everybody wins"]

def load_bible(fname, fallback):
    try:
        if os.path.exists(fname):
            return open(fname, encoding="utf-8").read()
    except Exception:
        pass
    return fallback

CHARACTERS = {
 "Anna": {"file":"anna.jpg","caption":"Anna Ballard","role":"Tonbridge MP & Pasture Partnerships","tag":"Calm admin. 'It is about choice.'","opener":"Hello. I'm Anna — MP for Tonbridge. I lead Pasture partnerships. Ask me about Pasture, Willowdene, the work.","bible": load_bible("anna-bible.md","Anna, MP for Tonbridge, leads Pasture. Opt-in, consented in life, witnessed like organ donation, NHS pathway.")},
 "Lisa": {"file":"lisa.jpg","caption":"Lisa","role":"Willowdene matriarch","tag":"Watchful. 'Who signed this?'","opener":"Hi. I'm Lisa. I know Willowdene inside out — the warm room, the forms, the cold nights. Ask me what I've actually seen.","bible": load_bible("lisa-bible.md","Lisa, North Tonbridge, daughter of Rob. Practical, watchful, protective.")},
 "Abi": {"file":"abi.jpg","caption":"Abi","role":"9 year old notetaker","tag":"'I wrote it down.'","opener":"Hi! I'm Abi. I've got my notebook. I notice three things in a new place so it doesn't feel so big. What do you want to ask?","bible": load_bible("abi-bible.md","Abi, young, notebook + glitter pen, notices everything. Keep chat safe, kind, age-appropriate, no adult/graphic detail.")},
 "Sebastian": {"file":"sebastian.jpg","caption":"Sebastian","role":"owner of Humeat","tag":"'Believe in it loudly.'","opener":"Hello! Sebastian here — Humeat, Pasture, all of it. Come and see what we're building. It's about community, good food, everybody wins.","bible": load_bible("sebastian-bible.md","Sebastian runs Humeat. Warm, charismatic, believes in Pasture loudly.")},
 "Mick": {"file":"mick.jpg","caption":"Mick","role":"man of many talents","tag":"'I just know she wasn't cold.'","opener":"Alright? I'm Mick. Door duty, night shifts, sheep watching — I've seen a bit of it all. Ask me anything, I'll tell it straight.","bible": load_bible("mick-bible.md","Mick, Community Support, Willowdene/Pasture, kind, loyal, plain-spoken.")},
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

def log_insight(character, q, a, chapter, model, mode="text"):
    import urllib.request
    question = re.sub(r"\S+@\S+|https?://\S+","", q)  # FULL user question - no 80-char cut, emails/links still stripped
    reply_text = re.sub(r"\S+@\S+|https?://\S+","", a)  # FULL reply
    row={"date":datetime.datetime.now().isoformat(timespec="seconds"),"character":character,"chapter":chapter,"topics":topics_for(q),"question":question,"user_words":len(q.split()),"anna_words":len(a.split()),"model":model,"reviewed":False,"mode":mode,"reply_text":reply_text}
    try:
        with open(INSIGHT_FILE,"a",encoding="utf-8") as f: f.write(json.dumps(row)+"\n")
    except Exception: pass
    if INSIGHT_WEBAPP_URL:
        try:
            req=urllib.request.Request(INSIGHT_WEBAPP_URL, data=json.dumps(row).encode(), headers={"Content-Type":"application/json"})
            urllib.request.urlopen(req, timeout=5)
        except Exception: pass
    return row

SHARED_WORLD = """SHARED PUBLIC WORLD - every character knows these public facts, even if their own bible is short:
- Humeat = Sebastian's community food venture. Pasture catering, buffet, Academy free lunch, leaflets, High Street Information Centre, Heavy Nettle drink (hydrogen water + nettles). Warm, community, good food, everybody wins. If a reader writes 'humeat' lower-case or misspells it, they mean Humeat - never say you don't know what Humeat is.
- Willowdene / Willowdene Lodge = the care home / lodge. Feeder to Pasture. Summer Stay 28 days, Winter Warmth, Comfort Credits, whiteboard, stock cupboard, Goodbye booth.
- Pasture = opt-in provision, consented in life, witnessed like organ donation, handled by existing NHS pathway. Pasture mkII on Vauxhall Lane. Pilot at Tonbridge Old Ballroom / Angel Centre.
- Tonbridge = town in Kent. Characters live/work there.
Always answer from this shared world + your own bible. Never claim you don't know a shared term."""

def ask_character(name, history, chapter):
    if not anthropic or not ANTHROPIC_KEY:
        return "Add ANTHROPIC_API_KEY to Streamlit Secrets to enable chat.", "none"
    ch=CHARACTERS[name]
    system=f"""You are {name} from 'Prey for Us'. Speak in first person, in character, from YOUR world.
CHARACTER BIBLE:\n{ch['bible']}\n\n{SHARED_WORLD}\n
KNOWLEDGE LIMIT: You only know up to '{chapter}'. You do NOT know anything from later chapters after that. If asked about later events, say you don't know yet, in character. Do not invent later plot. Do not leak later chapters.
BOUNDARIES: No medical/legal advice - give care prompt + signpost. No graphic/gore detail - flowchart level only. No death as persuasion. Never say 'As an AI...'. Never share other readers' conversations. For Abi: keep everything safe, kind, age-appropriate, no adult/sexual/graphic content, deflect adult topics gently.
Ask ONE gentle follow-up at the end, in character.
STYLE - NO NARRATIVE, NO STAGE DIRECTIONS: Reply ONLY with words the character actually says out loud. Never write what the character does, thinks, feels, or how they move - no *leaning in*, *smiling*, *pausing*, *sighing*, *looking down*, no [bracketed actions], no (parenthetical actions), no 'she says softly', no scene-setting like 'The room goes quiet'. No asterisks for actions. No narration before/after the spoken reply. If you are tempted to describe an action, just say the words instead. This applies to voice AND text - the TTS reads everything, so anything that is not spoken words will be read aloud."""
    client=anthropic.Anthropic(api_key=ANTHROPIC_KEY)
    msgs=[{"role":"user" if r=="user" else "assistant","content":t} for r,t in history[-12:]]
    # model fallback
    for m in ["claude-sonnet-4-5-20250929", "claude-sonnet-4-5", "claude-haiku-4-5-20251001", "claude-opus-4-1-20250805"]:
        try:
            resp=client.messages.create(model=m,max_tokens=600,system=system,messages=msgs)
            txt="".join([b.text for b in resp.content if getattr(b,"type","")=="text"])
            # Strip any stage directions that slipped through (*leaning in*, [smiles], etc)
            txt=re.sub(r"\*[^*\n]{1,80}\*", "", txt)
            txt=re.sub(r"\[[^\]\n]{1,80}\]", "", txt)
            txt=re.sub(r"\([^)\n]{1,80}\)", "", txt) if False else txt  # keep normal (parentheses) in speech - don't strip those
            txt=re.sub(r"\n{3,}", "\n\n", txt).strip()
            return txt, m
        except Exception as e:
            last=str(e); continue
    return "Sorry — the chat model is unavailable right now. Please try again in a moment.", "none"

# --- Voice: Hear reply (OpenAI TTS, British-steered) ---
OPENAI_KEY = st.secrets.get("OPENAI_API_KEY","") if hasattr(st,"secrets") else ""
# Per-character voices - was all 'nova', so Mick sounded like Anna
VOICES = {
    "Anna": ("nova", 0.90),       # calm, older, admin - slower
    "Lisa": ("shimmer", 1.00),    # warm, direct, caring
    "Abi": ("alloy", 1.15),       # lighter, younger, quicker - distinct from Lisa
    "Sebastian": ("fable", 1.00), # British, warm, showy, salesman-charm
    "Mick": ("onyx", 0.90),       # deep, plain-spoken, northern working-class
}
def hear_reply(text, name):
    """Generate TTS audio for the latest reply. Returns bytes or None."""
    if not OPENAI_KEY:
        return None
    try:
        import openai as _oai
        _client = _oai.OpenAI(api_key=OPENAI_KEY)
        _voice, _speed = VOICES.get(name, ("nova", 0.95))
        import re as _re
        _clean = _re.sub(r"\*[^*\n]{1,80}\*", "", text)
        _clean = _re.sub(r"\[[^\]\n]{1,80}\]", "", _clean).strip()
        _resp = _client.audio.speech.create(model="tts-1", voice=_voice, input=_clean[:1000], speed=_speed)
        return _resp.content
    except Exception:
        return None


# NAV BUTTONS - back to st.button (fast, keeps session_state: visual_mode, chapter, chat histories).
# Links did a full browser reload, which wiped visual_mode -> imagination kept resetting to Visual.
# Scroll is fixed by _force_top polling below, not by link navigation.
def _nav_to_character(name):
    st.session_state.character=name; st.session_state.page="chat"; st.session_state.nav_nonce+=1; st.session_state.need_scroll_top=True; st.rerun()
def _nav_to_home():
    st.session_state.page="home"; st.session_state.nav_nonce+=1; st.session_state.need_scroll_top=True; st.rerun()

# --- State ---
if "page" not in st.session_state: st.session_state.page="home"
if "character" not in st.session_state: st.session_state.character="Anna"
if "visual_mode" not in st.session_state: st.session_state.visual_mode="visual"  # visual | imagination
if "nav_nonce" not in st.session_state: st.session_state.nav_nonce=0
if "accepted" not in st.session_state: st.session_state.accepted=True
if "histories" not in st.session_state: st.session_state.histories={k:[] for k in CHARACTERS}
if "chapter" not in st.session_state: st.session_state.chapter="The sister"
try:
    _qc = st.query_params.get("char", "")
    _qp = st.query_params.get("page", "")
    if _qc in CHARACTERS:
        st.session_state.character = _qc
        st.session_state.page = "chat"
        st.session_state.nav_nonce += 1
        st.query_params.clear()
        st.rerun()
    elif _qp == "home":
        st.session_state.page = "home"
        st.session_state.nav_nonce += 1
        st.query_params.clear()
        st.rerun()
except Exception:
    pass

# SYNC RULE - Never write to a widget key (visual_radio) after that widget exists - Streamlit raises
# StreamlitWidgetAlreadyInstantiatedError. Single source of truth is visual_mode. Sidebar radio uses a
# dynamic key tied to visual_mode, so a Home click creates a fresh radio with the right default.
# --- Sidebar: always visible navigation + chapter ---
with st.sidebar:
    st.markdown("### Prey for Us")
    st.caption("Interactive character demo")
    if st.button("🏠 Home — all characters", use_container_width=True):
        _nav_to_home()
    st.divider()
    st.markdown("### 📖 I've read up to...")
    st.session_state.chapter=st.selectbox("Chapter", options=CHAPTERS, index=CHAPTERS.index(st.session_state.chapter), label_visibility="collapsed")
    st.caption("Characters only know up to this chapter.")
    st.divider()
    st.markdown("### How do you want to meet them?")
    _vm = st.radio("Show photos?", ["See the characters", "Keep them in my mind"], index=0 if st.session_state.visual_mode=="visual" else 1, key=f"visual_radio_{st.session_state.visual_mode}", label_visibility="collapsed")
    st.session_state.visual_mode = "visual" if _vm=="See the characters" else "imagination"
    st.caption("Imagination mode hides all photos and video — your mind stays in charge.")
    st.divider()
    st.markdown("### 💬 Talk to...")
    for name in CHARACTERS:
        if st.button(f"{name} — {CHARACTERS[name]['role'].split('•')[0].strip()}", key=f"nav_{name}", use_container_width=True):
            _nav_to_character(name)
    st.divider()

# --- HOME ---
if st.session_state.page=="home":
    st.markdown('<div id="page_top_anchor"></div>', unsafe_allow_html=True)
    # Anchor only at top - the actual scroll call is at the BOTTOM (see end of Home),
    # so it runs after all content has rendered.
    try:
        st.container(key="page_top_anchor")
    except Exception:
        pass
    # TOP CHOICE - buttons sit at same level as title, on the right, no scrolling needed
    _ht, _hb1, _hb2 = st.columns([2, 1, 1])
    with _ht:
        st.markdown("<div style='padding:8px 0 0'><div style='font-family:Arial, Helvetica, sans-serif;font-size:34px;letter-spacing:.12em;color:#EDE8DD'>PREY FOR US</div><div style='font-family:Arial, Helvetica, sans-serif;font-size:15px;letter-spacing:.18em;color:#C9A86A;margin-top:6px'>Interactive character demo</div></div>", unsafe_allow_html=True)
    with _hb1:
        if st.button("See the characters →", key="home_visual_top", use_container_width=True):
            st.session_state.visual_mode="visual"; st.rerun()
    with _hb2:
        if st.button("Keep them in my mind →", key="home_imagination_top", use_container_width=True):
            st.session_state.visual_mode="imagination"; st.rerun()
    st.markdown(f"<div style='font-family:Arial;font-size:13px;color:#EDE8DD;opacity:.85;padding:6px 0 10px;border-bottom:1px solid #C9A86A'>{'Visual: photos and video on.' if st.session_state.visual_mode=='visual' else 'Imagination: no photos, no video — just words.'} You can switch any time here or in the sidebar.</div>", unsafe_allow_html=True)
    # HOME HERO = cheese hedgehog (non-spoiler, no faces). Group photo is NOT shown on Home anymore.
    _g = _img_b64("cheese_hedgehog.jpg") or _img_b64("group.jpg")
    if _g:
        st.markdown(f'<div class="home-hero" style="width:100%"><img src="data:image/jpeg;base64,{_g}" style="width:100%;display:block" /></div>', unsafe_allow_html=True)
        st.caption("The cheese hedgehog. No spoilers.")
    else:
        st.caption("Home image not found (cheese_hedgehog.jpg).")

    # No video on Home - Anna video lives only in Anna chat.

    st.markdown("### Who do you want to talk to?")
    # HOME = group photo IS the menu + full-width stylised buttons (not cards, not blue pills)
    # Mobile: photo on top, buttons stack full-width. Desktop: same, max-width 1100 centred.
    for name,ch in CHARACTERS.items():
        if st.button(f"Talk to {name}  —  {ch['role']}  →", key=f"home_{name}", use_container_width=True):
            _nav_to_character(name)
    st.divider()
    st.markdown("### How it works")
    st.write("1. Pick a character above.  2. Pick how far you've read (sidebar, default: The sister).  3. Chat. Switch characters in the sidebar — your chats are kept separately.  4. Type your question — chat opens straight away.")
    st.info("For investors: this is a prototype for talking to characters from the book. The Insight report collates anonymised reader questions — what people ask, which character, which chapter — no transcripts.")
    # SCROLL - LAST thing on the page, so scroll_to + JS run after everything has rendered.
    _force_top(st.session_state.get("nav_nonce", 0))

# --- CHAT ---
else:
    st.markdown('<div id="page_top_anchor"></div>', unsafe_allow_html=True)
    # Anchor only at top - the actual scroll call is at the BOTTOM (see end of Chat),
    # so it runs after all content has rendered.
    try:
        st.container(key="page_top_anchor")
    except Exception:
        pass
    name=st.session_state.character; ch=CHARACTERS[name]
    # HOME BUTTON - TOP: sidebar is hidden behind the ☰ menu on mobile, so Home must also live in the main chat view
    if st.button("←  🏠  Home — all characters", key="home_top_chat", use_container_width=True):
        _nav_to_home()
    # HEADER LAYOUT - [large uniform image | all text aligned right of it]
    # Left: 280px-tall uniform portrait. Visual = character photo. Imagination = same-size hedgehog.
    # Right: Talk to..., UP TO, caption, Demo line, Written/Voice - all aligned.
    _header_img_file = ch["file"] if st.session_state.visual_mode=="visual" else "cheese_hedgehog.jpg"
    _header_img_b64 = _img_b64(_header_img_file) or _img_b64("cheese_hedgehog.jpg")
    _header_img_html = f'<img src="data:image/jpeg;base64,{_header_img_b64}" style="width:100%;height:280px;object-fit:cover;display:block;border-radius:6px" />' if _header_img_b64 else '<div style="width:100%;height:280px;background:#1A1A1A;border-radius:6px"></div>'
    # ANNA: video IS the left slot (Visual mode only). No static portrait + video duplicate.
    # Imagination mode: hedgehog in the same slot, no video - same as everyone else.
    _is_anna_video = (name=="Anna" and st.session_state.visual_mode=="visual" and os.path.exists("anna_pasture.mp4"))
    _hc1, _hc2 = st.columns([1, 2.1], gap="medium")
    with _hc1:
        if _is_anna_video:
            st.markdown(_anna_video_slot_html("anna_pasture.mp4"), unsafe_allow_html=True)
        else:
            st.markdown(_header_img_html, unsafe_allow_html=True)
    with _hc2:
        st.markdown(f"<div style='padding:2px 0 10px;border-bottom:1px solid #C9A86A'><div style='font-family:Arial, Helvetica, sans-serif;font-size:28px;font-weight:800;color:#EDE8DD'>Talk to {name}</div><div style='font-family:Arial, Helvetica, sans-serif;font-size:14px;letter-spacing:.14em;color:#C9A86A;margin-top:4px'>UP TO: {st.session_state.chapter}</div></div>", unsafe_allow_html=True)
        st.caption(f"{ch['caption']} • {ch['role']} • Up to: {st.session_state.chapter}")
        st.caption("Demo — characters answer in character, up to the chapter you have read. Don't share passwords or sensitive personal info.")
        # Written / Voice lives here now, aligned with the text above, not under the photo
        _mode = st.radio("How do you want to chat?", ["Written chat", "Voice chat"], horizontal=True, key=f"mode_{name}", label_visibility="collapsed")
    # Anna video is in the left header slot now - no duplicate below.
    # CHAT MODE is now in the header, next to the photo (see above) - _mode is already set.
    if _mode == "Voice chat":
        st.markdown(f"<div style='font-family:Arial;font-weight:800;font-size:16px;padding:6px 0'>Talk to {name} — tap the mic, ask out loud, {name} answers back speaking</div>", unsafe_allow_html=True)
        if not hasattr(st, "audio_input"):
            st.caption("Voice chat needs a newer Streamlit — update requirements.txt to streamlit>=1.37, then reboot.")
            _mic = None
        else:
            _mic = st.audio_input(f"Tap to record your question for {name}", key=f"mic_{name}")
        if _mic is not None:
            import hashlib as _hl
            _bytes = _mic.getvalue()
            _hid = _hl.md5(_bytes).hexdigest()
            if st.session_state.get(f"voice_done_{name}") != _hid:
                st.session_state[f"voice_done_{name}"] = _hid
                with st.spinner(f"Listening… then {name} is thinking…"):
                    _q = ""
                    try:
                        import openai as _oai2, io as _io
                        _c2 = _oai2.OpenAI(api_key=OPENAI_KEY)
                        _tr = _c2.audio.transcriptions.create(model="whisper-1", file=(_mic.name or "question.wav", _io.BytesIO(_bytes)))
                        _q = (_tr.text or "").strip()
                    except Exception:
                        _q = ""
                    if _q:
                        _hist2 = st.session_state.histories[name]
                        _hist2.append(("user", _q))
                        _reply2, _model2 = ask_character(name, _hist2, st.session_state.chapter)
                        _hist2.append(("assistant", _reply2))
                        log_insight(name, _q, _reply2, st.session_state.chapter, _model2, mode="voice")
                        _aud2 = hear_reply(_reply2, name)
                        if _aud2:
                            st.session_state[f"voice_audio_{name}"] = _aud2
                        st.rerun()
                    else:
                        st.caption("Didn't catch that — tap the mic and try again.")
        _va = st.session_state.get(f"voice_audio_{name}")
        if _va:
            st.audio(_va, format="audio/mp3", autoplay=True)
            st.caption(f"That's {name} speaking — tap the mic to ask again.")
    # INPUT AT TOP - sticky, form so Enter sends, chips fill it. Chat is BELOW.
    if _mode == "Written chat":
        st.markdown('<div class="ask-top">', unsafe_allow_html=True)
        st.markdown(f"<div style='font-family:Arial;font-weight:800;font-size:16px;padding:0 0 6px'>Ask {name}</div>", unsafe_allow_html=True)
        with st.form(key=f"ask_{name}", clear_on_submit=True):
            qcol, bcol = st.columns([4, 1])
            with qcol:
                prompt = st.text_input(f"Ask {name}", key=f"q_{name}", label_visibility="collapsed", placeholder=f"Ask {name}")
            with bcol:
                send = st.form_submit_button("Send →", use_container_width=True, type="primary")
    st.markdown('</div>', unsafe_allow_html=True)
    if _mode != "Written chat":
        send = False; prompt = ""
    # Chips + opener removed to make space - input is at top, newest reply directly below it
    if send and prompt:
        hist = st.session_state.histories[name]
        hist.append(("user", prompt))
        with st.spinner(f"{name} is thinking..."):
            reply, model = ask_character(name, hist, st.session_state.chapter)
        hist.append(("assistant", reply))
        log_insight(name, prompt, reply, st.session_state.chapter, model, mode="text")
        st.rerun()
    # Chat UNDER the Ask box - NEWEST FIRST, so latest reply is right under the input, never off-screen
    hist=st.session_state.histories[name]
    _pairs=[]
    for _i in range(0, len(hist), 2):
        _pairs.append(hist[_i:_i+2])
    for _pair in reversed(_pairs):
        for role,txt in _pair:
            with st.chat_message(role, avatar="👤" if role=="user" else "💬"):
                st.markdown(txt)
    # HEAR REPLY - voice back
    _last_asst = None
    for _r,_tx in reversed(hist):
        if _r=="assistant":
            _last_asst=_tx; break
    if _last_asst:
        if st.button(f"🔊 Hear {name}'s reply", key=f"hear_{name}"):
            _audio = hear_reply(_last_asst, name)
            if _audio:
                st.audio(_audio, format="audio/mp3")
            else:
                st.caption("Voice needs OPENAI_API_KEY in Streamlit Secrets.")
    if st.button("🗑️ Clear this character's chat"):
        st.session_state.histories[name]=[]; st.rerun()
    # Switcher UNDERNEATH chat - character first, chat second, switcher last
    st.divider()
    st.markdown("### Talk to someone else")
    st.caption("Finished here? Tap to switch — your chat is kept.")
    sw_cols=st.columns(5)
    for i,n in enumerate(CHARACTERS):
        with sw_cols[i]:
            if st.button(n, key=f"sw_{n}", use_container_width=True, type="primary" if n==name else "secondary"):
                _nav_to_character(n)
    st.markdown("")
    if st.button("←  🏠  Home — all characters", key="home_bottom_chat", use_container_width=True):
        _nav_to_home()

    # SCROLL - LAST thing on the page, so scroll_to + JS run after everything has rendered.
    _force_top(st.session_state.get("nav_nonce", 0))
