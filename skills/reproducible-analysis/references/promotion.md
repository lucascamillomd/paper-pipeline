# Reference: promoting scratch work

Promotion turns scratch work into strict work, so that a declared output, finding, figure or reply
may rely on it. SKILL.md's Stage section owns when promotion is needed and who authorizes it. This
reference owns the steps.

In a repository that does not follow the standard, there is no strict work to promote into. Stop,
say so, and offer an adoption assessment.

1. **Name it.** Identify the result, its artifacts under `results/exploratory/` and its notebook
   entries. Promote nothing from memory: a result with no saved command or notebook entry is new
   strict work.
2. **Design.** Classify the promoted analysis under SKILL.md's Change classification and complete
   that gate. Obtain the independent critique that `references/analysis.md` requires before
   implementing. Record every choice made after inspecting results, with the alternatives tried, as
   post hoc in `docs/ANALYSIS_PLAN.md` and the notebook. A successful rerun never makes an analysis
   prespecified.
3. **Implement.** Where set-up deferred the pipeline, add it first under `references/bootstrap.md`.
   Implement the logic as tested code outside `exploratory/`, with settings owned under
   `references/configuration.md` and outputs declared in the pipeline. Obtain the simplifier review
   that `references/governance.md` requires and rerun the covering checks.
4. **Regenerate.** Produce the result through the pipeline from a clean checkout in the locked
   environment. Never copy a file out of `results/exploratory/`.
5. **Compare.** Compare the regenerated values with the retained scratch ones. Investigate any
   difference and record its cause and disposition in the notebook. Until then promotion is
   incomplete, and no finding, figure or reply uses either value.
6. **Keep the trail.** Preserve the scratch artifacts and entries, and record the promotion, its
   authorization and the comparison in the notebook. A publication figure then follows
   `references/figures.md`. `references/governance.md` owns the disposition at finalization.

Then resume the figure, manuscript or reply that needed the result.
