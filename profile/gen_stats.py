"""Gera os cards de atividade (stats, linguagens, heatmap 2D e 3D) com dados reais.

Modos suportados:
- Com GH_TOKEN (GraphQL): usa `METRICS_TOKEN` (inclui repositórios privados) ou `GITHUB_TOKEN`.
- Sem GH_TOKEN (fallback público): usa a API pública REST + calendário público do GitHub.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from theme import (
    BLUE,
    BORDER,
    BORDER_HI,
    CYAN,
    GREEN,
    MONO,
    MUTED,
    PANEL,
    SANS,
    SKY,
    TEXT,
    corners,
    svg,
    text,
)

OUT = Path(__file__).parent
USER = os.environ.get("GH_USER", "ronizada")

# Linguagens auxiliares/configuração ignoradas para destacar linguagens principais
IGNORED_LANGS = {
    "HTML",
    "CSS",
    "SCSS",
    "Batchfile",
    "PowerShell",
    "Shell",
    "Dockerfile",
    "Makefile",
    "Procfile",
    "Jupyter Notebook",
}

LANG_COLORS = {
    "Python": "#38bdf8",
    "TypeScript": "#3b82f6",
    "JavaScript": "#facc15",
    "Java": "#fb923c",
    "Solidity": "#818cf8",
    "PLpgSQL": "#2dd4bf",
    "SQL": "#2dd4bf",
    "C": "#94a3b8",
    "C++": "#f472b6",
}


# ------------------------------------------------------------------ coleta GraphQL
def gql(query: str, variables: dict, token: str):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ronizada-profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    return res["data"]


Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){
  user(login:$login){
    createdAt
    contributionsCollection(from:$from,to:$to){
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar{
        totalContributions
        weeks{ contributionDays{ date contributionCount } }
      }
    }
  }
}"""

Q_REPOS = """query($login:String!,$cursor:String){
  user(login:$login){
    repositories(first:100, after:$cursor, ownerAffiliations:[OWNER,COLLABORATOR,ORGANIZATION_MEMBER]){
      pageInfo{ hasNextPage endCursor }
      nodes{
        name
        isFork
        isPrivate
        owner{ login }
        languages(first:15, orderBy:{field:SIZE,direction:DESC}){
          edges{ size node{ name color } }
        }
      }
    }
  }
}"""


def collect_graphql(token: str) -> dict:
    now = datetime.now(timezone.utc)
    first = gql(
        Q_YEAR,
        {
            "login": USER,
            "from": (now - timedelta(days=365)).isoformat(),
            "to": now.isoformat(),
        },
        token,
    )["user"]
    created = datetime.fromisoformat(first["createdAt"].replace("Z", "+00:00"))
    last_year = first["contributionsCollection"]
    calendar = [
        [(d["date"], d["contributionCount"]) for d in w["contributionDays"]]
        for w in last_year["contributionCalendar"]["weeks"]
    ]

    total = commits = prs = 0
    for year in range(created.year, now.year + 1):
        c = gql(
            Q_YEAR,
            {
                "login": USER,
                "from": f"{year}-01-01T00:00:00Z",
                "to": f"{year}-12-31T23:59:59Z",
            },
            token,
        )["user"]["contributionsCollection"]
        total += c["contributionCalendar"]["totalContributions"]
        commits += c["totalCommitContributions"]
        prs += c["totalPullRequestContributions"]

    shares, colors, repos, has_private, cursor = {}, {}, 0, False, None
    while True:
        r = gql(Q_REPOS, {"login": USER, "cursor": cursor}, token)["user"]["repositories"]
        for n in r["nodes"]:
            if n["owner"]["login"].lower() != USER.lower():
                continue
            repos += 1
            if n.get("isPrivate"):
                has_private = True
            if n["isFork"]:
                continue
            edges = [
                e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS
            ]
            total_repo = sum(e["size"] for e in edges)
            if not total_repo:
                continue
            for e in edges:
                name = e["node"]["name"]
                shares[name] = shares.get(name, 0.0) + e["size"] / total_repo
                colors[name] = LANG_COLORS.get(name) or e["node"]["color"] or "#7b8fb2"
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]

    tot = sum(shares.values()) or 1.0
    langs = sorted(
        ([k, colors[k], v * 100 / tot] for k, v in shares.items()),
        key=lambda x: -x[2],
    )
    return {
        "total": total,
        "since": created.year,
        "commits": commits,
        "prs": prs,
        "repos": repos,
        "last_year": last_year["contributionCalendar"]["totalContributions"],
        "langs": langs,
        "calendar": calendar,
        "includes_private": has_private,
    }


# ------------------------------------------------------------------ fallback público
def _get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "ronizada-profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="ignore")


def collect_public() -> dict:
    user_info = _get_json(f"https://api.github.com/users/{USER}")
    created_year = int(user_info["created_at"][:4])
    now_year = datetime.now(timezone.utc).year

    # Calendário público dos últimos 365 dias
    html = _get_text(f"https://github.com/users/{USER}/contributions")
    dates = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"', html)
    tips = dict(re.findall(r'for="([^"]+)"[^>]*>([^<]+)<', html))
    day_list = []
    for dt, tid in dates:
        m = re.match(r"\s*(\d+)\s+contribution", tips.get(tid, ""))
        day_list.append((dt, int(m.group(1)) if m else 0))
    day_list.sort()

    # Agrupar em semanas (domingo a sábado)
    weeks = []
    cur_week = []
    for dt, cnt in day_list:
        wd = (date.fromisoformat(dt).weekday() + 1) % 7  # domingo = 0
        if wd == 0 and cur_week:
            weeks.append(cur_week)
            cur_week = []
        cur_week.append((dt, cnt))
    if cur_week:
        weeks.append(cur_week)

    last_year_total = sum(c for _, c in day_list)

    # Total acumulado desde a criação da conta
    total_all = 0
    for yr in range(created_year, now_year + 1):
        y_html = _get_text(
            f"https://github.com/users/{USER}/contributions?from={yr}-01-01&to={yr}-12-31"
        )
        m = re.search(rf"([\d,\.]+)\s+contributions?\s+in\s+{yr}", y_html, re.I)
        if m:
            total_all += int(re.sub(r"[^\d]", "", m.group(1)))

    # Linguagens dos repositórios públicos
    repos_data = _get_json(f"https://api.github.com/users/{USER}/repos?per_page=100")
    shares = {}
    for repo in repos_data:
        if repo.get("fork"):
            continue
        langs_map = _get_json(repo["languages_url"])
        filtered = {k: v for k, v in langs_map.items() if k not in IGNORED_LANGS}
        total_repo = sum(filtered.values())
        if not total_repo:
            continue
        for lang, sz in filtered.items():
            shares[lang] = shares.get(lang, 0.0) + sz / total_repo

    tot = sum(shares.values()) or 1.0
    langs = sorted(
        ([k, LANG_COLORS.get(k, "#7b8fb2"), v * 100 / tot] for k, v in shares.items()),
        key=lambda x: -x[2],
    )

    return {
        "total": max(total_all, last_year_total),
        "since": created_year,
        "commits": max(total_all, last_year_total),
        "prs": 0,
        "repos": int(user_info.get("public_repos", len(repos_data))),
        "last_year": last_year_total,
        "langs": langs,
        "calendar": weeks,
        "includes_private": False,
    }


# ------------------------------------------------------------------ desenho SVGs
def fmt(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def dia_br(iso: str) -> str:
    return f"{iso[8:10]}/{iso[5:7]}/{iso[:4]}"


def _shade(hex_color: str, factor: float) -> str:
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * factor))) for c in (r, g, b))


def stats_card(d: dict) -> str:
    W, H = 880, 170
    priv_label = "inclui privados" if d.get("includes_private") else "repositórios públicos"
    repo_label = "públicos e privados" if d.get("includes_private") else "repositórios públicos"
    tiles = [
        (fmt(d["total"]), "CONTRIBUIÇÕES", f"desde {d['since']}", BLUE),
        (fmt(d["commits"]), "COMMITS", priv_label, CYAN),
        (fmt(d["last_year"]), "NO ÚLTIMO ANO", "contribuições", GREEN),
        (fmt(d["repos"]), "REPOSITÓRIOS", repo_label, SKY),
    ]
    tw, gap = 205, 20
    out = []
    for i, (num, lab, sub, c) in enumerate(tiles):
        x = i * (tw + gap)
        dl = 0.12 + i * 0.14
        out.append(
            f"""<g opacity="0">
  <animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{dl:.2f}s" fill="freeze"/>
  <animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" dur=".5s" begin="{dl:.2f}s" fill="freeze"/>
  <rect x="{x+.5}" y=".5" width="{tw-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="{x+20}" y="22" width="28" height="4" rx="2" fill="{c}"/>
  {text(x+20, 92, num, 46, TEXT, SANS, 800, "start", 'letter-spacing="-1"')}
  {text(x+20, 124, lab, 11.5, c, MONO, 700, "start", 'letter-spacing="1.8"')}
  {text(x+20, 145, sub, 12, MUTED, MONO)}
</g>"""
        )
    return svg(
        W,
        H,
        "\n".join(out),
        "Estatísticas: " + ", ".join(f"{t[0]} {t[1].lower()}" for t in tiles),
    )


def langs_card(d: dict, limit: int = 7) -> str:
    W, H = 880, 152
    langs = d["langs"][:limit]
    rest = 100.0 - sum(l[2] for l in langs)
    if rest > 0.5:
        langs = langs + [["Outras", "#33476b", rest]]
    subtitle = (
        "média entre os projetos · inclui privados"
        if d.get("includes_private")
        else "média equilibrada entre os projetos"
    )
    out = [
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        corners(W, H, 10, 10, BORDER_HI),
        text(24, 38, "LINGUAGENS MAIS USADAS", 11.5, SKY, MONO, 700, "start", 'letter-spacing="2"'),
        text(W - 24, 38, subtitle, 11.5, MUTED, MONO, 400, "end"),
        f'<clipPath id="bar"><rect x="24" y="54" width="{W-48}" height="12" rx="6"/></clipPath>',
        f'<rect x="24" y="54" width="{W-48}" height="12" rx="6" fill="#131e36"/>',
    ]
    x, bw = 24.0, W - 48
    segs = []
    for i, (name, color, pct) in enumerate(langs):
        w = bw * pct / 100.0
        segs.append(
            f'<rect x="{x:.1f}" y="54" width="0" height="12" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{w:.1f}" dur=".7s" begin="{0.18 + i*0.12:.2f}s" fill="freeze"/></rect>'
        )
        x += w
    out.append(f'<g clip-path="url(#bar)">{"".join(segs)}</g>')
    cols = 3 if len(langs) <= 6 else 4
    col_w = (W - 48) / cols
    for i, (name, color, pct) in enumerate(langs):
        cx = 24 + (i % cols) * col_w
        cy = 100 + (i // cols) * 26
        out.append(
            f'<circle cx="{cx+5:.1f}" cy="{cy-4}" r="5" fill="{color}"/>'
            + text(cx + 18, cy, name, 14, TEXT, SANS, 600)
            + text(cx + col_w - 28, cy, f"{pct:.1f}%", 12.5, MUTED, MONO, 400, "end")
        )
    return svg(
        W,
        H,
        "\n".join(out),
        "Linguagens: " + ", ".join(f"{l[0]} {l[2]:.1f}%" for l in langs),
    )


def heatmap(d: dict) -> str:
    W, H = 880, 205
    cal = d["calendar"][-53:]
    days_flat = [c for w in cal for _, c in w]
    mx = max(days_flat + [1])
    levels = ["#121c33", "#0c3b66", "#0284c7", "#38bdf8", "#67e8f9"]

    def lvl(c: int) -> int:
        if c == 0:
            return 0
        r = (c / mx) ** 0.5
        return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4

    cell, gap = 12, 3
    total_w = len(cal) * (cell + gap) - gap
    x0 = (W - total_w) / 2 + 12
    y0 = 66

    out = [
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        corners(W, H, 10, 10, BORDER_HI),
        text(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO", 11.5, SKY, MONO, 700, "start", 'letter-spacing="2"'),
        f'<text x="{W-24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5">'
        f'<tspan fill="{TEXT}" font-weight="700">{fmt(d["last_year"])}</tspan>'
        f'<tspan fill="{MUTED}"> contribuições</tspan></text>',
    ]
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    last_m, last_wi = None, -99
    for wi, week in enumerate(cal):
        x = x0 + wi * (cell + gap)
        m = int(week[0][0][5:7])
        if m != last_m and wi < len(cal) - 2:
            # Evita rótulo espremido quando o calendário começa nos últimos dias de um mês
            next_m = int(cal[min(wi + 2, len(cal) - 1)][0][0][5:7])
            if not (wi == 0 and next_m != m) and wi - last_wi >= 3:
                out.append(text(round(x, 1), y0 - 10, meses[m - 1], 10.5, MUTED, MONO))
                last_wi = wi
            last_m = m
        dl = 0.08 + wi * 0.022
        cells = []
        for day, cnt in week:
            wd = (date.fromisoformat(day).weekday() + 1) % 7
            cells.append(
                f'<rect x="{x:.1f}" y="{y0 + wd*(cell+gap)}" width="{cell}" height="{cell}" rx="3" '
                f'fill="{levels[lvl(cnt)]}"><title>{dia_br(day)}: {cnt}</title></rect>'
            )
        out.append(
            f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".28s" '
            f'begin="{dl:.3f}s" fill="freeze"/>{"".join(cells)}</g>'
        )
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        out.append(text(round(x0 - 10, 1), y0 + i * (cell + gap) + 10, lab, 10.5, MUTED, MONO, 400, "end"))

    lx = W - 24 - 5 * 15 - 40
    out.append(text(lx - 8, H - 14, "menos", 10.5, MUTED, MONO, 400, "end"))
    for i, c in enumerate(levels):
        out.append(f'<rect x="{lx + i*15}" y="{H-24}" width="11" height="11" rx="3" fill="{c}"/>')
    out.append(text(lx + 5 * 15 + 4, H - 14, "mais", 10.5, MUTED, MONO))
    return svg(W, H, "\n".join(out), f"{d['last_year']} contribuições no último ano")


def heatmap_3d(d: dict) -> str:
    W, H = 880, 354
    cal = d["calendar"][-53:]
    days = [(day, cnt) for w in cal for day, cnt in w]
    mx = max([c for _, c in days] + [1])

    WX, WY = 13.6, 2.2
    DX, DY = -8.0, 7.0
    ZMAX = 88
    S = 0.78
    ox, oy = 92, 154

    def P(w, dd, z=0.0):
        return ox + w * WX + dd * DX, oy + w * WY + dd * DY - z

    def pts(*ps):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

    levels = ["#121c33", "#0c4a6e", "#0284c7", "#38bdf8", "#67e8f9"]

    def lvl(c: int) -> int:
        if c == 0:
            return 0
        r = (c / mx) ** 0.5
        return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4

    def faces(w, dd, h):
        a, b = w, dd
        top = pts(P(a, b, h), P(a + S, b, h), P(a + S, b + S, h), P(a, b + S, h))
        front = pts(P(a, b + S, 0), P(a + S, b + S, 0), P(a + S, b + S, h), P(a, b + S, h))
        side = pts(P(a + S, b, 0), P(a + S, b + S, 0), P(a + S, b + S, h), P(a + S, b, h))
        return top, front, side

    out = [
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>',
        corners(W, H, 10, 10, BORDER_HI),
        text(24, 38, "CONTRIBUIÇÕES NO ÚLTIMO ANO · 3D", 11.5, SKY, MONO, 700, "start", 'letter-spacing="2"'),
        f'<text x="{W-24}" y="38" text-anchor="end" font-family="{MONO}" font-size="12.5">'
        f'<tspan fill="{TEXT}" font-weight="700">{fmt(d["last_year"])}</tspan>'
        f'<tspan fill="{MUTED}"> contribuições</tspan></text>',
    ]

    n = len(cal)
    out.append(
        f'<polygon points="{pts(P(-.3, -.3), P(n + .1, -.3), P(n + .1, 7.1), P(-.3, 7.1))}" '
        f'fill="#090e1a" stroke="{BORDER}" stroke-width="1"/>'
    )

    cells = []
    for wi, week in enumerate(cal):
        for day, cnt in week:
            wd = (date.fromisoformat(day).weekday() + 1) % 7
            cells.append((wi + wd, wi, wd, day, cnt))
    cells.sort()

    for _, wi, wd, day, cnt in cells:
        c = levels[lvl(cnt)]
        h = 2.0 if cnt == 0 else 6.0 + ZMAX * (cnt / mx) ** 0.5
        top, front, side = faces(wi, wd, h)
        polys = [(top, c), (front, _shade(c, 0.64)), (side, _shade(c, 0.44))]
        if cnt == 0:
            out.append(
                "<g>"
                + "".join(f'<polygon points="{p}" fill="{f}"/>' for p, f in polys)
                + f"<title>{dia_br(day)}: nenhuma contribuição</title></g>"
            )
            continue
        flat = faces(wi, wd, 2.0)
        dl = 0.22 + wi * 0.028
        anim = []
        for (p, f), p0 in zip(polys, flat):
            anim.append(
                f'<polygon points="{p}" fill="{f}">'
                f'<animate attributeName="points" from="{p0}" to="{p}" dur=".6s" '
                f'begin="{dl:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .3 1" keyTimes="0;1"/>'
                f"</polygon>"
            )
        out.append(
            f'<g opacity="0"><set attributeName="opacity" to="1" begin="{dl:.2f}s" fill="freeze"/>'
            f'{"".join(anim)}<title>{dia_br(day)}: {cnt} contribuiç{"ão" if cnt == 1 else "ões"}</title></g>'
        )

    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    last_m, last_wi = None, -99
    for wi, week in enumerate(cal):
        m = int(week[0][0][5:7])
        if m != last_m and wi < n - 2:
            next_m = int(cal[min(wi + 2, n - 1)][0][0][5:7])
            if not (wi == 0 and next_m != m) and wi - last_wi >= 3:
                x, y = P(wi, 7.9)
                out.append(text(round(x, 1), round(y + 4, 1), meses[m - 1], 10.5, MUTED, MONO))
                last_wi = wi
            last_m = m
    for i, lab in [(1, "seg"), (3, "qua"), (5, "sex")]:
        x, y = P(-0.7, i + 0.5)
        out.append(text(round(x, 1), round(y + 4, 1), lab, 10.5, MUTED, MONO, 400, "end"))

    active = sum(1 for _, c in days if c > 0)
    best = cur = 0
    for _, c in days:
        cur = cur + 1 if c > 0 else 0
        best = max(best, cur)
    avg = f"{d['last_year'] / max(active, 1):.1f}".replace(".", ",")

    info = [
        (f"{active}", "dias ativos", CYAN),
        (f"{best} dias", "maior sequência", GREEN),
        (avg, "média por dia ativo", BLUE),
    ]
    for i, (num, lab, col) in enumerate(info):
        x = 24 + i * 144
        out.append(
            f'<rect x="{x}" y="58" width="18" height="3" rx="1.5" fill="{col}"/>'
            + text(x, 86, num, 20, TEXT, SANS, 800)
            + text(x, 103, lab, 10.5, MUTED, MONO)
        )

    lx = W - 24 - 5 * 15 - 30
    out.append(text(lx - 8, 86, "menos", 10.5, MUTED, MONO, 400, "end"))
    for i, c in enumerate(levels):
        hh = 3 + i * 3
        out.append(f'<rect x="{lx + i*15}" y="{87-hh}" width="11" height="{hh}" rx="1.5" fill="{c}"/>')
    out.append(text(lx + 5 * 15 + 4, 86, "mais", 10.5, MUTED, MONO))
    out.append(text(W - 24, 103, "altura = contribuições do dia", 10.5, MUTED, MONO, 400, "end"))

    return svg(W, H, "\n".join(out), f"{d['last_year']} contribuições no último ano, em 3D")


def render(d: dict):
    (OUT / "stats.svg").write_text(stats_card(d), encoding="utf-8")
    (OUT / "langs.svg").write_text(langs_card(d), encoding="utf-8")
    (OUT / "heatmap.svg").write_text(heatmap(d), encoding="utf-8")
    (OUT / "heatmap-3d.svg").write_text(heatmap_3d(d), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--mock":
        data = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GH_TOKEN", "").strip()
        if token:
            data = collect_graphql(token)
        else:
            data = collect_public()
        print(json.dumps({k: v for k, v in data.items() if k != "calendar"}, ensure_ascii=False))
    render(data)
    print("Cards de estatísticas gerados com sucesso.")
