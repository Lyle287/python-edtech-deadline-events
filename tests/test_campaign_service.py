from datetime import date

from src.campaign_service import deadline_action


def test_deadline_decision_prioritizes_a_near_due_learner():
    assert deadline_action(date(2026, 10, 26), date(2026, 10, 24)) == "due-soon"
    assert deadline_action(date(2026, 10, 24), date(2026, 10, 24)) == "due-soon"
    assert deadline_action(date(2026, 10, 23), date(2026, 10, 24)) == "overdue"
