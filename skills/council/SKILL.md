---
name: council
description:
  Convene a three-model panel (latest Astra, Fable, and Neon by default) for independent review,
  ideas, or consensus debate on any task. Use only when the user explicitly invokes council, such as
  "use council", "use council high", or "use council consensus".
---

# Council

**Panel.** Use models the user names. Otherwise resolve the latest general Astra, Fable, and Neon
from the host's model catalog (`orchestrator_capabilities` in T3 Code) by numeric version, excluding
mini, lite, preview, or orchestrator variants. If a default family is unavailable or its run fails,
fall back to the latest general Sol for Astra, Opus for Fable, and Hydrogen for Neon under the same
exclusions, and report the swap. Pin resolved IDs across rounds. Run all three in parallel via
`delegate_task` in T3 Code, or the host subagent tool elsewhere, even if you run one of them. Never
substitute any other unavailable member; report the gap and confirm before changing the panel.

**Effort.** Read effort only when it modifies "council", such as "council high" or "council
consensus max"; otherwise use `medium`. Pass effort explicitly via each model's advertised option
key. Order levels `low < medium < high < xhigh < max < ultra`, treating `ultrathink` as `ultra`, and
send each model its own name for the level (Claude calls `ultra` `ultrathink`). Cap higher requests
at a model's ceiling and note any cap.

**Brief and execution.** Before reviewing kept work, apply known fixes and run checks. Send every
member the same blind, self-contained brief: goal, source material, constraints, scope, and desired
output. Omit your verdict, secrets, and restricted data. Members stay read-only: no edits, commits,
pushes, or comments. Check replies against the source as they arrive, and never edit files an active
member is reading. Give every member a fixed snapshot, quoting key file text when a member's sandbox
may not read the repository, and treat replies that arrive after you report as unscored feedback.

**Modes.** Report consensus, material disagreements, and lone findings with your accept or reject
reason.

- **Default.** One blind unscored round for advice, ideas, or decisions.
- **Consensus (`council consensus`).** Run Round 1 blind. On material disagreement, run fresh
  delegates with the other members' anonymized positions and evidence to defend, concede, or refine
  their view. Stop on convergence or after 3 rounds, reporting any remaining split.
- **Review.** Apply accepted in-scope edits and recheck with fresh delegates using the same panel,
  effort, a short changelog, and declined findings with reasons. Guard scope. Stop when no blocking
  issue remains, a round adds nothing new, or after 3 rounds.

**Reporting.** Ask for a score out of 10 and blocking issues on code reviews or when requested. For
scored reviews, add `## Council review` with round count, effort, and a table of resolved model IDs
by round, using `no score` when omitted. Edit it into the open PR description before the model and
harness footer, never as a comment, or include it in the final reply.
