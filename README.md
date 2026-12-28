# Elektroakts website

Latvian site for small electrical jobs in Riga, with a price per job. Separate from datacraft.lv on purpose.

Plain HTML, CSS and JavaScript on GitHub Pages. All pages are written by `tools/build.py`, so change text, prices and settings there and run:

    python tools/build.py

| Setting | Change it when |
|---|---|
| `DOMAIN` | The domain is bought and its DNS points to GitHub |
| `LIVE` | The site is ready for Google. Until then every page is `noindex` |
| `PRICES`, `MINIMUM` | Prices change |
| `PANEL` | Other jobs should be on the front page fuse box |
| `GOOGLE_VERIFY`, `CLOUDFLARE_TOKEN`, `UMAMI_ID` | Search Console and analytics are set up |
