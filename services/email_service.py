"""
email_service.py  –  Gmail SMTP mailer (v2)

Fixes vs original:
  • Accepts List[str] for To/CC/BCC (multi-recipient)
  • Detailed exception logging (exact SMTP error shown, not just "Failed")
  • Sends both plain-text + HTML parts (better deliverability)
  • ssl.create_default_context() for proper certificate validation
  • Reads credentials from config.settings (consistent with rest of app)
  • validate_email works on lists
"""

import smtplib
import ssl
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Union

from config import settings
from utils.logger import agent_logger

_EMAIL_RE = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


class EmailService:
    def __init__(self):
        self.smtp_host     = settings.SMTP_HOST      # smtp.gmail.com
        self.smtp_port     = settings.SMTP_PORT      # 465
        self.smtp_email    = settings.SMTP_EMAIL
        self.smtp_password = settings.SMTP_PASSWORD

    # ── Validation ─────────────────────────────────────────────────────
    @staticmethod
    def _valid(addr: str) -> bool:
        return bool(_EMAIL_RE.match(addr.strip()))

    def _validate_list(self, addresses: List[str], label: str) -> List[str]:
        good, bad = [], []
        for a in addresses:
            (good if self._valid(a) else bad).append(a.strip())
        if bad:
            agent_logger.warning(f"[EmailService] Invalid {label} address(es) skipped: {bad}")
        return good

    # ── Send ────────────────────────────────────────────────────────────
    def send_email(
        self,
        to_addresses:  Union[List[str], str],
        subject:       str,
        body:          str,
        cc_addresses:  List[str] | None = None,
        bcc_addresses: List[str] | None = None,
    ) -> bool:
        """
        Send an email to one or more recipients.

        Parameters
        ----------
        to_addresses  : str or list – primary recipients
        subject       : email subject
        body          : plain-text body (HTML version auto-generated)
        cc_addresses  : optional CC list
        bcc_addresses : optional BCC list (hidden from headers)

        Returns True on success, False on any error.
        """

        # Normalise to lists
        if isinstance(to_addresses, str):
            to_addresses = [to_addresses]
        cc_addresses  = cc_addresses  or []
        bcc_addresses = bcc_addresses or []

        # Validate each group
        to_list  = self._validate_list(to_addresses,  "To")
        cc_list  = self._validate_list(cc_addresses,  "CC")
        bcc_list = self._validate_list(bcc_addresses, "BCC")

        if not to_list:
            agent_logger.error("[EmailService] No valid To recipients after validation.")
            return False

        # Guard: credentials present
        if not self.smtp_email or not self.smtp_password:
            agent_logger.error(
                "[EmailService] SMTP_EMAIL or SMTP_PASSWORD missing from .env"
            )
            return False

        # Build MIME message
        msg = MIMEMultipart("alternative")
        msg["From"]    = self.smtp_email
        msg["To"]      = ", ".join(to_list)
        msg["Subject"] = subject
        if cc_list:
            msg["Cc"] = ", ".join(cc_list)

        # Plain text + HTML (clients use whichever they prefer)
        msg.attach(MIMEText(body, "plain"))
        msg.attach(MIMEText(self._html_wrap(body), "html"))

        all_recipients = to_list + cc_list + bcc_list

        # SMTP send
        try:
            agent_logger.info(
                f"[EmailService] Connecting to {self.smtp_host}:{self.smtp_port}"
            )
            context = ssl.create_default_context()

            if self.smtp_port == 465:
                # SSL from the start (Gmail default)
                with smtplib.SMTP_SSL(
                    self.smtp_host, self.smtp_port, context=context
                ) as server:
                    server.login(self.smtp_email, self.smtp_password)
                    server.sendmail(self.smtp_email, all_recipients, msg.as_string())

            elif self.smtp_port in (587, 25):
                # STARTTLS
                with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(self.smtp_email, self.smtp_password)
                    server.sendmail(self.smtp_email, all_recipients, msg.as_string())

            else:
                agent_logger.error(
                    f"[EmailService] Unsupported SMTP port: {self.smtp_port}"
                )
                return False

            agent_logger.info(
                f"[EmailService] ✅ Sent '{subject}' → "
                f"{len(to_list)} To, {len(cc_list)} CC, {len(bcc_list)} BCC"
            )
            return True

        # ── Specific SMTP errors with actionable messages ────────────
        except smtplib.SMTPAuthenticationError:
            agent_logger.error(
                "[EmailService] ❌ Authentication failed!\n"
                "   → Your Gmail password was rejected.\n"
                "   → You MUST use a 16-character App Password, not your real password.\n"
                "   → Enable 2FA first, then visit: "
                "https://myaccount.google.com/apppasswords"
            )
        except smtplib.SMTPRecipientsRefused as exc:
            agent_logger.error(
                f"[EmailService] ❌ Recipient(s) refused by Gmail: {exc.recipients}"
            )
        except smtplib.SMTPSenderRefused as exc:
            agent_logger.error(
                f"[EmailService] ❌ Sender address refused: {exc}"
            )
        except smtplib.SMTPDataError as exc:
            agent_logger.error(
                f"[EmailService] ❌ Data error (message rejected): {exc}"
            )
        except smtplib.SMTPConnectError as exc:
            agent_logger.error(
                f"[EmailService] ❌ Could not connect to {self.smtp_host}:{self.smtp_port} — "
                f"check your internet/firewall: {exc}"
            )
        except smtplib.SMTPException as exc:
            agent_logger.error(f"[EmailService] ❌ SMTP error: {exc}")
        except OSError as exc:
            agent_logger.error(
                f"[EmailService] ❌ Network/OS error: {exc}"
            )
        except Exception as exc:
            agent_logger.error(
                f"[EmailService] ❌ Unexpected error: {exc}"
            )

        return False

    # ── HTML wrapper ───────────────────────────────────────────────────
    @staticmethod
    def _html_wrap(text: str) -> str:
        """Convert plain text to a clean HTML email body."""
        escaped = (
            text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\n", "<br>\n")
        )
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    body   {{ margin:0; padding:0; background:#f4f4f4;
              font-family: Arial, sans-serif; }}
    .wrap  {{ max-width:600px; margin:32px auto; background:#ffffff;
              border-radius:8px; overflow:hidden;
              box-shadow:0 2px 8px rgba(0,0,0,.10); }}
    .body  {{ padding:32px 36px; font-size:15px;
              line-height:1.7; color:#333333; }}
    .footer{{ padding:16px 36px; background:#f9f9f9;
              font-size:12px; color:#999999;
              border-top:1px solid #eeeeee; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="body">{escaped}</div>
    <div class="footer">This email was generated by AI Email Automation Agent.</div>
  </div>
</body>
</html>"""


# Singleton
mailer = EmailService()