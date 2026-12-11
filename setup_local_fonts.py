
from pathlib import Path
import re

BASE_DIR = Path(__file__).resolve().parent

STATIC_DIR = BASE_DIR / "static"
FONT_DIR = STATIC_DIR / "fonts"
HTML_FILE = BASE_DIR / "templates" / "index.html"
FONT_CSS = STATIC_DIR / "fonts.css"

print("=" * 55)
print("STOCKVISION AI - OFFLINE FONT INTEGRATION")
print("=" * 55)

# Verify downloaded fonts

required_fonts = [
    "Inter.ttf",
    "SpaceGrotesk.ttf"
]

for filename in required_fonts:

    path = FONT_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(f"Missing font: {filename}")

    print(f"Verified: {filename}")


# Create local font stylesheet

font_css_content = '''
/* StockVision AI - Local Typography */

@font-face {
    font-family: "Inter";
    src: url("./fonts/Inter.ttf") format("truetype");
    font-style: normal;
    font-weight: 100 900;
    font-display: swap;
}

@font-face {
    font-family: "Space Grotesk";
    src: url("./fonts/SpaceGrotesk.ttf") format("truetype");
    font-style: normal;
    font-weight: 300 700;
    font-display: swap;
}
'''

FONT_CSS.write_text(
    font_css_content.strip() + "\n",
    encoding="utf-8"
)

print("Created: static/fonts.css")


# Read existing dashboard HTML

html = HTML_FILE.read_text(encoding="utf-8")


# Remove external Google Fonts links

html = re.sub(
    r'<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>',
    "",
    html,
    flags=re.IGNORECASE | re.DOTALL
)


# Add local font stylesheet

font_link = (
    '<link rel="stylesheet" '
    'href="{{ url_for(\'static\', filename=\'fonts.css\') }}">'
)

if "fonts.css" not in html:

    html, count = re.subn(
        r"</head>",
        lambda match: "    " + font_link + "\n" + match.group(),
        html,
        count=1,
        flags=re.IGNORECASE
    )

    if count != 1:
        raise ValueError("HTML head closing tag not found.")


# Save integrated HTML

HTML_FILE.write_text(
    html,
    encoding="utf-8"
)

print("Updated: templates/index.html")
print("Removed external Google Fonts dependencies.")
print("Activated local Inter and Space Grotesk fonts.")

print("\n" + "=" * 55)
print("OFFLINE FONT INTEGRATION COMPLETED")
print("=" * 55)
