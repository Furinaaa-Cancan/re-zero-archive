"""Extract named Memory Crystal illustrations from SEGA's own public releases."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import re
from bs4 import BeautifulSoup

RELEASES = (3385, 3449, 3653, 4070, 4303, 4548, 4723, 4829, 4958, 4996)


def discover_cards(get, permitted):
    def read(number):
        page = f"https://prtimes.jp/main/html/rd/p/{number:09d}.000005397.html"
        if not permitted(page):
            return page, [], "Disallowed by robots.txt"
        try:
            response = get(page, timeout=(7, 25))
            response.raise_for_status()
            doc = BeautifulSoup(response.content, "html.parser")
            if (
                "リゼロ" not in doc.title.get_text()
                and "Re:ゼロ" not in doc.title.get_text()
            ):
                raise ValueError("Release title does not identify Re:Zero")
            found = {}
            for image in doc.select("span.text-image-caption img[src]"):
                url = image["src"]
                if urlsplit(url).hostname != "prcdn.freetls.fastly.net":
                    continue
                caption = image.find_previous(string=lambda t: t.strip())
                if not caption or caption.find_next("img") is not image:
                    continue
                label = str(caption).strip().lstrip("▲ ").strip()
                # A short card caption rather than a paragraph mentioning the gacha.
                if len(label) > 100 or not re.match(
                    r"^(?:想い出|カスタム)?記憶結晶.{0,3}[「【]", label
                ):
                    continue
                if not re.search(r"/5397/" + str(number) + r"/", url):
                    continue
                found[url] = {
                    "category": "cards",
                    "title": label.strip("▲ ■\n"),
                    "url": url,
                    "source_page": page,
                    "pages": [page],
                }
            return page, list(found.values()), ""
        except Exception as e:
            return page, [], str(e)

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(read, RELEASES))
