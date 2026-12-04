"""Extract named Memory Crystal illustrations from SEGA's own public releases."""

from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import re
from bs4 import BeautifulSoup

RELEASES = (
    3385,
    3449,
    3653,
    3699,
    3749,
    4070,
    4302,
    4303,
    4316,
    4548,
    4589,
    4596,
    4632,
    4643,
    4723,
    4748,
    4829,
    4847,
    4924,
    4946,
    4958,
    4996,
)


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
                if not re.search(r"/5397/" + str(number) + r"/", url):
                    continue
                caption = image.find_previous(string=lambda t: t.strip())
                label = str(caption).strip().lstrip("▲ ").strip()
                category = "cards"
                if not (
                    caption
                    and caption.find_next("img") is image
                    and len(label) <= 100
                    and re.match(
                        r"^(?:想い出|カスタム|描き下ろし)?記憶結晶.{0,3}[「【]", label
                    )
                ):
                    # In SEGA's birthday gallery the character caption follows the illustration.
                    if number != 4302:
                        continue
                    caption = image.find_next(string=lambda t: t.strip())
                    if (
                        not caption
                        or caption.find_previous("img") is not image
                        or not str(caption).strip().startswith("▲【")
                    ):
                        continue
                    label = str(caption).strip().lstrip("▲ ")
                    category = "character-art"
                found[url] = {
                    "category": category,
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
