from html import escape
from app.domain.notification import NotificationChannel, NotificationRequest


def build_notification_content(req: NotificationRequest) -> tuple[str, str, str]:
    """
    Retourne (subject, plain_text, html_body) pour un message clair et bien structuré.
    """
    name_safe = escape(req.recipient_name)
    event_safe = escape(req.event_type)

    default_subject = f"CampusConnect — Notification ({req.event_type})"
    subject = (req.subject or default_subject).strip()

    if req.message and req.message.strip():
        body_text = req.message.strip()
    else:
        body_text = (
            f"Bonjour {req.recipient_name},\n\n"
            f"Une nouvelle activité liée à l'événement '{req.event_type}' a été enregistrée "
            f"sur votre espace CampusConnect."
        )

    meta_rows = ""
    if req.metadata:
        for key, value in req.metadata.items():
            meta_rows += (
                f"<tr>"
                f"<td style='padding:6px 10px;border-bottom:1px solid #e5e7eb;font-weight:600;color:#374151;'>{escape(str(key))}</td>"
                f"<td style='padding:6px 10px;border-bottom:1px solid #e5e7eb;color:#111827;'>{escape(str(value))}</td>"
                f"</tr>"
            )

    meta_block = ""
    if meta_rows:
        meta_block = (
            f"<table style='width:100%;border-collapse:collapse;margin-top:16px;background:#f9fafb;border-radius:6px;'>"
            f"{meta_rows}"
            f"</table>"
        )

    body_html_text = escape(body_text).replace("\n", "<br>")
    html_body = f"""\
<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"></head>
<body style="margin:0;padding:24px;background-color:#f3f4f6;font-family:Arial,sans-serif;">
  <div style="max-width:580px;margin:0 auto;background:#ffffff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.06);">
    <div style="background:#1e3a8a;color:#ffffff;padding:20px 24px;">
      <div style="font-size:12px;text-transform:uppercase;letter-spacing:1px;opacity:0.85;">CampusConnect</div>
      <h2 style="margin:6px 0 0;font-size:19px;font-weight:600;">{escape(subject)}</h2>
    </div>
    <div style="padding:24px;color:#1f2937;line-height:1.6;font-size:15px;">
      <p style="margin-top:0;">Bonjour <strong>{name_safe}</strong>,</p>
      <p>{body_html_text}</p>
      {meta_block}
      <p style="margin-top:24px;font-size:12px;color:#6b7280;">
        Canal sélectionné : <strong>{req.channel.value}</strong> • Événement : <strong>{event_safe}</strong>
      </p>
    </div>
    <div style="background:#f9fafb;padding:14px 24px;text-align:center;font-size:12px;color:#6b7280;border-top:1px solid #e5e7eb;">
      Message automatique envoyé par CampusConnect Notification Service
    </div>
  </div>
</body>
</html>
"""

    if req.channel == NotificationChannel.WHATSAPP:
        whatsapp_text = f"*CampusConnect — {subject}*\n\n{body_text}"
        return subject, whatsapp_text, html_body

    return subject, body_text, html_body