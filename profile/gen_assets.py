"""Gera todos os SVGs visuais do perfil do GitHub (ronizada)."""
from pathlib import Path
from theme import (
    AMBER,
    BG,
    BLUE,
    BORDER,
    BORDER_HI,
    CYAN,
    GREEN,
    INDIGO,
    MONO,
    MUTED,
    PANEL,
    PANEL2,
    SANS,
    SKY,
    SUBTEXT,
    TEAL,
    TEXT,
    chips,
    corners,
    esc,
    svg,
    text,
    wrap,
)

OUT = Path(__file__).parent


def save(name: str, content: str):
    (OUT / name).write_text(content, encoding="utf-8")


# ------------------------------------------------------------------ header
def header():
    W, H = 1200, 320

    phrases = [
        "Desenvolvimento Backend · Java & SQL",
        "Sistemas de Informação · IFES",
        "Arquitetura, APIs & Sistemas Distribuídos",
    ]
    dur = 10.5
    slot = dur / len(phrases)
    rotating = []
    for i, ph in enumerate(phrases):
        t0 = i * slot / dur
        t1 = (i * slot + 0.45) / dur
        t2 = ((i + 1) * slot - 0.55) / dur
        t3 = ((i + 1) * slot) / dur
        kt = f"0;{t0:.4f};{t1:.4f};{t2:.4f};{min(t3, 0.999):.4f};1"
        vals = "0;0;1;1;0;0" if i > 0 else "1;1;1;1;0;0"
        if i == 0:
            kt = f"0;{t2:.4f};{min(t3, 0.999):.4f};0.96;1"
            vals = "1;1;0;0;1"
        rotating.append(
            f'<text x="58" y="206" font-family="{MONO}" font-size="16" font-weight="500" '
            f'fill="{SUBTEXT}" opacity="0">'
            f'<tspan fill="{CYAN}">&gt; </tspan>{esc(ph)}'
            f'<tspan fill="{SKY}" class="cur"> ▌</tspan>'
            f'<animate attributeName="opacity" values="{vals}" keyTimes="{kt}" '
            f'dur="{dur:.1f}s" repeatCount="indefinite"/></text>'
        )

    code_lines = [
        ("header", "", "", None),
        ("  String ", "curso ", " = ", '"Sistemas de Informação"'),
        ("  String ", "campus", " = ", '"IFES · Cachoeiro, ES"'),
        ("  String ", "foco  ", " = ", '"Backend · Java & SQL"'),
        ("  String ", "base  ", " = ", '"Java · POO · C · Git"'),
        ("  String ", "trilha", " = ", '"Spring Boot · Docker"'),
        ("}", "", "", None),
    ]
    code_svg = []
    for i, (t, name, eq, val) in enumerate(code_lines):
        y = 106 + i * 24
        dl = 0.45 + i * 0.18
        if i == 0:
            spans = (
                f'<tspan fill="{SKY}">public class</tspan>'
                f'<tspan fill="{TEXT}"> RoniProfile</tspan>'
                f'<tspan fill="{MUTED}"> {{</tspan>'
            )
        elif t == "}":
            spans = f'<tspan fill="{MUTED}">}}</tspan>'
        else:
            spans = (
                f'<tspan fill="{SKY}">{esc(t)}</tspan>'
                f'<tspan fill="{CYAN}">{esc(name)}</tspan>'
                f'<tspan fill="{MUTED}">{esc(eq)}</tspan>'
                f'<tspan fill="{GREEN}">{esc(val)}</tspan>'
                f'<tspan fill="{MUTED}">;</tspan>'
            )
        code_svg.append(
            f'<text x="722" y="{y}" font-family="{MONO}" font-size="12" fill="#33476b" text-anchor="end">{i+1}</text>'
            f'<text x="738" y="{y}" font-family="{MONO}" font-size="13" opacity="0" xml:space="preserve">{spans}'
            f'<animate attributeName="opacity" from="0" to="1" dur=".35s" begin="{dl:.2f}s" fill="freeze"/></text>'
        )

    body = f"""
<defs>
  <pattern id="grid" width="36" height="36" patternUnits="userSpaceOnUse">
    <path d="M 36 0 L 0 0 0 36" fill="none" stroke="{BLUE}" stroke-opacity=".06" stroke-width="1"/>
    <circle cx="0" cy="0" r="1.2" fill="{CYAN}" fill-opacity=".18"/>
  </pattern>
  <radialGradient id="g1" cx=".14" cy=".18" r=".58">
    <stop offset="0" stop-color="{BLUE}" stop-opacity=".28"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="g2" cx=".88" cy=".85" r=".52">
    <stop offset="0" stop-color="{CYAN}" stop-opacity=".18"/>
    <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="nameGrad" x1="0" x2="1">
    <stop offset="0" stop-color="#ffffff"/>
    <stop offset=".52" stop-color="{SKY}"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <linearGradient id="barGrad" x1="0" x2="1">
    <stop offset="0" stop-color="{BLUE}"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <linearGradient id="scan" x1="0" x2="1">
    <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{CYAN}" stop-opacity=".9"/>
    <stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clipCard"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  <clipPath id="revealName">
    <rect x="0" y="0" width="0" height="{H}">
      <animate attributeName="width" from="0" to="660" dur="1.15s" begin=".1s" fill="freeze"
               calcMode="spline" keyTimes="0;1" keySplines=".2 .75 .25 1"/>
    </rect>
  </clipPath>
  <style>@keyframes bl{{50%{{opacity:0}}}} .cur{{animation:bl 1s steps(1) infinite}}</style>
</defs>

<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#grid)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g1)"/>
<rect width="{W}" height="{H}" rx="14" fill="url(#g2)"/>
<g clip-path="url(#clipCard)">
  <rect x="-260" y="0" width="260" height="2.5" fill="url(#scan)">
    <animate attributeName="x" values="-260;{W};{W}" keyTimes="0;.55;1" dur="5.5s" repeatCount="indefinite"/>
  </rect>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{BORDER}"/>
{corners(W, H, 12, 16, BORDER_HI)}

<circle cx="64" cy="50" r="4.5" fill="{GREEN}">
  <animate attributeName="opacity" values="1;.28;1" dur="1.9s" repeatCount="indefinite"/>
</circle>
{text(78, 55, "~/ronizada  ·  online  ·  Cachoeiro de Itapemirim, ES", 12.5, MUTED, MONO, 500, "start", 'letter-spacing="1.2"')}

<g clip-path="url(#revealName)">
  {text(56, 138, "Roni Herculano", 72, "url(#nameGrad)", SANS, 800, "start", 'letter-spacing="-1.8"')}
</g>

<rect x="58" y="158" width="0" height="4" rx="2" fill="url(#barGrad)">
  <animate attributeName="width" from="0" to="148" dur=".85s" begin=".75s" fill="freeze"/>
</rect>

{"".join(rotating)}

{chips(58, 240, ["IFES · SI", "Backend Java", "POO & SQL", "Distribuídos"], SKY, 8, 11.5)}

<!-- Painel de código à direita -->
<g>
  <rect x="688" y="42" width="460" height="236" rx="12" fill="{PANEL}" stroke="{BORDER_HI}"/>
  <rect x="688" y="42" width="460" height="34" rx="12" fill="{PANEL2}"/>
  <rect x="688" y="64" width="460" height="12" fill="{PANEL2}"/>
  <line x1="688" y1="76" x2="1148" y2="76" stroke="{BORDER}"/>
  <circle cx="708" cy="59" r="5" fill="#ef4444" fill-opacity=".85"/>
  <circle cx="725" cy="59" r="5" fill="#f59e0b" fill-opacity=".85"/>
  <circle cx="742" cy="59" r="5" fill="#22c55e" fill-opacity=".85"/>
  {text(764, 63, "RoniProfile.java", 12, MUTED, MONO, 500)}
  {text(1132, 63, "JAVA · UTF-8", 10.5, "#4a628a", MONO, 600, "end", 'letter-spacing="1"')}
  {"".join(code_svg)}
</g>
"""
    save("header.svg", svg(W, H, body, "Roni Herculano — Sistemas de Informação no IFES · Desenvolvimento Backend com Java"))


# ------------------------------------------------------------------ titles
def title(slug: str, num: str, cmd: str, tag: str):
    W, H = 880, 52
    tag_w = int(len(tag) * 7.8) + 28
    cmd_end = 74 + int(len(cmd) * 8.8) + 16
    line_end = W - tag_w - 16
    line_w = max(20, line_end - cmd_end)
    body = f"""
<defs>
  <linearGradient id="ln" x1="0" x2="1">
    <stop offset="0" stop-color="{BLUE}" stop-opacity=".75"/>
    <stop offset=".5" stop-color="{CYAN}" stop-opacity=".4"/>
    <stop offset="1" stop-color="{BORDER_HI}" stop-opacity=".15"/>
  </linearGradient>
</defs>
<rect x="1" y="10" width="38" height="30" rx="7" fill="{BLUE}" fill-opacity=".14" stroke="{BLUE}" stroke-opacity=".5"/>
{text(20, 29.5, num, 12.5, SKY, MONO, 700, "middle")}
<text x="52" y="30" font-family="{MONO}" font-size="14.5" font-weight="600">
  <tspan fill="{CYAN}">$ </tspan><tspan fill="{TEXT}">{esc(cmd)}</tspan>
</text>
<rect x="{cmd_end}" y="24.5" width="{line_w}" height="1.5" rx=".75" fill="url(#ln)"/>
<rect x="{W - tag_w}" y="12" width="{tag_w - 1}" height="26" rx="6" fill="{PANEL}" stroke="{BORDER_HI}"/>
{text(W - tag_w / 2, 29, tag, 10.5, SKY, MONO, 700, "middle", 'letter-spacing="2"')}
"""
    save(f"title-{slug}.svg", svg(W, H, body, f"{num} / {tag}"))


# ------------------------------------------------------------------ about
def about():
    W, H = 880, 198
    highlights = [
        ("FORMAÇÃO", "Sistemas de Informação · IFES", BLUE),
        ("FOCO ATUAL", "Desenvolvimento Backend · Java", CYAN),
        ("BASE & TRILHA", "Java · SQL · Git → Spring Boot", GREEN),
    ]
    right_rows = []
    for i, (k, v, col) in enumerate(highlights):
        y = 32 + i * 52
        right_rows.append(
            f'<rect x="576" y="{y}" width="3.5" height="34" rx="1.75" fill="{col}"/>'
            + text(592, y + 12, k, 10.5, col, MONO, 700, "start", 'letter-spacing="1.8"')
            + text(592, y + 31, v, 14, TEXT, SANS, 600)
        )

    body = f"""
<defs>
  <linearGradient id="topAccent" x1="0" x2="1">
    <stop offset="0" stop-color="{BLUE}"/>
    <stop offset=".55" stop-color="{CYAN}"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="abGlow" cx=".08" cy=".2" r=".65">
    <stop offset="0" stop-color="{BLUE}" stop-opacity=".14"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="abClip"><rect width="{W}" height="{H}" rx="12"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#abGlow)"/>
<g clip-path="url(#abClip)"><rect x="0" y="0" width="{W}" height="3" fill="url(#topAccent)"/></g>
{corners(W, H, 10, 12, BORDER_HI)}

{text(30, 38, "SOBRE MIM · DESENVOLVIMENTO BACKEND", 11, SKY, MONO, 700, "start", 'letter-spacing="2"')}
{text(30, 72, "Estudante de Sistemas de Informação no IFES (ES),", 15, SUBTEXT, SANS, 400)}
{text(30, 96, "direcionando minha formação para Backend com Java,", 15, SUBTEXT, SANS, 400)}
{text(30, 120, "bancos de dados SQL e boas práticas de engenharia.", 15, SUBTEXT, SANS, 400)}

{chips(30, 146, ["IFES · SI", "Backend Java", "POO & SQL", "Git"], CYAN, 8, 11.5)}

<line x1="552" y1="26" x2="552" y2="{H-26}" stroke="{BORDER}" stroke-width="1"/>
{"".join(right_rows)}
"""
    save(
        "about-card.svg",
        svg(
            W,
            H,
            body,
            "Estudante de Sistemas de Informação no IFES, focado em Desenvolvimento Backend com Java, SQL e boas práticas de engenharia.",
        ),
    )


# ------------------------------------------------------------------ project cards
def project_half(slug: str, kicker: str, name: str, desc: str, stack, color: str, status: str = "PÚBLICO"):
    W, H = 430, 236
    lines = wrap(desc, 47)[:4]
    st_color = GREEN if status == "PÚBLICO" else AMBER
    stw = int(len(status) * 7.2) + 28
    out = [
        f"""<defs>
  <linearGradient id="sweep" x1="0" x2="1">
    <stop offset="0" stop-color="{color}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{color}"/>
    <stop offset="1" stop-color="{color}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="cardClip"><rect width="{W}" height="{H}" rx="12"/></clipPath>
  <radialGradient id="gl" cx="1" cy="0" r=".9">
    <stop offset="0" stop-color="{color}" stop-opacity=".16"/>
    <stop offset="1" stop-color="{color}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#gl)"/>
<g clip-path="url(#cardClip)">
  <rect x="-170" y="0" width="170" height="3" fill="url(#sweep)">
    <animate attributeName="x" values="-170;{W};{W}" keyTimes="0;.58;1" dur="4.2s" repeatCount="indefinite"/>
  </rect>
</g>
{corners(W, H, 9, 10, BORDER_HI)}
{text(24, 36, kicker, 10.5, color, MONO, 700, "start", 'letter-spacing="2"')}
{text(24, 68, name, 22.5, TEXT, SANS, 800)}
<rect x="{W-22-stw}" y="20" width="{stw}" height="22" rx="11" fill="{st_color}" fill-opacity=".12" stroke="{st_color}" stroke-opacity=".5"/>
<circle cx="{W-22-stw+12}" cy="31" r="3.5" fill="{st_color}">
  <animate attributeName="opacity" values="1;.3;1" dur="1.7s" repeatCount="indefinite"/>
</circle>
{text(W-22-stw/2+6, 35, status, 10, st_color, MONO, 700, "middle", 'letter-spacing="1"')}"""
    ]
    for i, ln in enumerate(lines):
        out.append(text(24, 98 + i * 21, ln, 13.8, SUBTEXT))
    out.append(chips(24, H - 44, stack, color, 7, 11))
    save(f"project-{slug}.svg", svg(W, H, "\n".join(out), f"{name}: {desc}"))


def project_achados_grpc_wide():
    """Card destaque full-width do projeto Java + JavaFX + PostgreSQL + gRPC."""
    W, H = 880, 232
    status = "JAVA · POSTGRESQL"
    stw = int(len(status) * 6.9) + 28
    desc = (
        "Sistema de gestão de achados e perdidos em Java (JavaFX, DAO/Service e JDBC) "
        "com PostgreSQL, relatórios JasperReports e comunicação distribuída via gRPC."
    )
    lines = wrap(desc, 56)[:3]

    body = f"""
<defs>
  <linearGradient id="sweepJ" x1="0" x2="1">
    <stop offset="0" stop-color="{AMBER}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{AMBER}"/>
    <stop offset="1" stop-color="{SKY}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clipJ"><rect width="{W}" height="{H}" rx="12"/></clipPath>
  <radialGradient id="glJ" cx=".88" cy=".2" r=".7">
    <stop offset="0" stop-color="{AMBER}" stop-opacity=".18"/>
    <stop offset=".55" stop-color="{BLUE}" stop-opacity=".10"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>
</defs>

<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#glJ)"/>
<g clip-path="url(#clipJ)">
  <rect x="-260" y="0" width="260" height="3" fill="url(#sweepJ)">
    <animate attributeName="x" values="-260;{W};{W}" keyTimes="0;.55;1" dur="4.5s" repeatCount="indefinite"/>
  </rect>
</g>
{corners(W, H, 10, 12, BORDER_HI)}

{text(28, 36, "JAVA · SISTEMAS DISTRIBUÍDOS · IFES", 11, AMBER, MONO, 700, "start", 'letter-spacing="2"')}
{text(28, 70, "Achados & Perdidos — Java & gRPC", 24, TEXT, SANS, 800)}

<rect x="{W-24-stw}" y="20" width="{stw}" height="22" rx="11" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".5"/>
<circle cx="{W-24-stw+12}" cy="31" r="3.5" fill="{GREEN}">
  <animate attributeName="opacity" values="1;.3;1" dur="1.7s" repeatCount="indefinite"/>
</circle>
{text(W-24-stw/2+6, 35, status, 10, GREEN, MONO, 700, "middle", 'letter-spacing="1"')}

{"".join(text(28, 102 + i * 22, ln, 14, SUBTEXT) for i, ln in enumerate(lines))}

{chips(28, H - 44, ["Java", "JavaFX", "PostgreSQL", "JDBC", "gRPC", "Protobuf"], AMBER, 7, 11)}

<!-- Mini diagrama Cliente Java <-> Servidor gRPC/PostgreSQL -->
<g>
  <rect x="556" y="54" width="298" height="158" rx="10" fill="{PANEL2}" stroke="{BORDER_HI}"/>
  {text(572, 74, "ARQUITETURA EM CAMADAS", 10, MUTED, MONO, 700, "start", 'letter-spacing="1.6"')}

  <!-- Bloco Cliente Java -->
  <rect x="572" y="84" width="266" height="42" rx="7" fill="{BG}" stroke="{AMBER}" stroke-opacity=".6"/>
  <circle cx="588" cy="105" r="4" fill="{AMBER}"/>
  {text(600, 101, "APP · JAVA + JAVAFX", 10, AMBER, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 117, "DAO · Service · JDBC · Jasper", 12, TEXT, MONO, 500)}

  <!-- Conector animado -->
  <line x1="705" y1="126" x2="705" y2="158" stroke="{SKY}" stroke-opacity=".55" stroke-width="1.5" stroke-dasharray="3 3"/>
  <circle cx="705" cy="128" r="3" fill="{SKY}">
    <animate attributeName="cy" values="128;156;128" dur="2.1s" repeatCount="indefinite"/>
  </circle>
  <rect x="720" y="133" width="114" height="18" rx="4" fill="{SKY}" fill-opacity=".12" stroke="{SKY}" stroke-opacity=".35"/>
  {text(777, 145, "gRPC · Protobuf", 9.5, SKY, MONO, 600, "middle")}

  <!-- Bloco Servidor + Banco -->
  <rect x="572" y="158" width="266" height="42" rx="7" fill="{BG}" stroke="{BLUE}" stroke-opacity=".65"/>
  <circle cx="588" cy="179" r="4" fill="{GREEN}"/>
  {text(600, 175, "SERVER · PERSISTÊNCIA", 10, GREEN, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 191, "Python gRPC + PostgreSQL", 12, TEXT, MONO, 500)}
</g>
"""
    save(
        "project-achados-grpc.svg",
        svg(
            W,
            H,
            body,
            "Achados & Perdidos — Java & gRPC: sistema em Java/JavaFX com camadas DAO/Service, PostgreSQL, JasperReports e servidor gRPC",
        ),
    )


def project_nexo_wide():
    """Card destaque full-width do Nexo Screen com mini-diagrama Desktop <-> Server."""
    W, H = 880, 232
    status = "SELF-HOSTED · MIT"
    stw = int(len(status) * 6.9) + 28
    desc = (
        "Compartilhamento de tela WebRTC (até 1440p 60 FPS) para Windows com captura de "
        "áudio nativa em C++17 (WASAPI) sem eco do Discord, salas permanentes e auto-update SHA-256."
    )
    lines = wrap(desc, 57)[:3]

    body = f"""
<defs>
  <linearGradient id="sweepN" x1="0" x2="1">
    <stop offset="0" stop-color="{TEAL}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{CYAN}"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clipN"><rect width="{W}" height="{H}" rx="12"/></clipPath>
  <radialGradient id="glN" cx=".88" cy=".2" r=".7">
    <stop offset="0" stop-color="{TEAL}" stop-opacity=".22"/>
    <stop offset=".55" stop-color="{BLUE}" stop-opacity=".09"/>
    <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
  </radialGradient>
</defs>

<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#glN)"/>
<g clip-path="url(#clipN)">
  <rect x="-260" y="0" width="260" height="3" fill="url(#sweepN)">
    <animate attributeName="x" values="-260;{W};{W}" keyTimes="0;.55;1" dur="4.6s" repeatCount="indefinite"/>
  </rect>
</g>
{corners(W, H, 10, 12, BORDER_HI)}

{text(28, 36, "DESKTOP · TEMPO REAL · OPEN SOURCE", 11, TEAL, MONO, 700, "start", 'letter-spacing="2"')}
{text(28, 70, "Nexo Screen — Streaming P2P", 24, TEXT, SANS, 800)}

<rect x="{W-24-stw}" y="20" width="{stw}" height="22" rx="11" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".5"/>
<circle cx="{W-24-stw+12}" cy="31" r="3.5" fill="{GREEN}">
  <animate attributeName="opacity" values="1;.3;1" dur="1.7s" repeatCount="indefinite"/>
</circle>
{text(W-24-stw/2+6, 35, status, 10, GREEN, MONO, 700, "middle", 'letter-spacing="1"')}

{"".join(text(28, 102 + i * 22, ln, 14, SUBTEXT) for i, ln in enumerate(lines))}

{chips(28, H - 44, ["Electron", "C++17", "WebRTC", "Node.js", "PostgreSQL", "Docker"], TEAL, 7, 11)}

<!-- Mini diagrama de arquitetura Desktop <-> Server -->
<g>
  <rect x="556" y="54" width="298" height="158" rx="10" fill="{PANEL2}" stroke="{BORDER_HI}"/>
  {text(572, 74, "ARQUITETURA EM TEMPO REAL", 10, MUTED, MONO, 700, "start", 'letter-spacing="1.6"')}

  <!-- Bloco Desktop -->
  <rect x="572" y="84" width="266" height="42" rx="7" fill="{BG}" stroke="{TEAL}" stroke-opacity=".6"/>
  <circle cx="588" cy="105" r="4" fill="{TEAL}"/>
  {text(600, 101, "DESKTOP · WINDOWS 11", 10, TEAL, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 117, "Electron + C++17 (WASAPI)", 12, TEXT, MONO, 500)}

  <!-- Conector animado -->
  <line x1="705" y1="126" x2="705" y2="158" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="3 3"/>
  <circle cx="705" cy="128" r="3" fill="{CYAN}">
    <animate attributeName="cy" values="128;156;128" dur="2.0s" repeatCount="indefinite"/>
  </circle>
  <rect x="720" y="133" width="114" height="18" rx="4" fill="{CYAN}" fill-opacity=".12" stroke="{CYAN}" stroke-opacity=".35"/>
  {text(777, 145, "WebRTC P2P + WS", 9.5, CYAN, MONO, 600, "middle")}

  <!-- Bloco Server -->
  <rect x="572" y="158" width="266" height="42" rx="7" fill="{BG}" stroke="{BLUE}" stroke-opacity=".65"/>
  <circle cx="588" cy="179" r="4" fill="{SKY}"/>
  {text(600, 175, "SERVER · SELF-HOSTED", 10, SKY, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 191, "Node.js + PostgreSQL + Admin", 12, TEXT, MONO, 500)}
</g>
"""
    save(
        "project-nexo-screen.svg",
        svg(
            W,
            H,
            body,
            "Nexo Screen — Streaming P2P: Electron + C++17 WASAPI + WebRTC 1440p 60 FPS com servidor self-hosted em Node.js e PostgreSQL",
        ),
    )


def project_blockchain_wide():
    """Card destaque full-width com mini-diagrama Off-chain <-> On-chain."""
    W, H = 880, 232
    status = "ETHEREUM SEPOLIA"
    stw = int(len(status) * 6.9) + 28
    desc = (
        "Sistema web com Cadeia de Custódia imutável na Ethereum Sepolia via MetaMask. "
        "Mantém dados pessoais off-chain (LGPD) e ancora provas keccak256 on-chain com RBAC Argon2."
    )
    lines = wrap(desc, 59)[:3]

    body = f"""
<defs>
  <linearGradient id="sweepW" x1="0" x2="1">
    <stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{CYAN}"/>
    <stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clipW"><rect width="{W}" height="{H}" rx="12"/></clipPath>
  <radialGradient id="glW" cx=".88" cy=".2" r=".7">
    <stop offset="0" stop-color="{INDIGO}" stop-opacity=".22"/>
    <stop offset=".55" stop-color="{SKY}" stop-opacity=".08"/>
    <stop offset="1" stop-color="{SKY}" stop-opacity="0"/>
  </radialGradient>
</defs>

<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#glW)"/>
<g clip-path="url(#clipW)">
  <rect x="-260" y="0" width="260" height="3" fill="url(#sweepW)">
    <animate attributeName="x" values="-260;{W};{W}" keyTimes="0;.55;1" dur="4.8s" repeatCount="indefinite"/>
  </rect>
</g>
{corners(W, H, 10, 12, BORDER_HI)}

{text(28, 36, "WEB3 · SISTEMAS DISTRIBUÍDOS · IFES", 11, CYAN, MONO, 700, "start", 'letter-spacing="2"')}
{text(28, 70, "Achados & Perdidos — Blockchain", 24, TEXT, SANS, 800)}

<rect x="{W-24-stw}" y="20" width="{stw}" height="22" rx="11" fill="{CYAN}" fill-opacity=".12" stroke="{CYAN}" stroke-opacity=".5"/>
<circle cx="{W-24-stw+12}" cy="31" r="3.5" fill="{CYAN}">
  <animate attributeName="opacity" values="1;.3;1" dur="1.7s" repeatCount="indefinite"/>
</circle>
{text(W-24-stw/2+6, 35, status, 10, CYAN, MONO, 700, "middle", 'letter-spacing="1"')}

{"".join(text(28, 102 + i * 22, ln, 14, SUBTEXT) for i, ln in enumerate(lines))}

{chips(28, H - 44, ["FastAPI", "Solidity", "Ethereum", "MetaMask", "SQLite", "Python"], SKY, 7, 11)}

<!-- Mini diagrama de arquitetura híbrida -->
<g>
  <rect x="556" y="54" width="298" height="158" rx="10" fill="{PANEL2}" stroke="{BORDER_HI}"/>
  {text(572, 74, "ARQUITETURA HÍBRIDA", 10, MUTED, MONO, 700, "start", 'letter-spacing="1.6"')}

  <!-- Bloco Off-chain -->
  <rect x="572" y="84" width="266" height="42" rx="7" fill="{BG}" stroke="{BLUE}" stroke-opacity=".55"/>
  <circle cx="588" cy="105" r="4" fill="{BLUE}"/>
  {text(600, 101, "OFF-CHAIN · LGPD", 10, SKY, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 117, "FastAPI + SQLite + Argon2", 12, TEXT, MONO, 500)}

  <!-- Conector animado -->
  <line x1="705" y1="126" x2="705" y2="158" stroke="{CYAN}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="3 3"/>
  <circle cx="705" cy="128" r="3" fill="{CYAN}">
    <animate attributeName="cy" values="128;156;128" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <rect x="720" y="133" width="114" height="18" rx="4" fill="{CYAN}" fill-opacity=".12" stroke="{CYAN}" stroke-opacity=".35"/>
  {text(777, 145, "keccak256(bytes32)", 9.5, CYAN, MONO, 600, "middle")}

  <!-- Bloco On-chain -->
  <rect x="572" y="158" width="266" height="42" rx="7" fill="{BG}" stroke="{INDIGO}" stroke-opacity=".7"/>
  <circle cx="588" cy="179" r="4" fill="{GREEN}"/>
  {text(600, 175, "ON-CHAIN · SEPOLIA", 10, GREEN, MONO, 700, "start", 'letter-spacing="1"')}
  {text(600, 191, "CadeiaCustodia.sol · MetaMask", 12, TEXT, MONO, 500)}
</g>
"""
    save(
        "project-blockchain.svg",
        svg(
            W,
            H,
            body,
            "Achados & Perdidos — Blockchain: arquitetura híbrida FastAPI + Solidity na Ethereum Sepolia com prova keccak256",
        ),
    )


# ------------------------------------------------------------------ footer
def footer():
    W, H = 1200, 140
    body = f"""
<defs>
  <linearGradient id="waveGrad" x1="0" x2="1">
    <stop offset="0" stop-color="{BLUE}"/>
    <stop offset=".55" stop-color="{SKY}"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
</defs>
<path fill="url(#waveGrad)" fill-opacity=".18" d="M0 68 C 200 30 400 106 600 68 S 1000 30 1200 68 V140 H0Z">
  <animate attributeName="d" dur="9s" repeatCount="indefinite"
           values="M0 68 C 200 30 400 106 600 68 S 1000 30 1200 68 V140 H0Z;
                   M0 78 C 200 106 400 34 600 78 S 1000 106 1200 60 V140 H0Z;
                   M0 68 C 200 30 400 106 600 68 S 1000 30 1200 68 V140 H0Z"/>
</path>
<path fill="url(#waveGrad)" fill-opacity=".34" d="M0 96 C 250 76 450 122 650 96 S 1000 76 1200 100 V140 H0Z">
  <animate attributeName="d" dur="7s" repeatCount="indefinite"
           values="M0 96 C 250 76 450 122 650 96 S 1000 76 1200 100 V140 H0Z;
                   M0 102 C 250 122 450 80 650 104 S 1000 120 1200 92 V140 H0Z;
                   M0 96 C 250 76 450 122 650 96 S 1000 76 1200 100 V140 H0Z"/>
</path>
<text x="600" y="34" text-anchor="middle" font-family="{MONO}" font-size="14">
  <tspan fill="{GREEN}">✓</tspan>
  <tspan fill="{MUTED}">  build passed  ·  </tspan>
  <tspan fill="{TEXT}">evoluindo um commit de cada vez</tspan>
  <tspan fill="{CYAN}"> ▌</tspan>
</text>
"""
    save("footer.svg", svg(W, H, body, "Build passed — evoluindo um commit de cada vez"))


def main():
    header()
    for slug, num, cmd, tag in [
        ("about", "01", "whoami", "SOBRE"),
        ("projects", "02", "ls projetos/ --destaque", "PROJETOS"),
        ("stack", "03", "cat stack.json", "TECNOLOGIAS"),
        ("stats", "04", "git log --stat --all", "ATIVIDADE"),
        ("contact", "05", "./contato.sh", "CONTATO"),
    ]:
        title(slug, num, cmd, tag)
    about()

    project_achados_grpc_wide()
    project_nexo_wide()
    project_half(
        "gar-painel",
        "ECOSSISTEMA G.A.R · WEB",
        "G.A.R — Painel Tático",
        "Painel tático web integrado ao gar-bot via PostgreSQL: telemetria operacional, perfil de pilotos, proxy de evidências e relatórios oficiais em PDF A4 vetorial.",
        ["React", "TypeScript", "FastAPI", "Tailwind"],
        BLUE,
    )
    project_half(
        "gar-bot",
        "ECOSSISTEMA G.A.R · BOT",
        "G.A.R — Bot Discord",
        "Bot em Components V2 que automatiza efetivo, hierarquia, auditoria e apreensões com motor local de inferência de veículos (fuzzy matching e auto-aprendizado).",
        ["Python", "discord.py", "SQLAlchemy", "PostgreSQL"],
        CYAN,
    )
    project_blockchain_wide()
    project_half(
        "silk-painel",
        "ECOSSISTEMA SILK ROAD · WEB",
        "Silk Road — Painel",
        "Painel administrativo full-stack com autenticação JWT e controle de permissões: dashboard, produtos, vendas, parcerias, anúncios e backup automático do banco.",
        ["React", "Node.js", "Express", "PostgreSQL"],
        SKY,
    )
    project_half(
        "silk-bot",
        "ECOSSISTEMA SILK ROAD · BOT",
        "Silk Road — Bot Discord",
        "Bot modular baseado em cogs e slash commands para gestão de vendas, produtos, cadastros, parcerias, recebimentos e avisos integrado ao PostgreSQL.",
        ["Python", "discord.py", "PostgreSQL", "Discloud"],
        TEAL,
    )

    footer()
    print("SVGs estáticos gerados com sucesso.")


if __name__ == "__main__":
    main()
