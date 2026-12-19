"""Email alerts for open tasks (run by .github/workflows/alerts.yml).

A task with `alert: "HH:MM"` gets one email when, at that time (Europe/Rome)
on its due day, it is still not done. `alertSent` stores the due day already
mailed, so each due day mails once. Late tasks mail once on the next run.
Tasks with no date count as due every day.
"""
import json
import os
import re
import smtplib
import urllib.request
from datetime import datetime
from email.message import EmailMessage
from zoneinfo import ZoneInfo

DB = "https://groceries-d6616-default-rtdb.europe-west1.firebasedatabase.app/taskApp/tasks"
APP = "https://stefanoamato93-wq.github.io/tasks/"
MO = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]

USER = os.environ["GMAIL_USER"]
PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
TO = os.environ.get("ALERT_TO") or USER


def due_day(due):
    """Return the due day as YYYY-MM-DD, like dueDate() in index.html."""
    if not due:
        return None
    s = str(due).strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return "-".join(m.groups())
    m = re.match(r"^(\d{1,2}) (\w{3})\w* (\d{4})", s)
    if m and m.group(2).lower() in MO:
        return f"{m.group(3)}-{MO.index(m.group(2).lower()) + 1:02d}-{int(m.group(1)):02d}"
    return None


def main():
    now = datetime.now(ZoneInfo("Europe/Rome"))
    today, hhmm = now.strftime("%Y-%m-%d"), now.strftime("%H:%M")
    with urllib.request.urlopen(DB + ".json", timeout=30) as r:
        tasks = json.load(r) or {}

    due_alerts = []
    for tid, t in tasks.items():
        if not isinstance(t, dict) or t.get("done") or not t.get("alert"):
            continue
        day = due_day(t.get("due")) or today
        if t.get("alertSent") == day:
            continue
        if day > today or (day == today and hhmm < t["alert"]):
            continue
        due_alerts.append((tid, t, day))

    if not due_alerts:
        print("No alerts due.")
        return

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(USER, PASSWORD)
        for tid, t, day in due_alerts:
            msg = EmailMessage()
            msg["From"], msg["To"] = USER, TO
            msg["Subject"] = f"Task non fatta: {t.get('title', '')}"
            msg.set_content(
                f"Non hai ancora completato: {t.get('title', '')}\n"
                f"Categoria: {t.get('list') or 'Inbox'}\n"
                f"Scadenza: {day}, avviso alle {t['alert']}\n\n{APP}\n"
            )
            smtp.send_message(msg)
            req = urllib.request.Request(
                f"{DB}/{tid}.json", data=json.dumps({"alertSent": day}).encode(),
                method="PATCH", headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=30).close()
            print(f"Sent: {t.get('title')}")


if __name__ == "__main__":
    main()
