# Fonts

Self-hosted web fonts (Latin subset, WOFF2).

| File | Font | Used for | License |
| --- | --- | --- | --- |
| `geist-latin.woff2` | Geist (variable, 100–900) | Body text, UI, buttons | SIL Open Font License 1.1 — https://github.com/vercel/geist-font |
| `fraunces-latin-500.woff2` | Fraunces 500 | Headings | SIL Open Font License 1.1 — https://github.com/undercasetype/Fraunces |
| `space-grotesk-*.woff2`, `ibm-plex-mono-500.woff2` | Space Grotesk, IBM Plex Mono | Old homepage (`oldhome.html`) | SIL Open Font License 1.1 |

The `@font-face` rules live at the top of `css/style-guide.css`; the pages preload the two main files in `<head>`.
