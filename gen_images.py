import os, random, math

OUT = "/home/claude/mubyhin/public/images"
os.makedirs(OUT, exist_ok=True)

PALETTE = ["#1c1a17", "#2b2822", "#a9743c", "#c9975f", "#3a352c", "#0b0a08"]
PAPER = "#f2ecdf"

def spine_rects(width, height, n, seed, x_offset=0):
    random.seed(seed)
    rects = []
    x = x_offset
    while x < width:
        w = random.randint(int(width/n*0.5), int(width/n*1.4))
        color = random.choice(PALETTE)
        h = height * random.uniform(0.55, 1.0)
        y = height - h
        rects.append(f'<rect x="{x}" y="{y:.0f}" width="{w}" height="{h:.0f}" fill="{color}" opacity="{random.uniform(0.75,1):.2f}"/>')
        x += w + random.randint(1, 4)
    return "\n".join(rects)

def write(name, svg):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)
    print("wrote", name)

# ---------- Hero: cinematic book-spine skyline ----------
w, h = 1920, 1080
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
  <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0b0a08"/>
    <stop offset="55%" stop-color="#1c1a17"/>
    <stop offset="100%" stop-color="#2b2822"/>
  </linearGradient>
  <linearGradient id="glow" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#c9975f" stop-opacity="0.35"/>
    <stop offset="100%" stop-color="#c9975f" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect width="{w}" height="{h}" fill="url(#skyGrad)"/>
<ellipse cx="{w*0.72}" cy="{h*0.15}" rx="500" ry="300" fill="url(#glow)"/>
{spine_rects(w, h*0.62, 90, 7)}
<rect x="0" y="{h*0.6}" width="{w}" height="{h*0.4}" fill="#0b0a08" opacity="0.55"/>
</svg>'''
write("hero-books.svg", svg)

# ---------- Generic book covers (seed + reusable placeholders) ----------
def book_cover(name, seed, title_lines, subtitle, palette_bias=None):
    random.seed(seed)
    w, h = 640, 960
    bg = palette_bias or random.choice(["#1c1a17", "#2b2822", "#0b0a08", "#3a352c"])
    accent = random.choice(["#c9975f", "#a9743c", "#f2ecdf"])
    lines_svg = ""
    y = h*0.42
    for i, line in enumerate(title_lines):
        lines_svg += f'<text x="60" y="{y}" font-family="Georgia, serif" font-size="54" fill="{PAPER}" font-weight="600">{line}</text>'
        y += 62
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{bg}"/>
<rect x="0" y="0" width="{w}" height="{h}" fill="none" stroke="{accent}" stroke-width="10" opacity="0.5"/>
<line x1="60" y1="{h*0.28}" x2="{w-60}" y2="{h*0.28}" stroke="{accent}" stroke-width="2" opacity="0.7"/>
{lines_svg}
<text x="60" y="{y+20}" font-family="Georgia, serif" font-size="26" fill="{accent}" font-style="italic">{subtitle}</text>
<circle cx="{w-90}" cy="90" r="26" fill="none" stroke="{accent}" stroke-width="2" opacity="0.6"/>
</svg>'''
    write(name, svg)

book_cover("book-you-owe-me-a-breath.svg", 42, ["You Owe Me", "a Breath"], "Eleonor Beauvill", "#1c1a17")
for i in range(1, 13):
    book_cover(f"book-placeholder-{i}.svg", 100+i, [f"Untitled", f"Vol. {i}"], "A Mubyhin Campaign")

# ---------- Author portrait placeholders (abstract, not photo) ----------
def author_avatar(name, seed):
    random.seed(seed)
    w = h = 480
    bg = random.choice(["#2b2822", "#1c1a17", "#3a352c"])
    accent = random.choice(["#c9975f", "#a9743c"])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{bg}"/>
<circle cx="{w/2}" cy="{h*0.4}" r="90" fill="{accent}" opacity="0.85"/>
<path d="M {w*0.18} {h*0.95} Q {w/2} {h*0.62} {w*0.82} {h*0.95} Z" fill="{accent}" opacity="0.85"/>
</svg>'''
    write(name, svg)

author_avatar("author-christopher-four.svg", 5)
for i in range(1, 6):
    author_avatar(f"author-placeholder-{i}.svg", 50+i)

# ---------- Section imagery: about / services / how-it-works / CTA / discovery ----------
def editorial_panel(name, seed, mode="ledger"):
    random.seed(seed)
    w, h = 1200, 900
    bg = random.choice(["#f2ecdf", "#1c1a17"])
    is_dark = bg == "#1c1a17"
    line_color = "#a9743c" if not is_dark else "#c9975f"
    ink = "#1c1a17" if not is_dark else "#f2ecdf"
    rows = ""
    y = 80
    while y < h - 60:
        rows += f'<line x1="60" y1="{y}" x2="{w-60}" y2="{y}" stroke="{line_color}" stroke-width="1" opacity="0.25"/>'
        y += 46
    deco = spine_rects(w*0.32, h*0.5, 14, seed+1) if mode == "spines" else ""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" fill="{bg}"/>
{rows}
<g transform="translate({w*0.62},{h*0.42})">{deco}</g>
<circle cx="{w*0.22}" cy="{h*0.3}" r="120" fill="none" stroke="{line_color}" stroke-width="2" opacity="0.5"/>
<rect x="{w*0.15}" y="{h*0.55}" width="180" height="240" fill="{line_color}" opacity="0.15"/>
</svg>'''
    write(name, svg)

editorial_panel("about-editorial.svg", 11, "spines")
editorial_panel("how-it-works-editorial.svg", 22, "ledger")
editorial_panel("cta-editorial.svg", 33, "spines")
editorial_panel("discovery-editorial.svg", 44, "ledger")

service_names = [
    "service-campaign-promotion", "service-reader-outreach", "service-audience-growth",
    "service-campaign-intelligence", "service-launch-campaigns", "service-reader-engagement",
    "service-campaign-analytics", "service-campaign-reporting", "service-global-campaigns"
]
for i, n in enumerate(service_names):
    editorial_panel(n + ".svg", 60+i, "spines" if i % 2 == 0 else "ledger")

step_names = ["step-1-create", "step-2-activation", "step-3-discovery", "step-4-intelligence", "step-5-growth"]
for i, n in enumerate(step_names):
    editorial_panel(n + ".svg", 80+i, "ledger" if i % 2 == 0 else "spines")

print("DONE")
