"""Paleta tática (azul elétrico & ciano) e helpers para os SVGs do perfil."""
from html import escape

BG = "#070b14"
PANEL = "#0d1322"
PANEL2 = "#111a2e"
BORDER = "#1d2b45"
BORDER_HI = "#2a416b"
TEXT = "#e8f0fe"
MUTED = "#7b8fb2"
SUBTEXT = "#b4c5e0"

BLUE = "#3b82f6"
SKY = "#38bdf8"
CYAN = "#22d3ee"
TEAL = "#2dd4bf"
INDIGO = "#6366f1"
GREEN = "#34d399"
AMBER = "#f59e0b"

SANS = "'Segoe UI',Inter,Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,'SF Mono',Menlo,monospace"


def esc(s: str) -> str:
    return escape(str(s), quote=True)


def svg(w: int, h: int, body: str, title: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img">\n'
        f"<title>{esc(title)}</title>\n{body}\n</svg>\n"
    )


def text(
    x: float,
    y: float,
    s: str,
    size: float = 16,
    fill: str = TEXT,
    font: str = SANS,
    weight: int = 400,
    anchor: str = "start",
    extra: str = "",
) -> str:
    extra_attr = f" {extra}" if extra else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra_attr}>'
        f"{esc(s)}</text>"
    )


def chip(x: float, y: float, label: str, color: str = SKY, size: float = 11.5):
    """Pílula arredondada com borda suave; retorna (svg, largura)."""
    w = int(len(label) * size * 0.64) + 22
    body = (
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="6" '
        f'fill="{color}" fill-opacity=".11" stroke="{color}" stroke-opacity=".42"/>'
        + text(x + w / 2, y + 16, label, size, color, MONO, 600, "middle")
    )
    return body, w


def chips(x: float, y: float, labels, color: str = SKY, gap: int = 8, size: float = 11.5) -> str:
    out = []
    for lab in labels:
        b, w = chip(x, y, lab, color, size)
        out.append(b)
        x += w + gap
    return "".join(out)


def corners(w: int, h: int, pad: int = 10, ln: int = 14, color: str = BORDER_HI) -> str:
    """Cantoneiras táticas (HUD) nos 4 cantos."""
    return (
        f'<path d="M{pad} {pad+ln} V{pad} H{pad+ln} '
        f'M{w-pad-ln} {pad} H{w-pad} V{pad+ln} '
        f'M{pad} {h-pad-ln} V{h-pad} H{pad+ln} '
        f'M{w-pad-ln} {h-pad} H{w-pad} V{h-pad-ln}" '
        f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>'
    )


def wrap(s: str, max_chars: int):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines
