# DC Elektro website

Latvian site for electrical work in Riga, with a price per job. DC stands for DataCraft and direct current. Separate from datacraft.lv on purpose.

Plain HTML, CSS and JavaScript on GitHub Pages. All pages are written by `tools/build.py`, so change text, prices and settings there and run:

    python tools/build.py

| Setting | Change it when |
|---|---|
| `DOMAIN` | The domain is bought and its DNS points to GitHub |
| `LIVE` | The site is ready for Google. Until then every page is `noindex` |
| `PRICES`, `MINIMUM` | Prices change |
| `PHOTO` | There is a photo for the top of the front page |
| `PANEL` | Other jobs should be on the front page fuse box |
| `GOOGLE_VERIFY`, `CLOUDFLARE_TOKEN`, `UMAMI_ID` | Search Console and analytics are set up |
