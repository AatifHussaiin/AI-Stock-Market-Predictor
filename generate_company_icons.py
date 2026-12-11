
from pathlib import Path

# StockVision AI 2.0
# Offline company identity icons

BASE_DIR = Path(__file__).resolve().parent
LOGO_DIR = BASE_DIR / "static" / "logos"

LOGO_DIR.mkdir(parents=True, exist_ok=True)


def create_svg(filename, content):

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
        width="64"
        height="64"
        viewBox="0 0 64 64">

        {content}

    </svg>'''

    path = LOGO_DIR / filename

    path.write_text(svg, encoding="utf-8")

    print(f"Created: {filename}")


# 01. APPLE

create_svg("aapl.svg", '''
    <path fill="#E5E7EB"
        d="M43 32
        C43 25 49 22 49 22
        C46 17 41 16 37 17
        C34 18 32 19 29 18
        C23 15 17 18 14 24
        C9 34 17 49 23 52
        C27 54 30 50 34 50
        C38 50 41 54 45 51
        C49 47 52 40 52 38
        C47 37 43 35 43 32Z"/>

    <path fill="#E5E7EB"
        d="M32 16
        C31 9 37 4 44 4
        C44 11 39 16 32 16Z"/>
''')


# 02. MICROSOFT

create_svg("msft.svg", '''
    <rect x="8" y="8" width="22" height="22"
          fill="#F25022"/>

    <rect x="34" y="8" width="22" height="22"
          fill="#7FBA00"/>

    <rect x="8" y="34" width="22" height="22"
          fill="#00A4EF"/>

    <rect x="34" y="34" width="22" height="22"
          fill="#FFB900"/>
''')


# 03. ALPHABET / GOOGLE

create_svg("googl.svg", '''
    <g fill="none"
       stroke-width="9"
       stroke-linecap="butt">

        <path d="M48 15 A23 23 0 0 0 11 23"
              stroke="#EA4335"/>

        <path d="M11 23 A23 23 0 0 0 11 41"
              stroke="#FBBC05"/>

        <path d="M11 41 A23 23 0 0 0 48 49"
              stroke="#34A853"/>

        <path d="M48 49
                 Q57 42 55 32
                 H32"
              stroke="#4285F4"/>

    </g>
''')


# 04. AMAZON

create_svg("amzn.svg", '''
    <text x="32" y="43"
          text-anchor="middle"
          font-family="Arial, sans-serif"
          font-size="51"
          font-weight="bold"
          fill="#FFFFFF">a</text>

    <path d="M9 47 Q31 61 54 46"
          fill="none"
          stroke="#FF9900"
          stroke-width="4"
          stroke-linecap="round"/>

    <path d="M46 45 L55 44 L54 53"
          fill="none"
          stroke="#FF9900"
          stroke-width="3"
          stroke-linecap="round"
          stroke-linejoin="round"/>
''')


# 05. NVIDIA

create_svg("nvda.svg", '''
    <g fill="none"
       stroke="#A3E635"
       stroke-width="4"
       stroke-linecap="round"
       stroke-linejoin="round">

        <path d="M5 32
                 Q30 5 57 31
                 Q36 57 13 39"/>

        <path d="M15 32
                 Q32 15 47 32
                 Q32 47 22 35"/>

        <path d="M25 31
                 Q32 24 39 32
                 Q32 40 27 34"/>

        <path d="M32 7 V19"/>

    </g>
''')


# 06. TESLA

create_svg("tsla.svg", '''
    <path fill="#FB7185"
        d="M5 12
           Q32 0 59 12
           L55 19
           Q32 9 9 19Z"/>

    <path fill="#FB7185"
        d="M13 23
           Q32 15 51 23
           L47 29
           L38 26
           L32 59
           L26 26
           L17 29Z"/>
''')


# 07. RELIANCE INDUSTRIES

create_svg("reliance-ns.svg", '''
    <path fill="#E5C37C"
        d="M33 5
           C19 20 11 31 15 43
           C19 56 38 60 48 46
           C55 35 43 23 33 5Z"/>

    <path fill="#3C3222"
        d="M33 22
           C27 31 23 38 28 44
           C34 51 44 44 40 36Z"/>
''')


# 08. TATA CONSULTANCY SERVICES

create_svg("tcs-ns.svg", '''
    <text x="32" y="41"
          text-anchor="middle"
          font-family="Arial, sans-serif"
          font-size="29"
          font-weight="bold"
          letter-spacing="-2"
          fill="#A5B4FC">TCS</text>

    <rect x="9" y="47"
          width="46" height="3"
          rx="1.5"
          fill="#818CF8"/>
''')


# 09. INFOSYS

create_svg("infy-ns.svg", '''
    <text x="32" y="42"
          text-anchor="middle"
          font-family="Arial, sans-serif"
          font-size="27"
          font-weight="bold"
          letter-spacing="-1"
          fill="#7DD3FC">Infy</text>
''')


# 10. HDFC BANK

create_svg("hdfcbank-ns.svg", '''
    <rect x="7" y="7"
          width="50" height="50"
          fill="#E53945"/>

    <rect x="14" y="14"
          width="36" height="36"
          fill="#FFFFFF"/>

    <rect x="21" y="21"
          width="22" height="22"
          fill="#2563A8"/>

    <rect x="28" y="7"
          width="8" height="14"
          fill="#FFFFFF"/>

    <rect x="28" y="43"
          width="8" height="14"
          fill="#FFFFFF"/>

    <rect x="7" y="28"
          width="14" height="8"
          fill="#FFFFFF"/>

    <rect x="43" y="28"
          width="14" height="8"
          fill="#FFFFFF"/>
''')


print("\n" + "=" * 50)
print("STOCKVISION AI - COMPANY ICONS")
print("=" * 50)
print("All 10 company icons generated successfully.")
print(f"Location: {LOGO_DIR}")
print("Internet connection is not required.")
