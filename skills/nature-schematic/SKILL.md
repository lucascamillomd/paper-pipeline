---
name: nature-schematic
description:
  Use when making, revising or reviewing a scientific schematic, such as a mechanism, pathway,
  workflow, model architecture, disease progression, multi-organ overview or graphical abstract, for
  a paper, review or grant, especially in the style of Nature figures. Not for plots of data.
---

# Nature-style schematics

Build a schematic as editable vector art in the style recorded in
[references/style.md](references/style.md). No image-generation model takes part. Every shape is
drawn in code or comes from an asset whose source, licence and credit line you record.

In a repository that follows the paper-pipeline standard, the `references/figures.md` of
`reproducible-analysis` owns paths and records. A schematic panel of a paper figure takes its names,
export formats and cell from `multipanel-figure`.

## Brief

Before drawing, write `brief.md` from the source:

- the one claim a reader should take away
- the lead object, the drawn thing whose visible parts explain that claim, and which parts
- each entity and compartment the claim needs, with its exact label
- each relation, with the entities it runs from and acts on, type, certainty and place in the
  source, such as "cGAS makes cGAMP (section 2, paragraph 1)"
- what the source leaves open and the drawing must not decide, such as where on a route a step
  happens
- what the source holds that the schematic leaves out, and where it goes instead
- each shape whose form conveys a scientific detail, with the source and the feature you checked. If
  you cannot verify the feature, draw a labelled generic symbol and note that in the brief.
- the size in mm. A panel takes the cell its figure gives it, so get that cell before drawing. A
  standalone schematic is 89 mm wide for one column or 183 mm for two, and its height follows the
  chosen option, up to 247 mm.

Everything drawn is an entity or relation in the brief. If nothing relates to anything, say so and
suggest a table. If the user is unavailable, make their choices and record why in the brief.

## Drawing

View the six [bundled examples](assets/examples/) before drawing, with any examples or assets the
user supplies. Where the two differ, follow the user's. Take style from the style record and the
examples, never their artwork.

Write Python that outputs SVG, with text as text, and one function per drawn object, reused wherever
that object recurs. If the content does not fit at the style record's object sizes, cut content in
the brief, never the sizes.

Make the visuals look better than a plain correct drawing: from the Objects step on, refine each
object's outline, tones, landmarks and spacing to the finish of the examples, within the style
record. The options stay rough. Polish adds no entity, label or mark that the brief lacks.

A box marks a group or boundary the source defines, never every step. Each line style, tint and mark
has one meaning, labelled in place where it can be, and a key in the figure names the rest.

Review renders are PNGs at final size and 300 dpi, each with lists from the script that give every
text with its size in points and every drawn object with its width and height in mm. If nothing can
render the SVG, say so and stop.

## Steps

Reviewers are fresh subagents: pickers, critics and judges. Give the examples to every reviewer,
with the brief, the style record, each render's size, dpi and lists, and the opening and its own
section of [references/reviewer.md](references/reviewer.md). Give each critic of a panel the render
in its figure once that exists. Save each report under `review/`. If the host cannot start
subagents, say so, review from the PNG alone yourself, and label the delivery self-reviewed.

1. **Options.** Draw three options as rough drafts in `options/` at final size: placed, labelled and
   connected, without polish. Each draws every relation in the brief. They differ in carrying
   structure and reading route: with frames, numbers and backgrounds removed, no two look alike. One
   is the most pictorial treatment the claim allows and, where the claim is a contrast or sequence,
   one sets it as parallel arms or stages under headings. Three pickers rank them independently,
   lettered in a different random order for each. The lowest rank sum wins, and first places break a
   tie. If the user is there, show them the options and the ranking, which they may overrule. Apply
   the pickers' fixes that hold against the brief and the style record.

2. **Objects.** Draw the winner's lead object and every other object of 6 mm or more alone on one
   sheet at final size, and at four times that for objects under 30 mm, beside crops of the nearest
   objects in the examples at the same print scale. One critic reviews the sheet. Redraw what it
   names, once, in the winner.

3. **Rounds.** Run two rounds on the winner, one after another, then further rounds while the latest
   critic confirmed a blocker, up to five in all.
   - Review. A critic gets the current PNG and `settled.md`, without earlier renders or your
     commentary.
   - Revise. Check each claim against the PNG and the brief before acting. Fix confirmed blockers
     first, then the named repairs, removing or redrawing before adding. A new label, mark or word
     goes in only to fix a confirmed defect or complete the key. Record each rejected claim in
     `settled.md`, with its reason. Save the script and render as `rounds/N.py` and `rounds/N.png`.
   - Compare. A judge gets the renders from before and after the round as X and Y in random order.
     Keep the revision if the judge prefers it, or calls a tie and it fixed a confirmed blocker, and
     add its design decisions to `settled.md`. Otherwise discard it. A discarded round still counts,
     and the next round skips review and tries another repair from the same report, or gets a fresh
     review if none is left.

   After the last round, one more critic checks the kept render. Make one edit for its confirmed
   defects, check it against the brief, and keep or discard it by the Compare rule. Nothing drawn
   changes after that, unless assembly into a figure resizes the panel: then one fresh critic checks
   the delivered render. If a confirmed blocker remains, label the delivery a draft in your report.

4. **Deliver** the SVG, PDF and a PNG at 300 dpi or more, with the build script, brief, options,
   rounds and reports. Add a log of each round's blockers and judge verdict, and a draft caption
   that repeats the key. Reopen the exports and check size, appearance and that text is still text.
   Report what you could not verify.
