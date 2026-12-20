"""Gera assets/terminal.svg: um terminal animado digitando os comandos abaixo.

Para mudar o texto, edite SESSION e rode:  python assets/make_terminal.py
Cada letra tem posição fixa (CW px), então o layout fica igual em qualquer
sistema, e o cursor consegue acompanhar a digitação.
"""
from pathlib import Path
from xml.sax.saxutils import escape

# ---- conteúdo ---------------------------------------------------------------
USER, HOST = "thiago", "brasil"

# ("cmd", texto digitado) ou ("out", [(texto, cor, negrito), ...])
SESSION = [
    ("cmd", "cat greeting.txt"),
    ("out", [("Hello!! Nice to meet you! :)", "text", False)]),
    ("cmd", "whoami"),
    ("out", [("Thiago Serafina", "white", True), (" · Full-Stack Developer · Brazil", "text", False)]),
    ("cmd", "cat now.md"),
    ("out", [("▸ ", "warm", False), ("currently working as a Full-Stack Developer", "text", False)]),
    ("out", [("▸ ", "warm", False), ("expanding my knowledge in back-end development", "text", False)]),
    ("out", [("▸ ", "warm", False), ("pronouns: he/him", "text", False)]),
    ("cmd", "ls ~/stack"),
    ("out", [
        ("java/", "blue", True), ("  ", "text", False),
        ("typescript/", "blue", True), ("  ", "text", False),
        ("react/", "blue", True), ("  ", "text", False),
        ("angular/", "blue", True), ("  ", "text", False),
        ("flutter/", "blue", True), ("  ", "text", False),
        ("postgres/", "blue", True), ("  ", "text", False),
        ("docker/", "blue", True),
    ]),
    ("cmd", "./snake.sh --eat=contributions"),
]

# ---- visual -----------------------------------------------------------------
COLORS = {
    "user": "#8FA6C6",   # o azul do README antigo
    "path": "#7ee787",
    "white": "#f0f6fc",
    "text": "#b1bac4",
    "warm": "#f0b56d",
    "blue": "#79c0ff",
    "muted": "#6e7681",
}
FONT = ("ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, "
        "'Cascadia Mono', 'DejaVu Sans Mono', 'Liberation Mono', monospace")
W = 900
CW = 9.0          # largura de cada caractere
FS = 15           # tamanho da fonte
LH = 26           # altura da linha
PAD_X = 46        # margem esquerda do texto
TOP = 16 + 40 + 34  # primeira linha de base

# ---- tempo (segundos) -------------------------------------------------------
START = 0.8
KEY = 0.055           # por tecla
AFTER_CMD = 0.35      # "enter" -> saída
BETWEEN_OUT = 0.09
BEFORE_NEXT = 0.55


def jitter(i):
    # variação determinística, para a digitação não parecer robótica
    return ((i * 37) % 7 - 3) * 0.012


def xs(col, n):
    return " ".join(f"{PAD_X + (col + k) * CW:g}" for k in range(n))


def build():
    lines, cursor = [], []   # cursor: (tempo, x, y)
    t, y, key_i = START, TOP, 0
    prompt = [(f"{USER}@{HOST}", "user", True), (":", "white", False),
              ("~", "path", True), ("$ ", "white", False)]
    plen = sum(len(s) for s, _, _ in prompt)

    for kind, payload in SESSION:
        if kind == "cmd":
            if lines:
                t += BEFORE_NEXT
            parts, col = [], 0
            for s, c, b in prompt:
                parts.append(tspan(s, col, c, b))
                col += len(s)
            cursor.append((t, PAD_X + col * CW, y))
            for ch in payload:
                t += KEY + jitter(key_i)
                key_i += 1
                parts.append(tspan(ch, col, "white", False, show=t))
                col += 1
                cursor.append((t, PAD_X + col * CW, y))
            lines.append(text_line(y, parts, show=cursor[-len(payload) - 1][0]))
            t += AFTER_CMD
        else:
            t += BETWEEN_OUT
            parts, col = [], 0
            for s, c, b in payload:
                parts.append(tspan(s, col, c, b))
                col += len(s)
            lines.append(text_line(y, parts, show=t))
        y += LH

    end = t - AFTER_CMD
    height = y - LH + 34 + 16
    return lines, cursor, end, height


def tspan(s, col, color, bold, show=None):
    attrs = f'x="{xs(col, len(s))}" fill="{COLORS[color]}"'
    if bold:
        attrs += ' font-weight="700"'
    if show is None:
        return f"<tspan {attrs}>{escape(s)}</tspan>"
    return (f'<tspan {attrs} visibility="hidden">{escape(s)}'
            f'<set attributeName="visibility" to="visible" begin="{show:.2f}s" fill="freeze"/></tspan>')


def text_line(y, parts, show):
    return (f'<g visibility="hidden"><set attributeName="visibility" to="visible" '
            f'begin="{show:.2f}s" fill="freeze"/><text y="{y}">{"".join(parts)}</text></g>')


def cursor_svg(cursor, end):
    times = [0.0] + [c[0] for c in cursor]
    xs_ = [cursor[0][1]] + [c[1] for c in cursor]
    ys_ = [cursor[0][2]] + [c[2] for c in cursor]
    kt = ";".join(f"{tt / end:.4f}" for tt in times)
    xv = ";".join(f"{v:g}" for v in xs_)
    yv = ";".join(f"{v - 13:g}" for v in ys_)
    return f'''<rect x="{xs_[0]}" y="{ys_[0] - 13}" width="{CW}" height="17" rx="1.5" fill="{COLORS['user']}" opacity="0">
    <set attributeName="opacity" to="0.85" begin="{cursor[0][0]:.2f}s" fill="freeze"/>
    <animate attributeName="x" calcMode="discrete" values="{xv}" keyTimes="{kt}" dur="{end:.2f}s" fill="freeze"/>
    <animate attributeName="y" calcMode="discrete" values="{yv}" keyTimes="{kt}" dur="{end:.2f}s" fill="freeze"/>
    <animate attributeName="opacity" values="0.85;0.85;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" begin="{end + 0.3:.2f}s" repeatCount="indefinite"/>
  </rect>'''


def main():
    lines, cursor, end, H = build()
    win_h = H - 32
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
  <title id="t">{USER}@{HOST}: Thiago Serafina, Full-Stack Developer from Brazil</title>
  <defs>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="120%">
      <feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#000" flood-opacity="0.28"/>
    </filter>
    <radialGradient id="glow" cx="88%" cy="0%" r="70%">
      <stop offset="0" stop-color="#8FA6C6" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#8FA6C6" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="win"><rect x="20" y="16" width="{W - 40}" height="{win_h}" rx="12"/></clipPath>
  </defs>
  <rect x="20" y="16" width="{W - 40}" height="{win_h}" rx="12" fill="#0d1117" filter="url(#shadow)"/>
  <g clip-path="url(#win)">
    <rect x="20" y="16" width="{W - 40}" height="{win_h}" fill="url(#glow)"/>
    <rect x="20" y="16" width="{W - 40}" height="40" fill="#161b22"/>
    <rect x="20" y="55" width="{W - 40}" height="1" fill="#30363d"/>
  </g>
  <rect x="20.5" y="16.5" width="{W - 41}" height="{win_h - 1}" rx="11.5" fill="none" stroke="#30363d"/>
  <circle cx="44" cy="36" r="6" fill="#ff5f57"/>
  <circle cx="64" cy="36" r="6" fill="#febc2e"/>
  <circle cx="84" cy="36" r="6" fill="#28c840"/>
  <text x="{W / 2:g}" y="40.5" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="{COLORS['muted']}">{USER}@{HOST}: ~ — zsh</text>
  <g font-family="{FONT}" font-size="{FS}" xml:space="preserve">
  {chr(10).join("  " + l for l in lines)}
  </g>
  {cursor_svg(cursor, end)}
</svg>
'''
    out = Path(__file__).with_name("terminal.svg")
    out.write_text(svg, encoding="utf-8")
    print(f"{out} ({len(svg) / 1024:.1f} KB, {end:.1f}s de animação)")


if __name__ == "__main__":
    main()
