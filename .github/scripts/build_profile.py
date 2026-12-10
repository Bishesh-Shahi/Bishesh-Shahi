#!/usr/bin/env python3
"""Rebuilds the profile README and its SVGs from live GitHub data.

Runs in GitHub Actions on a schedule. Standard library only.
    python .github/scripts/build_profile.py                 # live data
    python .github/scripts/build_profile.py --fixture f.json  # offline test
Env: GH_USER, GITHUB_TOKEN (optional), REDACT_TERMS (comma-separated, optional).
"""
import json, os, re, sys, statistics, urllib.request
from datetime import datetime, timedelta, timezone
from html import escape, unescape

USER = os.environ.get("GH_USER", "Bishesh-Shahi")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
REDACT = [t.strip().lower() for t in os.environ.get("REDACT_TERMS", "").split(",") if t.strip()]
SHOW_CLOSED_PRS = True      # set False to hide upstream PRs closed without merge
STALE_DAYS = 7              # latest push older than this -> WARN
SCHEDULE = "6h"
try:
    from zoneinfo import ZoneInfo
    TZ, TZ_LABEL = ZoneInfo("America/Chicago"), "CT"
except Exception:
    TZ, TZ_LABEL = timezone.utc, "UTC"

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
GREEN, BLUE, GOLD, PURPLE, GREY, WHITE, YELLOW = "#3fb950", "#58a6ff", "#f0b429", "#d2a8ff", "#7d8590", "#e6edf3", "#d29922"


# ------------------------------------------------------------------ fetching
def _get(url, accept="application/vnd.github+json", raw=False):
    headers = {"Accept": accept, "User-Agent": f"{USER}-profile-builder", "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8")
    return body if raw else json.loads(body)


def _graphql_days():
    q = """query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{
           weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", method="POST",
                                 data=json.dumps({"query": q, "variables": {"l": USER}}).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "profile-builder"})
    with urllib.request.urlopen(req, timeout=30) as r:
        weeks = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def _html_days():
    html = _get(f"https://github.com/users/{USER}/contributions", accept="text/html", raw=True)
    tips = {m.group(1): unescape(m.group(2)) for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html)}
    days = []
    for td in re.findall(r"<td\b[^>]*data-date=[^>]*>", html):
        date = re.search(r'data-date="([\d-]+)"', td).group(1)
        idm = re.search(r'\bid="([^"]+)"', td)
        tip = tips.get(idm.group(1), "") if idm else ""
        n = re.match(r"\s*(\d[\d,]*)", tip)
        days.append((date, int(n.group(1).replace(",", "")) if n else 0))
    return sorted(days)


def fetch():
    data = {"now": datetime.now(timezone.utc).isoformat()}
    data["user"] = _get(f"https://api.github.com/users/{USER}")
    data["repos"] = _get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=pushed")
    try:
        data["prs"] = _get(f"https://api.github.com/search/issues?q=author:{USER}+type:pr+-user:{USER}&per_page=50&sort=created&order=desc")["items"]
    except Exception as e:
        print("warn: PR search failed:", e); data["prs"] = []
    try:
        data["events"] = _get(f"https://api.github.com/users/{USER}/events/public?per_page=100")
    except Exception as e:
        print("warn: events failed:", e); data["events"] = []
    days = []
    try:
        days = _html_days()
    except Exception as e:
        print("warn: calendar html failed:", e)
    if len(days) < 300 and TOKEN:
        try:
            days = _graphql_days()
        except Exception as e:
            print("warn: graphql calendar failed:", e)
    data["days"] = days
    return data


# ------------------------------------------------------------------ helpers
def redacted(*texts):
    blob = " ".join(t or "" for t in texts).lower()
    return any(term in blob for term in REDACT)


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def ago(ts, now):
    s = (now - ts).total_seconds()
    if s < 3600: return f"{max(1, int(s // 60))}m ago"
    if s < 86400: return f"{int(s // 3600)}h ago"
    return f"{int(s // 86400)}d ago"


def local(ts, fmt="%b %d, %H:%M"):
    return ts.astimezone(TZ).strftime(fmt).replace(" 0", " ") + f" {TZ_LABEL}"


def pr_tag(m, long=False):
    parts = []
    if m["merged"]: parts.append(f"{m['merged']} merged")
    if m["open"]: parts.append(f"{m['open']} in review")
    if not parts: parts.append(f"{len(m['prs'])} opened")
    return " · ".join(parts) + (" upstream" if long else "") if long else "[" + " · ".join(parts) + "]"


def md(s):
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


# ------------------------------------------------------------------ model
def build_model(data):
    now = parse_ts(data["now"])
    repos = [r for r in data["repos"] if not r.get("fork") and r["name"].lower() != USER.lower()
             and not redacted(r["name"], r.get("description"))]
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    latest = max(repos, key=lambda r: r["pushed_at"]) if repos else None

    prs = []
    for it in data.get("prs", []):
        repo = it["repository_url"].split("/repos/")[-1]
        if redacted(repo, it.get("title")):
            continue
        merged = bool((it.get("pull_request") or {}).get("merged_at"))
        state = "merged" if merged else it["state"]
        if state == "closed" and not SHOW_CLOSED_PRS:
            continue
        prs.append({"repo": repo, "number": it["number"], "title": it["title"], "url": it["html_url"],
                    "state": state, "created": it["created_at"]})

    events = []
    for e in data.get("events", []):
        repo, p, t = e["repo"]["name"], e.get("payload") or {}, e["type"]
        if repo.lower() == f"{USER}/{USER}".lower() or redacted(repo, json.dumps(p)[:2000]):
            continue
        ts = parse_ts(e["created_at"])
        if t == "PushEvent":
            ev = ("push", f"→ `{(p.get('ref') or '').replace('refs/heads/', '')}`")
        elif t == "PullRequestEvent":
            pr = p.get("pull_request") or {}
            act = "merged" if p.get("action") == "closed" and pr.get("merged") else p.get("action", "")
            title = pr.get("title") or next((x["title"] for x in prs if x["repo"] == repo and x["number"] == pr.get("number")), "")
            ev = (f"pr.{act}", f"#{pr.get('number', '')} {title}".strip())
        elif t == "PullRequestReviewEvent":
            ev = ("review", f"#{(p.get('pull_request') or {}).get('number', '')}")
        elif t == "CreateEvent" and p.get("ref_type") == "repository":
            ev = ("create", "new repository")
        elif t == "ReleaseEvent":
            ev = ("release", (p.get("release") or {}).get("tag_name", ""))
        elif t == "ForkEvent":
            ev = ("fork", "forked to contribute")
        else:
            continue
        key = (ev[0], repo, ev[1])
        if events and events[-1]["key"] == key:
            continue
        events.append({"key": key, "ts": ts, "event": ev[0], "repo": repo, "detail": ev[1]})

    days = data.get("days") or []
    counts = [c for _, c in days]
    total = sum(counts)
    c30 = sum(counts[-30:])
    c14 = sum(counts[-14:])
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur, i = 0, len(counts) - 1
    if counts and counts[-1] == 0:
        i -= 1
    while i >= 0 and counts[i] > 0:
        cur += 1; i -= 1
    busiest = max(days, key=lambda d: d[1]) if days else ("", 0)
    weeks = []
    for k in range(0, len(days), 7):
        chunk = days[k:k + 7]
        weeks.append((chunk[0][0], sum(c for _, c in chunk)))
    wt = [w for _, w in weeks]
    mu = statistics.fmean(wt) if wt else 0
    sd = statistics.pstdev(wt) if len(wt) > 1 else 0
    anomalies = [i for i, w in enumerate(wt) if sd and (w - mu) / sd >= 2 and w >= 10]

    pushed_ts = parse_ts(latest["pushed_at"]) if latest else None
    stale = (pushed_ts is None) or (now - pushed_ts) > timedelta(days=STALE_DAYS)
    return {
        "now": now, "repos": repos, "repo_count": len(repos), "stars": stars, "latest": latest,
        "pushed_ts": pushed_ts, "stale": stale, "prs": prs, "events": events,
        "merged": sum(p["state"] == "merged" for p in prs), "open": sum(p["state"] == "open" for p in prs),
        "days": days, "total": total, "c30": c30, "c14": c14, "longest": longest, "current": cur,
        "busiest": busiest, "weeks": weeks, "mu": mu, "sd": sd, "anomalies": anomalies,
    }


# ------------------------------------------------------------------ hero terminal
def hero(m):
    now = m["now"]
    projects = []
    for p in m["prs"]:
        n = p["repo"].split("/")[1].lower()
        if n not in projects:
            projects.append(n)
    proj = " · ".join(projects[:3]) or "none yet"
    latest_name = (m["latest"]["name"] if m["latest"] else "n/a")[:26]
    ship_tag = f"[pushed {ago(m['pushed_ts'], now)}]" if m["pushed_ts"] else "[no pushes]"
    rows = [
        ("OK", "bronze", "bs_computer_science", "winona state", "[4.0 yrs]"),
        ("OK", "silver", "event_streaming", "insurance", "[2M events/day]"),
        ("OK", "silver", "claims_lakehouse", "healthcare", "[5M rows/day]"),
        ("OK" if m["prs"] else "WARN", "silver", "upstream_oss", proj, pr_tag(m)),
        ("WARN" if m["stale"] else "OK", "gold", "latest_ship", latest_name, ship_tag),
        ("OK", "gold", "bishesh_shahi", "", f"[{m['total']} contribs/yr]"),
    ]
    warns = sum(r[0] == "WARN" for r in rows)
    passes = len(rows) - warns
    W, H = 880, 400
    css = f"""
text{{font-family:{MONO};font-size:15px;white-space:pre}}
.d{{fill:{GREY}}} .u{{fill:{GREEN};font-weight:700}} .p{{fill:{BLUE};font-weight:700}} .c{{fill:{WHITE}}}
.ok{{fill:{GREEN};font-weight:700}} .warn{{fill:{YELLOW};font-weight:700}} .n{{fill:{WHITE}}} .t{{fill:{PURPLE}}}
.g{{fill:{GOLD};font-weight:700}} .live{{fill:{GREEN}}}
.ln{{opacity:0;animation:in .35s ease-out forwards}}
@keyframes in{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
.type{{clip-path:inset(0 100% 0 0);animation:type 1.1s steps(34) .3s forwards}}
@keyframes type{{to{{clip-path:inset(0 0 0 0)}}}}
.tag{{font-family:{MONO};font-size:22px;font-weight:700;fill:#f0f6fc}}
.tagw{{opacity:0;animation:in .6s ease-out 6.0s forwards}}
.cur{{fill:{GOLD};animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.dot{{animation:pulse 1.6s ease-in-out infinite}}
@keyframes pulse{{50%{{opacity:.25}}}}
.bar{{transform-origin:left;transform:scaleX(0);animation:grow 5s cubic-bezier(.4,0,.2,1) .3s forwards}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Live dbt build log for Bishesh Shahi, data engineer. Last refreshed {escape(local(now))}.">',
         f"<style>{css}</style>",
         f'<defs><linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d"/>',
         f'<path d="M1 15a14 14 0 0 1 14-14h{W-30}a14 14 0 0 1 14 14v25H1z" fill="#161b22"/>',
         '<circle cx="24" cy="21" r="6" fill="#ff5f57"/><circle cx="44" cy="21" r="6" fill="#febc2e"/><circle cx="64" cy="21" r="6" fill="#28c840"/>',
         f'<text x="{W/2}" y="26" text-anchor="middle" class="d" style="font-size:13px">bishesh-shahi — dbt build — {escape(local(now))}</text>',
         f'<circle cx="{W-86}" cy="21" r="4" fill="{GREEN}" class="dot"/><text x="{W-76}" y="26" class="live" style="font-size:12px">LIVE</text>',
         f'<rect x="0" y="40" width="{W}" height="2" fill="url(#gl)" class="bar"/>']

    def text(y, segs, delay=None, cls="ln"):
        tsp = "".join(f'<tspan class="{c}">{escape(t)}</tspan>' for t, c in segs)
        style = f' style="animation-delay:{delay}s"' if delay is not None else ""
        return f'<text x="24" y="{y}" class="{cls}"{style}>{tsp}</text>'

    o.append(text(74, [("bishesh@lakehouse", "u"), (":", "d"), ("~", "p"), ("$ ", "d"), ("dbt build --select +bishesh_shahi", "c")], cls="type"))
    o.append(text(98, [(f"Running with dbt=1.9  ·  found {m['repo_count']} repos, {len(m['prs'])} upstream PRs, {m['stars']} stars", "d")], 1.6))
    y, delay = 146, 2.2
    for i, (st, layer, model, src, tag) in enumerate(rows, 1):
        head = f"{i} of {len(rows)} "
        stat = st.ljust(4)
        mid = f"  {layer}."
        width = 62 - len(head) - len(stat) - len(mid) - len(model)
        tail = f" {src} " if src else " "
        dots = " " + "·" * max(2, width - len(tail) - 1) + tail
        o.append(text(y, [(head, "d"), (stat, "ok" if st == "OK" else "warn"), (mid, "d"),
                          (model, "g" if model == "bishesh_shahi" else "n"), (dots, "d"), (tag, "t")], round(delay, 1)))
        y += 24; delay += 0.5
    y += 24
    if warns:
        done = [(f"Completed with {warns} warning{'s' if warns > 1 else ''}.  ", "warn")]
    else:
        done = [("Completed successfully.  ", "ok")]
    o.append(text(y, done + [(f"PASS={passes}  WARN={warns}  ERROR=0  SKIP=0", "d")], round(delay + 0.2, 1)))
    y += 42
    o.append(f'<g class="tagw"><text x="24" y="{y}" class="tag"><tspan fill="{GOLD}">❯ </tspan>I make data that businesses, and their AI, can trust.</text>'
             f'<rect x="772" y="{y-19}" width="12" height="24" class="cur"/></g>')
    o.append("</svg>")
    return "\n".join(o), passes, warns


# ------------------------------------------------------------------ lineage DAG
def lineage(m):
    W, H = 880, 360
    now = m["now"]
    bronze = [("python", "sql · pandas"), ("spark", "pyspark · streaming"), ("kafka", "events · cdc"), ("cloud", "aws · gcp · databricks")]
    silver = [("insurance_co", "30+ ETL jobs → Spark, ~40% faster"), ("healthcare_co", "Delta Live Tables · PHI-safe RAG"),
              ("open_source", pr_tag(m, long=True))]
    bx, sx, gx, bw, sw, gw = 40, 300, 640, 180, 280, 210
    css = f"""
text{{font-family:{MONO}}} .nt{{fill:{WHITE};font-size:14px;font-weight:700}} .ns{{fill:{GREY};font-size:11.5px}}
.hd{{font-size:12px;font-weight:700;letter-spacing:3px}}
.e{{fill:none;stroke:#30363d;stroke-width:1.6}}
.f{{fill:none;stroke-width:2;stroke-dasharray:4 14;stroke-linecap:round;animation:flow 1.2s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-18}}}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes pulse{{50%{{opacity:.35}}}}
"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Career lineage graph from bronze skills to silver experience to gold: Bishesh Shahi, with live freshness checks">',
         f"<style>{css}</style>",
         '<defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d"/>',
         f'<text x="{bx}" y="36" class="hd" fill="#cd7f32">BRONZE · raw</text>',
         f'<text x="{sx}" y="36" class="hd" fill="#c0c8d2">SILVER · cleaned</text>',
         f'<text x="{gx}" y="36" class="hd" fill="{GOLD}">GOLD · served</text>']
    bpos = [(bx, 60 + i * 70) for i in range(4)]
    spos = [(sx, 80 + i * 85) for i in range(3)]
    gy, gh = 140, 80
    edges = []
    for bi, si in [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (3, 1), (0, 2), (3, 2)]:
        x1, y1, x2, y2 = bpos[bi][0] + bw, bpos[bi][1] + 25, spos[si][0], spos[si][1] + 25
        edges.append((f"M{x1} {y1} C{x1+60} {y1},{x2-60} {y2},{x2} {y2}", "#cd7f32"))
    for si in range(3):
        x1, y1, x2, y2 = spos[si][0] + sw, spos[si][1] + 25, gx, gy + gh / 2
        edges.append((f"M{x1} {y1} C{x1+40} {y1},{x2-40} {y2},{x2} {y2}", GOLD))
    for i, (d, c) in enumerate(edges):
        o.append(f'<path d="{d}" class="e"/><path d="{d}" class="f" stroke="{c}" style="animation-delay:-{i*0.15:.2f}s"/>')

    def node(x, y, w, title, sub, color):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="50" rx="9" fill="#161b22" stroke="{color}" stroke-width="1.5"/>'
                f'<rect x="{x}" y="{y}" width="5" height="50" rx="2" fill="{color}"/>'
                f'<text x="{x+16}" y="{y+22}" class="nt">{escape(title)}</text><text x="{x+16}" y="{y+40}" class="ns">{escape(sub)}</text>')
    for (x, y), (t, s) in zip(bpos, bronze):
        o.append(node(x, y, bw, t, s, "#cd7f32"))
    for (x, y), (t, s) in zip(spos, silver):
        o.append(node(x, y, sw, t, s, "#8b949e"))
    o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12" fill="{GOLD}" filter="url(#glow)" class="pulse" opacity=".55"/>')
    o.append(f'<rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="12" fill="#1c1708" stroke="{GOLD}" stroke-width="2"/>')
    o.append(f'<text x="{gx+gw/2}" y="{gy+32}" text-anchor="middle" style="font-size:17px;font-weight:700" fill="{GOLD}">bishesh_shahi</text>')
    o.append(f'<text x="{gx+gw/2}" y="{gy+54}" text-anchor="middle" class="ns">data engineer</text>')
    o.append(f'<text x="{gx+8}" y="{gy-20}" class="ns">fort worth, tx · remote ok</text>')
    checks = [
        (not m["stale"], f"last push {ago(m['pushed_ts'], now)}" if m["pushed_ts"] else "no recent pushes"),
        (m["c30"] > 0, f"{m['c30']} contributions / 30d"),
        (True, f"{m['current']}d streak · best {m['longest']}d"),
        (True, "open to new roles"),
    ]
    for k, (ok, label) in enumerate(checks):
        mark, col = ("✓", GREEN) if ok else ("!", YELLOW)
        o.append(f'<text x="{gx+8}" y="{gy+gh+34+k*20}" class="ns"><tspan fill="{col}" font-weight="700">{mark}</tspan> {escape(label)}</text>')
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------ volume monitor
def monitor(m):
    W, H = 880, 300
    weeks, mu, sd, anomalies = m["weeks"], m["mu"], m["sd"], set(m["anomalies"])
    healthy = m["c14"] > 0
    cx0, cx1, cy0, cy1 = 48, 852, 78, 206
    n = max(1, len(weeks))
    step = (cx1 - cx0) / n
    bw = max(3, step - 3)
    vmax = max([w for _, w in weeks] + [mu + 2 * sd, 1])
    sy = lambda v: cy1 - (v / vmax) * (cy1 - cy0)
    css = f"""
text{{font-family:{MONO}}} .h{{fill:{WHITE};font-size:14px;font-weight:700}} .s{{fill:{GREY};font-size:11.5px}}
.v{{fill:{WHITE};font-size:15px;font-weight:700}}
.b{{transform:scaleY(0);animation:g .7s cubic-bezier(.2,.8,.2,1) forwards}}
@keyframes g{{to{{transform:scaleY(1)}}}}
.a{{animation:bob 1.4s ease-in-out infinite}}
@keyframes bob{{50%{{transform:translateY(-3px)}}}}
.scan{{animation:scan 6s linear infinite}}
@keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX({cx1-cx0}px)}}}}
.dot{{animation:p 1.6s ease-in-out infinite}} @keyframes p{{50%{{opacity:.25}}}}
"""
    pill_col, pill = (GREEN, "HEALTHY") if healthy else (YELLOW, "STALE")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Volume monitor of weekly GitHub contributions over 52 weeks, with anomaly detection. Status {pill}.">',
         f"<style>{css}</style>",
         f'<defs><linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".16"/></linearGradient></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0d1117" stroke="#30363d"/>',
         f'<text x="24" y="36" class="h"><tspan fill="{BLUE}">◉</tspan> volume monitor <tspan class="s" font-weight="400">· source: github.contributions · window: 52w · grain: week</tspan></text>',
         f'<rect x="{W-128}" y="20" width="104" height="24" rx="12" fill="{pill_col}" fill-opacity=".15" stroke="{pill_col}"/>',
         f'<circle cx="{W-112}" cy="32" r="4" fill="{pill_col}" class="dot"/>',
         f'<text x="{W-100}" y="36" style="font-size:12px;font-weight:700" fill="{pill_col}">{pill}</text>']
    if sd:
        top, bot = sy(mu + 2 * sd), sy(max(0, mu - 2 * sd))
        o.append(f'<rect x="{cx0}" y="{top:.1f}" width="{cx1-cx0}" height="{bot-top:.1f}" fill="{BLUE}" fill-opacity=".06"/>')
        o.append(f'<text x="{cx0+6}" y="{top+12:.1f}" class="s" style="font-size:10px" fill-opacity=".8">expected band · μ ± 2σ</text>')
    o.append(f'<line x1="{cx0}" x2="{cx1}" y1="{cy1}" y2="{cy1}" stroke="#30363d"/>')
    o.append(f'<line x1="{cx0}" x2="{cx1}" y1="{sy(mu):.1f}" y2="{sy(mu):.1f}" stroke="{GREY}" stroke-dasharray="3 4"/>')
    last_month, last_x = None, -99
    for i, (start, w) in enumerate(weeks):
        x = cx0 + i * step + (step - bw) / 2
        h = max(1.5, (w / vmax) * (cy1 - cy0)) if w else 1.5
        col = GOLD if i in anomalies else (GREEN if w else "#21262d")
        o.append(f'<rect x="{x:.1f}" y="{cy1-h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="1.5" fill="{col}" class="b" style="transform-origin:{x+bw/2:.1f}px {cy1}px;animation-delay:{i*0.025:.2f}s"/>')
        if i in anomalies:
            o.append(f'<text x="{x+bw/2:.1f}" y="{cy1-h-6:.1f}" text-anchor="middle" fill="{GOLD}" style="font-size:10px" class="a">▲</text>')
        mon = start[5:7]
        if mon != last_month:
            if x - last_x >= 34:
                label = datetime.strptime(start, "%Y-%m-%d").strftime("%b")
                o.append(f'<text x="{x:.1f}" y="{cy1+16}" class="s" style="font-size:10px">{label}</text>')
                last_x = x
            last_month = mon
    o.append(f'<rect x="{cx0}" y="{cy0-6}" width="28" height="{cy1-cy0+6}" fill="url(#scan)" class="scan"/>')
    if anomalies:
        i = max(anomalies)
        start, w = weeks[i]
        z = (w - mu) / sd
        lbl = datetime.strptime(start, "%Y-%m-%d").strftime("%b %d").replace(" 0", " ")
        o.append(f'<text x="24" y="62" class="s"><tspan fill="{GOLD}">▲ anomaly detected</tspan> · week of {lbl} · {w} rows · {z:.1f}σ above baseline '
                 f'<tspan fill="{GREY}">({len(anomalies)} in window)</tspan></text>')
    else:
        o.append(f'<text x="24" y="62" class="s">no anomalies in window · baseline {mu:.1f} rows/week</text>')
    busy_d, busy_n = m["busiest"]
    busy = datetime.strptime(busy_d, "%Y-%m-%d").strftime("%b %d").replace(" 0", " ") if busy_d else "n/a"
    stats = [("rows · 12 mo", f"{m['total']}"), ("current streak", f"{m['current']}d"), ("longest streak", f"{m['longest']}d"),
             ("busiest day", f"{busy} · {busy_n}"), ("last run", local(m["now"]))]
    colw = (W - 48) / len(stats)
    for k, (lab, val) in enumerate(stats):
        x = 24 + k * colw
        o.append(f'<text x="{x:.0f}" y="252" class="s">{escape(lab)}</text><text x="{x:.0f}" y="274" class="v">{escape(val)}</text>')
    o.append("</svg>")
    return "\n".join(o)


# ------------------------------------------------------------------ README
def render_readme(tpl, m, passes, warns):
    now = m["now"]
    icon = {"merged": "🟣&nbsp;merged", "open": "🟢&nbsp;in&nbsp;review", "closed": "⚪&nbsp;closed"}
    rows = ["| status | project | pull request |", "|:--|:--|:--|"]
    for p in m["prs"]:
        owner, name = p["repo"].split("/")
        title = md(p["title"])
        title = title if len(title) <= 90 else title[:87] + "…"
        rows.append(f'| {icon.get(p["state"], p["state"])} | <img src="https://github.com/{owner}.png" width="16"> **{name}** | '
                    f'[{title}]({p["url"]}) |')
    upstream = "\n".join(rows) if m["prs"] else "_No upstream PRs yet._"

    act = ["| ts | event | repo | detail |", "|:--|:--|:--|:--|"]
    for e in m["events"][:6]:
        short = e["repo"].split("/", 1)[1] if e["repo"].lower().startswith(USER.lower() + "/") else e["repo"]
        stamp = local(e["ts"], "%b %d %H:%M").replace(" " + TZ_LABEL, "").replace(" ", "&nbsp;")
        act.append(f'| {stamp} | `{e["event"]}` | [{short}](https://github.com/{e["repo"]}) | {md(e["detail"])[:70]} |')
    activity = "\n".join(act) if m["events"] else "_No recent public activity._"

    by_name = {r["name"]: r for r in m["repos"]}
    def meta(name):
        r = by_name.get(name)
        return f'★&nbsp;{r.get("stargazers_count", 0)}&nbsp;·&nbsp;{ago(parse_ts(r["pushed_at"]), now).replace(" ", "&nbsp;")}' if r else "—"

    out = tpl
    out = re.sub(r"\{\{meta:([^}]+)\}\}", lambda mm: meta(mm.group(1).strip()), out)
    out = (out.replace("{{REFRESHED}}", local(now)).replace("{{SCHEDULE}}", SCHEDULE)
              .replace("{{UPSTREAM_TABLE}}", upstream).replace("{{ACTIVITY_TABLE}}", activity)
              .replace("{{PASS}}", str(passes)).replace("{{WARN}}", str(warns))
              .replace("{{N_EVENTS}}", str(min(6, len(m["events"])))))
    return out


# ------------------------------------------------------------------ main
def main():
    if "--fixture" in sys.argv:
        data = json.load(open(sys.argv[sys.argv.index("--fixture") + 1]))
    else:
        data = fetch()
    if not data.get("repos") or len(data.get("days") or []) < 300:
        print("error: core data missing; keeping the current files"); return 0
    m = build_model(data)
    hero_svg, passes, warns = hero(m)
    outputs = {
        "assets/hero.svg": hero_svg,
        "assets/lineage.svg": lineage(m),
        "assets/monitor.svg": monitor(m),
        "README.md": render_readme(open(".github/profile/README.tpl.md", encoding="utf-8").read(), m, passes, warns),
    }
    for path, content in outputs.items():
        hits = [t for t in REDACT if t in content.lower()]
        if hits:
            print(f"error: redacted term found in {path}; nothing written"); return 1
    for path, content in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"built: {m['repo_count']} repos, {len(m['prs'])} PRs, {len(m['events'])} events, "
          f"{m['total']} contributions, PASS={passes} WARN={warns}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
