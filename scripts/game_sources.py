"""Discover publisher-hosted game artwork and Japanese Weiß Schwarz card images."""

import re
from pathlib import PurePosixPath
from urllib.parse import urlencode, urljoin, urlsplit

from bs4 import BeautifulSoup

MAGES = "https://game.mages.co.jp/re-zero/"
SPIKE = "https://www.spike-chunsoft.co.jp/pages/re-zero/"
WS = "https://ws-tcg.com"
GAME_PAGES = (
    MAGES,
    MAGES + "character/",
    MAGES + "product/",
    MAGES + "system/",
    SPIKE,
    SPIKE + "benefits/",
)


def game_art(page, soup):
    if page.startswith(MAGES):
        for img in soup.select("img[src]"):
            url = urljoin(page, img["src"])
            path = urlsplit(url).path
            name = PurePosixPath(path).stem
            if path.startswith("/re-zero/character/img/image"):
                label = (
                    img.find_parent("section")
                    .select_one(".text1")
                    .get_text(strip=True)
                    .splitlines()[0]
                    .split("（CV")[0]
                    .strip()
                )
                yield url, "character-art", f"Death or Kiss · {label}"
            elif path.startswith("/re-zero/system/img/image"):
                yield url, "game-stills", img.get("alt") or f"Death or Kiss · {name}"
            elif path.startswith("/re-zero/product/img/") and "nowprinting" not in name:
                if re.fullmatch(r"shop2?_image_\w+", name):
                    caption = (
                        img.parent.get_text(" ", strip=True).split("予約")[0].strip()
                    )
                    yield url, "merchandise", caption or f"Death or Kiss · {name}"
                elif name in (
                    "limited_image_fig2",
                    "limited_image_cd",
                    "jacket",
                    "specialbonus_image",
                ):
                    yield (
                        url,
                        "merchandise",
                        f"Death or Kiss · {name.replace('_', ' ')}",
                    )
    else:
        names = [h.get_text(strip=True) for h in soup.select(".charas__content h3")]
        for img in soup.select("img[src]"):
            url = urljoin(page, img["src"])
            bits = urlsplit(url)
            if (
                bits.hostname != "media.spike-chunsoft.co.jp"
                or not bits.path.startswith("/pages/re-zero/assets/images/")
            ):
                continue
            name = PurePosixPath(bits.path).stem
            char = re.fullmatch(r"sec03_chara(\d+)", name)
            if char and 0 < int(char[1]) <= len(names):
                yield (
                    url,
                    "character-art",
                    "The Prophecy of the Throne · " + names[int(char[1]) - 1],
                )
            elif name == "main_logo":
                yield url, "logos", "The Prophecy of the Throne"
            elif re.fullmatch(r"mov\d+", name):
                yield (
                    url,
                    "video-thumbnails",
                    f"The Prophecy of the Throne · trailer {int(name[3:])}",
                )
            elif name.startswith("sec02_modal"):
                yield (
                    url,
                    "game-stills",
                    "The Prophecy of the Throne · " + img.get("alt", name),
                )
            elif name.startswith(("shop_img", "reservation_img")):
                caption = (
                    img.parent.parent.get_text(" ", strip=True)
                    .split("PS4版")[0]
                    .strip()
                )
                yield (
                    url,
                    "merchandise",
                    f"The Prophecy of the Throne · {caption or name}",
                )


def read(url, get, permitted):
    if not permitted(url):
        raise ValueError(f"robots.txt disallows {url}")
    response = get(url, timeout=(7, 30))
    response.raise_for_status()
    return response


def discover_games(get, permitted):
    for page in GAME_PAGES:
        try:
            soup = BeautifulSoup(read(page, get, permitted).content, "html.parser")
            items = list(game_art(page, soup))
            # The publishers deliver their main visuals as CSS backgrounds.
            if page in (MAGES, SPIKE):
                for link in soup.select('link[rel~="stylesheet"][href]'):
                    sheet = urljoin(page, link["href"])
                    if not urlsplit(sheet).path.endswith(
                        ("/common/css/pc.css", "/assets/css/main.css")
                    ):
                        continue
                    css = read(sheet, get, permitted)
                    for raw in re.findall(r"url\(([^)]+)\)", css.text):
                        url = urljoin(css.url, raw.strip(" '\""))
                        path = urlsplit(url).path
                        if re.fullmatch(r"/re-zero/top/img/top_image2s?\.jpg", path):
                            items.append(
                                (url, "key-visuals", "Death or Kiss · main visual")
                            )
                        elif re.fullmatch(
                            r"/pages/re-zero/assets/images/release/(?:sp/)?mv_bg\.jpg",
                            path,
                        ):
                            items.append(
                                (
                                    url,
                                    "key-visuals",
                                    "The Prophecy of the Throne · main visual",
                                )
                            )
            rows = {
                u: dict(url=u, category=c, title=t, source_page=page)
                for u, c, t in items
            }
            yield page, list(rows.values()), ""
        except Exception as exc:
            yield page, [], str(exc)

    # Mirror the public search form. Only accept pictures attached to an RZ card record.
    number = 1
    while True:
        params = {"title_number": "RZ", "show_page_count": 120}
        page = f"{WS}/cardlist/search/?" + urlencode(dict(params, page_num=number))
        endpoint = f"{WS}/manage/CardListUser/searchJson?" + urlencode(
            dict(params, page=number)
        )
        try:
            if not permitted(page):
                raise ValueError("robots.txt disallows card list")
            result = read(endpoint, get, permitted).json()
            if int(result["page"]) != number or not result["items"]:
                raise ValueError("Unexpected card catalog pagination")
            rows = []
            for item in result["items"]:
                picture = item.get("picture") or ""
                if not item["card_number"].startswith("RZ/") or not re.fullmatch(
                    r"[\w/-]+\.(?:png|jpg|webp)", picture, re.I
                ):
                    continue
                rows.append(
                    dict(
                        url=f"{WS}/wordpress/wp-content/images/cardlist/{picture}",
                        category="cards",
                        title=f"{item['card_name']} · {item['card_number']}",
                        source_page=f"{WS}/cardlist/?"
                        + urlencode({"cardno": item["card_number"]}),
                    )
                )
            yield page, rows, ""
            if number >= int(result["page_count"]):
                return
            number += 1
        except Exception as exc:
            yield page, [], str(exc)
            return
