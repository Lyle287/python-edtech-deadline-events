from datetime import date

from src.campaign_service import LearnerDeadline, deliver_deadline_notice
from src.infrai_client import InfraiEmailClient


def main() -> None:
    recipient = __import__("os").environ["DEMO_EMAIL_TO"]
    item = LearnerDeadline(recipient, "Learner", "Python Foundations", date.today())
    report = deliver_deadline_notice(InfraiEmailClient(), item, date.today())
    print(report)


if __name__ == "__main__":
    main()
