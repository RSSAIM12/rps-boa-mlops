import base64
import os
import sys

import streamlit as st
from auth import check_password, logout
from i18n import translate

sys.path.append(os.path.abspath(os.path.join(os.getcwd(), "..")))

# ── Load BOA logo as base64 for reuse ─────────────────────────────────────────
_boa_logo_b64 = None
_logo_path = os.path.join(os.path.dirname(__file__), "assets", "boa_logo.png")
if os.path.exists(_logo_path):
    with open(_logo_path, "rb") as _f:
        _boa_logo_b64 = base64.b64encode(_f.read()).decode()

st.set_page_config(
    page_title="BOA RPS | Bank of Africa", page_icon="🏦", layout="wide", initial_sidebar_state="expanded"
)

# ── Session defaults ──────────────────────────────────────────────────────────
for k, v in [("language", "fr"), ("dark_mode", False), ("chat_open", False), ("messages", [])]:
    if k not in st.session_state:
        st.session_state[k] = v

if "app_users" not in st.session_state:
    st.session_state.app_users = {
        "admin": {
            "password": "admin123",
            "role": "admin",
            "name": "Admin Système",
            "email": "admin@boa.ma",
            "statut": "actif",
            "pages": ["Toutes les pages"],
        },
        "drh": {
            "password": "drh123",
            "role": "rh_senior",
            "name": "Directrice RH",
            "email": "drh@boa.ma",
            "statut": "actif",
            "pages": [
                "Tableau de Bord",
                "Employés à Risque",
                "Alertes",
                "Analyse Hiérarchique",
                "Performance IA",
                "Suivi Pipeline",
            ],
        },
        "rh": {
            "password": "rh123",
            "role": "rh",
            "name": "Chargé RH",
            "email": "rh@boa.ma",
            "statut": "actif",
            "pages": ["Tableau de Bord", "Employés à Risque", "Analyse Hiérarchique"],
        },
        "it": {
            "password": "it123",
            "role": "viewer",
            "name": "Manager IT",
            "email": "it@boa.ma",
            "statut": "inactif",
            "pages": ["Tableau de Bord"],
        },
    }


def t(key, *a, **kw):
    return translate(st.session_state.language, key, *a, **kw)


# ── Load CSS ──────────────────────────────────────────────────────────────────
css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
if os.path.exists(css_path):
    with open(css_path, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── Inject dark mode (override CSS variables directly) ──────────────────────
if st.session_state.dark_mode:
    st.markdown(
        """
    <style>
    /* ── Override CSS variables (instant + propagates everywhere) ────────── */
    :root, html, body, .stApp {
        --bg-main:         #0B1121 !important;
        --bg-card:         #131C2F !important;
        --bg-card-hover:   #1A2542 !important;
        --bg-input:        #1A2542 !important;
        --bg-table-alt:    #131C2F !important;
        --bg-table-header: #1A2542 !important;
        --bg-badge-area:   #1A2542 !important;
        --text-main:       #E8ECF4 !important;
        --text-sub:        #C1C9D9 !important;
        --text-muted:      #94A3B8 !important;
        --text-light:      #64748B !important;
        --border:          #1F2B47 !important;
        --border-strong:   #2A3B5F !important;
        --border-input:    #2A3B5F !important;
        --boa-blue-light:  #1E2A4F !important;
    }
    /* ── Backgrounds globaux ────────────────────────────────────────────── */
    [data-testid="stAppViewContainer"], .stApp, html, body,
    [data-testid="stMainBlockContainer"], [data-testid="stMain"] {
        background-color: #0B1121 !important;
        color: #E8ECF4 !important;
    }
    /* ── Cartes et conteneurs ──────────────────────────────────────────── */
    .clean-card, .kpi-card, [data-testid="stMetric"],
    .stDataFrame, [data-testid="stTable"] {
        background: #131C2F !important;
        border-color: #1F2B47 !important;
        color: #E8ECF4 !important;
    }
    /* ── Tous les textes par défaut ────────────────────────────────────── */
    .stApp, .stApp p, .stApp span, .stApp div,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: #E8ECF4 !important;
    }
    /* ── Titres ───────────────────────────────────────────────────────── */
    h1, h2, h4, h5, h6,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h4,
    [data-testid="stMarkdownContainer"] h5 {
        color: #F1F5F9 !important;
    }
    /* h3 (titres de chart) → garder bleu/doré mais ajuster fond ───────── */
    [data-testid="stMarkdownContainer"] h3 {
        color: #E6CC85 !important;
        -webkit-text-fill-color: #E6CC85 !important;
        background: linear-gradient(90deg, rgba(201,168,76,0.12) 0%, rgba(201,168,76,0) 100%) !important;
        border-left-color: #C9A84C !important;
    }
    /* ── Inputs (text, password, chat) ─────────────────────────────────── */
    input[type="text"], input[type="password"], input[type="number"],
    textarea, select,
    div[data-testid="stTextInput"] input,
    div[data-testid="stChatInput"] textarea,
    div[data-baseweb="select"] > div {
        background: #1A2542 !important;
        color: #E8ECF4 !important;
        -webkit-text-fill-color: #E8ECF4 !important;
        border-color: #2A3B5F !important;
        caret-color: #C9A84C !important;
    }
    input::placeholder, textarea::placeholder {
        color: #64748B !important;
        -webkit-text-fill-color: #64748B !important;
    }
    /* ── Labels des inputs ────────────────────────────────────────────── */
    div[data-testid="stTextInput"] label,
    div[data-testid="stSelectbox"] label,
    .stRadio label, .stCheckbox label {
        color: #C1C9D9 !important;
    }
    /* ── Tableaux ─────────────────────────────────────────────────────── */
    [data-testid="stDataFrame"] *, .dataframe {
        background: #131C2F !important;
        color: #E8ECF4 !important;
    }
    [data-testid="stDataFrame"] thead tr th {
        background: #1A2542 !important;
        color: #E6CC85 !important;
    }
    /* ── Chart background (Plotly) ───────────────────────────────────── */
    .js-plotly-plot .plotly .modebar { background: transparent !important; }
    .js-plotly-plot text { fill: #C1C9D9 !important; }
    /* ── Boutons normaux (pas sidebar) ────────────────────────────────── */
    .main .stButton > button, [data-testid="stFormSubmitButton"] > button {
        color: #FFFFFF !important;
    }
    /* ── Alertes / Info boxes ─────────────────────────────────────────── */
    [data-testid="stAlert"] {
        background: rgba(0, 80, 208, 0.10) !important;
        color: #E8ECF4 !important;
        border-color: rgba(0, 80, 208, 0.3) !important;
    }
    /* ── Expander / Tabs ──────────────────────────────────────────────── */
    [data-testid="stExpander"] {
        background: #131C2F !important;
        border-color: #1F2B47 !important;
    }
    [data-baseweb="tab-list"] {
        background: transparent !important;
        border-bottom: 1px solid #1F2B47 !important;
    }
    [data-baseweb="tab"] {
        color: #94A3B8 !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        color: #E6CC85 !important;
    }
    /* ── Métriques Streamlit ──────────────────────────────────────────── */
    [data-testid="stMetric"] label, [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }
    [data-testid="stMetricValue"] {
        color: #F1F5F9 !important;
    }
    /* ── Chat messages ────────────────────────────────────────────────── */
    [data-testid="stChatMessage"] {
        background: #131C2F !important;
        color: #E8ECF4 !important;
    }
    [data-testid="stChatMessage"] * {
        color: #E8ECF4 !important;
    }
    </style>
    <script>
    const root = window.parent.document.documentElement;
    root.setAttribute('data-theme', 'dark');
    </script>
    """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
    <script>
    const root = window.parent.document.documentElement;
    root.removeAttribute('data-theme');
    </script>
    """,
        unsafe_allow_html=True,
    )


# ── AI Assistant Dialog ───────────────────────────────────────────────────────
@st.dialog("🤖 Assistant IA BOA", width="large")
def assistant_dialog():
    # Header
    st.markdown(
        """
    <div style="background:linear-gradient(135deg,#003087,#0050d0);border-radius:14px;padding:16px 20px;margin-bottom:16px;display:flex;align-items:center;gap:14px;">
        <div style="width:44px;height:44px;border-radius:12px;background:rgba(255,255,255,0.15);display:flex;align-items:center;justify-content:center;font-size:22px;">🤖</div>
        <div style="flex:1;">
            <p style="margin:0;font-size:15px;font-weight:700;color:white;">Assistant IA — Text-to-SQL</p>
            <p style="margin:2px 0 0;font-size:11px;color:rgba(255,255,255,0.7);">Interrogez vos données RH en langage naturel · Propulsé par Claude</p>
        </div>
        <div style="padding:4px 12px;background:rgba(16,185,129,0.2);border:1px solid rgba(16,185,129,0.4);border-radius:20px;color:#10b981;font-size:11px;font-weight:700;">● En ligne</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    if "last_assistant_df" not in st.session_state:
        st.session_state.last_assistant_df = None

    chat_container = st.container(height=400)

    with chat_container:
        if not st.session_state.chat_messages:
            st.markdown(
                """
            <div style="text-align:center;padding:30px 20px;color:#94A3B8;">
                <p style="font-size:32px;margin:0 0 10px;">💬</p>
                <p style="font-size:14px;font-weight:600;color:#64748B;margin:0 0 6px;">Posez votre question en langage naturel</p>
                <p style="font-size:12px;margin:0;">L'assistant interroge directement votre base de données RH pour vous répondre.</p>
            </div>
            """,
                unsafe_allow_html=True,
            )
        for message in st.session_state.chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                # Show table data if stored
                if message["role"] == "assistant" and message.get("dataframe") is not None:
                    try:
                        import pandas as _pd

                        _df = _pd.DataFrame(message["dataframe"])
                        if not _df.empty:
                            st.dataframe(_df, use_container_width=True, hide_index=True)
                    except Exception:
                        pass

    def _process_question(question_text):
        """Process a question and add response to chat."""
        st.session_state.last_assistant_df = None
        result_df = None
        response = ""
        st.session_state.chat_messages.append({"role": "user", "content": question_text})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(question_text)
            with st.chat_message("assistant"):
                with st.spinner("🔍 Analyse de votre question..."):
                    try:
                        from ai_assistant import ask_assistant

                        response = ask_assistant(question_text)
                    except Exception as e:
                        response = f"❌ Erreur : {e}"
                    st.markdown(response)
                    # Show dataframe if the assistant returned one
                    result_df = st.session_state.get("last_assistant_df")
                    if result_df is not None and not result_df.empty:
                        st.dataframe(result_df, use_container_width=True, hide_index=True)
        msg_entry = {"role": "assistant", "content": response}
        if result_df is not None and hasattr(result_df, "empty") and not result_df.empty:
            msg_entry["dataframe"] = result_df.to_dict("records")
        st.session_state.chat_messages.append(msg_entry)

    # Quick questions — two rows
    st.markdown(
        '<p style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:0.06em;margin:0 0 6px;">Questions rapides</p>',
        unsafe_allow_html=True,
    )
    qq_cols = st.columns(3)
    quick_qs = [
        ("📊 Risque critique?", "Combien d'employés ont un risque critique ?"),
        ("🏢 Top département?", "Quel département a le plus d'employés à risque ?"),
        ("📈 Score moyen?", "Quel est le score PSY moyen de tous les employés ?"),
    ]
    for i, (label, question) in enumerate(quick_qs):
        with qq_cols[i]:
            if st.button(label, key=f"qq_dialog_{i}", use_container_width=True):
                _process_question(question)

    qq_cols2 = st.columns(3)
    quick_qs2 = [
        ("👥 Effectif total?", "Combien d'employés au total dans la base ?"),
        ("📋 Absences fréquentes?", "Quels employés ont le plus d'absences ?"),
        ("⚡ Dernier pipeline?", "Quel est le statut du dernier pipeline exécuté ?"),
    ]
    for i, (label, question) in enumerate(quick_qs2):
        with qq_cols2[i]:
            if st.button(label, key=f"qq_dialog2_{i}", use_container_width=True):
                _process_question(question)

    prompt = st.chat_input("Ex: Quels employés du département IT ont un score > 70% ?")
    if prompt:
        _process_question(prompt)


# ── Page definitions ──────────────────────────────────────────────────────────
ALL_PAGES = {
    "Tableau de Bord": "_views/overview.py",
    "Employés à Risque": "_views/employees.py",
    "Alertes": "_views/alerts.py",
    "Analyse Hiérarchique": "_views/hierarchy.py",
    "Performance IA": "_views/model_tracking.py",
    "Suivi Pipeline": "_views/pipeline_status.py",
    "Configuration": "_views/admin_config.py",
}

TITLES = {
    "Tableau de Bord": "Tableau de Bord",
    "Employés à Risque": "Employés à Risque",
    "Alertes": "Alertes & Notifications",
    "Analyse Hiérarchique": "Analyse Hiérarchique des Risques",
    "Performance IA": "Performance du Modèle IA",
    "Suivi Pipeline": "Suivi du Pipeline MLOps",
    "Configuration": "Configuration & Permissions",
}


# ── Compute allowed pages for the current user ────────────────────────────────
def get_allowed_pages():
    login_key = st.session_state.get("login_key", "")
    if not login_key:
        allowed = st.session_state.get("pages", [])
    else:
        user_data = st.session_state.app_users.get(login_key, {})
        allowed = user_data.get("pages", st.session_state.get("pages", []))

    if "Toutes les pages" in allowed:
        return list(ALL_PAGES.keys())
    return [p for p in ALL_PAGES.keys() if p in allowed]


# ── Nav icons mapping ─────────────────────────────────────────────────────────
NAV_ICONS = {
    "Tableau de Bord": "📊",
    "Employés à Risque": "👥",
    "Alertes": "🔔",
    "Analyse Hiérarchique": "🏗️",
    "Performance IA": "🤖",
    "Suivi Pipeline": "⚙️",
    "Configuration": "🛡️",
}


# ── Sidebar ───────────────────────────────────────────────────────────────────
def render_sidebar():
    page_list = get_allowed_pages()
    if not page_list:
        page_list = ["Tableau de Bord"]

    if "current_page" not in st.session_state or st.session_state.current_page not in page_list:
        st.session_state.current_page = page_list[0]

    _nav_target = None
    if "page" in st.query_params:
        q_page = st.query_params["page"]
        if q_page in page_list:
            _nav_target = q_page
        del st.query_params["page"]

    if "emp_id" in st.query_params:
        if "Employés à Risque" in page_list:
            _nav_target = "Employés à Risque"

    if _nav_target:
        st.session_state.current_page = _nav_target

    if st.session_state.current_page not in page_list:
        st.session_state.current_page = page_list[0]

    # Build display labels with icons
    display_pages = [f"{NAV_ICONS.get(p, '📄')}  {p}" for p in page_list]
    display_map = {f"{NAV_ICONS.get(p, '📄')}  {p}": p for p in page_list}
    current_disp = f"{NAV_ICONS.get(st.session_state.current_page, '📄')}  {st.session_state.current_page}"
    current_idx = display_pages.index(current_disp) if current_disp in display_pages else 0

    with st.sidebar:
        # Branding
        if _boa_logo_b64:
            st.markdown(
                f"""
            <div style="padding:20px 18px 16px;border-bottom:1px solid rgba(255,255,255,0.08);margin-bottom:12px;">
                <div style="text-align:center;margin-bottom:8px;">
                    <div style="display:inline-block;background:white;border-radius:10px;padding:8px 16px;">
                        <img src="data:image/png;base64,{_boa_logo_b64}" alt="Bank of Africa" style="height:30px;object-fit:contain;">
                    </div>
                </div>
                <p style="margin:0;text-align:center;font-size:10px;color:rgba(255,255,255,0.4);font-weight:700;letter-spacing:0.1em;text-transform:uppercase;">
                    Système RPS · v2.0
                </p>
            </div>
            """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
            <div style="padding:20px 18px 16px;border-bottom:1px solid rgba(255,255,255,0.08);margin-bottom:12px;">
                <div style="display:flex;align-items:center;gap:12px;">
                    <div style="width:42px;height:42px;border-radius:11px;background:linear-gradient(135deg,#C9A84C,#a8852a);display:flex;align-items:center;justify-content:center;font-weight:900;font-size:13px;color:white;flex-shrink:0;box-shadow:0 2px 8px rgba(0,0,0,0.3);">BOA</div>
                    <div>
                        <p style="margin:0;font-size:14px;font-weight:800;color:white;line-height:1.2;letter-spacing:-0.3px;">Bank of Africa</p>
                        <p style="margin:2px 0 0;font-size:10px;color:rgba(255,255,255,0.45);font-weight:600;text-transform:uppercase;letter-spacing:0.06em;">Système RPS · v2.0</p>
                    </div>
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.markdown(
            '<p style="margin:0 0 6px 16px;font-size:9.5px;font-weight:800;color:rgba(255,255,255,0.3);letter-spacing:0.14em;text-transform:uppercase;">Navigation</p>',
            unsafe_allow_html=True,
        )

        selected_display = st.radio("Menu", display_pages, index=current_idx, label_visibility="collapsed")
        selection = display_map.get(selected_display, page_list[0])
        st.session_state.current_page = selection

        st.markdown("<div style='height:50px;'></div>", unsafe_allow_html=True)

        if st.button(
            "💬  Assistant IA", use_container_width=True, key="fab_assistant_sidebar", help="Ouvrir l'Assistant IA"
        ):
            assistant_dialog()

        if st.button("🚪  Déconnexion", use_container_width=True, key="logout_sidebar"):
            logout()

        # User Footer
        user_name = st.session_state.get("username", "Utilisateur")
        user_role = st.session_state.get("role", "rh")
        initials = "".join([n[0] for n in user_name.split()[:2]]).upper() if user_name else "U"

        role_label = {"admin": "Administrateur", "rh_senior": "RH Senior", "rh": "Chargé RH", "viewer": "Lecteur"}.get(
            user_role, user_role
        )

        role_colors = {
            "admin": ("#EF4444", "#FEF2F2"),
            "rh_senior": ("#7C3AED", "#F5F3FF"),
            "rh": ("#003087", "#EFF6FF"),
            "viewer": ("#64748B", "#F1F5F9"),
        }
        rc, rb = role_colors.get(user_role, ("#64748B", "#F1F5F9"))

        st.markdown(
            f"""
        <div style="padding:14px 16px;border-top:1px solid rgba(255,255,255,0.08);margin-top:16px;">
            <div style="display:flex;align-items:center;gap:10px;">
                <div style="width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#C9A84C,#a8852a);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;color:white;flex-shrink:0;box-shadow:0 2px 6px rgba(0,0,0,0.25);">{initials}</div>
                <div style="flex:1;min-width:0;">
                    <p style="margin:0;font-size:12.5px;font-weight:700;color:white;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{user_name}</p>
                    <span style="font-size:10px;font-weight:700;color:rgba(255,255,255,0.45);">{role_label}</span>
                </div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    return selection, initials, page_list


# ── Main ──────────────────────────────────────────────────────────────────────
if check_password():
    if "login_key" not in st.session_state:
        uname = st.session_state.get("username", "")
        for k, v in st.session_state.app_users.items():
            if v.get("name") == uname:
                st.session_state.login_key = k
                break

    _lk = st.session_state.get("login_key", "")
    if _lk and _lk in st.session_state.app_users:
        _u = st.session_state.app_users[_lk]
        st.session_state.role = _u.get("role", st.session_state.get("role", "viewer"))
        st.session_state.username = _u.get("name", st.session_state.get("username", ""))

    selection, initials, page_list = render_sidebar()

    from datetime import datetime

    today_str = datetime.now().strftime("%d %b %Y")
    title = TITLES.get(selection, selection)

    # ── Topbar ──
    page_icon = NAV_ICONS.get(selection, "📄")
    topbar_left, topbar_right = st.columns([5, 1])
    with topbar_left:
        dm_color = "#E8ECF4" if st.session_state.dark_mode else "#0F172A"
        dm_sub = "#7A8BA0" if st.session_state.dark_mode else "#94A3B8"
        st.markdown(
            f"""
        <div class="custom-topbar">
            <div style="display:flex;align-items:center;gap:14px;">
                <div style="width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,#EFF6FF,#DBEAFE);display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;border:1px solid #BFDBFE;">
                    {page_icon}
                </div>
                <div>
                    <h1 style="margin:0;font-size:20px;font-weight:800;color:{dm_color};letter-spacing:-0.4px;">{title}</h1>
                    <p style="margin:1px 0 0;font-size:11.5px;color:{dm_sub};">Bank of Africa · RPS Intelligence · {today_str}</p>
                </div>
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )

    with topbar_right:
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        bell_cols = st.columns([1, 1, 1])
        with bell_cols[0]:
            if st.button("🔔", key="topbar_bell", help="Alertes"):
                if "Alertes" in page_list:
                    st.session_state.current_page = "Alertes"
                    st.rerun()
                else:
                    st.toast("⛔ Accès refusé à la page Alertes.", icon="🔒")
        with bell_cols[1]:
            mode_icon = "☀️" if st.session_state.dark_mode else "🌙"
            if st.button(mode_icon, key="topbar_dark_toggle", help="Mode clair/sombre"):
                st.session_state.dark_mode = not st.session_state.dark_mode
                st.rerun()
        with bell_cols[2]:
            avatar_bg = "#003087"
            st.markdown(
                f'<div style="width: 38px; height: 38px; border-radius: 10px; background: {avatar_bg}; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 12px; color: white; margin-top: 2px;">{initials}</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="main-content-wrapper">', unsafe_allow_html=True)

    # ── PERMISSION GUARD ──
    if selection not in page_list:
        st.error("⛔ Accès refusé. Vous n'avez pas la permission d'accéder à cette page.")
        st.stop()

    page_file = ALL_PAGES[selection]
    page_path = os.path.join(os.path.dirname(__file__), page_file)
    try:
        with open(page_path, encoding="utf-8") as f:
            code = f.read()
        ns = {"get_translation": t, "t": t, "st": st, "__name__": "__main__"}
        exec(compile(code, page_path, "exec"), ns)
    except Exception as e:
        st.error(f"Erreur : {e}")
        import traceback

        st.code(traceback.format_exc())

    st.markdown("</div>", unsafe_allow_html=True)
