"""Discover official media, hydrate a catalog, and verify the on-disk collection."""

import argparse
import csv
import hashlib
import io
import json
import re
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "catalog"
CACHE = ROOT / ".cache"
CAT.mkdir(exist_ok=True)
CACHE.mkdir(exist_ok=True)
ANIME = "re-zero-anime.jp"
NOVEL = "re-zero.com"
UA = "ReZeroFanArchive/1.0 (+https://github.com/Furinaaa-Cancan/re-zero-archive)"
LOCAL = threading.local()
ROBOTS = {}
SEEDS = [
    f"https://{ANIME}/{p}"
    for p in (
        "",
        "tv/",
        "tv/character/",
        "tv/story/",
        "tv/movie/",
        "tv/music/",
        "tv/bluray/",
        "tv/special/",
        "tv/news/",
        "books/",
        "bddvd/",
        "memorysnow/",
        "hyoketsu/",
        "news/",
    )
]
SEEDS += [f"https://{NOVEL}/{p}" for p in ("", "character/", "books/")]
IMG = re.compile(r"\.(?:png|jpe?g|webp|gif)$", re.I)
FIELDS = [
    "category",
    "title",
    "path",
    "width",
    "height",
    "bytes",
    "md5",
    "sha256",
    "url",
    "source_page",
]
NAMES = {
    "character-art": "Character illustrations",
    "character-portraits": "Character portraits",
    "character-icons": "Character icons",
    "key-visuals": "Key visuals",
    "logos": "Logos",
    "episode-stills": "Episode stills",
    "video-thumbnails": "Official video thumbnails",
    "book-covers": "Novel and manga covers",
    "music-art": "Music artwork",
    "disc-art": "Blu-ray, DVD, and bonus artwork",
    "acrylic-stands": "Acrylic stands",
    "merchandise": "Merchandise, tickets, and admission bonuses",
    "special-art": "Special illustrations and event artwork",
    "publicity": "Publicity images",
    "cards": "Game cards",
}


def http():
    if not hasattr(LOCAL, "session"):
        s = requests.Session()
        s.headers["User-Agent"] = UA
        s.mount(
            "https://",
            HTTPAdapter(
                max_retries=Retry(
                    total=2,
                    backoff_factor=0.4,
                    status_forcelist=(429, 500, 502, 503, 504),
                )
            ),
        )
        LOCAL.session = s
    return LOCAL.session


def robots(host):
    url = f"https://{host}/robots.txt"
    r = http().get(url, timeout=(6, 18))
    policy = RobotFileParser(url)
    if r.status_code in (404, 410):
        policy.parse([])
    elif (
        host == "prcdn.freetls.fastly.net"
        and r.status_code == 403
        and "s3:ListBucket" in r.text
    ):
        # This S3 origin reports a missing robots object as a bucket-list error.
        # Only fetch the individual media URL embedded in a public release.
        policy.parse([])
    elif r.status_code in (401, 403):
        policy.parse(["User-agent: *", "Disallow: /"])
    else:
        r.raise_for_status()
        policy.parse(r.text.splitlines())
    return policy


def permitted(url):
    host = urlsplit(url).hostname
    if host not in ROBOTS:
        ROBOTS[host] = robots(host)
    return ROBOTS[host].can_fetch(UA, url)


def absolute(page, value):
    url = urldefrag(urljoin(page, value.strip()))[0]
    bits = urlsplit(url)
    return (
        urlunsplit(("https", bits.netloc, bits.path, bits.query, ""))
        if bits.scheme in ("http", "https")
        else ""
    )


def page_ok(url):
    u = urlsplit(url)
    if u.query or u.hostname not in (ANIME, NOVEL):
        return False
    if u.hostname == NOVEL:
        return u.path in ("/", "/character/", "/books/")
    return bool(
        re.fullmatch(
            r"/(?:|(?:books|bddvd|news|tv|hyoketsu|memorysnow)/(?:[\w-]+/)?(?:[\w-]+\.html)?)",
            u.path,
        )
    )


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def classify(page, url, tag):
    u = urlsplit(url)
    p = unquote(u.path).lower()
    file = p.rsplit("/", 1)[-1]
    if not IMG.search(file):
        return None
    if "/sps/" in p:
        return None
    title = tag.get("alt", "").strip()[:95]
    name = slug(Path(p).stem)
    if re.search(r"(^|[-_/])logo[-./]", p) and not any(
        t in p
        for t in (
            "amazon",
            "mf_logo",
            "/common/img/footer",
            "twitter",
            "tiktok",
            "kd_logo",
            "bn-",
            "footer",
            "youtube",
            "mfj",
            "kadokawa",
        )
    ):
        return "logos", title or name
    if u.hostname == NOVEL:
        section = tag.find_parent("section")
        heading = section.select_one("h2") if section else None
        label = heading.get_text(" ", strip=True) if heading else title or name
        if (
            "/wp-content/uploads/" in p
            and "/character/" in page
            and tag.find_parent(class_="character-image")
        ):
            return "character-art", label
        if (
            "/books/" in page
            and tag.find_parent(class_="book-image")
            and "/wp-content/uploads/" in p
        ):
            return "book-covers", label
        if "slide_book_img" in file:
            return "book-covers", title or name
        return None
    if "/character/" in p:
        sec = tag.find_parent("section", class_="character-block")
        en = sec.select_one(".name-e") if sec else None
        jp = sec.select_one(".name") if sec else None
        label = " / ".join(t.get_text(" ", strip=True) for t in [en, jp] if t) or name
        kind = (
            "character-portraits"
            if "/f/" in p
            else "character-icons"
            if "/n/" in p
            else "character-art"
        )
        return kind, label
    if "/episode/" in p:
        return "episode-stills", p.split("/episode/")[-1].split(".")[0]
    if re.search(
        r"(?:/kv[-_.]|/keyvisual|/gallery/kv|/main-tv\d|/top-main\d?(?:-sp)?\.)", p
    ) and not re.search("catch|mask|logo|onair|spacer", file):
        return "key-visuals", title or name
    if (
        "/movie/" in p
        or "special-minianime" in p
        or (tag.find_parent("a", href=re.compile(r"youtu[.]?be")) and "/assets/" in p)
    ):
        return "video-thumbnails", title or name
    if "/books/" in p:
        return "book-covers", title or name
    if "/music/" in p:
        return "music-art", title or name
    if "/goods/" in p or "/novelty/" in p or "/ticket/" in p:
        section = tag.find_parent("section")
        context = section.get_text(" ", strip=True) if section else ""
        if len(context) < 800 and re.search(
            "アクリルスタンド|アクスタ|アクリルフィギュア", context
        ):
            return "acrylic-stands", title or context.split("価格")[0][:72]
        return "merchandise", title or (
            context[:58] if len(context) < 600 else ""
        ) or name
    if "/bluray/" in p or "/bddvd/" in p:
        return "disc-art", title or name
    if "/assets/news/" in p:
        return "publicity", title or name
    if "/assets/special" in p or "/assets/event" in p:
        return "special-art", title or name
    return None


def scrape(page):
    if not permitted(page):
        raise ValueError("robots.txt disallows page")
    r = http().get(page, timeout=(7, 25))
    r.raise_for_status()
    if urlsplit(r.url).hostname not in (ANIME, NOVEL):
        raise ValueError("off-site page redirect")
    soup = BeautifulSoup(r.content, "html.parser")
    links = set()
    items = []
    for a in soup.select("a[href]"):
        u = absolute(r.url, a["href"])
        if page_ok(u):
            if u.endswith("/index.html"):
                u = u[:-10]
            links.add(u)
    for tag in soup.select("img, a[href]"):
        raw = tag.get("data-src") or tag.get("src") or tag.get("href")
        if not raw:
            continue
        url = absolute(r.url, raw)
        if urlsplit(url).hostname not in (ANIME, NOVEL):
            continue
        info = classify(page, url, tag)
        if info:
            items.append(
                dict(url=url, category=info[0], title=info[1], source_page=page)
            )
    return links, items


def write_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def discover():
    seen = set()
    current = set(SEEDS)
    assets = {}
    origins = defaultdict(set)
    report = []
    errors = []
    while current:
        batch = sorted(current - seen)
        seen.update(batch)
        current = set()
        if not batch:
            break
        with ThreadPoolExecutor(5) as pool:
            jobs = [(p, pool.submit(scrape, p)) for p in batch]
            for page, job in jobs:
                try:
                    links, items = job.result()
                except Exception as e:
                    errors.append({"page": page, "error": str(e)})
                    continue
                current.update(links - seen)
                report.append(
                    {"page": page, "image_urls": len({r["url"] for r in items})}
                )
                for row in items:
                    u = row["url"]
                    origins[u].add(page)
                    old = assets.get(u)
                    if not old or (
                        old["title"] == slug(Path(urlsplit(u).path).stem)
                        and old["title"] != row["title"]
                    ):
                        assets[u] = row
        print("discovery", len(seen), "pages,", len(assets), "asset URLs", flush=True)
    from card_sources import discover_cards

    for page, items, error in discover_cards(http().get, permitted):
        if error:
            errors.append({"page": page, "error": error})
            continue
        report.append({"page": page, "image_urls": len(items)})
        for row in items:
            assets[row["url"]] = row
            origins[row["url"]].add(page)
    for u, row in assets.items():
        row["pages"] = sorted(origins[u])
    write_json(
        CACHE / "discovered.json", sorted(assets.values(), key=lambda r: r["url"])
    )
    write_json(CAT / "sources.json", {"pages": report, "page_errors": errors})


def download(row):
    url = row["url"]
    if not permitted(url):
        raise ValueError("robots.txt disallows image")
    r = http().get(url, timeout=(7, 35))
    r.raise_for_status()
    data = r.content
    with Image.open(io.BytesIO(data)) as im:
        width, height = im.size
        fmt = im.format
        im.verify()
    md5 = hashlib.md5(data).hexdigest()
    sha = hashlib.sha256(data).hexdigest()
    if "sha256" in row and (sha != row["sha256"] or md5 != row["md5"]):
        raise ValueError("upstream bytes changed; refresh catalog")
    ext = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp", "GIF": "gif"}[fmt]
    key = slug(unquote(urlsplit(url).path).rsplit(".", 1)[0])[-90:] or "image"
    if (
        row["category"] in ("character-art", "character-portraits")
        and " / " in row["title"]
    ):
        key = slug(row["title"].split(" / ")[0]) + "-" + key
    path = row.get("path") or f"assets/media/{row['category']}/{key}--{md5[:12]}.{ext}"
    return dict(
        row, path=path, md5=md5, sha256=sha, width=width, height=height, bytes=len(data)
    ), data


def dump_csv(path, fields, rows):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(path)


def run_downloads(rows, collect):
    journal = CACHE / "downloads.jsonl"
    cache = {}
    if journal.exists():
        for line in journal.read_text().splitlines():
            try:
                saved = json.loads(line)
            except ValueError:
                continue
            cache[saved["url"]] = saved
    canonical = {}
    for old in cache.values():
        sha = old["sha256"]
        if sha in canonical:
            continue
        target = ROOT / old["path"]
        if (
            target.is_file()
            and target.stat().st_size == old["bytes"]
            and hashlib.sha256(target.read_bytes()).hexdigest() == sha
        ):
            canonical[sha] = old["path"]
    successes = []
    errors = []
    pending = []
    for row in rows:
        old = cache.get(row["url"])
        if (
            old
            and old["sha256"] in canonical
            and ("sha256" not in row or row["sha256"] == old["sha256"])
        ):
            successes.append(dict(old, **row))
            continue
        pending.append(row)
    # Bounded batches avoid retaining a full site's worth of blobs in memory.
    with journal.open("a") as log, ThreadPoolExecutor(8) as pool:
        for start in range(0, len(pending), 32):
            jobs = [(r, pool.submit(download, r)) for r in pending[start : start + 32]]
            for row, job in jobs:
                try:
                    result, data = job.result()
                    key = result["sha256"]
                    if key in canonical:
                        result["path"] = canonical[key]
                    else:
                        target = ROOT / result["path"]
                        target.parent.mkdir(parents=True, exist_ok=True)
                        tmp = target.with_suffix(".part")
                        tmp.write_bytes(data)
                        tmp.replace(target)
                        canonical[key] = result["path"]
                    log.write(json.dumps(result, ensure_ascii=False) + "\n")
                    successes.append(result)
                except Exception as e:
                    errors.append(dict(url=row["url"], error=str(e)))
                    if len(errors) <= 4:
                        print("Failed:", row["url"], str(e)[:180], flush=True)
            log.flush()
            if start % 192 == 0:
                print(
                    "download",
                    len(successes),
                    "of",
                    len(rows),
                    "errors",
                    len(errors),
                    flush=True,
                )
    if collect:
        write_catalog(successes, errors)
    print("completed:", len(successes), "URLs,", len(errors), "errors")
    return errors


def write_catalog(successes, errors):
    # One file per digest; retain every asset URL and source page as provenance.
    groups = defaultdict(list)
    for row in successes:
        groups[row["sha256"]].append(row)
    unique = []
    aliases = []
    for group in groups.values():
        group.sort(
            key=lambda x: (
                x["category"]
                not in (
                    "character-art",
                    "key-visuals",
                    "episode-stills",
                    "video-thumbnails",
                ),
                not x["source_page"].endswith("/character/"),
                x["title"] == slug(Path(urlsplit(x["url"]).path).stem),
                x["url"],
            )
        )
        leader = next(
            (r for r in group if "/" + r["category"] + "/" in r["path"]), group[0]
        )
        unique.append(leader)
        for row in group:
            for page in row.get("pages", [row["source_page"]]):
                aliases.append(
                    {
                        "md5": row["md5"],
                        "category": row["category"],
                        "url": row["url"],
                        "source_page": page,
                    }
                )
    unique.sort(key=lambda x: (x["category"], x["title"], x["path"]))
    dump_csv(CAT / "assets.csv", FIELDS, unique)
    dump_csv(
        CAT / "provenance.csv",
        ["md5", "category", "url", "source_page"],
        sorted(aliases, key=lambda r: (r["md5"], r["url"], r["source_page"])),
    )
    write_json(CAT / "download-errors.json", errors)


def read_rows():
    with (CAT / "assets.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=("discover", "collect", "fetch", "verify"))
    ap.add_argument("--category", choices=NAMES)
    a = ap.parse_args()
    if a.command == "discover":
        discover()
        return
    if a.command == "collect":
        rows = json.loads((CACHE / "discovered.json").read_text())
    else:
        rows = read_rows()
    if a.category:
        if a.command == "collect":
            ap.error("collect writes a full catalog; use fetch --category for a subset")
        rows = [r for r in rows if r["category"] == a.category]
    if a.command == "verify":
        bad = []
        for row in rows:
            try:
                data = (ROOT / row["path"]).read_bytes()
                if (
                    hashlib.sha256(data).hexdigest() != row["sha256"]
                    or hashlib.md5(data).hexdigest() != row["md5"]
                ):
                    bad.append(row["path"])
            except OSError:
                bad.append(row["path"])
        print("Verified", len(rows) - len(bad), "of", len(rows), "files")
        print("\n".join(bad[:12]))
        raise SystemExit(bool(bad))
    failures = run_downloads(rows, a.command == "collect")
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
