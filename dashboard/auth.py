import base64
import os

import streamlit as st
from i18n import translate

_logo_b64_cache = {}


def _get_logo_b64():
    if "b64" in _logo_b64_cache:
        return _logo_b64_cache["b64"]
    logo_path = os.path.join(os.path.dirname(__file__), "assets", "boa_logo.png")
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            _logo_b64_cache["b64"] = base64.b64encode(f.read()).decode()
    else:
        _logo_b64_cache["b64"] = None
    return _logo_b64_cache["b64"]


def check_password():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "language" not in st.session_state:
        st.session_state.language = "fr"
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    if st.session_state.authenticated:
        return True

    def t(key):
        return translate(st.session_state.language, key)

    logo_b64 = _get_logo_b64()
    logo_html = (
        f'<img src="data:image/png;base64,{logo_b64}" alt="Bank of Africa - BMCE Group" style="max-width:240px;height:auto;">'
        if logo_b64
        else '<div style="font-weight:900;font-size:22px;color:#0B3C5D;letter-spacing:1px;">BANK OF AFRICA</div>'
    )

    st.markdown(
        """
<style>
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],
[data-testid="stStatusWidget"],[data-testid="stSidebar"],#MainMenu,footer
{display:none!important;}

html,body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}

[data-testid="stAppViewContainer"]{
    background:#f4f6f8!important;
    min-height:100vh!important;
    display:flex!important;
    align-items:center!important;
    justify-content:center!important;
    padding:20px!important;
}
[data-testid="stAppViewContainer"]>section{padding:0!important;}

.main .block-container{
    background:#ffffff!important;
    border-radius:12px!important;
    box-shadow:0 4px 24px rgba(11,60,93,0.08)!important;
    padding:40px 36px!important;
    width:100%!important;
    max-width:420px!important;
    margin:0 auto!important;
}

.logo-wrapper{display:flex;justify-content:center;margin-bottom:24px;}
.login-header{text-align:center;margin-bottom:28px;}
.login-header h1{font-size:20px;font-weight:600;color:#0B3C5D;margin:0 0 6px 0;}
.login-header p{font-size:13px;color:#6b7280;margin:0;}

div[data-testid="stTextInput"]{margin-bottom:18px!important;}
div[data-testid="stTextInput"] label{
    font-size:13px!important;font-weight:500!important;
    color:#1f2937!important;margin-bottom:8px!important;
}
div[data-testid="stTextInput"]>div>div>input{
    background:#ffffff!important;
    border:1px solid #d1d5db!important;
    border-radius:8px!important;
    padding:11px 14px!important;
    font-size:14px!important;
    color:#1f2937!important;
    height:44px!important;
    transition:border-color .2s,box-shadow .2s!important;
}
div[data-testid="stTextInput"]>div>div>input:focus{
    border-color:#0B3C5D!important;
    box-shadow:0 0 0 3px rgba(11,60,93,.12)!important;
}
div[data-testid="stTextInput"]>div>div>input::placeholder{color:#9ca3af!important;}

[data-testid="stFormSubmitButton"]>button{
    width:100%!important;
    background:#0B3C5D!important;
    color:#ffffff!important;
    border:none!important;
    padding:12px!important;
    height:46px!important;
    border-radius:8px!important;
    font-size:14px!important;
    font-weight:600!important;
    margin-top:10px!important;
    transition:background .2s!important;
}
[data-testid="stFormSubmitButton"]>button:hover{background:#0a3251!important;}
[data-testid="stFormSubmitButton"]>button:active{transform:scale(.99)!important;}

[data-testid="stForm"]{background:transparent!important;border:none!important;padding:0!important;box-shadow:none!important;}
[data-testid="stAlert"]{border-radius:8px!important;font-size:13px!important;margin-top:12px!important;}
</style>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="logo-wrapper">{logo_html}</div>'
        f'<div class="login-header"><h1>Surveillance des Risques Psychosociaux</h1><p>Connectez-vous à votre compte</p></div>',
        unsafe_allow_html=True,
    )

    with st.form("login_form", border=False):
        user = st.text_input("Identifiant", placeholder="Entrez votre identifiant")
        password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
        submitted = st.form_submit_button("Se connecter", use_container_width=True)

        if submitted:
            USERS = st.session_state.app_users
            if user in USERS and password == USERS[user]["password"]:
                if USERS[user].get("statut") == "inactif":
                    st.error(f"❌ {t('invalid_credentials')} (Compte inactif)")
                else:
                    st.session_state.authenticated = True
                    st.session_state.login_key = user
                    st.session_state.role = USERS[user]["role"]
                    st.session_state.username = USERS[user]["name"]
                    st.session_state.pages = USERS[user].get("pages", ["Toutes les pages"])
                    st.rerun()
            else:
                st.error(f"❌ {t('invalid_credentials')}")

    return False


def logout():
    for key in ["authenticated", "login_key", "role", "username", "messages", "current_page", "pages"]:
        st.session_state.pop(key, None)
    st.rerun()
