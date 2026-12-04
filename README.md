# Re:Zero 同人素材整理库

《Re:从零开始的异世界生活》 / **Re:ゼロから始める異世界生活** / **Re:ZERO − Starting Life in Another World**。按角色和素材用途整理，供非商业同人创作查找、比较和溯源。

2026-12-04 快照从 **123 个可读取的来源页**整理出 **2,772 个已验证图片地址**。按内容去重后有 **2,709 张图片，共 350.3 MiB**。GitHub 分类页可直接打开原站图片；下载工具会在本地生成按分类整理的原文件。角色配色和开放许可字体随仓库提供。

| 分类 | 独立文件 |
| --- | ---: |
| [角色立绘](catalog/categories/character-art.md) | 78 |
| [角色头像与面部特写](catalog/categories/character-portraits.md) | 45 |
| [主视觉 KV](catalog/categories/key-visuals.md) | 29 |
| [作品标识 Logo](catalog/categories/logos.md) | 12 |
| [动画先行截图](catalog/categories/episode-stills.md) | 715 |
| [卡面](catalog/categories/cards.md) | 14 |
| [官方视频缩略图](catalog/categories/video-thumbnails.md) | 163 |
| [亚克力立牌商品图](catalog/categories/acrylic-stands.md) | 3 |
| [周边、票券与入场特典](catalog/categories/merchandise.md) | 54 |
| [官方插画与活动素材](catalog/categories/special-art.md) | 217 |
| [音乐与唱片](catalog/categories/music-art.md) | 71 |
| [影碟与特典](catalog/categories/disc-art.md) | 165 |
| [原作与漫画封面](catalog/categories/book-covers.md) | 225 |
| [角色导航图标](catalog/categories/character-icons.md) | 48 |
| [官方新闻配图](catalog/categories/publicity.md) | 870 |
| [配色 · 从立绘取样](assets/palettes/README.md) | 48 组 |
| [字体 · Noto Serif JP](assets/fonts/noto-serif-jp/README.md) | 1 套 |

## 找素材

- **找角色。** 在[角色立绘](catalog/categories/character-art.md)中搜索英文、日文名字或常用中文别名，例如 Emilia、蕾姆、ラム。面部与官网角色选择图标各有独立分类。
- **找画面。** [动画截图](catalog/categories/episode-stills.md)收录官网发布的分集先行图。标题沿用网站的集号和图片序号。[官方视频缩略图](catalog/categories/video-thumbnails.md)涵盖 PV、CM、OP/ED 和短篇。
- **查来源或重复项。** [主索引](catalog/assets.csv)记录标题、尺寸、字节数、本地路径、原图 URL、来源页、MD5 与 SHA-256。[来源对照表](catalog/provenance.csv)保留同一文件出现过的页面与地址。不同裁切、尺寸或压缩版本保留为不同文件。

## 下载和离线浏览

需要 Python 3.10 或更高版本。在仓库根目录运行：

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/archive.py fetch --category character-art
python scripts/archive.py verify --category character-art
```

下载全部已收录的原文件，用 `python scripts/archive.py fetch`；校验全部用 `python scripts/archive.py verify`。打开仓库根目录的 [gallery.html](gallery.html) 可按类别和关键词浏览本地图像。每张图片均保留独立的原站链接。

## 来源与范围

包括[动画官网](https://re-zero-anime.jp/tv/)各季公开栏目、《[Memory Snow](https://re-zero-anime.jp/memorysnow/)》与《[氷結の絆](https://re-zero-anime.jp/hyoketsu/)》、[原作官网](https://re-zero.com/)的角色及书籍页面，以及 SEGA 公开新闻稿中有明确图注的《Lost in Memories》记忆结晶卡图。亚克力立牌项是商品展示图。配色从立绘像素提取，不代表官方设计规范。

收录范围是采集器实际发现并验证的公开文件。广播全片逐帧、未公开原画、零售印刷源文件及所有手游卡池均不在当前覆盖范围。[页面覆盖与失效页](catalog/sources.json) · [失效图片链接](catalog/download-errors.json) · [数量统计](catalog/summary.json)

## 更新

```sh
python scripts/archive.py discover
python scripts/archive.py collect
python scripts/archive.py verify
python scripts/build_catalog.py
```

`discover` 跟踪指定栏目内的公开链接。`collect` 校验实际图像格式并按内容保存，记录失效地址。`fetch` 复现当前索引，若上游替换了文件会报告校验失败。文件名由来源路径、可取得的角色名及 12 位 MD5 前缀组成；判重和校验使用完整摘要。

## 使用说明

本库是非官方同人索引。角色、标识、插图、截图及商品图片的权利归各权利人。非商业用途说明不构成原作者的再分发授权。引用或使用时请保留来源，并遵循权利人的适用条款。字体按随附 SIL Open Font License 使用。如有署名错误或需要移除条目，请通过本仓库 Issues 提供条目链接或 MD5。
