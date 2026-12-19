# retsurf-site

Source of [retsurf.app](https://retsurf.app/), the landing page for [retsurf](https://github.com/mxmgorin/retsurf).

The site is self-contained: images, videos, fonts and the logo live here, and a push to `main`
deploys it. The page is laid out as a game's box, styled by `box.css` over `style.css`: the front
with a handheld that plays the app (`console.js`) and the back, each on a store shelf, then a
till receipt, a flyer, the instruction booklet, the copies to download as cartridges, a book, a memory
card and floppy disks, and a registration card, all lying on a table.
`tools/brand.py` redraws the hero's horizon, the shorelines and the section seam, with
`brand.css`, from the app's banner in `../retsurf`, and draws each scheme's pegboard and table:
a cutting mat, a rug, kraft paper, wood, an arcade carpet, the DOS shade fill, fanfold paper and
a handheld RPG's floor; `brand.css` also carries the app's color
schemes from its theme files, which the theme tab on the left edge switches: Modern's Night,
Dusk, Sand and Woodgrain, and Retro's Surf (the default), DOS, Amber and DMG, which bring the
VGA face, box frames and the block logo over pixel waves. `images/shots/<scheme>/` holds the
app's screenshots in each of those schemes, which the page swaps with the theme.
`images/retsurf-og.png`, the link preview, is a 1200x630 screenshot of `tools/og.html`.
`tools/badges.py` fills the hero's badges from the GitHub API at each deploy; the deploy also
reruns every six hours.

Copyright (C) 2025-2026 Maxim Gorin. All rights reserved. The retsurf app is licensed
separately under GPL-3.0-or-later.
