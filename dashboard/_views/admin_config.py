import streamlit as st

# ── Guard: only admins may access this page ───────────────────────────────────
if st.session_state.get("role") != "admin":
    st.markdown(
        """
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;
                padding:60px 20px;text-align:center;">
        <div style="font-size:56px;margin-bottom:16px;">🔒</div>
        <h2 style="margin:0 0 8px;font-size:22px;font-weight:800;color:#0F172A;">
            Accès Restreint
        </h2>
        <p style="color:#64748B;font-size:14px;max-width:360px;line-height:1.6;">
            Cette section est réservée aux <strong>administrateurs</strong> du système.
            Contactez votre administrateur si vous pensez qu'il s'agit d'une erreur.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )
    st.stop()

# ── Palette ────────────────────────────────────────────────────────────────────
BOA_BLUE = "#003087"
ALL_PAGES_LIST = [
    "Tableau de Bord",
    "Employés à Risque",
    "Alertes",
    "Performance IA",
    "Suivi Pipeline",
    "Configuration",
]

# ── Role dictionaries ─────────────────────────────────────────────────────────
if "role_labels" not in st.session_state:
    st.session_state.role_labels = {
        "admin": "Administrateur",
        "rh_senior": "RH Senior",
        "rh": "Chargé RH",
        "viewer": "Lecteur",
    }
if "role_styles" not in st.session_state:
    st.session_state.role_styles = {
        "admin": {"bg": "#EFF6FF", "tx": BOA_BLUE},
        "rh_senior": {"bg": "#F0FDF4", "tx": "#15803D"},
        "rh": {"bg": "#FFFBEB", "tx": "#92400E"},
        "viewer": {"bg": "#F1F5F9", "tx": "#64748B"},
    }

ROLE_LABELS = st.session_state.role_labels
ROLE_STYLES = st.session_state.role_styles

# ── SVG Icons ─────────────────────────────────────────────────────────────────
ICON_SHIELD = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#92400E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
ICON_USER = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M20 21a8 8 0 1 0-16 0"/></svg>'
ICON_EDIT = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>'
ICON_PLUS = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>'
ICON_TRASH = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>'

# ── Header Banner ─────────────────────────────────────────────────────────────
st.markdown(
    f"""
<div style="background:linear-gradient(135deg,#FFFBEB,#FEF9EC);border:1px solid #FDE68A;
            border-radius:14px;padding:14px 20px;margin-bottom:24px;
            display:flex;align-items:center;gap:12px;">
  {ICON_SHIELD}
  <div>
    <span style="font-size:13px;color:#92400E;font-weight:700;">Zone Administrateur</span>
    <span style="font-size:12px;color:#B45309;margin-left:8px;">
      Toute modification est enregistrée dans les journaux d'audit.
    </span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Stats Row ─────────────────────────────────────────────────────────────────
users = st.session_state.app_users
n_total = len(users)
n_actif = sum(1 for u in users.values() if u.get("statut") == "actif")
n_inactif = n_total - n_actif

st.markdown(
    f"""
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:24px;">
  <div style="background:white;border-radius:12px;border:1px solid #F1F5F9;
              box-shadow:0 1px 4px rgba(0,48,135,.06);padding:16px 20px;">
    <p style="margin:0 0 4px;font-size:11px;font-weight:700;color:#94A3B8;
              text-transform:uppercase;letter-spacing:.06em;">Total Utilisateurs</p>
    <p style="margin:0;font-size:30px;font-weight:800;color:{BOA_BLUE};">{n_total}</p>
  </div>
  <div style="background:white;border-radius:12px;border:1px solid #F1F5F9;
              box-shadow:0 1px 4px rgba(0,48,135,.06);padding:16px 20px;">
    <p style="margin:0 0 4px;font-size:11px;font-weight:700;color:#94A3B8;
              text-transform:uppercase;letter-spacing:.06em;">Comptes Actifs</p>
    <p style="margin:0;font-size:30px;font-weight:800;color:#16A34A;">{n_actif}</p>
  </div>
  <div style="background:white;border-radius:12px;border:1px solid #F1F5F9;
              box-shadow:0 1px 4px rgba(0,48,135,.06);padding:16px 20px;">
    <p style="margin:0 0 4px;font-size:11px;font-weight:700;color:#94A3B8;
              text-transform:uppercase;letter-spacing:.06em;">Comptes Inactifs</p>
    <p style="margin:0;font-size:30px;font-weight:800;color:#94A3B8;">{n_inactif}</p>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1 — Add user
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(
    """
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;">
  <h3 style="margin:0;font-size:15px;font-weight:800;color:#0F172A;">
    Gestion des utilisateurs &amp; permissions
  </h3>
</div>
""",
    unsafe_allow_html=True,
)

with st.expander("➕  Ajouter un utilisateur", expanded=False):
    with st.form("add_user_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_username = st.text_input("Identifiant (login) *")
            new_password = st.text_input("Mot de passe *", type="password")
            new_nom = st.text_input("Nom & Prénom *")
        with col2:
            new_email = st.text_input("Email")
            new_role_sel = st.selectbox(
                "Rôle existant",
                [""] + list(ROLE_LABELS.keys()),
                format_func=lambda x: ROLE_LABELS.get(x, "— Sélectionner —"),
            )
            new_role_custom = st.text_input("Ou nouveau rôle (ex: Auditeur)")
            new_pages = st.multiselect("Pages accessibles *", ALL_PAGES_LIST)

        if st.form_submit_button("✅  Créer l'utilisateur", use_container_width=True):
            if new_username and new_password and new_nom and new_pages and (new_role_sel or new_role_custom):
                if new_username in st.session_state.app_users:
                    st.error("⚠️ Cet identifiant existe déjà.")
                else:
                    role_id = new_role_sel
                    if new_role_custom:
                        role_id = new_role_custom.lower().replace(" ", "_")
                        if role_id not in ROLE_LABELS:
                            st.session_state.role_labels[role_id] = new_role_custom
                            st.session_state.role_styles[role_id] = {"bg": "#F3F4F6", "tx": "#4B5563"}
                    st.session_state.app_users[new_username] = {
                        "name": new_nom,
                        "email": new_email,
                        "role": role_id,
                        "password": new_password,
                        "statut": "actif",
                        "pages": new_pages,
                    }
                    st.success(f"✅ Utilisateur **{new_username}** créé avec succès.")
                    st.rerun()
            else:
                st.error("Veuillez remplir tous les champs obligatoires (*).")

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2 — User list with inline edit
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown(
    """
<div style="background:white;border-radius:14px;border:1px solid #F1F5F9;
            box-shadow:0 1px 4px rgba(0,48,135,.06);overflow:hidden;margin-top:8px;">
  <div style="background:#F8FAFC;border-bottom:1px solid #F1F5F9;
              padding:11px 18px;display:grid;
              grid-template-columns:2fr 1.4fr 1fr 1.6fr .8fr .9fr;gap:0;">
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Utilisateur</span>
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Email</span>
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Rôle</span>
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Pages</span>
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Statut</span>
    <span style="font-size:11px;font-weight:700;color:#94A3B8;text-transform:uppercase;letter-spacing:.06em;">Actions</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# Track which user's edit panel is open
if "editing_user" not in st.session_state:
    st.session_state.editing_user = None

users_snapshot = list(st.session_state.app_users.items())

for username, u in users_snapshot:
    rs = ROLE_STYLES.get(u["role"], {"bg": "#F3F4F6", "tx": "#4B5563"})
    initials = "".join([n[0] for n in u.get("name", "U").split()]).upper()[:2]
    statut = u.get("statut", "actif")
    pages_str = ", ".join(u.get("pages", []))
    is_self = username == st.session_state.get("login_key", "")

    status_html = (
        '<span style="background:#F0FDF4;color:#15803D;padding:3px 10px;'
        'border-radius:10px;font-size:11px;font-weight:700;">● Actif</span>'
        if statut == "actif"
        else '<span style="background:#F1F5F9;color:#94A3B8;padding:3px 10px;'
        'border-radius:10px;font-size:11px;font-weight:700;">○ Inactif</span>'
    )

    # ── Row display ──
    row_col, act_col = st.columns([8, 1])
    with row_col:
        st.markdown(
            f"""
<div style="background:white;border:1px solid #F1F5F9;border-top:none;
            padding:12px 18px;display:grid;
            grid-template-columns:2fr 1.4fr 1fr 1.6fr .8fr;gap:0;align-items:center;">
  <div style="display:flex;align-items:center;gap:10px;">
    <div style="width:34px;height:34px;border-radius:50%;background:#EFF6FF;
                display:flex;align-items:center;justify-content:center;
                font-size:11px;font-weight:800;color:{BOA_BLUE};flex-shrink:0;">{initials}</div>
    <div>
      <span style="font-size:13px;font-weight:600;color:#0F172A;display:block;">
        {u.get('name','')}{' 👑' if username=='admin' else ''}
      </span>
      <span style="font-size:11px;color:#94A3B8;font-family:monospace;">@{username}</span>
    </div>
  </div>
  <div style="font-size:12px;color:#64748B;">{u.get('email','—')}</div>
  <div>
    <span style="background:{rs['bg']};color:{rs['tx']};padding:3px 10px;
                 border-radius:10px;font-size:11px;font-weight:700;">
      {ROLE_LABELS.get(u['role'], u['role'])}
    </span>
  </div>
  <div style="font-size:11px;color:#64748B;line-height:1.5;">{pages_str}</div>
  <div>{status_html}</div>
</div>
        """,
            unsafe_allow_html=True,
        )

    with act_col:
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            edit_label = "✏️" if st.session_state.editing_user != username else "✖️"
            if st.button(edit_label, key=f"edit_btn_{username}", help="Modifier", use_container_width=True):
                st.session_state.editing_user = None if st.session_state.editing_user == username else username
                st.rerun()
        with btn_col2:
            if username == "admin" or is_self:
                st.button(
                    "🗑️",
                    key=f"del_btn_{username}",
                    disabled=True,
                    help="Impossible de supprimer ce compte",
                    use_container_width=True,
                )
            else:
                if st.button("🗑️", key=f"del_btn_{username}", help="Supprimer l'utilisateur", use_container_width=True):
                    del st.session_state.app_users[username]
                    if st.session_state.editing_user == username:
                        st.session_state.editing_user = None
                    st.success(f"Utilisateur **{username}** supprimé.")
                    st.rerun()

    # ── Inline edit panel ──
    if st.session_state.editing_user == username:
        with st.container():
            st.markdown(
                f"""
<div style="background:#F8FAFF;border:1px solid #DBEAFE;border-top:none;
            border-radius:0 0 12px 12px;padding:18px 20px;margin-bottom:4px;">
  <p style="margin:0 0 14px;font-size:13px;font-weight:700;color:{BOA_BLUE};">
    ✏️  Modifier — <span style="font-family:monospace;">@{username}</span>
  </p>
</div>
            """,
                unsafe_allow_html=True,
            )

            with st.form(f"edit_user_{username}"):
                e1, e2 = st.columns(2)
                with e1:
                    e_name = st.text_input("Nom & Prénom", value=u.get("name", ""))
                    e_email = st.text_input("Email", value=u.get("email", ""))
                    e_pwd = st.text_input("Nouveau mot de passe (laisser vide = inchangé)", type="password", value="")
                with e2:
                    current_role_idx = list(ROLE_LABELS.keys()).index(u["role"]) if u["role"] in ROLE_LABELS else 0
                    e_role = st.selectbox(
                        "Rôle",
                        list(ROLE_LABELS.keys()),
                        index=current_role_idx,
                        format_func=lambda x: ROLE_LABELS.get(x, x),
                    )

                    current_pages = u.get("pages", [])
                    has_all = "Toutes les pages" in current_pages
                    e_all = st.checkbox("Toutes les pages", value=has_all, disabled=(username == "admin"))
                    if not e_all and username != "admin":
                        existing = [p for p in current_pages if p in ALL_PAGES_LIST]
                        e_pages = st.multiselect("Pages accessibles", ALL_PAGES_LIST, default=existing)
                    else:
                        e_pages = None  # will be set to ["Toutes les pages"] below

                    statut_options = ["actif", "inactif"]
                    cur_stat_idx = statut_options.index(statut) if statut in statut_options else 0
                    e_statut = st.selectbox(
                        "Statut",
                        statut_options,
                        index=cur_stat_idx,
                        format_func=lambda x: "● Actif" if x == "actif" else "○ Inactif",
                        disabled=(username == "admin" or is_self),
                    )

                save_col, cancel_col = st.columns(2)
                with save_col:
                    saved = st.form_submit_button("💾  Enregistrer", use_container_width=True)
                with cancel_col:
                    cancelled = st.form_submit_button("✖️  Annuler", use_container_width=True)

                if saved:
                    if not e_name:
                        st.error("Le nom est obligatoire.")
                    else:
                        final_pages = ["Toutes les pages"] if (e_all or username == "admin") else (e_pages or [])
                        if not final_pages:
                            st.error("Veuillez sélectionner au moins une page accessible.")
                        else:
                            st.session_state.app_users[username]["name"] = e_name
                            st.session_state.app_users[username]["email"] = e_email
                            st.session_state.app_users[username]["role"] = e_role
                            st.session_state.app_users[username]["pages"] = final_pages
                            if username != "admin" and not is_self:
                                st.session_state.app_users[username]["statut"] = e_statut
                            if e_pwd.strip():
                                st.session_state.app_users[username]["password"] = e_pwd.strip()
                            st.session_state.editing_user = None
                            st.success(f"✅ Utilisateur **{username}** mis à jour.")
                            st.rerun()

                if cancelled:
                    st.session_state.editing_user = None
                    st.rerun()

# ── Close card ────────────────────────────────────────────────────────────────
st.markdown("</div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3 — Quick permission guide
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    """
<div style="background:white;border-radius:14px;border:1px solid #F1F5F9;
            box-shadow:0 1px 4px rgba(0,48,135,.06);padding:22px;">
  <h3 style="margin:0 0 16px;font-size:15px;font-weight:800;color:#0F172A;">
    Guide des rôles &amp; permissions
  </h3>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;">
    <div style="background:#EFF6FF;border-radius:10px;padding:14px;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:800;color:#003087;">👑 Administrateur</p>
      <p style="margin:0;font-size:11px;color:#1D4ED8;line-height:1.5;">
        Accès complet — gestion des utilisateurs, configuration système et toutes les pages.
      </p>
    </div>
    <div style="background:#F0FDF4;border-radius:10px;padding:14px;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:800;color:#15803D;">🧑‍💼 RH Senior</p>
      <p style="margin:0;font-size:11px;color:#16A34A;line-height:1.5;">
        Tableau de bord, employés à risque, alertes. Consultation avancée.
      </p>
    </div>
    <div style="background:#FFFBEB;border-radius:10px;padding:14px;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:800;color:#92400E;">👤 Chargé RH</p>
      <p style="margin:0;font-size:11px;color:#B45309;line-height:1.5;">
        Tableau de bord et liste des employés à risque uniquement.
      </p>
    </div>
    <div style="background:#F1F5F9;border-radius:10px;padding:14px;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:800;color:#475569;">👁️ Lecteur</p>
      <p style="margin:0;font-size:11px;color:#64748B;line-height:1.5;">
        Accès en lecture seule au tableau de bord uniquement.
      </p>
    </div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)
