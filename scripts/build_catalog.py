"""Generate GitHub category guides, an offline contact sheet and illustration palettes."""

import csv
import html
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from PIL import Image
from archive import CAT, NAMES, ROOT, read_rows, write_json

ORDER = (
    "character-art",
    "character-portraits",
    "key-visuals",
    "logos",
    "episode-stills",
    "cards",
    "video-thumbnails",
    "acrylic-stands",
    "merchandise",
    "special-art",
    "music-art",
    "disc-art",
    "book-covers",
    "character-icons",
    "publicity",
)


def clean(s):
    return " ".join(s.split()).replace("|", "／").replace("[", "［").replace("]", "］")


def md_url(url):
    return quote(url, safe=":/?#&=%._~-")


def write_folder_guide(category, rows):
    directory = ROOT / "assets/media" / category
    directory.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {NAMES[category]}",
        "",
        f"{len(rows):,} original images. Open a filename above to preview it, then choose **Download raw file** to save it.",
        "",
        f"[Titles, dimensions, and sources](../../../catalog/categories/{category}.md) · [All categories](../../../README.md)",
        "",
    ]
    samples = min(3, len(rows))
    subfolders = Counter((ROOT / r["path"]).parent.relative_to(directory) for r in rows)
    for folder, count in sorted(subfolders.items()):
        if folder != Path("."):
            lines.append(
                f"- [{folder.name.replace('-', ' ').capitalize()}](./{folder}/) ({count} images)"
            )
    if len(subfolders) > 1 or Path(".") not in subfolders:
        lines.append("")
    for part in range(samples):
        selection = rows[
            part * len(rows) // samples : (part + 1) * len(rows) // samples
        ]
        row = min(selection, key=lambda r: abs(int(r["bytes"]) - 65536))
        name = md_url((ROOT / row["path"]).relative_to(directory).as_posix())
        title = html.escape(row["title"], quote=True)
        lines.append(
            f'<a href="./{name}"><img src="./{name}" alt="{title}" width="160"></a>'
        )
    (directory / "README.md").write_text("\n".join(lines) + "\n")


def palettes(rows):
    results = []
    for r in rows:
        if (
            r["category"] != "character-art"
            or "/tv/assets/character/c/" not in r["url"]
            or " / " not in r["title"]
        ):
            continue
        if any(x["name"] == r["title"] for x in results):
            continue
        with Image.open(ROOT / r["path"]) as im:
            im = im.convert("RGBA")
            im.thumbnail((200, 240))
            pixels = [p[:3] for p in im.getdata() if p[3] >= 224]
        if not pixels:
            continue
        strip = Image.new("RGB", (len(pixels), 1))
        strip.putdata(pixels)
        q = strip.quantize(6)
        palette = q.getpalette()
        colors = [
            "#%02X%02X%02X" % tuple(palette[i * 3 : i * 3 + 3])
            for n, i in sorted(q.getcolors(), reverse=True)
        ]
        results.append(
            {
                "name": r["title"],
                "colors": colors,
                "source_md5": r["md5"],
                "source_url": r["url"],
            }
        )
    d = ROOT / "assets/palettes"
    d.mkdir(parents=True, exist_ok=True)
    write_json(d / "characters.json", results)
    guide = [
        "# 角色立绘取色",
        "",
        "以下色值来自角色立绘中接近不透明的像素，按出现频率排列。光影、服装面积和缩略尺寸都会影响结果。这是一组同人制作参考色。",
        "",
        "| 角色 | 常见色（HEX） | 取样图 |",
        "| --- | --- | --- |",
    ]
    for r in results:
        guide.append(
            f"| {clean(r['name'])} | {' '.join(r['colors'])} | [原图]({md_url(r['source_url'])}) |"
        )
    (d / "README.md").write_text("\n".join(guide) + "\n")
    return results


def build():
    rows = read_rows()
    search_aliases = {
        "エミリア": "爱蜜莉雅 / 艾米莉娅",
        "ラム": "拉姆",
        "レム": "蕾姆",
        "ベアトリス": "碧翠丝",
        "ナツキ・スバル": "菜月昴",
        "パック": "帕克",
        "エキドナ": "艾姬多娜",
        "フェルト": "菲鲁特",
    }
    for row in rows:
        jp = row["title"].split(" / ")[-1]
        if row["category"].startswith("character-") and jp in search_aliases:
            row["title"] += " / " + search_aliases[jp]
    by = defaultdict(list)
    for r in rows:
        by[r["category"]].append(r)
    pal = palettes(rows)
    pages = json.loads((CAT / "sources.json").read_text())
    errors = json.loads((CAT / "download-errors.json").read_text())
    with (CAT / "provenance.csv").open() as f:
        origins = list(csv.DictReader(f))
    categories = CAT / "categories"
    categories.mkdir(exist_ok=True)
    index = ["| Folder | Files | Title index |", "| --- | ---: | --- |"]
    for k in ORDER:
        data = by[k]
        if not data:
            continue
        index.append(
            f"| [{NAMES[k]}](assets/media/{k}/) | {len(data):,} | [View titles](catalog/categories/{k}.md) |"
        )
        write_folder_guide(k, data)
        for offset in range(0, len(data), 100):
            start = offset // 100 + 1
            pages_count = (len(data) + 99) // 100

            def filename(n):
                return k + ("" if n == 1 else f"-{n}") + ".md"

            nav = " · ".join(
                str(n) if n == start else f"[{n}]({filename(n)})"
                for n in range(1, pages_count + 1)
            )
            lines = [
                f"# {NAMES[k]}",
                "",
                f"{len(data):,} images · Page {start} of {pages_count} · [Image folder](../../assets/media/{k}/) · [All categories](../../README.md)",
                "",
                nav,
                "",
                "| Title | Dimensions | Image | Source | MD5 prefix |",
                "| --- | ---: | --- | --- | --- |",
            ]
            for row in data[offset : offset + 100]:
                lines.append(
                    f"| {clean(row['title'])} | {row['width']} × {row['height']} | [Preview](../../{md_url(row['path'])}) | [Original file]({md_url(row['url'])}) · [Page]({md_url(row['source_page'])}) | `{row['md5'][:12]}` |"
                )
            (categories / filename(start)).write_text("\n".join(lines) + "\n")
    index.append(
        f"| [Character palettes](assets/palettes/) | {len(pal)} palettes | [Swatches](assets/palettes/README.md) |"
    )
    index.append(
        "| [Noto Serif JP](assets/fonts/noto-serif-jp/) | 1 font family | [Font and license](assets/fonts/noto-serif-jp/README.md) |"
    )
    totals = sum(int(r["bytes"]) for r in rows)
    summary = {
        "unique_images": len(rows),
        "image_bytes": totals,
        "distinct_asset_urls": len(set(r["url"] for r in origins)),
        "source_pages_read": len(pages["pages"]),
        "source_page_errors": len(pages["page_errors"]),
        "image_errors": len(errors),
        "character_palettes": len(pal),
        "categories": dict(sorted(Counter(r["category"] for r in rows).items())),
    }
    write_json(CAT / "summary.json", summary)
    template = (ROOT / "scripts/readme.template.md").read_text()
    (ROOT / "README.md").write_text(
        template.replace("@@INDEX@@", "\n".join(index))
        .replace("@@IMAGES@@", f"{len(rows):,}")
        .replace("@@MIB@@", f"{totals / 2**20:,.1f}")
        .replace("@@PAGES@@", str(len(pages["pages"])))
        .replace("@@URLS@@", f"{summary['distinct_asset_urls']:,}")
    )
    template = (ROOT / "scripts/gallery.template.html").read_text()
    data = [
        (
            r["category"],
            r["title"],
            r["path"],
            r["url"],
            r["source_page"],
            r["width"] + " × " + r["height"],
        )
        for r in rows
    ]
    opts = "".join(
        f'<option value="{k}">{html.escape(NAMES[k])} ({len(by[k])})</option>'
        for k in ORDER
        if by[k]
    )
    (ROOT / "gallery.html").write_text(
        template.replace("@@OPTIONS@@", opts).replace(
            "@@DATA@@",
            json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace(
                "<", "\\u003c"
            ),
        )
    )
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    build()
