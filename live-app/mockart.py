"""Mock artwork used when no API key is present.

Lets the full request -> convert -> download loop run end to end without a
model call, so the plumbing can be tested before a key is supplied.
Each function returns a standalone SVG string using the live brand tokens.
"""


def _b(brand):
    brand = brand or {}
    pal = brand.get("palette", {}) or {}
    return {
        "p": pal.get("primary", "#1A73E8"),
        "s": pal.get("secondary", "#0B2A4A"),
        "a": pal.get("accent", "#FF6B35"),
        "sw": brand.get("stroke", 9),
    }


def icon(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#ffffff"/>'
        '<g fill="none" stroke="' + c["p"] + '" stroke-width="' + str(c["sw"] * 2.5) + '" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M250 488 C250 413 310 375 350 380 C375 290 505 275 540 370 '
        'C620 345 670 405 660 465 C655 515 605 535 565 530 L330 530 C280 530 250 520 250 488 Z"/>'
        '<path d="M455 445 L455 350"/>'
        '<path d="M415 390 L455 345 L495 390"/>'
        '</g></svg>'
    )


def logo(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#ffffff"/>'
        '<rect x="120" y="360" width="240" height="240" rx="55" fill="' + c["p"] + '"/>'
        '<path d="M185 545 L235 425 L285 545" fill="none" stroke="#ffffff" stroke-width="25" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="235" cy="425" r="15" fill="' + c["a"] + '"/>'
        '<text x="420" y="500" font-family="Arial, Helvetica, sans-serif" font-size="120" '
        'font-weight="700" fill="' + c["s"] + '" letter-spacing="6">NOVA</text>'
        '<text x="425" y="565" font-family="Courier New, monospace" font-size="34" '
        'fill="#64748b" letter-spacing="18">STUDIO</text>'
        '</svg>'
    )


def diagram(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#ffffff"/>'
        '<defs><marker id="a" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">'
        '<path d="M0 0 L8 3 L0 6 z" fill="' + c["s"] + '"/></marker></defs>'
        '<rect x="80" y="440" width="220" height="130" rx="20" fill="#ffffff" stroke="' + c["p"] + '" stroke-width="10"/>'
        '<text x="190" y="518" text-anchor="middle" font-family="Courier New, monospace" font-size="30" fill="' + c["s"] + '">INPUT</text>'
        '<line x1="300" y1="505" x2="400" y2="505" stroke="' + c["s"] + '" stroke-width="8" marker-end="url(#a)"/>'
        '<polygon points="515,395 630,505 515,615 400,505" fill="none" stroke="' + c["p"] + '" stroke-width="10"/>'
        '<text x="515" y="515" text-anchor="middle" font-family="Courier New, monospace" font-size="26" fill="' + c["s"] + '">VALID?</text>'
        '<line x1="630" y1="505" x2="730" y2="505" stroke="' + c["s"] + '" stroke-width="8" marker-end="url(#a)"/>'
        '<rect x="740" y="440" width="200" height="130" rx="20" fill="#ffffff" stroke="' + c["p"] + '" stroke-width="10"/>'
        '<text x="840" y="518" text-anchor="middle" font-family="Courier New, monospace" font-size="30" fill="' + c["s"] + '">OUTPUT</text>'
        '<line x1="515" y1="615" x2="515" y2="710" stroke="' + c["a"] + '" stroke-width="8" marker-end="url(#a)"/>'
        '<rect x="405" y="720" width="220" height="120" rx="20" fill="#ffffff" stroke="' + c["a"] + '" stroke-width="10"/>'
        '<text x="515" y="792" text-anchor="middle" font-family="Courier New, monospace" font-size="30" fill="' + c["s"] + '">ERROR</text>'
        '</svg>'
    )


def mapart(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#eef2f5"/>'
        '<rect x="80" y="80" width="240" height="190" rx="24" fill="#d9e8cf"/>'
        '<text x="200" y="185" text-anchor="middle" font-family="Courier New, monospace" font-size="26" fill="#5a7a4a">PARK</text>'
        '<path d="M-20 830 C300 790 520 890 1020 820" fill="none" stroke="#cfe3f0" stroke-width="75" stroke-linecap="round"/>'
        '<text x="280" y="850" font-family="Courier New, monospace" font-size="26" fill="#5b8fb0">RIVER</text>'
        '<line x1="0" y1="400" x2="1000" y2="350" stroke="#c2ccd6" stroke-width="10"/>'
        '<line x1="380" y1="0" x2="490" y2="1000" stroke="#c2ccd6" stroke-width="10"/>'
        '<path d="M0 650 C330 620 520 500 1000 460" fill="none" stroke="' + c["p"] + '" stroke-width="24"/>'
        '<text x="620" y="510" font-family="Courier New, monospace" font-size="28" fill="' + c["s"] + '" transform="rotate(-8 620 510)">MG ROAD</text>'
        '<circle cx="760" cy="590" r="18" fill="' + c["a"] + '"/>'
        '<text x="790" y="600" font-family="Courier New, monospace" font-size="26" fill="' + c["s"] + '">POI</text>'
        '<g transform="translate(910,120)">'
        '<path d="M0 -40 L18 20 L0 5 L-18 20 Z" fill="' + c["s"] + '"/>'
        '<text x="0" y="66" text-anchor="middle" font-family="Courier New, monospace" font-size="26" fill="' + c["s"] + '">N</text>'
        '</g></svg>'
    )


def chart(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#ffffff"/>'
        '<g stroke="#dfe6ec" stroke-width="2">'
        '<line x1="140" y1="660" x2="920" y2="660"/>'
        '<line x1="140" y1="495" x2="920" y2="495"/>'
        '<line x1="140" y1="330" x2="920" y2="330"/>'
        '</g>'
        '<line x1="140" y1="180" x2="140" y2="830" stroke="' + c["s"] + '" stroke-width="5"/>'
        '<line x1="140" y1="830" x2="920" y2="830" stroke="' + c["s"] + '" stroke-width="5"/>'
        '<rect x="200" y="530" width="100" height="300" rx="6" fill="' + c["p"] + '"/>'
        '<rect x="350" y="360" width="100" height="470" rx="6" fill="' + c["p"] + '"/>'
        '<rect x="500" y="630" width="100" height="200" rx="6" fill="' + c["p"] + '"/>'
        '<rect x="650" y="250" width="100" height="580" rx="6" fill="' + c["p"] + '"/>'
        '<rect x="800" y="430" width="100" height="400" rx="6" fill="' + c["a"] + '"/>'
        '<g font-family="Courier New, monospace" font-size="28" fill="#64748b" text-anchor="middle">'
        '<text x="250" y="880">A</text><text x="400" y="880">B</text><text x="550" y="880">C</text>'
        '<text x="700" y="880">D</text><text x="850" y="880">E</text></g>'
        '<g font-family="Courier New, monospace" font-size="26" fill="#94a3b8" text-anchor="end">'
        '<text x="125" y="840">0</text><text x="125" y="670">50</text>'
        '<text x="125" y="505">100</text><text x="125" y="340">150</text></g>'
        '<text x="140" y="130" font-family="Arial, Helvetica, sans-serif" font-size="36" '
        'font-weight="600" fill="' + c["s"] + '">Monthly volume</text>'
        '</svg>'
    )


def ui(brand):
    c = _b(brand)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">'
        '<rect width="1000" height="1000" fill="#ffffff"/>'
        '<rect x="290" y="50" width="420" height="900" rx="58" fill="#ffffff" stroke="#d5dde5" stroke-width="6"/>'
        '<path d="M348 50 h304 a58 58 0 0 1 58 58 v88 h-420 v-88 a58 58 0 0 1 58 -58 z" fill="' + c["p"] + '"/>'
        '<text x="500" y="150" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
        'font-size="44" font-weight="600" fill="#ffffff">Dashboard</text>'
        '<rect x="326" y="240" width="348" height="140" rx="26" fill="#eef2f7"/>'
        '<rect x="358" y="278" width="160" height="22" rx="11" fill="#c3ced9"/>'
        '<rect x="358" y="320" width="240" height="22" rx="11" fill="#dbe3ea"/>'
        '<rect x="326" y="410" width="348" height="140" rx="26" fill="#eef2f7"/>'
        '<rect x="358" y="448" width="190" height="22" rx="11" fill="#c3ced9"/>'
        '<rect x="358" y="490" width="260" height="22" rx="11" fill="#dbe3ea"/>'
        '<rect x="326" y="620" width="348" height="96" rx="48" fill="' + c["a"] + '"/>'
        '<text x="500" y="682" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" '
        'font-size="40" font-weight="600" fill="#ffffff">Continue</text>'
        '<circle cx="420" cy="850" r="16" fill="' + c["p"] + '"/>'
        '<circle cx="500" cy="850" r="16" fill="#c3ced9"/>'
        '<circle cx="580" cy="850" r="16" fill="#c3ced9"/>'
        '</svg>'
    )


BUILDERS = {
    "icon": icon,
    "logo": logo,
    "diagram": diagram,
    "map": mapart,
    "chart": chart,
    "ui": ui,
}


def build(engine, brand):
    return BUILDERS.get(engine, icon)(brand)
