from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .infrai_client import EmailReceipt, InfraiEmailClient


@dataclass(frozen=True)
class LearnerDeadline:
    learner_email: str
    learner_name: str
    course_title: str
    deadline: date


@dataclass(frozen=True)
class DeliveryReport:
    learner_email: str
    message_id: str
    opened: bool
    bounced: bool
    action: str


def deadline_action(deadline: date, today: date) -> str:
    days_left = (deadline - today).days
    if days_left < 0:
        return "overdue"
    if days_left <= 2:
        return "due-soon"
    return "on-track"


def deliver_deadline_notice(client: InfraiEmailClient, item: LearnerDeadline, today: date) -> DeliveryReport:
    action = deadline_action(item.deadline, today)
    subject = f"{item.course_title}: {action} deadline reminder"
    body = f"Hello {item.learner_name}, your {item.course_title} deadline is {item.deadline.isoformat()}."
    receipt: EmailReceipt = client.send(item.learner_email, subject, body)
    events = client.events(receipt.message_id)
    names = {str(event.get("type", event.get("event", ""))).lower() for event in events}
    return DeliveryReport(item.learner_email, receipt.message_id, "open" in names, "bounce" in names, action)
