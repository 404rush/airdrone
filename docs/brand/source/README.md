# Brand generator

`brand.py` redraws every brand asset. `fonts.py` embeds the font files so the renders don't depend on what's installed.

```bash
npm i @fontsource-variable/anybody @fontsource/b612 @fontsource/b612-mono @fontsource/noto-sans-egyptian-hieroglyphs
pip install playwright && playwright install chromium
FONTS_DIR=node_modules python brand.py out
```

It uses Playwright's own Chromium. Set `CHROME_PATH` to use a different browser.
