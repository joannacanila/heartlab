# Heartlab design system: the plate

A scientific plate: alabaster paper, deep ink and one arterial crimson. Light and dark themes are designed separately; neither is an inversion of the other. The landing page uses the same paper and ink as the app.

## Colour (tokens in `app/frontend/styles.css` `:root`)
| Role | Light | Dark | Meaning |
|---|---|---|---|
| `--bg` | #f7f7f5 | #0d0f16 | Paper |
| `--surface` / `--sunken` | #ffffff / #eeeeea | #151824 / #1b1f2d | Inputs, stat cells / tips, equation strip |
| `--line` / `--line-2` | #e2e2e6 / #c9c9d1 | #262a39 / #3b4053 | Hairlines / control borders, slider tracks |
| `--ink`, `--ink-2`, `--ink-3` | #11131e, #3b3e4d, #5c5f70 | #eceef4, #c0c3d0, #9599ab | Text tiers |
| `--accent` | #c81e3c | #ff5a70 | **The scenario estimate** and current focus. Never decoration. |
| `--base` | #4a5878 | #9cadd6 | The starting point (marker, slider tick, −1 SD) |
| `--amber` (+ wash, line) | #8a5a00 | #e8b75c | **User-supplied assumptions** (smoking response), extrapolation flags, the fruit/veg sign note |
| `--dot` | #b9bcc8 | #4a5066 | Observed state data in charts |

Charts read these tokens through inline `style` (see `charts.js`), so they follow the theme.

## Theme
`data-theme` on `<html>` (`light` or `dark`), stored in `localStorage["heartlab-theme"]` and applied by an inline script before first paint. With nothing stored, `prefers-color-scheme` decides. The toggle sits in the top bar on every view.

## Type
- **Hanken Grotesk** (variable, 300–800, self-hosted): everything, with tabular figures for numbers.
- **Fragment Mono**: only the fitted equation and source column names.
- Scale: landing title sized from the screen height (about 1.6 map rows), 800 weight; view titles 32–34px; section heads 19–23px; body 16px; captions 13–13.5px. The headline estimate is 60–92px, 620 weight, in crimson.
- No uppercase micro-labels and no letter-spaced eyebrows.

## Mark
One cardiac cycle (ECG trace) whose R peak is a data point: the trace in ink, the point in crimson. It is used in the bar and as the favicon: `mark.svg` (theme-aware), plus `icons/` with `favicon.ico` (16/32/48), a 32px PNG, the 180px Apple touch icon and 192/512 manifest icons, all on a #0d0f16 tile. Regenerate them with `scripts/make_icons.py`.

## Structure
- **Landing:** one full screen set like an atlas plate, in the app's paper and ink, on a 12-column by 10-row grid that runs the full width. **HEARTLAB** runs large across rows 1–2 (800 weight, tight tracking) under a one-line kicker with the subject and year. The 51 jurisdictions fill rows 3–10 as a tile map. Everything else sits in the map's empty ocean cells on the same column edges: variable chips in the top row, the legend top-left, the description with **About this tool** bottom-left, **Explore the simulator** in the gap between Texas and Florida, and the state readout bottom-right. Short screens tighten the corner blocks; portrait screens and phones stack the same parts. The bar and theme toggle are the same as everywhere else.
- **App:** one top bar on every view: Simulator, Model evidence, Methods & data, and the theme toggle.
  - **Simulator:** "Build a scenario", then three numbered steps:
    1. Starting point (select).
    2. Adjust the risk factors (presets and Reset as text buttons, four factor rows, the collapsed pricing section).
    3. How the estimate changed: the estimate, starting point versus scenario bars, one sentence, the state comparison, the contribution bars, and a folded "Statistical details" panel.

    Below 980px the steps stack in order and a small estimate bar follows the scroll.
  - **Model evidence** and **Methods & data:** long-form pages with a section index.

## Components
- **Disclaimer:** a text button "About this tool" with a small ⓘ, beside the call to action. Hover or keyboard focus previews the popover above it, a click or tap pins it, and Escape or a click outside closes it.
- **Call to action:** a solid ink rectangle (8px radius) with an arrow that steps right on hover; crimson on hover.
- **Tile map:** one rounded square per jurisdiction in roughly its geographic place, labelled with its code. Colour is a single crimson scale from the lowest to the highest state for the chosen variable (death rate, smoking, obesity, inactivity, low fruit & veg), mixed into the surface so it works in both themes; labels turn to paper on the darker tiles. Hover or focus lifts a tile 2px with an ink ring and quietens the others; the legend marks its value; the readout, in the map's bottom-right ocean, shows the state's five observed values on small range tracks (median tick, crimson dot for the chosen variable) and "Click to start here". Variable chips are outlined; the chosen one is solid ink.
- **Factor row:** name; change in points (crimson, only when moved); the value as an editable field (dotted underline at rest, hairline on hover, crimson ring on focus, amber when the text is invalid) followed by a muted %. The track fills crimson from the starting tick to the thumb, and the observed state range is a faint band. On hover or focus the row shows the starting value and the states' range. When the value is outside the historical data, or a typed value is refused, an amber line explains why.
- **Presets:** underlined text buttons; the active one is underlined in crimson.
- **Starting point versus scenario:** two 12px bars from zero on one scale. The starting point is slate. The scenario is crimson, with its uncertainty range as a translucent band and a slate tick where the starting point ends.
- **Statistical details:** a folded panel with R², adjusted R², F and n as a stat row, a compact coefficient table, and the scenario's CI and prediction interval.
- **Pricing:** price slider, a smoking-response segmented control (amber, because it is an assumption), a two-by-two pathway, and the sourced demand figure as a reference set off by a dashed margin.
- **State comparison:** all 51 observed rates as dots, the starting point as a slate line, and the scenario as a crimson point with its uncertainty band. The axis widens to fit the scenario; values beyond every state are hatched and labelled. Labels stack when they are close.
- **Contribution bars:** ink bars from a zero line. Untouched factors show an open dot and "unchanged". The counter-intuitive fruit and veg coefficient is hatched amber.

## Motion
On the landing page the tiles appear once in a short stagger (about 0.7s in all), recolour over 350ms when the variable changes, and lift on hover; the legend marker slides to the hovered value. In the app, numbers tween in about 320ms, comparison bars ease in 350ms, and the view swap uses a View Transition. `prefers-reduced-motion` removes the stagger, the tweens and the transitions.
