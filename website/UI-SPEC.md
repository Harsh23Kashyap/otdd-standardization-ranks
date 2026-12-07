# UI spec: dataset distances as a road atlas table

## Audience and job

A reader who knows machine learning but not this paper, most likely the professor or a student in the lab. In under a minute they should learn the question, what the paper's Figure 4 showed, what our runs found under raw pixels and under per-image standardization, and they should be able to pick one dataset pair, read its rank in both settings on each of 3 seeds, compare it with a second pair and export a record that a bundled checker accepts.

## Direction

- Product: a report on one independent study of OTDD, a distance between labeled datasets, with a pair bench over the saved runs.
- Character: exact, unhurried, a little old-fashioned.
- World: a printed road atlas. Figure 4 of the paper is a table of distances between 5 places (MNIST, EMNIST, Fashion-MNIST, KMNIST, USPS), which is what the mileage chart in the back of an atlas is.
- Moment: the mileage triangle. The 10 pairs sit in the lower triangle of a 5 by 5 table; each cell carries its rank (1 is closest) and the chosen pair's cell is filled in atlas green, like the marked route on an atlas page.
- Signature: atlas green, used only for the chosen pair: its filled cell in the triangle and its route line in the chart.

## Type pairing

Rockwell for headings (slab serif, the face of atlas legends), Avenir Next for text and controls, Menlo for ranks, seeds and figures, all as system stacks with fallbacks (Rockwell, "Roboto Slab", Georgia, serif). Weights 400 and 600 only. Sizes: 15, 17, 21, 28, 40 px at 100% text. Tabular figures in the triangle and the chart.

## Palette and contrast

Paper #f6f2e7, sheet #fffdf7, ink #23211c, muted #5a5547, accent #3d6b2a; dark: paper #1b1d18, sheet #252820, ink #ece7da, muted #b3ad9e, accent #9cc985. Every text and line pair is in palette.json and passes (lowest text pair 5.63, lowest line pair 3.97). One accent, used for the chosen pair, the primary action and the focus ring.

## Spacing

4 px grid; steps 4, 8, 12, 16, 24, 32, 48. Sheets pad 24, page edges 24 on phone and 32 above 768 px. Text measure capped at 68 characters.

## Layout archetype

Split first screen: question, the paper's result and our finding on the left; one saved seed's mileage triangle on the right. Then two facing columns, "The paper (Figure 4, its own setting)" and "Our runs (1000 test images per dataset, 3 seeds)", each under a heading that names its setting. Then the pair bench: pair list, seed switch, compare picker, evidence sheet and export beside one chart. Then closed disclosures for methods, limits, evidence and sources. Everything stacks into one column under 900 px and at 200% text.

## Signature visualisation

The mileage triangle (an HTML table, so it reads with a screen reader and reflows) and one measured chart: a rank slope chart for the chosen seed, raw rank on the left axis and standardized rank on the right, 10 lines, the chosen pair in accent, the compare pair in ink, the rest in a muted line. Ranks are structural positions 1 to 10; no OTDD value is drawn that is not in claims.json.

## Control states

Buttons and list items: 44 px minimum, 1 px border, accent fill when pressed (aria-pressed), 2 px accent focus ring offset 2 px, disabled not used. Seed switch is a radio group. Compare picker is a native select.

## Motion

One user-started "step through seeds" playback, 3 steps at 1.2 s, with Pause; it stops at the last seed, pauses when the tab is hidden and is replaced by a static note under reduced motion. No other animation.

## Copy tone

Plain declarative sentences with denominators ("on 3 of 3 seeds"). The sensitive difference (our raw runs put Fashion-MNIST and USPS closest where Figure 4 puts MNIST and EMNIST closest) sits in the study column as a difference in setup, never on the first screen as a headline.

## References and the decision each informed

1. The mileage chart in a printed road atlas: the lower-triangle table and the route-line highlight.
2. Figure 4 of Alvarez-Melis and Fusi (arXiv 2002.02923): the 5 datasets and their order in the triangle.
3. Unslop signs by Damir Sokolovsky (CC BY 4.0): one accent used once or twice per screen, no uppercase tracked labels, muted chart grid with one highlight colour.
4. Bump charts in sports league tables: rank on both axes so the change reads as a slope.
