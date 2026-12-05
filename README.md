# Re:Zero Fan Archive

**English** · [日本語](README.ja.md)

A visual reference library for fans of *Re:ZERO − Starting Life in Another World*. Browse character illustrations, key visuals, anime stills, video game screenshots, trading cards, book covers, and merchandise. Each image has a source link and a checksum.

[Open the image folders](assets/media/) · [File manifest](catalog/assets.csv) · [Source records](catalog/provenance.csv)

The December 4, 2026 snapshot contains **4,583 distinct images (783.3 MiB)**. The catalog records 400 inspected pages and 4,653 verified image URLs. Files are preserved in the format and resolution published at each URL.

## Browse and download

Open a category, select a filename to preview it, then choose **Download raw file** to save the original. The title indexes list dimensions and source pages. The Weiß Schwarz card filenames also carry their set and card numbers.

| Folder | Files | Title index |
| --- | ---: | --- |
| [Character illustrations](assets/media/character-art/) | 160 | [View titles](catalog/categories/character-art.md) |
| [Character portraits](assets/media/character-portraits/) | 45 | [View titles](catalog/categories/character-portraits.md) |
| [Key visuals](assets/media/key-visuals/) | 50 | [View titles](catalog/categories/key-visuals.md) |
| [Logos](assets/media/logos/) | 15 | [View titles](catalog/categories/logos.md) |
| [Episode stills](assets/media/episode-stills/) | 719 | [View titles](catalog/categories/episode-stills.md) |
| [Video game screenshots](assets/media/game-stills/) | 107 | [View titles](catalog/categories/game-stills.md) |
| [Game cards](assets/media/cards/) | 1,052 | [View titles](catalog/categories/cards.md) |
| [Official video thumbnails](assets/media/video-thumbnails/) | 163 | [View titles](catalog/categories/video-thumbnails.md) |
| [Acrylic stands](assets/media/acrylic-stands/) | 19 | [View titles](catalog/categories/acrylic-stands.md) |
| [Merchandise, tickets, and admission bonuses](assets/media/merchandise/) | 154 | [View titles](catalog/categories/merchandise.md) |
| [Special illustrations and event artwork](assets/media/special-art/) | 236 | [View titles](catalog/categories/special-art.md) |
| [Music artwork](assets/media/music-art/) | 71 | [View titles](catalog/categories/music-art.md) |
| [Blu-ray, DVD, and bonus artwork](assets/media/disc-art/) | 165 | [View titles](catalog/categories/disc-art.md) |
| [Novel and manga covers](assets/media/book-covers/) | 225 | [View titles](catalog/categories/book-covers.md) |
| [Character icons](assets/media/character-icons/) | 56 | [View titles](catalog/categories/character-icons.md) |
| [Publicity images](assets/media/publicity/) | 1,346 | [View titles](catalog/categories/publicity.md) |
| [Character palettes](assets/palettes/) | 48 palettes | [Swatches](assets/palettes/README.md) |
| [Noto Serif JP](assets/fonts/noto-serif-jp/) | 1 font family | [Font and license](assets/fonts/noto-serif-jp/README.md) |

For the whole archive, choose **Code → Download ZIP** on GitHub, or clone the repository. Extract the files and open [gallery.html](gallery.html) in a browser to search offline by title, character, or filename. Try `Emilia`, `レム`, or a card number such as `RZ/S46-T19`.

## Sources and coverage

- **Anime and novels.** Episode previews, film stills, book covers, and promotional artwork come from the [TV anime site](https://re-zero-anime.jp/tv/), the official sites for [Memory Snow](https://re-zero-anime.jp/memorysnow/) and [The Frozen Bond](https://re-zero-anime.jp/hyoketsu/), and the [novel site](https://re-zero.com/) and its [news archive](https://re-zero.com/news/).
- **Games and cards.** Character art, screenshots, and retailer bonuses come from [Death or Kiss](https://game.mages.co.jp/re-zero/). [The Prophecy of the Throne](https://www.spike-chunsoft.co.jp/pages/re-zero/) is linked for reference because its media host disallows automated downloads. The cards folder includes SEGA's *Lost in Memories* memory crystals and the [Japanese Weiß Schwarz card catalog](https://ws-tcg.com/cardlist/search/?title_number=RZ). SEGA also published a [Ram and Rem birthday gallery](https://prtimes.jp/main/html/rd/p/000004302.000005397.html).
- **Events and merchandise.** Sources include the [Pacific League collaboration](https://re-zero-anime.jp/pl/) and the [anime's 10th anniversary site](https://10th.re-zero-anime.jp/). Acrylic stand images show the retail products. Character palettes are sampled from the archived illustrations.
- **Game collaborations.** Browse [Grand Cross character art](assets/media/character-art/grand-cross/) by rarity, [Puyo Puyo Quest illustrations](assets/media/character-art/puyo-puyo-quest/) by character, and [Summons Board screenshots](assets/media/game-stills/summons-board/) from two campaigns. Other publisher sources include [Monster Strike](https://www.monster-strike.com/news/20260926_1.html), [Shironeko Project](https://colopl.co.jp/news/pressrelease/2026032301.php), and [Goddess of Victory: NIKKE](https://prtimes.jp/main/html/rd/p/000000174.000084968.html).
- **Exhibition and campaign extras.** The [10th Anniversary Exhibition shop](https://10th-exhibition.re-zero-anime.jp/s/ex/page/goods) shows the full product lineup and individual [acrylic stand designs](assets/media/acrylic-stands/10th-anniversary-exhibition/). The *Lost in Memories* special-art folder includes four watermarked mobile wallpaper previews and two social icon sheets published in SEGA’s [first](https://prtimes.jp/main/html/rd/p/000003269.000005397.html) and [second campaign announcements](https://prtimes.jp/main/html/rd/p/000003342.000005397.html).

Coverage follows the publicly accessible sources listed in the [page inventory](catalog/sources.json). Members-only features, unpublished production art, complete episode footage, and complete digital game collections are outside this snapshot. See the [unavailable image URLs](catalog/download-errors.json) and [category totals](catalog/summary.json).

## Verify or restore images

Browsing requires no installation. To verify a local copy, install Python 3.10 or later and run these commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/archive.py verify --category character-art
```

Omit `--category character-art` to check every image. To restore missing files in that category from their sources, run `python scripts/archive.py fetch --category character-art`.

The file manifest records dimensions, byte counts, paths, source URLs, MD5, and SHA-256. Identical files share one entry. Distinct crops, resolutions, and encodings have separate entries.

## Rebuild the archive

```sh
python scripts/archive.py discover
python scripts/archive.py collect
python scripts/archive.py verify
python scripts/build_catalog.py
```

The collector reads the configured public sources, checks image formats, and writes the catalog. Filenames include a source identifier and a 12-character MD5 prefix. Verification uses full hashes. The last command regenerates both READMEs, the category indexes, and the offline gallery.

## Credits and use

This unofficial archive is intended for noncommercial fan reference. The characters, logos, illustrations, stills, and product images belong to their respective rights holders. Keep the source credits and check the applicable terms before reusing a file. The bundled font is distributed under the SIL Open Font License. To request a correction or removal, open an issue with the file link or MD5.
