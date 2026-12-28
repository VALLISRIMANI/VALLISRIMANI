"""Draws assets/stats.svg from GitHub's own API. Run by .github/workflows/stats.yml."""
import json, os, urllib.request

USER = "VALLISRIMANI"
QUERY = """query($u:String!){user(login:$u){
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
 contributionsCollection{contributionCalendar{totalContributions
 weeks{contributionDays{contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:          # fail loudly, so the last good card is kept
        raise SystemExit(data["errors"])
    return data["data"]["user"]

def streaks(days):
    longest = run = 0
    for n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # a day with no commit yet does not break the current streak
    tail = days[:-1] if days and not days[-1] else days
    current = 0
    for n in reversed(tail):
        if not n: break
        current += 1
    return current, longest

def draw(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]]
    current, longest = streaks([n for w in weeks for n in w])
    totals = [sum(w) for w in weeks]
    top = max(totals) or 1
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 220" font-family="Segoe UI,Helvetica,Arial,sans-serif">']
    stats = [(cal["totalContributions"], "contributions in the last year", "#6366f1"),
             (current, "day current streak", "#e5604d"),
             (longest, "day best streak this year", "#0d9488"),
             (user["repositories"]["totalCount"], "public repositories", "#6366f1")]
    for i, (value, label, color) in enumerate(stats):
        x = 20 + i * 210
        out.append(f'<text x="{x}" y="42" font-size="34" font-weight="700" fill="{color}">{value}</text>'
                   f'<text x="{x}" y="64" font-size="13" fill="#7d8590">{label}</text>')
    step = 800 / len(totals)
    for i, t in enumerate(totals):
        h = max(3, t / top * 100)
        out.append(f'<rect x="{20 + i*step:.1f}" y="{190-h:.1f}" width="{step-4:.1f}" height="{h:.1f}" rx="2" fill="#0d9488"/>')
    out.append('<text x="20" y="212" font-size="12" fill="#7d8590">Weekly contributions</text></svg>')
    return "\n".join(out)

if __name__ == "__main__":
    svg = draw(fetch())
    with open("assets/stats.svg", "w") as f:
        f.write(svg)
