"""
Page Import HR — Permet à un utilisateur RH d'importer un fichier Excel HR Access
sans passer par la ligne de commande.
"""

import sys
from pathlib import Path

import streamlit as st

# S'assurer que /app est dans le path pour importer etl_hr
sys.path.insert(0, "/app")

from etl_hr import db as etl_db
from etl_hr import main as etl_main
from etl_hr.mapping import IGNORED_SHEETS, INSERTION_ORDER, SHEET_MAPPINGS

# ════════════════════════════════════════════════════════════════════════════
# 1. Vérification connexion DB
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 🔌 Vérification de la connexion")

try:
    ok = etl_db.ping()
    if ok:
        st.markdown(
            """
<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-left:4px solid #16A34A;
            border-radius:10px;padding:12px 16px;margin-bottom:14px;">
  <p style="margin:0;font-size:13px;font-weight:700;color:#15803D;">
    ✅ Connexion PostgreSQL OK
  </p>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.error("❌ Impossible de se connecter à PostgreSQL")
        st.stop()
except Exception as e:
    st.error(f"❌ Erreur connexion DB : {e}")
    st.stop()


# ════════════════════════════════════════════════════════════════════════════
# 2. Format attendu
# ════════════════════════════════════════════════════════════════════════════
with st.expander("📋 Sheets attendues dans le fichier Excel", expanded=False):
    EXPECTED_SHEETS = list(SHEET_MAPPINGS.keys())

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**✅ Sheets traitées**")
        for sheet in EXPECTED_SHEETS:
            spec = SHEET_MAPPINGS.get(sheet, {})
            table = spec.get("table", sheet) if isinstance(spec, dict) else sheet
            st.markdown(f"- `{sheet}` → table `{table}`")
    with col2:
        st.markdown("**⏭️ Sheets ignorées**")
        if not IGNORED_SHEETS:
            st.caption("_Aucune_")
        for sheet, reason in IGNORED_SHEETS.items():
            r = str(reason)
            st.markdown(f"- `{sheet}` — _{r[:60]}…_" if len(r) > 60 else f"- `{sheet}` — _{r}_")

    st.markdown("---")
    st.markdown(
        "**Format attendu de chaque sheet** : "
        "ligne 1 = titre · ligne 2 = vide · **ligne 3 = en-têtes** · "
        "ligne 4 = exemple (ignoré) · ligne 5+ = données."
    )


# ════════════════════════════════════════════════════════════════════════════
# 3. Upload
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 1️⃣ Upload du fichier Excel")
uploaded = st.file_uploader(
    "Glisser-déposer le fichier .xlsx exporté depuis HR Access",
    type=["xlsx", "xls"],
    key="hr_upload",
    label_visibility="collapsed",
)

if uploaded is None:
    st.markdown(
        "<p style='color:#0F172A;font-size:14px;font-weight:600;margin:8px 0;'>"
        "ℹ️ Aucun fichier chargé. Glisse ton fichier Excel HR Access ci-dessus pour commencer."
        "</p>",
        unsafe_allow_html=True,
    )
    st.stop()


# ════════════════════════════════════════════════════════════════════════════
# 4. Sauvegarde temporaire + Dry-run (lecture + validation)
# ════════════════════════════════════════════════════════════════════════════
tmp_path = Path("/tmp") / uploaded.name
tmp_path.write_bytes(uploaded.getvalue())

st.markdown("### 2️⃣ Validation du fichier")

with st.spinner("Lecture et validation en cours…"):
    try:
        records_by_table = etl_main.process_file(str(tmp_path))
    except Exception as e:
        st.error(f"❌ Erreur lors de la lecture : {e}")
        st.stop()

if not records_by_table:
    st.warning("⚠️ Aucune donnée détectée dans le fichier.")
    st.stop()

# Affichage récap
st.markdown("**Résumé des données détectées :**")
total = 0
for sheet_name, info in records_by_table.items():
    n = int(info.get("rows", 0) or 0)
    tbl = info.get("spec", {}).get("table", sheet_name)
    if n > 0:
        total += n
        st.markdown(f"- 📊 `{sheet_name}` → table `{tbl}` : **{n:,}** lignes")

st.markdown(
    f"""
<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-left:4px solid #16A34A;
            border-radius:10px;padding:12px 16px;margin-top:10px;">
  <p style="margin:0;font-size:13px;font-weight:700;color:#15803D;">
    ✅ {total:,} lignes prêtes à être insérées
  </p>
</div>
""",
    unsafe_allow_html=True,
)


# ════════════════════════════════════════════════════════════════════════════
# 5. Confirmation + insertion
# ════════════════════════════════════════════════════════════════════════════
st.markdown("### 3️⃣ Lancer l'insertion")

st.info(
    "L'import utilise `ON CONFLICT DO NOTHING` — les doublons sont ignorés. "
    "Le pipeline Airflow RPS les reprendra au prochain cycle mensuel."
)

if st.button("🚀 Lancer l'import dans PostgreSQL", type="primary", use_container_width=True):
    with st.spinner("Insertion en cours…"):
        try:
            result = etl_main.insert_all(records_by_table)
            inserted_total = sum(result.values()) if isinstance(result, dict) else 0
            st.toast(f"✅ {inserted_total:,} lignes insérées", icon="🎉")
            st.markdown(
                f"""
<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-left:4px solid #16A34A;
            border-radius:10px;padding:14px 18px;margin-top:14px;">
  <p style="margin:0;font-size:14px;font-weight:700;color:#15803D;">
    🎉 Import terminé avec succès
  </p>
  <p style="margin:4px 0 0;font-size:12px;color:#166534;">
    {inserted_total:,} nouvelles lignes insérées dans la base de données.
    Les données seront prises en compte au prochain cycle du pipeline RPS.
  </p>
</div>
""",
                unsafe_allow_html=True,
            )
        except Exception as e:
            st.error(f"❌ Erreur lors de l'insertion : {e}")
