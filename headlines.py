import sys
import requests
from bs4 import BeautifulSoup

URL = "https://www.bbc.com/news"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}
MAX_HEADLINES = 5


def extract_top_headlines(html: str, limit: int = MAX_HEADLINES) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")

    # Inspecting BBC News shows headlines commonly sit inside h2/h3 or card-headline test IDs
    candidates = soup.select('[data-testid="card-headline"], h2, h3')

    headlines: list[str] = []
    seen: set[str] = set()

    for tag in candidates:
        text = " ".join(tag.get_text(" ", strip=True).split())
        if not text:
            continue

        normalized_key = text.casefold()
        if normalized_key in seen:
            continue

        seen.add(normalized_key)
        headlines.append(text)

        if len(headlines) >= limit:
            break

    return headlines


def main() -> None:
    try:
        response = requests.get(URL, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        print(f"Error fetching {URL}: {exc}", file=sys.stderr)
        sys.exit(1)

    headlines = extract_top_headlines(response.text, limit=MAX_HEADLINES)

    if not headlines:
        print("No headlines found on the page.")
        return

    for idx, headline in enumerate(headlines, start=1):
        print(f"{idx}. {headline}")

    if len(headlines) < MAX_HEADLINES:
        print(
            f"\nNote: Found {len(headlines)} unique headline(s) "
            f"(fewer than the requested {MAX_HEADLINES})."
        )


if __name__ == "__main__":
    main()