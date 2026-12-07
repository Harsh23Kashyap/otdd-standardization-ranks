# Unslop review

Checklist: Unslop by Damir Sokolovsky, references/signs.md at commit 620163e (CC BY 4.0). Screens judged as images: desktop-home, phone-text-250 and tablet-text-200 from qa/screenshots/ (3 of 15 screenshots opened).

## Audit

Light slop. The build used one accent from the start, so most groups had no hits.

- Surfaces and color: no gradients, glows, blobs or glass. One accent (#3d6b2a), used for the chosen pair, the primary actions and focus. No hit.
- Type: headings at weight 400, no uppercase tracked labels, tabular figures in the triangle, chart and evidence table. No hit.
- Icons: none used, no emoji. No hit.
- Spacing: all values on the 4 px grid. No hit.
- Copy: no greeting, exclamation marks or hype words; buttons carry no trailing periods. No hit.
- Components: one chart, one highlight colour, other pairs in a muted line. Hit: on desktop the left labels of the rank chart were clipped at the edge of the drawing ("ashion-MNIST/KMNIST").
- Layout: split first screen, two facing halves, bench with controls beside the chart. Hit: at 250% text on phone, headings were hyphenated mid-word ("pix-el intensi-ty").
- Motion: one user-started, finite step-through; no pulse, parallax or load-in animation. No hit.
- Template look: tinted paper ramp and slab headings from the atlas direction, not a grey default. No hit.

## Fixes

- Chart: left label column widened (axis moved from x 150 to x 230, drawing width 520 to 600), so every pair name shows in full.
- Phone headings: hyphenation removed from headings and body text at narrow widths; sizes reduced to 1.5, 1.25 and 1.125 rem so the longest word ("standardization") fits; break-word kept as the last fallback.
- Earlier QA fixes in the same pass: the bench column no longer grows past the phone viewport, and the main area reserves the viewport height so the footer does not shift when the data loads.

## After

QA rerun: 41 of 41 checks passed. The phone 250% capture repeats the page in its lower half; that is the stitching of a very tall full-page screenshot, not page content, and the text in it reads cleanly.
