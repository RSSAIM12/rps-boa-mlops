import streamlit as st
import pandas as pd

if 'get_translation' not in dir():
    from i18n import translate
    def get_translation(key, *a, **kw):
        return translate(st.session_state.get('language', 'fr'), key, *a, **kw)
t = get_translation
lang = st.session_state.get("language", "fr")


# ── Context loader ────────────────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def load_context():
    _empty = {"total": 0, "n_crit": 0, "n_high": 0, "avg_score": 0.0,
              "top_dept": "N/A", "top_pole": "N/A", "dist": {}}
    try:
        from db_connector import _run_query
        df = _run_query("""
            SELECT
                p.matricule,
                ROUND(p.score_psy::numeric * 100, 1)          AS score_psy,
                p.niveau_risque,
                COALESCE(e.hier_departement, 'Autre') AS hier_departement,
                COALESCE(e.hier_pole,        'Autre') AS hier_pole
            FROM predictions p
            JOIN employes e ON p.matricule = e.matricule
            WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        """)
        if df is None or df.empty:
            return _empty
        total    = len(df)
        n_crit   = int((df["niveau_risque"] == "Critique").sum())
        n_high   = int(df["niveau_risque"].isin(["Élevé", "Critique"]).sum())
        avg_s    = float(df["score_psy"].mean())
        top_dept = df.groupby("hier_departement").size().idxmax() if not df["hier_departement"].isna().all() else "N/A"
        top_pole = df.groupby("hier_pole").size().idxmax() if not df["hier_pole"].isna().all() else "N/A"
        dist     = df["niveau_risque"].value_counts().to_dict()
        return {"total": total, "n_crit": n_crit, "n_high": n_high, "avg_score": avg_s,
                "top_dept": top_dept, "top_pole": top_pole, "dist": dist}
    except Exception:
        return _empty


ctx = load_context()


# ── Response engine ───────────────────────────────────────────────────────────
def respond(prompt: str, lang: str, ctx: dict) -> str:
    try:
        from ai_assistant import ask_assistant
        ai_prompt = prompt
        if lang == "en":
            ai_prompt += " (Please answer in English)"
        elif lang == "ar":
            ai_prompt += " (الرجاء الإجابة باللغة العربية)"

        history = st.session_state.get("messages", [])
        history_for_ai = [m for m in history if m.get("content") != prompt]

        ai_response = ask_assistant(ai_prompt, history=history_for_ai)
        if ai_response:
            return ai_response
    except Exception as e:
        print(f"Error calling ask_assistant: {e}")

    # Fallback local
    m = prompt.lower()
    total, n_crit, n_high, avg = ctx["total"], ctx["n_crit"], ctx["n_high"], ctx["avg_score"]
    top_d, top_p = ctx["top_dept"], ctx["top_pole"]
    dist = ctx["dist"]

    if lang == "fr":
        if any(w in m for w in ["combien", "nombre", "total", "effectif"]) and any(w in m for w in ["employé", "salarié", "person"]):
            return f"📊 Le système suit actuellement **{total:,}** employés au total dans le Groupe Bank of Africa."
        if "critique" in m:
            return f"🚨 Il y a actuellement **{n_crit}** employés en situation **critique** (score PSY > 85). Rendez-vous sur la page **Employés à Risque** pour voir la liste."
        if any(w in m for w in ["risque élevé", "risque haut", "haut risque", "à risque"]):
            pct = n_high / total * 100 if total else 0
            return f"⚠️ **{n_high}** employés ({pct:.1f}%) sont en situation de risque élevé ou critique. Le département le plus touché est **{top_d}**."
        if any(w in m for w in ["score", "moyen", "moyenne", "psy"]):
            situ = "préoccupante" if avg > 60 else "modérée" if avg > 45 else "stable"
            return f"📈 Le score psychosocial moyen est **{avg:.1f}/100**. La situation est **{situ}**."
        if any(w in m for w in ["département", "departement", "division", "service"]):
            return f"🏢 Le département le plus représenté est **{top_d}** et le pôle principal est **{top_p}**."
        return f"🤔 En résumé : **{total:,}** employés suivis, **{n_crit}** critiques, score moyen **{avg:.1f}**."

    elif lang == "en":
        if "critical" in m:
            return f"🚨 There are currently **{n_crit}** employees in **critical** status."
        return f"🤔 Current data: **{total:,}** employees monitored, **{n_crit}** critical, average score **{avg:.1f}**."

    elif lang == "ar":
        return f"📊 بيانات النظام : **{total:,}** موظف، **{n_crit}** حالة حرجة، متوسط النقاط **{avg:.1f}/100**."

    return t("hello_message")


# ── Page Styles ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
.assistant-hero {
    background: linear-gradient(135deg, rgba(0,48,135,0.06) 0%, rgba(201,168,76,0.04) 100%);
    border: 1px solid rgba(0,48,135,0.10);
    border-radius: 18px;
    padding: 22px 26px;
    margin-bottom: 22px;
    display: flex; align-items: center; gap: 18px;
    position: relative; overflow: hidden;
}
.assistant-hero::before {
    content: ""; position: absolute; top:0; left:0; right:0; height: 3px;
    background: linear-gradient(90deg, #003087, #C9A84C, #003087);
}
.hero-avatar {
    width: 56px; height: 56px; border-radius: 16px;
    background: linear-gradient(135deg, #003087, #0050d0);
    display: flex; align-items: center; justify-content: center;
    font-size: 26px;
    box-shadow: 0 6px 20px rgba(0,48,135,0.25);
    flex-shrink: 0;
}
.hero-text h3 {
    margin: 0 0 4px;
    font-family: 'Outfit', sans-serif;
    font-size: 22px; font-weight: 800;
    color: #0F172A; letter-spacing: -0.5px;
}
.hero-text p {
    margin: 0; font-size: 13.5px; color: #64748B;
    font-weight: 500; line-height: 1.5;
}
.status-badge {
    margin-left: auto; padding: 7px 14px;
    background: rgba(16,185,129,0.10);
    border: 1px solid rgba(16,185,129,0.3);
    border-radius: 999px;
    color: #10b981; font-size: 12px; font-weight: 700;
    display: inline-flex; align-items: center; gap: 6px;
    flex-shrink: 0;
}
.status-badge .pulse {
    width: 6px; height: 6px; border-radius: 50%;
    background: #10b981;
    box-shadow: 0 0 10px #10b981;
    animation: pulseDot 2s infinite;
}
@keyframes pulseDot { 0%,100%{opacity:1} 50%{opacity:.5} }

.kpi-strip {
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
    margin-bottom: 22px;
}
.kpi-mini {
    background: white;
    border: 1px solid #E5E9F2;
    border-radius: 14px;
    padding: 14px 18px;
    transition: all 0.2s;
    position: relative; overflow: hidden;
}
.kpi-mini::before {
    content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
    background: var(--accent, #003087);
}
.kpi-mini:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(0,48,135,0.08);
    border-color: var(--accent, #003087);
}
.kpi-mini-label {
    font-size: 10.5px; font-weight: 700;
    color: #64748B; letter-spacing: 0.08em;
    text-transform: uppercase; margin: 0 0 4px;
}
.kpi-mini-value {
    font-family: 'Outfit', sans-serif;
    font-size: 22px; font-weight: 800;
    color: #0F172A; line-height: 1.1; margin: 0;
}
.kpi-mini-sub {
    font-size: 11px; color: #94A3B8;
    font-weight: 500; margin: 3px 0 0;
}

.chat-frame {
    background: white;
    border: 1px solid #E5E9F2;
    border-radius: 18px;
    padding: 6px 8px 4px;
    box-shadow: 0 1px 3px rgba(0,48,135,0.04), 0 4px 16px rgba(0,48,135,0.06);
    margin-bottom: 18px;
}

.section-title {
    display: flex; align-items: center; gap: 10px;
    font-size: 14px; font-weight: 700; color: #334155;
    margin: 8px 0 12px;
}
.section-title .bar {
    width: 3px; height: 16px; border-radius: 2px;
    background: linear-gradient(180deg, #003087, #C9A84C);
}

div[data-testid="stChatInput"] textarea,
div[data-testid="stChatInput"] > div {
    border-radius: 14px !important;
    border: 1.5px solid #E2E8F0 !important;
    background: #ffffff !important;
}
div[data-testid="stChatInput"] textarea {
    color: #0F172A !important;
    caret-color: #003087 !important;
    font-size: 14px !important;
    -webkit-text-fill-color: #0F172A !important;
}
div[data-testid="stChatInput"] textarea::placeholder {
    color: #94A3B8 !important;
    -webkit-text-fill-color: #94A3B8 !important;
}
div[data-testid="stChatInput"]:focus-within > div {
    border-color: #003087 !important;
    box-shadow: 0 0 0 4px rgba(0,48,135,0.06) !important;
}

[data-testid="stChatMessage"] {
    border-radius: 14px !important;
    padding: 14px 16px !important;
    margin-bottom: 8px !important;
}

button[kind="secondary"] {
    border-radius: 12px !important;
    border: 1.5px solid #E2E8F0 !important;
    background: white !important;
    color: #334155 !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 12px 14px !important;
    transition: all 0.2s !important;
    height: auto !important;
    text-align: left !important;
}
button[kind="secondary"]:hover {
    border-color: #003087 !important;
    color: #003087 !important;
    background: rgba(0,48,135,0.03) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(0,48,135,0.08) !important;
}

#clear-chat-btn button {
    background: rgba(239,68,68,0.04) !important;
    border: 1.5px solid rgba(239,68,68,0.2) !important;
    color: #dc2626 !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    text-align: center !important;
}
#clear-chat-btn button:hover {
    background: rgba(239,68,68,0.08) !important;
    border-color: rgba(239,68,68,0.4) !important;
    color: #b91c1c !important;
}

@media (max-width: 760px) {
    .kpi-strip { grid-template-columns: repeat(2, 1fr); }
}
</style>
""", unsafe_allow_html=True)


# ── Hero Header ────────────────────────────────────────────────────────────────
hero_html = (
    '<div class="assistant-hero">'
    '<div class="hero-avatar">🤖</div>'
    '<div class="hero-text">'
    f"<h3>{t('intelligent_assistant')}</h3>"
    "<p>Posez vos questions sur les risques RPS, les employés, les statistiques — en langage naturel.</p>"
    '</div>'
    '<div class="status-badge"><span class="pulse"></span>En ligne</div>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)


# ── KPI Strip (live data) ──────────────────────────────────────────────────────
pct_crit = (ctx["n_crit"] / ctx["total"] * 100) if ctx["total"] else 0
pct_high = (ctx["n_high"] / ctx["total"] * 100) if ctx["total"] else 0
score_status = ("Préoccupant" if ctx["avg_score"] > 60
                else "Modéré" if ctx["avg_score"] > 45
                else "Stable")

kpi_html = (
    '<div class="kpi-strip">'
    '<div class="kpi-mini" style="--accent:#003087;">'
    '<p class="kpi-mini-label">Effectif suivi</p>'
    f'<p class="kpi-mini-value">{ctx["total"]:,}</p>'
    '<p class="kpi-mini-sub">employés analysés</p>'
    '</div>'
    '<div class="kpi-mini" style="--accent:#dc2626;">'
    '<p class="kpi-mini-label">Critiques</p>'
    f'<p class="kpi-mini-value">{ctx["n_crit"]}</p>'
    f'<p class="kpi-mini-sub">{pct_crit:.1f}% de l\'effectif</p>'
    '</div>'
    '<div class="kpi-mini" style="--accent:#f59e0b;">'
    '<p class="kpi-mini-label">À risque (élevé+critique)</p>'
    f'<p class="kpi-mini-value">{ctx["n_high"]}</p>'
    f'<p class="kpi-mini-sub">{pct_high:.1f}% de l\'effectif</p>'
    '</div>'
    '<div class="kpi-mini" style="--accent:#C9A84C;">'
    '<p class="kpi-mini-label">Score moyen PSY</p>'
    f'<p class="kpi-mini-value">{ctx["avg_score"]:.1f}<span style="font-size:14px;color:#94A3B8;font-weight:600;">/100</span></p>'
    f'<p class="kpi-mini-sub">{score_status}</p>'
    '</div>'
    '</div>'
)
st.markdown(kpi_html, unsafe_allow_html=True)


# ── Init messages ──────────────────────────────────────────────────────────────
GREET = {
    "fr": (
        f"👋 Bonjour ! Je suis votre **Assistante RH Intelligente BOA**.\n\n"
        f"Je peux répondre à vos questions sur les risques RPS, les employés, les statistiques, "
        f"et le fonctionnement du système IA.\n\n"
        f"📌 **Aperçu actuel :** {ctx['total']:,} employés · {ctx['n_crit']} critiques · "
        f"Score moyen {ctx['avg_score']:.1f}/100\n\n"
        f"Comment puis-je vous aider ?"
    ),
    "en": (
        f"👋 Hello! I'm your **BOA Intelligent HR Assistant**.\n\n"
        f"📌 Current overview: {ctx['total']:,} employees · {ctx['n_crit']} critical · "
        f"Avg score {ctx['avg_score']:.1f}/100\n\nHow can I help you?"
    ),
    "ar": (
        f"👋 مرحباً! أنا **مساعدتك الذكية لبنك أفريقيا**.\n\n"
        f"📌 بيانات حالية: {ctx['total']:,} موظف · {ctx['n_crit']} حالة حرجة · "
        f"متوسط النقاط {ctx['avg_score']:.1f}/100\n\nكيف يمكنني مساعدتك؟"
    ),
}

if "messages" not in st.session_state or not st.session_state.messages:
    st.session_state.messages = [{"role": "assistant", "content": GREET.get(lang, GREET["fr"])}]


# ── Chat display ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-title"><span class="bar"></span>Conversation</div>', unsafe_allow_html=True)

with st.container():
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar="🤖" if msg["role"] == "assistant" else "👤"):
            st.markdown(msg["content"])
            if "df" in msg and msg["df"] is not None:
                st.dataframe(msg["df"], use_container_width=True)


# ── Chat input ─────────────────────────────────────────────────────────────────
prompt = st.chat_input({"fr": "Posez votre question ici…",
                        "en": "Ask your question here…",
                        "ar": "اكتب سؤالك هنا…"}.get(lang, "..."))
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    st.session_state.last_assistant_df = None

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Analyse en cours…"):
            resp = respond(prompt, lang, ctx)
        st.markdown(resp)
        df_to_show = st.session_state.get("last_assistant_df")
        if df_to_show is not None:
            st.dataframe(df_to_show, use_container_width=True)

    msg_to_append = {"role": "assistant", "content": resp}
    if df_to_show is not None:
        msg_to_append["df"] = df_to_show
    st.session_state.messages.append(msg_to_append)
    st.session_state.last_assistant_df = None


# ── Quick questions ────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-title"><span class="bar"></span>Suggestions rapides</div>', unsafe_allow_html=True)

QUICK = {
    "fr": [
        ("📊  Combien d'employés à risque ?",         "Combien d'employés sont à risque élevé ou critique ?"),
        ("🚨  Cas critiques actuels",                  "Donne-moi la liste des employés en situation critique."),
        ("📈  Score moyen global",                     "Quel est le score psychosocial moyen ?"),
        ("🏢  Département le plus touché",            "Quel est le département le plus touché par les risques ?"),
        ("📊  Répartition par niveau de risque",      "Donne-moi la répartition des employés par niveau de risque."),
        ("🤖  Performance du modèle IA",              "Quelle est la performance du modèle IA actuel ?"),
    ],
    "en": [
        ("📊  Employees at risk",       "How many employees are at high or critical risk?"),
        ("🚨  Critical cases",          "Give me the list of employees in critical situation."),
        ("📈  Average score",           "What is the average psychosocial score?"),
        ("🏢  Top department",          "Which department has the most employees at risk?"),
        ("📊  Risk distribution",       "Give me the distribution of employees by risk level."),
        ("🤖  AI model performance",    "What is the current AI model performance?"),
    ],
    "ar": [
        ("📊  موظفون معرضون للخطر",     "كم موظفاً معرضون للخطر العالي أو الحرج؟"),
        ("🚨  حالات حرجة",              "كم موظفاً في وضع حرج؟"),
        ("📈  متوسط النتيجة",           "ما هو متوسط النتيجة النفسية الاجتماعية؟"),
    ],
}

questions = QUICK.get(lang, QUICK["fr"])
q_cols = st.columns(min(3, len(questions)))
for i, (label, question) in enumerate(questions):
    with q_cols[i % 3]:
        if st.button(label, key=f"qq_{i}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": question})
            st.session_state.last_assistant_df = None
            resp = respond(question, lang, ctx)
            msg_to_append = {"role": "assistant", "content": resp}
            df_to_show = st.session_state.get("last_assistant_df")
            if df_to_show is not None:
                msg_to_append["df"] = df_to_show
            st.session_state.messages.append(msg_to_append)
            st.rerun()


# ── Clear chat ─────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
_, mid, _ = st.columns([1, 2, 1])
with mid:
    st.markdown('<div id="clear-chat-btn">', unsafe_allow_html=True)
    if st.button("🗑️  Effacer la conversation", key="clear_chat", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": GREET.get(lang, GREET["fr"])}]
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
