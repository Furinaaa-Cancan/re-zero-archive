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
    "game-stills",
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


JAPANESE_NAMES = {
    "character-art": "キャラクター立ち絵・イラスト",
    "character-portraits": "キャラクターの肖像",
    "character-icons": "キャラクターアイコン",
    "key-visuals": "キービジュアル",
    "logos": "作品ロゴ",
    "episode-stills": "アニメの場面写真",
    "game-stills": "ゲームのスクリーンショット",
    "video-thumbnails": "公式動画のサムネイル",
    "book-covers": "小説・コミックスの書影",
    "music-art": "音楽ジャケット・関連画像",
    "disc-art": "Blu-ray・DVD・特典イラスト",
    "acrylic-stands": "アクリルスタンド",
    "merchandise": "グッズ・チケット・入場者特典",
    "special-art": "描き下ろし・イベントイラスト",
    "publicity": "告知・広報画像",
    "cards": "ゲーム・トレーディングカード",
}


def clean(s):
    return " ".join(s.split()).replace("|", "／").replace("[", "［").replace("]", "］")


def md_url(url):
    return quote(url, safe=":/?#&=%._~-")


def write_folder_guide(category, rows):
    directory = ROOT / "assets/media" / category
    directory.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {NAMES[category]} · {JAPANESE_NAMES[category]}",
        "",
        f"{len(rows):,} original images. Open a filename above to preview it, then choose **Download raw file** to save it.",
        "",
        f"{len(rows):,} 点を収録しています。ファイル名を選んで画像を確認し、**Download raw file** から保存できます。",
        "",
        f"[Title index / タイトル一覧](../../../catalog/categories/{category}.md) · [English guide](../../../README.md) · [日本語ガイド](../../../README.ja.md)",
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
        "# Character palettes · キャラクター配色見本",
        "",
        "Colors are sampled from nearly opaque pixels and ranked by frequency. The lighting, costume, and sampling size affect the resulting palette.",
        "",
        "立ち絵の不透明に近い部分から抽出した色を、出現頻度順に並べています。配色は光の当たり方、衣装の面積、サンプリング時の画像サイズによって変わります。",
        "",
        "| Character / キャラクター | HEX | Source / 出典 |",
        "| --- | --- | --- |",
    ]
    for r in results:
        guide.append(
            f"| {clean(r['name'])} | {' '.join(r['colors'])} | [Image]({md_url(r['source_url'])}) |"
        )
    (d / "README.md").write_text("\n".join(guide) + "\n")
    return results


def build():
    rows = read_rows()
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
    for k in ORDER:
        data = by[k]
        if not data:
            continue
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
    for lang in ("en", "ja"):
        japanese = lang == "ja"
        suffix = ".ja" if japanese else ""
        names = JAPANESE_NAMES if japanese else NAMES
        header = (
            "| フォルダー | 画像数 | タイトル一覧 |"
            if japanese
            else "| Folder | Files | Title index |"
        )
        label = "一覧を見る" if japanese else "View titles"
        index = [header, "| --- | ---: | --- |"]
        for key in ORDER:
            if by[key]:
                index.append(
                    f"| [{names[key]}](assets/media/{key}/) | {len(by[key]):,} | [{label}](catalog/categories/{key}.md) |"
                )
        if japanese:
            index.extend(
                [
                    f"| [キャラクター配色見本](assets/palettes/) | {len(pal)} 組 | [色見本](assets/palettes/README.md) |",
                    "| [Noto Serif JP](assets/fonts/noto-serif-jp/) | 1 書体 | [フォントとライセンス](assets/fonts/noto-serif-jp/README.md) |",
                ]
            )
        else:
            index.extend(
                [
                    f"| [Character palettes](assets/palettes/) | {len(pal)} palettes | [Swatches](assets/palettes/README.md) |",
                    "| [Noto Serif JP](assets/fonts/noto-serif-jp/) | 1 font family | [Font and license](assets/fonts/noto-serif-jp/README.md) |",
                ]
            )
        template = (ROOT / f"scripts/readme{suffix}.template.md").read_text()
        (ROOT / f"README{suffix}.md").write_text(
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
