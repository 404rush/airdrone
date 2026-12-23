# airdrone brand

## Name

Written **AirDrone** in sentences. The wordmark sets it in lowercase, `airdrone`, which is also the repository and web address.

## The idea

The whole game is one move: you fly a shaky line by hand, and the drone learns to fly it clean. The banner draws exactly that from above, like a plan of the test cell. Your flight comes in cyan and wobbles, it settles through the first gate, and leaves as the drone's own line in guidance magenta.

## Logo

The mark is a quadcopter seen from directly above with its props spinning, so each rotor is a disc rather than a blade. The magenta dot on the body is the nose.

| File | Use |
|---|---|
| `logo.svg` | App tile: the mark on magenta. Favicon and anywhere a square icon is needed. |
| `logo-512.png` | The tile as a PNG. |
| `mark.svg`, `mark-512.png` | The mark on its own, for light backgrounds. |
| `wordmark-dark.png` | Mark and wordmark for light backgrounds. |
| `wordmark-light.png` | Mark and wordmark for dark backgrounds. |

Keep clear space around the mark of at least one rotor disc. Don't rotate the tile version, recolour the discs, or set the wordmark in another face.

## Colours

| Name | Hex | Use |
|---|---|---|
| Guidance magenta | `#d63fd0` | the brand colour, the tile, anything the drone does on its own |
| Magenta text | `#a6309f` | magenta words and stamps on light paper, where the brighter one is too faint |
| Prop disc | `#ef9fea` | spinning rotors on the magenta tile |
| Pilot cyan | `#2fb3dc` | your input and your flights |
| Ink | `#17191a` | the wordmark, the airframe, text |
| Test cell grey | `#dfe1db` | backgrounds, the floor of the plan |
| Gate orange | `#f2641c` | gates, only in drawings of the course |

Magenta is the colour cockpit displays use for the flight path the autopilot is following, which is why it stands for the trained policy here and in the game.

## Type

- **Wordmark:** [Anybody](https://fonts.google.com/specimen/Anybody) Italic, weight 800, width 135%. Wide and slanted like lettering on an airframe.
- **Everything else:** [B612](https://github.com/polarsys/b612), the cockpit display face the game itself uses.

Both are under the SIL Open Font License.

## In the game

The menu opens with the tile and wordmark, the HUD and flight lines use the same magenta and cyan, and a banner with the mark hangs on the cage net by the pilot station. The 404 page uses the same plan drawing as the banner, with the line missing its gate.

## Rebuilding the assets

`source/brand.py` draws the banner, link preview, wordmarks, tile and icons with Playwright. It expects the fonts from npm (`@fontsource-variable/anybody`, `@fontsource/b612`, `@fontsource/b612-mono`, `@fontsource/noto-sans-egyptian-hieroglyphs`) and writes everything into the folder you pass it.

## Sign

﹏𓊝﹏ is the maker's mark. It sits quietly in the corner of the banner.
