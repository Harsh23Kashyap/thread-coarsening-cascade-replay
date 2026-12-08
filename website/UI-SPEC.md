# UI spec: thread-coarsening cascade replay

## Audience and job
A compilers or GPU researcher who knows the 2014 thread-coarsening paper, or a reader who does not. In one screen they should learn the question, what the paper reported, what this replay found on 51 kernel and device cases, and how to open one case and see where each predictor stopped on the factor ladder.

## Object and direction
The research object is a ladder of coarsening factors (1, 2, 4, 8, 16, 32) for one OpenCL kernel on one GPU. The cascade climbs it one rung at a time and stops; the one-shot classifier jumps straight to a rung. The page reads like a bench sheet clipped beside a graphics board: a pale green-grey sheet, ink text, and a single solder-mask green for the cascade and for links.

- Character: exact, plain, a little workshop.
- World: a test bench with a GPU board and a printed results sheet.
- Moment: the factor-ladder chart for the selected case, the only rich element on the page.
- Signature: a short vertical stop tick on the ladder where each predictor halted, reused in the legend and in the case table.

## Type pairing
Futura (medium, 500) for headings, Charter for body text, Menlo for factors and speedups with tabular figures. All are system fonts on macOS, with serif, sans-serif and monospace fallbacks; nothing is downloaded. Headings stay at weight 500; no uppercase tracked labels.

## Palette and contrast
Declared in palette.json and checked with `prt contrast` (all 18 pairs pass). Light: sheet #f5f6f1, panel #ffffff, ink #1b211a, muted #4b5749, accent #3c6e00. Dark: sheet #121611, panel #1b2119, ink #e4eadf, muted #a8b4a2, accent #9fcf62. The one-shot marker uses a brown (#7a4a12 light, #e0a560 dark) so the two compared predictors differ by shape and by hue. The oracle is an open ring in ink; the Unique Model and frozen cascade are grey shapes.

## Spacing
4px grid. Page edge 24px on phones, 32px from tablet up; sections 48px apart; panels 20px padding; table rows one height.

## Layout archetype
Bench-sheet split. First screen: the question and the paper's claim on the left, our replay result with its denominator and the control on the right, then one saved case and one action ("Open the case bench"). Below, one application view: case picker, the factor-ladder chart, the evidence table, the comparison and the export. Then disclosures for the paper, the extension, the reproduction, methods and limits, evidence, and sources and licenses.

## Signature visualisation
Factor-ladder chart (SVG): x is the coarsening factor on a log2 scale, y is the measured speedup over factor 1 from the released runtimes. A neutral line joins the measured rungs; the oracle rung has an open ring; each predictor's choices over 5 seeds are drawn as stop ticks in its row below the curve, so a disagreement between seeds shows as two ticks. Text equivalents sit in the evidence table.

## Control states
Selects and buttons are at least 44px tall with a 1px #6d7a69 border, 3px focus ring in the current text colour, hover darkens the surface one step, disabled is not used. Playback button states: "Step through the cascade", "Pause", "Replay".

## Motion
One user-started, finite playback that steps the cascade up the ladder for the selected case (at most 6 steps, 700 ms each). It pauses on a hidden tab, and under reduced motion the button is hidden and the final state is drawn at once.

## Copy tone
Plain sentences with denominators. No exclamation marks. The first screen leads with the question and what the paper showed; the gap between the paper's speedups and this replay sits in the study section, framed as a difference in setup.

## References used
- The paper's own Figure on per-kernel speedups (Magni, Dubach, O'Boyle, PACT 2014): decided a per-case view rather than only a device average.
- Edward Tufte's dot-dash plots: decided stop ticks instead of bars for the predictors' choices.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent, sentence-case labels, no glows or gradients.
- Printed lab bench sheets: decided the pale sheet with a white clipped panel and hairline rules.
