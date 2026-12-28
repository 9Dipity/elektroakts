# Elektroakts website

Latvian site for electrical testing and small electrical jobs in Riga. Separate from datacraft.lv on purpose.

Plain HTML, CSS and JavaScript on GitHub Pages. All pages are written by `tools/build.py`, so change text, prices and settings there and run:

    python tools/build.py

| Setting | Change it when |
|---|---|
| `DOMAIN` | The domain is bought and its DNS points to GitHub |
| `LIVE` | The site is ready for Google. Until then every page is `noindex` |
| `CERTIFIED` | The electrical specialist certificate has been issued. Removes the yellow notice |
| `PRICES`, `SMALL` | Prices change |
| `GOOGLE_VERIFY`, `CLOUDFLARE_TOKEN`, `UMAMI_ID` | Search Console and analytics are set up |
