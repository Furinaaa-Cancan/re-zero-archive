# Re:Zero Fan Archive

A visual reference library for *Re:ZERO − Starting Life in Another World* (Re:ゼロから始める異世界生活). Browse character illustrations, anime stills, key visuals, book covers, game cards, and merchandise images by category.

[Browse all image folders](assets/media/) · [File manifest](catalog/assets.csv) · [Source records](catalog/provenance.csv)

The December 4, 2026 snapshot contains **@@IMAGES@@ unique images (@@MIB@@ MiB)** from @@PAGES@@ source pages and @@URLS@@ verified image URLs. Each file retains the bytes and format served by its source.

## Browse and download

Choose a folder below and click a filename to preview the image on GitHub. Use **Download raw file** on the file page to save the original. The title indexes include dimensions, character names where known, and links to the source pages.

@@INDEX@@

To download the full collection, choose **Code → Download ZIP** on the repository homepage, or clone the repository. Open [gallery.html](gallery.html) from the extracted folder to browse offline. The gallery searches filenames and titles, including names such as Emilia, レム, and 蕾姆.

## Sources and coverage

The stills folder includes TV episode previews and story stills from *The Frozen Bond*. Game cards are memory crystals identified in SEGA's public *Lost in Memories* announcements. Acrylic stand images show the merchandise as advertised. Character palettes were sampled from illustrations for reference.

The collection covers files found on the [TV anime site](https://re-zero-anime.jp/tv/), the film sites for [Memory Snow](https://re-zero-anime.jp/memorysnow/) and [The Frozen Bond](https://re-zero-anime.jp/hyoketsu/), the [novel site](https://re-zero.com/) and its [news archive](https://re-zero.com/news/), the [Pacific League collaboration](https://re-zero-anime.jp/pl/), the [10th anniversary site's public pages](https://10th.re-zero-anime.jp/), and the linked SEGA announcements, including its [Ram and Rem birthday gallery](https://prtimes.jp/main/html/rd/p/000004302.000005397.html). It does not cover every frame of the anime, unpublished artwork, print production files, or every game card. The anniversary site’s members-only features are outside this snapshot. See the [page inventory](catalog/sources.json), [unavailable image URLs](catalog/download-errors.json), and [category counts](catalog/summary.json).

## Verify or restore files

Browsing and downloading from GitHub requires no setup. To verify the files or restore missing images from their original sources, install Python 3.10 or later and run these commands from the repository root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/archive.py verify --category character-art
```

Omit `--category character-art` to verify the entire collection. Use `python scripts/archive.py fetch --category character-art` to restore files for one category. The manifest records dimensions, byte counts, paths, source URLs, MD5, and SHA-256. Identical files share one entry. Distinct crops, sizes, and encodings retain separate entries.

## Update the archive

```sh
python scripts/archive.py discover
python scripts/archive.py collect
python scripts/archive.py verify
python scripts/build_catalog.py
```

The collector follows public links in the configured sections and validates file formats. Filenames preserve a source identifier, a character name when available, and the first 12 characters of the MD5 digest. Verification uses full digests.

## Credits and use

This unofficial archive is intended for noncommercial fan reference. Characters, logos, illustrations, stills, and merchandise images belong to their respective rights holders. Preserve the source credits and check the rights holder's terms before reusing a file. The bundled font is distributed under the SIL Open Font License. For a credit correction or removal, open a repository issue with the file link or MD5.
