# Multi-Brand Flooring Product Card Generator (`1000 × 1000 px`)

Web-based HTML5 Canvas generator for laminate, parquet, and engineered wood product cards intended for Telegram bot catalogs and e-commerce storefronts.

## Features
- **Multi-Brand Profiles (`config/brands.json`)**: Built-in support and PNG templates for **Egger, AGT, Swiss Krono, Kronotex, Kronopol, Ultrafloor, Бамонт, Паркет / Инженерная доска**.
- **Multi-Category Mode**: Seamless toggle between **Ламинат** (Load Class `31–34` + Abrasion `AC3–AC6`) and **Паркетная доска** (Core Type + Coating / Top Layer Thickness).
- **Calibrated Typography (`Lato`)**: Uses local `Lato-BlackItalic.ttf`, `Lato-Bold.ttf`, `Lato-BoldItalic.ttf`, and `Lato-Regular.ttf` loaded via `@font-face` and Canvas `FontFace` API with automatic font scaling for long/decimal values.
- **Tiered Auto-Scraper (Tier 1 → Tier 2 → Tier 3)**: Extracts product specs from official brand portals (`egger.com`, `agt.com.tr`, `swisskrono.com`, `kronotex.com`), distributor catalogs, or raw text descriptions.
- **Batch Processing**: Drag-and-drop multiple decor textures, auto-extract decor titles from filenames, and export all cards as a single **ZIP archive** or sequentially.

## Directory Structure
```text
/
├── index.html
├── README.md
├── assets/
│   ├── fonts/
│   │   ├── Lato-BlackItalic.ttf
│   │   ├── Lato-Bold.ttf
│   │   ├── Lato-BoldItalic.ttf
│   │   └── Lato-Regular.ttf
│   └── templates/
│       ├── egger_no_bevel.png
│       ├── egger_bevel_v4.png
│       ├── agt_no_bevel.png
│       ├── agt_bevel_v4.png
│       ├── swisskrono_no_bevel.png
│       ├── swisskrono_bevel_v4.png
│       ├── kronotex_no_bevel.png
│       ├── kronotex_bevel_v4.png
│       ├── kronopol_no_bevel.png
│       ├── kronopol_bevel_v4.png
│       ├── ultrafloor_bevel_v4.png
│       ├── bamont_bevel_v4.png
│       └── parquet_default_v4.png
└── config/
    └── brands.json
```
