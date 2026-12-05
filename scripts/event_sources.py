"""Collect Re:Zero exhibition art and publisher-hosted collaboration galleries."""

import re
from pathlib import PurePosixPath
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from game_sources import read


EXHIBITION = "https://10th-exhibition.re-zero-anime.jp/"
GRAND_CROSS = "https://7taizai.netmarble.jp/event/rezero/"
MONSTER_STRIKE = "https://www.monster-strike.com/news/20260926_1.html"
COLOPL = "https://colopl.co.jp/news/pressrelease/2026032301.php"
PUYO = "https://puyopuyoquest.sega-net.com/info/detail/001200.html"
PUYO_NAMES = {
    "ラム＆レム": "Ram and Rem",
    "エミリア＆パック": "Emilia and Puck",
    "ラム": "Ram",
    "レム": "Rem",
    "ベアトリス": "Beatrice",
    "クルシュ・カルステン": "Crusch Karsten",
    "フェリス": "Ferris",
    "フェルト": "Felt",
    "ラインハルト・ヴァン・アストレア": "Reinhard van Astrea",
    "アナスタシア・ホーシン": "Anastasia Hoshin",
    "ユリウス・ユークリウス": "Julius Juukulius",
    "プリシラ・バーリエル": "Priscilla Barielle",
    "アル": "Al",
}
SUMMONS = "https://sb.gungho.jp/member/collabo/re-zero_"
PRESS = "https://prtimes.jp/main/html/rd/p/"
NIKKE = PRESS + "000000174.000084968.html"
SEGA_SAMPLES = {
    PRESS + "000003269.000005397.html": {
        "879573-1.jpg": "mobile wallpaper sample 1",
        "305478-2.jpg": "mobile wallpaper sample 2",
        "253342-4.jpg": "mobile wallpaper sample 3",
        "143574-3.jpg": "social icon sample sheet",
    },
    PRESS + "000003342.000005397.html": {
        "640606-2.jpg": "second campaign · mobile wallpaper sample",
        "635105-1.jpg": "second campaign · social icon sample sheet",
    },
}


def exhibition_art(soup):
    for item in soup.select(".goods-item"):
        label = item.select_one(".goods-name").get_text(" ", strip=True)
        category = "acrylic-stands" if "アクリルスタンド" in label else "merchandise"
        for image in item.select('img[src*="/img/goods/"]'):
            path = image["src"]
            # Variant photos in the product modal often have no alt text.
            name = PurePosixPath(path).stem
            yield path, category, f"{label} · {name}"
    for image in soup.select("img[src]"):
        path = image["src"]
        name = PurePosixPath(path).stem
        if "/img/top/content_slide_" in path:
            yield path, "publicity", image.get("alt") or f"Exhibition preview · {name}"
        elif path.split("?")[0].endswith("/top/kv_logo.png"):
            yield path, "logos", "Re:Zero 10th Anniversary Exhibition"
        elif "/img/ticket/" in path and name.startswith(("giveaway_", "bundle_")):
            yield (
                path,
                "merchandise",
                f"10th Anniversary Exhibition · admission bonus · {name}",
            )
        elif image.find_parent(id="news_detail") and re.match(
            r"/(?:files/100/ex/(?!assets/)|images/100/).+\.(?:jpe?g|png|webp)$",
            path,
            re.I,
        ):
            title = soup.select_one("#news_detail h3")
            yield (
                path,
                "publicity",
                f"{title.get_text(strip=True) if title else 'Exhibition news'} · {name}",
            )


def grand_cross_art(soup, names):
    for image in soup.select('img[src*="characters_im"]'):
        match = re.search(r"characters_im(\d+)_part(\d+)_sp\.png$", image["src"])
        box = image.find_parent(class_=re.compile(r"^variableBox\d+$"))
        if not match or not box:
            continue
        caption = box.select_one('img[alt*="CV"]')
        if not caption:
            continue
        label = caption["alt"].split("CV")[0].strip()
        names[match[1]] = label
        grade = {"01": "SSR", "02": "UR"}.get(match[2], match[2])
        yield image["src"], "character-art", f"Grand Cross · {label} · {grade} (mobile)"
        source = image.parent.select_one("source[srcset]")
        if source:
            yield (
                source["srcset"],
                "character-art",
                f"Grand Cross · {label} · {grade} (desktop)",
            )


def css_art(page, soup, get, permitted, names):
    for tag in soup.select('link[rel~="stylesheet"][href]'):
        sheet = urljoin(page, tag["href"])
        path = urlsplit(sheet).path
        if urlsplit(sheet).hostname != urlsplit(page).hostname or not (
            (
                page == EXHIBITION
                and re.fullmatch(r"/files/100/ex/assets/css/main(?:_v\d+)?\.css", path)
            )
            or (page == GRAND_CROSS and path.endswith("/event/rezero/css/base.css"))
        ):
            continue
        css = read(sheet, get, permitted)
        for value in re.findall(r"url\(([^)]+)\)", css.text):
            url = urljoin(css.url, value.strip(" '\""))
            filename = PurePosixPath(urlsplit(url).path).name
            if page == EXHIBITION and filename in ("kv.webp", "kv.jpg"):
                yield (
                    url,
                    "key-visuals",
                    "Re:Zero 10th Anniversary Exhibition · key visual",
                )
            elif page == GRAND_CROSS and re.fullmatch(
                r"firstView_bg01_(?:pc|sp)\.jpg", filename
            ):
                yield (
                    url,
                    "key-visuals",
                    f"Grand Cross × Re:Zero · {filename.split('_')[-1].split('.')[0]}",
                )
            elif (
                page == GRAND_CROSS
                and (m := re.fullmatch(r"characters_bt(\d+)_on_(pc|sp)\.jpg", filename))
                and m[1] in names
            ):
                yield url, "character-icons", f"Grand Cross · {names[m[1]]} · {m[2]}"


def monster_strike_art(soup):
    for img in soup.select('.news-detail__body img[src*="/assets_mt/upload/"]'):
        src = img["src"]
        name = PurePosixPath(src).stem
        if name == "iKtYLGuQ20260926":
            yield (
                src,
                "key-visuals",
                "Monster Strike × Re:Zero · collaboration announcement",
            )
        elif re.fullmatch(
            r"(?:uKiBWdnD20260926([a-e])\1|deSsUZyp20260926aa|KgXnuSqt20261001aa|BbmpUstx20260926)",
            name,
        ):
            paragraph = img.find_parent("p")
            caption = paragraph.find_next_sibling("p") if paragraph else None
            label = caption.get_text(" ", strip=True) if caption else ""
            yield src, "character-art", f"Monster Strike · {label[:90] or name}"
        elif name == "SigReuBq20261008b":
            yield src, "cards", "Monster Strike · collaboration Striker Card preview"


def puyo_art(soup):
    for image in soup.select('img[src][alt$="全身.png"]'):
        name = image["alt"].removesuffix("全身.png")
        if name in PUYO_NAMES:
            yield (
                image["src"],
                "character-art",
                f"{PUYO_NAMES[name]} / {name} · Puyo Puyo Quest",
            )


def summons_art(soup, page, detail_name):
    campaign = "2nd" if page.startswith(SUMMONS + "2nd/") else "4th"
    for image in soup.select(
        ".imgEX-illust:not(.toggleBtn) > img[src], .imgEX-ss > img[src]"
    ):
        src = image["src"]
        if not src.startswith("img/") or not re.search(r"(?:chara|illust)", src):
            continue
        art = "imgEX-illust" in image.parent.get("class", [])
        stem = PurePosixPath(src).stem
        name = image.get("alt") or detail_name
        if not name and page.endswith("/gacya/"):
            art_panel = image.find_previous("p", class_="imgEX-illust")
            caption = art_panel.select_one("img[alt][src]") if art_panel else None
            number = re.match(r"chara(\d+)", stem)
            if (
                caption
                and number
                and re.search(rf"/(?:illust|chara){number[1]}(?=\D|$)", caption["src"])
            ):
                name = caption["alt"]
        if not art and name:
            name = f"{name} · {stem}"
        yield (
            src,
            "character-art" if art else "game-stills",
            f"Summons Board · {campaign} collaboration · {name or stem}",
        )


def press_art(page, soup):
    if page in SEGA_SAMPLES:
        for img in soup.select("span.text-image-caption img[src]"):
            for suffix, label in SEGA_SAMPLES[page].items():
                if img["src"].endswith(suffix):
                    yield (
                        img["src"],
                        "special-art",
                        f"Lost in Memories · {label} (SEGA press preview)",
                    )
    elif page == NIKKE:
        img = soup.select_one('img[src*="/release_image/84968/174/"]')
        if img:
            yield (
                img["src"],
                "key-visuals",
                "Goddess of Victory: NIKKE × Re:Zero · Re:CIPE FOR YOU",
            )
    elif page == COLOPL:
        for img in soup.select('img[src*="/news/img/20260323_01_"]'):
            name = PurePosixPath(img["src"]).stem
            number = int(name.rsplit("_", 1)[1])
            if number == 1:
                yield (
                    img["src"],
                    "key-visuals",
                    "Shironeko Project × Re:Zero · collaboration announcement",
                )
            elif 3 <= number <= 9:
                label = (
                    img.find_parent("figure")
                    .get_text(" ", strip=True)
                    .split("（CV")[0]
                    .strip()
                )
                yield img["src"], "character-art", f"Shironeko Project · {label}"


def discover_events(get, permitted):
    pages = [
        EXHIBITION,
        EXHIBITION + "s/ex/page/goods",
        EXHIBITION + "s/ex/page/ticket",
        *(EXHIBITION + f"s/ex/news/detail/{n}" for n in (10004, 10015, 10019, 10020)),
        GRAND_CROSS,
        MONSTER_STRIKE,
        PUYO,
        *(
            SUMMONS + campaign + "/" + section
            for campaign in ("2nd", "4th")
            for section in ("", "gacya/", "dungeon/")
        ),
        COLOPL,
        NIKKE,
        *SEGA_SAMPLES,
    ]
    detail_names = {}
    for page in pages:
        try:
            soup = BeautifulSoup(read(page, get, permitted).content, "html.parser")
            names = {}
            if page.startswith(EXHIBITION):
                candidates = list(exhibition_art(soup))
            elif page == GRAND_CROSS:
                candidates = list(grand_cross_art(soup, names))
            elif page == MONSTER_STRIKE:
                candidates = list(monster_strike_art(soup))
            elif page == PUYO:
                candidates = list(puyo_art(soup))
            elif page.startswith(SUMMONS):
                candidates = list(summons_art(soup, page, detail_names.get(page)))
                if page == SUMMONS + "2nd/gacya/":
                    for link in soup.select("a.overlayCont_ss[href]"):
                        if not re.fullmatch(r"chara\d+\.html", link["href"]):
                            continue
                        detail = urljoin(page, link["href"])
                        label = link.select_one("img[alt]")
                        if detail not in detail_names and label:
                            detail_names[detail] = label["alt"]
                            pages.append(detail)
            else:
                candidates = list(press_art(page, soup))
            if page in (GRAND_CROSS, EXHIBITION):
                candidates.extend(css_art(page, soup, get, permitted, names))
            rows = {}
            for value, category, title in candidates:
                url = urljoin(page, value)
                if urlsplit(url).hostname in (
                    urlsplit(page).hostname,
                    "prcdn.freetls.fastly.net",
                ):
                    rows[url] = dict(
                        category=category, title=title, url=url, source_page=page
                    )
            yield page, list(rows.values()), ""
        except Exception as exc:
            yield page, [], str(exc)
