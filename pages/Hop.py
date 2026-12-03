import streamlit as st
# Hop page: App.py sets session_state._hop_target = ("chat", "Abi") or ("home", None),
# then switch_page()s here. We apply it, clear it, and switch straight back to App.py.
# Because switch_page is a real page navigation, App.py loads at the top.
# Because session_state survives switch_page, visual_mode / chapter / histories survive too.
try:
    _t = st.session_state.get("_hop_target")
    if _t:
        _page, _char = _t
        st.session_state.page = _page
        if _char:
            st.session_state.character = _char
        st.session_state._hop_target = None
except Exception:
    pass
st.switch_page("App.py")
