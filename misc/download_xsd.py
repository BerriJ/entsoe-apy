from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import requests

PAGE_URL = (
    "https://www.entsoe.eu/publications/electronic-data-interchange-edi-library/"
)
SEARCH_TEXT = "EIC data exchange"
OUTPUT_PATH = Path("xsd_schema.zip")


def download_xsd(output_path: Path = OUTPUT_PATH) -> Path:
    response = requests.get(PAGE_URL, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    link = soup.find("a", string=SEARCH_TEXT)
    if link is None or not link.get("href"):
        raise RuntimeError(f"Link with text {SEARCH_TEXT!r} not found.")

    download_url = urljoin(response.url, link["href"])
    print(f"Found URL: {download_url}")

    download = requests.get(download_url, timeout=120)
    download.raise_for_status()
    content = download.content
    if not content.startswith((b"PK", b"7z\xbc\xaf\x27\x1c")):
        raise RuntimeError(
            f"Unexpected archive response from {download_url}; "
            f"Content-Type: {download.headers.get('Content-Type')!r}"
        )

    output_path.write_bytes(content)
    return output_path


if __name__ == "__main__":
    download_xsd()
