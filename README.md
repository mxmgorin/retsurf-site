# retsurf-site

Source of [retsurf.app](https://retsurf.app/), the landing page for [retsurf](https://github.com/mxmgorin/retsurf).

The site is self-contained: images, videos, fonts and the logo live here, and a push to `main`
deploys it. `tools/brand.py` redraws the hero's horizon, the shorelines and the section seam, with
`brand.css`, from the app's banner in `../retsurf`; `brand.css` also carries the app's
color schemes from its theme files, which the header's theme menu switches: Modern's Night (the
default), Dusk, Sand and Woodgrain, and Retro's Surf, DOS, Amber and Green, which bring
the VGA face, box frames and the block logo over pixel waves. `images/shots/<scheme>/` holds the
app's screenshots in each of those schemes, which the page swaps with the theme.
`images/retsurf-og.png`, the link preview, is a 1200x630 screenshot of `tools/og.html`.

Copyright (C) 2025-2026 Maxim Gorin. All rights reserved. The retsurf app is licensed
separately under GPL-3.0-or-later.
