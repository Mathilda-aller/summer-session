# Design system

## Physical scene

A lecturer reviews the report on a laptop the morning after the semifinal, moving between the emotional tempo of a sports newspaper and the restraint of a methods appendix.

## Aesthetic lane

European match programme meets evidence notebook. The page uses a strict editorial grid, oversized score typography, compact annotations, and generous pauses between findings.

## Color strategy

Full palette with named analytical roles:

- Ink: `oklch(23% 0.025 255)` for body text and structure.
- Paper: `oklch(97% 0.018 88)` for the main reading surface.
- France blue: `oklch(49% 0.16 255)` for pre-match expectation.
- Spain red: `oklch(52% 0.19 27)` for post-match reaction.
- Signal amber: `oklch(77% 0.15 76)` for caveats and methodology.

No pure black or white. Data colors must remain consistent across every chart.

## Typography

- Display: Bricolage Grotesque, with Arial fallback. Condensed-feeling, direct, and suited to scoreboard-scale headlines.
- Reading: Source Serif 4, with Georgia fallback. Calm at long-form sizes and distinct from the interface layer.
- Labels: Bricolage Grotesque in compact uppercase only for short metadata.
- Body width: 68 characters maximum.

## Layout

- Wide hero and section breaks, narrow prose column.
- Charts may break beyond the prose column when comparison benefits from width.
- Use rules, bands, and whitespace instead of repeated rounded cards.
- Mobile layout collapses comparisons into a single column without hiding evidence.

## Motion

Very light reveal motion for the rendered HTML, disabled for reduced-motion users. No movement in charts and no animation that delays reading.

## Accessibility

- Minimum 4.5:1 text contrast.
- Color is reinforced with labels and direct annotation.
- Keyboard-visible links and controls.
- Every figure includes a caption and a prose interpretation.

