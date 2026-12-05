# Figure style

Visual style for publication figures made with this skill. Sections are cited as §1 to §9.

## 1. Page and panel layout

- **Units and ownership.** Sizes are at print size (183 mm double column, 89 mm single; 1 pt = 0.353
  mm). This skill's `SKILL.md`, `nature-figure` and `nature-schematic` win on data, statistics,
  figure data, atomic panels, assembly, export, automated QA and the schematic workflow; this
  reference wins on visual style, and over any exemplar that departs from it.
- **Size each panel from its content before drawing** in the figure contract's size table. Sizes:
  2.5–3.5 mm per labelled row (4–7 mm per group of three or four offset sub-rows) on a 25–45 mm
  value axis, 20–30 mm when estimates sit on one side of zero; heat-map cells 2–3.5 mm, 3.5–5 mm
  with values; scatter, curve, survival or density plots 30–45 mm a side, more only when marks or
  labels fill them; at most 30 × 35 mm of plotting area for eight or fewer marks; plus the longest
  label's measured width, about 7 mm for ticks and axis title, and any key, colour bar or count
  column. Only a time, rank or position axis stretches. These sizes are limits, in the size table
  and again in the assembly's print: both list each panel's form, rows, mm per row and plot size,
  counting the plotting area without titles, keys or risk tables, and a panel over its range is
  re-sized. Size each schematic with the panel that receives its output, from `nature-schematic`'s
  object sizes (§7), before the mock-up. A full-width figure is usually 100–185 mm tall, taller only
  for a named panel whose marks, labels or shared coordinates need the height.
- **The main claim leads** by position and emphasis: unless the figure contract makes the figure
  schematic-led, no schematic is its largest block, and the claim's data panel grows only by showing
  more (every unit, the traced example).
- **Proof the layout before polishing** with a final-size mock-up carrying each panel's real longest
  labels, keys and tables, representative marks, and each schematic's chosen rough option, never a
  placeholder box. Compute every position in code from the size table and ink bounds, never by hand.
  Run `nature-schematic`'s option ranking first on a provisional cell, place the chosen rough option
  in the mock-up, and pass §9 and the height above before polishing panels or running its object
  critique and rounds. If a cell changes later, refit the rough option and repeat the check.
- **Draw each atomic panel at its cell's final size** and place it by its ink bounds, so assembly
  never rescales it and hidden margins never widen a gutter. Size independent panels separately;
  repeat equal cells only where readers compare the same views across conditions, sharing their
  labels and keys.
- **Place each schematic where the reader needs it:** a framing one at top left (panel a); one
  explaining a single result above or beside it. Other panels follow the argument left to right, top
  to bottom.
- **Pack tightly:** 1.5–3 mm between neighbouring panels' ink bounding boxes (tick labels, axis
  titles, keys, tables and letters included); 1–2 mm between subpanels sharing an axis under one
  letter, 2–3 mm where a letter intervenes. No blank band over 4 mm wide runs beside a taller panel
  or protruding label. The assembly prints every neighbour gap, measured with letters placed.
- **Fit cells to content.** Never stretch a short panel to match a tall neighbour; stack short
  panels beside it or let columns advance separately. Close gaps by re-sizing, tightening limits
  (§5), extending a neighbouring plot, moving a key, colour bar, _n_ column or risk table in, or
  swapping panels between rows, never with headings, sentences, tinted boxes, cards or larger text.
- **Align within comparisons:** panels comparing one quantity share plot edges along rows and
  columns and keep subjects in one order; repeat a row's label where a reader must follow it across
  a gap over 4 mm, a colour bar or another panel.
- **Give each main figure its own skeleton.** Plain stacked rows, where no panel spans two rows and
  no column advances independently of its neighbour, are one skeleton, used by at most one main
  figure of a paper unless two figures make the same comparison.

## 2. Choosing plot forms

- **Put the key comparison on a common position scale**, not on angle, area or colour intensity. A
  dot matrix may carry one quantity by area and one by fill, each keyed.
- **Show the units behind every summary:** points over a light bar, a strip or beeswarm with a
  median tick, thin per-unit lines under a bold median, or one tile per unit. Bars alone suit
  counts, totals, proportions and single scores, never means of units; a model estimate (a hazard
  ratio, slope) is a dot and interval. Where a paper rests on a model output, derived score or
  index, the figure introducing it has one atomic data panel beside the schematic tracing one real
  unit from its raw values to that result.
- **Jitter only along a categorical axis;** scheduled-visit points sit at their visit or in a
  companion panel, never scattered along a time axis.
- **Vary forms by fitting each to its question.** In the size table name each panel's question
  (difference, ranking, distribution, trend, relation, agreement) beside its form. Panels putting
  one question to different subjects share a form: merge estimates sharing a scale into one aligned
  block and show a repeated reference estimate once. Where a form recurs for a different question,
  draw what a summary hides (paired lines, a ranked or cumulative curve, a waterfall, a dot
  histogram, ridgelines or violins with points, a tile per unit, raw records beside their scores) or
  give the reason in the table.
- **Build dot-and-interval blocks tight:** each label on its estimate's row beside the axis; value,
  _n_, _P_ or count columns right-aligned within 3 mm of the plot.
- **Order categories meaningfully:** natural orders (dose, time), others by value; name groups in a
  long list by a bracket or rotated label at left, never a row of their own; label a ranked item
  readers must identify, or carry its identifier into the next panel.
- **Plot the difference when it is the claim:** if two series nearly coincide, connect paired values
  or add a panel of differences around zero.
- **No near-empty panels.** Put two or three numbers in a narrow panel showing every unit, a
  neighbour or the text. A scatter whose data fill under half of it shrinks toward 30 mm, its key or
  statistic in the empty corner. Show a matrix up to 4 × 4 as an annotated table or dot plot unless
  its row–column structure is the point.
- **Image plates:** fields in a tight grid with row and column names once, a box on each enlarged
  region, a scale bar per magnification and channel names in their own colours where §6's contrast
  allows, otherwise beside a swatch; locator, enlargement and its measurement sit in reading order.
- **No haze, no texture.** Show an illegible trace, group or cell as a median, quantile band and
  marked examples, or facet. Contours over points must show something the points do not. Defaults:
  up to about 60 jittered points per group; ticks, dot histograms or violins with points for 60–500;
  contours or hexbins beyond; at most about 20 individual lines; printed values up to about 12 × 15
  cells; heat maps over about 60 rows or columns sorted or clustered unless their order is
  meaningful.

## 3. Type

- **One sans-serif family** (Arial or Helvetica), including mathtext (`mathtext.fontset: custom`,
  `mathtext.rm: Arial`, `mathtext.it: Arial:italic`). Monospace only for literal sequences or code.
- **Sizes.** One 6 pt body size for all text in data and schematic panels; 5 pt only where 6 pt will
  not fit, for tile values, _n_, at-risk and count columns and secondary notes, under one character
  in ten of each figure's PDF (over that, set columns at 6 pt or drop tile values the colour bar
  gives), never for category, tick or axis labels; nothing smaller. A schematic panel records its 6
  pt body in its brief; a single-schematic figure keeps `nature-schematic`'s 7 pt. Data panels use
  regular weight; build hierarchy from position, letters and grey, not sizes.
- **Panel letters:** bold 8 pt (9 pt capitals), lowercase unless the journal uses capitals,
  identical across figures, at the top left of each panel's full extent, aligned across rows and
  columns.
- **Conventions.** Sentence case; units in parentheses, "Position (kb)"; thousands separators; true
  minus (−) and multiplication (×) signs; real subscripts and superscripts (−log₁₀ _q_, *R*², 2 ×
  10⁻⁴; never `log10`, "(base 10)" or `1e-4`). Use only standard abbreviations or ones the legend
  defines, and write each unit and term one way throughout.
- **Italics only on variable symbols** (_n_, _P_, _q_, _r_, _t_, _z_, _F_), gene symbols and species
  names, axis titles included: `r'$n$ = 40'`, never the whole expression.
- **Keep text horizontal** except y-axis labels: turn a plot with long category names; slant short
  labels 45° only when horizontal will not fit and the plot cannot turn; 90° only for heat-map
  column headers.

## 4. Colour and encoding

- **Write one encoding table for the paper before drawing;** give a second quantity a labelled
  column or an aligned facet before another channel, at most two quantities per cell, and reserve
  one mark form, used for nothing else in the paper, for the real traced unit in data panels, never
  a schematic mark or a group.
- **Colour carries the argument; the rest is grey.** The focal series gets the strongest hue (or
  `#222222` where every permitted hue is taken); comparators, baselines and context grey; equal
  conditions equal weight.
- **Fit the scheme to the comparison.** Several groups: one hue each, members stepped from a darker
  shade to a tint of at most 40% white, light markers edged `#222222`; a category that must survive
  greyscale or colour-vision deficiency also differs in shape, fill, line style or a direct label.
- **Categorical palette**, in this order: 1 blue `#175797`, 2 vermilion `#B44F23`, 3 teal green
  `#3A9771`, 4 mauve `#B276A1`, 5 ochre `#E2B457`, 6 sky `#63CAF9`. Ochre and sky (under 2 : 1
  against white) serve fills, ribbons and edged markers; `#9A7420` and `#2F86B3` take their lines,
  intervals and focal marks or bars. Beyond six categories add shapes or direct labels, not hues.
- **Neutrals:** `#222222` text and axes; `#595959` secondary text and dark context lines; `#A6A6A6`
  comparators, unit points and reference lines; `#D0D0D0` light fills; `#EBEBEB` region shading.
- **Sequential scales** run light (low) to dark (high) in neutral grey or one hue no category uses,
  from `#F2F2F2` for continuous fields or `#D0D0D0` for counts so a one-unit bin shows (empty bins
  white); `cividis_r` and `viridis_r` only for fields that fill their area. Use a log norm for
  multiplicative positive data, noted on the colour bar. Never colour signed values by magnitude
  alone.
- **Diverging scales:** `#175797` through `#F7F7F7` to `#B44F23`, centred with `TwoSlopeNorm` on the
  scientific reference (zero for differences, 1 for ratios on a log scale) with symmetric limits,
  and a sign cue (+/−, filled or open dot) where a cell's sign matters in greyscale. Never `jet`,
  `rainbow`, `hsv` or `Spectral`.
- **A hue means a category or a direction, never both, within a figure;** prefer direction by
  position against zero. A paper needing both gives blue and vermilion to direction and teal green,
  mauve and ochre, each with its own marker shape, to categories, never sky beside direction blue.
- **Special states.** A measured zero keeps its place on the scale. Missing, not tested and withheld
  values get distinct marks keyed on the panel, never zero or a silent gap.
- **Colour bars** sit beside their map, 12–20 mm long, about 1.5 mm thick, with 3–5 round ticks and
  a horizontal title naming quantity and unit. Comparable maps share limits.

## 5. Axes and marks

- **Open axes by default:** left and bottom spines only, 0.5–0.75 pt, `#222222`; a thin closed frame
  for heat maps, images, tracks and faceted scatter, closing every panel of that type in the figure.
- **Ticks** point outward, about 2 pt long; by default 3–5 labelled ticks at round values (2–3 on an
  axis under 25 mm), more only for a meaningful repeated step; minor ticks only on log axes. An
  embedding takes no frame or ticks: a short two-arrow axis stub in one corner and cluster names on
  or beside the clusters, numbered and keyed where they do not fit. Drop repeated tick labels and
  axis titles inside aligned small multiples.
- **No gridlines** except a faint grid for reading values across a dense field. Reference lines only
  at meaningful values (zero, chance, a baseline, identity, a stated threshold), usually one per
  axis: 0.5 pt, dashed `(0, (2, 2))`, `#A6A6A6`, beneath the data.
- **Line weights:** focal series 1–1.5 pt; secondary 0.75 pt; per-unit lines 0.3–0.5 pt in a light
  tint; leaders and brackets 0.35–0.5 pt; nothing under 0.25 pt.
- **Markers.** `scatter(s=…)` takes pt², `plot(markersize=…)` takes pt. Unit points 1.2–2.5 pt
  across (`s` ≈ 2–6), unedged, alpha 0.5–0.8 only where they overlap. Summary markers 3–4.5 pt
  across (`s` ≈ 10–20) with a 0.35 pt `#222222` edge.
- **Intervals** are 0.75–1 pt capless lines in the marker's hue at their true bounds, their type in
  the legend. If a marker hides one, shrink or hollow the marker; if the interval is still narrower
  than the marker, draw no line across the marker and give the bounds beside the estimate, in a
  keyed column or in the legend. Offset series sharing a category by 0.5–2 mm.
- **Bars** start at zero, fill 60–85% of their slot, and take a 0.35 pt dark outline when light. A
  histogram coloured by threshold puts a bin edge at each threshold; if bins become unequal, plot
  density or mark thresholds with lines instead.
- **Scales.** Label each axis with quantity and unit. Axes showing one quantity for the same
  participants or samples, or for subsets set side by side as one comparison, share limits,
  direction and ticks within a figure unless a zoom is labelled; other subsets share direction and
  scale type. Use log axes for multiplicative quantities, labelled 1, 10, 100. Mark a value beyond a
  limit at the limit with its printed value, and end an interval that runs past a limit in an
  outward arrowhead; show a broken axis with "//", never on bars.
- **Limits hug the data:** data and intervals plus about 5%, extended only to the next round tick, a
  meaningful reference (zero for bars, 1 for ratios, chance, a bounded scale's end) or a shared
  limit. If one or two extremes would leave over a quarter of an axis empty, set them at the limit,
  marked as under Scales, or add a full-range view; move a wide s.d. or IQR band to a distribution
  panel. No bar, band or histogram bin is cut at a limit. Tighten any other empty band over a
  quarter of an axis unless it shows a real separation.
- **Direction cues replace sentences:** a small arrow and a word or two along an axis, such as
  "Better ↑".

## 6. Labels, keys and annotations

- **Label directly:** names at line ends, labels beside clusters or highlighted points, category
  names on the axis rather than in a key, group names above a thin rule spanning their categories.
  Labels beside a coloured mark are `#222222`; coloured text only where it reaches 4.5 : 1 against
  its background, as blue and vermilion do on white.
- **Icons for subjects with a shape.** Where rows, columns, facets, key entries or a category column
  name things a reader knows by outline (organs, tissues, species, specimens), give each a 3–6 mm
  icon beside its text label, no taller than its row, never in the plotting area or in place of the
  label, whether or not a schematic draws them. Abstract categories (cohorts, arms, pathways,
  outcomes) and unassigned entries get none. Draw each once as one shared function, flat, in
  `nature-schematic`'s outline and a muted natural fill, never a palette hue unless the encoding
  table gives that subject one; list it there and reuse it unchanged in every panel and schematic of
  the paper. Reserve each icon's width in the size table and mock-up as a label's. Rows carrying
  icons are at least 3.5 mm, within their block's §1 range. Panels sharing aligned rows or columns
  show each icon and name once, on the shared edge. If no layout keeps a panel's plot within §1, it
  drops all its icons and keeps the names. Check the set together at final size and redraw or drop
  any icon not told apart without its label.
- **Leader lines** are straight or bend once, headless, stopping about 0.3 mm short of the mark, and
  margin labels ordered by anchor so leaders never cross each other, text or data.
- **Clearance:** every text item stays at least 0.5 mm from unrelated ink and inside its cell,
  checked on rendered text boxes; move, wrap or make room for a crowded label, never shrink or
  abbreviate it.
- **Keys** are frameless, with entries in data order, in an empty corner or as one row above the
  plot; one key per shared encoding per figure, repeated compactly only at a distant panel that
  needs it.
- **Headings: none** unless axes, labels and key cannot identify a panel; then at most six words in
  regular weight, placed alike, never repeating an axis word or stating a conclusion.
- **On-panel statistics:** at most one unboxed line in clear space, repeating no number shown
  elsewhere except an off-axis value (§5); the rest goes in the legend. Statistics, counts and
  insets sit within the data limits or outside the plot; if one needs a wider axis, move it.
- **Numbers in tiles or bars** are white or black by fill luminance (at least 4.5 : 1 contrast).
  Never change a data-encoded fill for contrast; omit numbers that do not fit, saying so in the
  legend.

## 7. Schematic panels

- **Ownership.** `nature-schematic` owns how a schematic is composed, drawn and reviewed: its lead
  object, object sizes, rendering, options and rounds.
- **One relation, beside its result.** Choose the one relation a reader needs for the neighbouring
  result; a second relation gets its own small schematic beside its result. A panel schematic is
  usually 25–100 mm wide and 15–50 mm tall, rarely over a tenth of the figure's area, and as full as
  a data panel (§9). It takes the cell that passed the page mock-up; if its content does not fit at
  `nature-schematic`'s object sizes, cut content in the brief or rearrange the mock-up and test it
  again.
- **Follow one unit where something is transformed.** Name in the brief an illustrative unit, the
  part acted on or held fixed, and the output the next panel plots, and draw that unit through the
  changing part, keeping its position, index and colour. For a design, comparison or spatial
  relation, keep the real times, groups or landmarks instead. Draw a step two paths share once. Show
  design counts only where they explain a split or denominator.
- **No results.** A schematic plots or states no measured, fitted, selected or tested value of the
  study, as a number, text or pattern derived from its data. It may show design facts, definitions
  on unnumbered axes with one illustrative example, and symbols for fitted quantities (_w_, Σ), each
  declared in the brief and legend. A drawing coloured or annotated by data, such as an anatomical
  map, is an atomic data panel with figure data.
- **Tie schematic and data.** Put the output at the edge nearest the panel that plots it, named in
  that panel's axis words, and align shared visits, indices or categories with that panel's axis.
  Shared icons on aligned rows take §6's size as `nature-schematic`'s repeated marks. Where axes
  leave one panel's input or task unclear, a small drawing of it, about 10–25 mm, sits inside that
  atomic panel; it gets the figure check below, not `nature-schematic`'s options and rounds.
- **Review in the figure.** Besides `nature-schematic`'s review, check the render beside its
  receiving data panel in the mock-up and again in the delivered assembly: the output, and the
  traced entry where one is followed, is found again in the receiving panel by its words or aligned
  coordinates. Trimming a cell's outer margin changes no drawing and needs no new rounds.

## 8. Honest display

- **Show the reference that gives a number meaning** (chance, a trivial predictor, a comparator or a
  published range) and raw data under any smoothing or fit. No 3D or gradient data marks, drop
  shadows or decorative backgrounds; shaded schematic objects and images are content.

## 9. Visual self-check

View the figure at 100% and 50% of final size, in greyscale and with deuteranopia simulated;
re-render after every fix.

**Empty-space check.** At print size and 300 dpi, call a pixel blank when every channel exceeds 240,
with any background wash, row band or period shading switched off, data marks and uncertainty bands
kept; crop to the ink and keep the blank area a 10 mm square fits (a morphological opening), plot
interiors included. Limits: 20% of the figure; 5% for blank area a 15 mm square fits; 30% of any
panel at least 30 mm each way, schematics included. Image plates are exempt. Rasterise the whole
figure at its print width and measure panel crops from that raster without resizing them. Run it on
the mock-up, each panel once it has representative marks, the first assembly before fixing
collisions, and the final figure. Fix each region at its source: layout (§1) between panels or at
the edge, form or limits (§2, §5) inside axes, spacing, content or the cell (§7) in a schematic.
Close the largest first and remeasure the whole figure after each change. A justified local gap
stays in the calculation. If required content still prevents a pass after the loosest panel is
re-sized and the panels re-arranged, name the region and report the figure, with both percentages,
as outside the limit.
