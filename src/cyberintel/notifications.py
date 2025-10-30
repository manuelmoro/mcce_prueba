"""Notification handling with analyst approval workflow."""
from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from .models import CredentialLeak, NotificationTemplate, PendingNotification, UserStatus


class NotificationService:
    """Builds and approves notifications based on templates."""

    def __init__(self) -> None:
        self.templates: Dict[str, NotificationTemplate] = {}

    def register_template(self, template: NotificationTemplate) -> None:
        self.templates[template.template_id] = template

    def build_notification(self, leak: CredentialLeak, status: UserStatus, template_id: str) -> PendingNotification:
        template = self.templates[template_id]
        return PendingNotification(
            leak=leak,
            user_status=status,
            template=template,
            creado_en=datetime.utcnow(),
        )

    def approve_notification(self, notification: PendingNotification, analyst: str) -> PendingNotification:
        notification.approve(analyst=analyst)
        return notification

    def list_templates(self) -> List[NotificationTemplate]:
        return list(self.templates.values())


DEFAULT_TEMPLATE = NotificationTemplate(
    template_id="default",
    subject="Credenciales comprometidas detectadas",
    body=(
        "Se ha identificado una filtración de credenciales asociada a tu cuenta. "
        "Por favor, sigue las instrucciones del equipo de seguridad para restablecer tus accesos."
    ),
)
