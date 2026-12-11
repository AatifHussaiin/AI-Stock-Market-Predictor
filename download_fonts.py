
from pathlib import Path
from urllib.request import Request, urlopen

BASE_DIR = Path(__file__).resolve().parent
FONT_DIR = BASE_DIR / "static" / "fonts"

FONT_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "google/fonts/main/ofl/"
)

FILES = {
    "Inter.ttf":
        "inter/Inter%5Bopsz%2Cwght%5D.ttf",

    "SpaceGrotesk.ttf":
        "spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",

    "Inter-LICENSE.txt":
        "inter/OFL.txt",

    "SpaceGrotesk-LICENSE.txt":
        "spacegrotesk/OFL.txt"
}

print("=" * 50)
print("STOCKVISION AI - PREMIUM TYPOGRAPHY")
print("=" * 50)

success = 0

for filename, relative_url in FILES.items():

    try:

        request = Request(
            BASE_URL + relative_url,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        with urlopen(request, timeout=60) as response:
            content = response.read()

        if filename.endswith(".ttf"):
            if content[:4] not in (
                b"\x00\x01\x00\x00",
                b"OTTO"
            ):
                raise ValueError("Invalid font file")

        destination = FONT_DIR / filename
        destination.write_bytes(content)

        success += 1

        print(f"Downloaded: {filename}")

    except Exception as error:

        print(f"Failed: {filename}")
        print(f"Reason: {error}")

if success == len(FILES):

    print("\nAll fonts downloaded successfully.")
    print("Fonts are now available offline.")

else:

    print("\nSome downloads failed. Please retry.")

print(f"\nLocation: {FONT_DIR}")
print("=" * 50)
