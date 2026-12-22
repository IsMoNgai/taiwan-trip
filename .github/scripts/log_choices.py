"""Add one submission to CHOICES.md, keeping only stops and dates that are on the page."""
import html
import os
import re
from datetime import datetime, timedelta, timezone

# GitHub accounts Mo has confirmed, in lower case, and who each one is.
CONFIRMED = {"ismongai": "Mo"}

LOG = "CHOICES.md"
MAX_LOG_BYTES = 500_000
CHOICES = ("想去", "不想去")


def known_days_and_stops(page):
    """Every day heading and stop name the page can submit."""
    main = page[page.index('<div class="band" id="days">'):page.index('<div class="band end">')]
    text = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    dates = [text(d) for d in re.findall(r'<span class="date">(.*?)</span>', main)]
    routes = [text(b) for b in re.findall(r'<button type="button" aria-pressed="[a-z]+" aria-controls="r\d">(.*?)</button>', main)]
    days = set(dates) | {f"{d}路線 {r}" for d in dates for r in routes}
    stops = set()
    for time, name in re.findall(r"<li><time>(.*?)</time><div><b>(.*?)</b>", main):
        time, name = text(time), text(name)
        if "/" in time:
            days.add(time)
            stops.update(name.split("、"))
        else:
            stops.add(f"{time} {name}")
    return days, stops


def read_choices(body, days, stops):
    picked = {c: [] for c in CHOICES}
    choice = day = None
    for line in body[:20_000].splitlines():
        line = line.strip()
        if line.startswith("【"):
            choice = next((c for c in CHOICES if line == f"【{c}】"), None)
            day = None
        elif line in days:
            day = line
        elif line.startswith("・") and choice and day and line[1:] in stops:
            entry = f"{day}：{line[1:]}"
            if entry not in picked[choice]:
                picked[choice].append(entry)
    return picked


def main():
    with open("index.html", encoding="utf-8") as f:
        picked = read_choices(os.environ["ISSUE_BODY"], *known_days_and_stops(f.read()))
    full = os.path.exists(LOG) and os.path.getsize(LOG) > MAX_LOG_BYTES
    logged = any(picked.values()) and not full
    if logged:
        user = re.sub(r"[^A-Za-z0-9\-\[\]]", "", os.environ["ISSUE_USER"])
        who = CONFIRMED.get(user.lower())
        sent = datetime.strptime(os.environ["ISSUE_TIME"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        local = sent.astimezone(timezone(timedelta(hours=8)))
        lines = [
            f"\n## {local:%Y-%m-%d %H:%M}（台灣時間）\n",
            f"- 帳號：`{user}`，" + (f"✅ 已確認是 {who}" if who else "⚠️ 未確認身分"),
            f"- 提交：#{int(os.environ['ISSUE_NUMBER'])}",
        ]
        for c in CHOICES:
            lines.append(f"- {c}：" + ("" if picked[c] else "沒有"))
            lines += [f"  - {p}" for p in picked[c]]
        with open(LOG, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
        f.write(f"logged={'true' if logged else 'false'}\n")


if __name__ == "__main__":
    main()
