from datetime import datetime

def _days(start: datetime, end: datetime) -> int:
    return max(1, (end - start).days + 1)

def decide(doc: dict) -> tuple[bool, str]:
    d = _days(doc["startDate"], doc["endDate"])
    t = doc["type"]
    # 🔸 Simple POC rules:
    # - SICK ≤ 2 days → approve
    # - ANNUAL ≤ 3 days → approve
    # - otherwise → reject
    approved = (t == "SICK" and d <= 2) or (t == "ANNUAL" and d <= 3)
    comment = f"Auto {'approve' if approved else 'reject'}: {t} for {d} day(s)"
    return approved, comment
