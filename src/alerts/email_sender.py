"""
email_sender.py — Module d'alertes email SMTP (couche src)
=============================================================
Fournit une interface haut-niveau pour l'envoi des alertes RPS.
Délègue l'envoi effectif à dags/utils/email_utils.py.

Usage :
    from src.alerts.email_sender import AlertSender
    sender = AlertSender()
    sender.send_risk_alert(employee_dict, "2026-01", "XGBoost")
"""
import os
import sys
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

log = logging.getLogger(__name__)


class AlertSender:
    """Gère l'envoi des différents types d'alertes email."""

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.smtp_from = os.getenv("SMTP_FROM", self.smtp_user)
        self.recipients = [
            r.strip() for r in os.getenv("ALERT_RECIPIENTS", "").split(",")
            if r.strip()
        ]

    @property
    def is_configured(self) -> bool:
        return bool(self.smtp_user and self.smtp_password)

    def _send(self, to_list: list, subject: str, html_body: str):
        """Envoie un email HTML via SMTP."""
        if not self.is_configured:
            log.info(f"[EMAIL] SMTP non configuré — simulation envoi à {to_list}")
            log.info(f"[EMAIL] Sujet : {subject}")
            return False

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.smtp_from
        msg["To"] = ", ".join(to_list)
        msg.attach(MIMEText(html_body, "html", "utf-8"))

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as s:
                s.starttls()
                s.login(self.smtp_user, self.smtp_password)
                s.sendmail(self.smtp_from, to_list, msg.as_string())
            log.info(f"[EMAIL] ✉️  Envoyé à {to_list} — {subject}")
            return True
        except Exception as e:
            log.error(f"[EMAIL] Erreur d'envoi : {e}")
            return False

    def send_risk_alert(self, employee: dict, mois_cycle: str, model_name: str):
        """Envoie une alerte de risque pour un employé."""
        # Déléguer à dags/utils/email_utils pour les templates HTML
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "dags"))
        try:
            from utils.email_utils import send_employee_alert
            send_employee_alert(employee, mois_cycle, model_name, self.recipients)
        except ImportError:
            log.warning("[EMAIL] Fallback — envoi simplifié")
            subject = f"⚠️ Alerte RPS — {employee.get('prenom', '')} {employee.get('nom_naissance', '')}"
            html = f"<h2>Alerte RPS</h2><p>Score PSY: {employee.get('score_psy', 0)}</p>"
            self._send(self.recipients, subject, html)

    def send_department_alert(self, dept_stats: dict, top_employes: list, mois_cycle: str):
        """Envoie une alerte département."""
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "dags"))
        try:
            from utils.email_utils import send_dept_alert
            send_dept_alert(dept_stats, top_employes, mois_cycle, self.recipients)
        except ImportError:
            log.warning("[EMAIL] Fallback — envoi département simplifié")

    def send_new_champion_alert(self, champion: dict, mois_cycle: str):
        """Envoie une notification de nouveau champion ML."""
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "dags"))
        try:
            from utils.email_utils import send_champion_alert
            send_champion_alert(champion, mois_cycle, self.recipients)
        except ImportError:
            log.warning("[EMAIL] Fallback — envoi champion simplifié")
