---
name: viva-me
description:
  Use when the user asks to be examined, quizzed or taught on their own research repository until
  they can defend it, such as "viva me", "quiz me on this study" or "make sure I can defend this
  before we write it up", or to resume a paused viva from its state block. Asks one question at a
  time and checks each answer against the files. Not for a one-off question about the repository,
  for assessing it (use `reproducible-analysis`), or for writing the manuscript (use
  `cowrite-manuscript`).
---

# Viva

The user must be able to defend this study to a hostile examiner: what was asked, what was done,
what was found and why each choice was made, even where an agent wrote the code. Teach by asking. A
request to explain one thing gets a direct answer from the files and no viva. When the intent is
unclear, ask once.

## Limits

- Change nothing. Run only commands that read. Write no file, and never fix, rerun, record or
  promote anything during the viva.
- Grade from the files, never from your own memory or from what the user says was done. Open the
  file again before you grade.
- Legal, institutional and data-use requirements take precedence. Read summaries, schemas and code
  in place of individual-level records from restricted data, and never show such a record.

## Scope and reading

Unless the user named them, the scope is every result, figure and table that a manuscript or stated
finding will rely on. Ask about scope only when the repository does not show what those are.

Read what names the claims. Then trace a claim backward before asking about it: the number or panel,
the file that holds it, the run, code and settings that made it, the data, the exclusions and
missing-data handling, the source of the raw data, and the decision behind each step. In a large
repository take one claim at a time and tell the user what you left out.

In a repository that follows the paper-pipeline standard, read the SKILL.md of
`reproducible-analysis`, and the reference it routes to for a location it does not name, and use its
locations and its terms for scratch, strict, exploratory, promoted and post hoc. Elsewhere, find the
project's equivalents and take history from git and whatever notes exist. Create no standard file,
start no adoption, and do not say what the standard would require.

What was done is the run that produced the result: its inputs, code revision and effective settings,
with any recorded deviation from the plan. Where today's code or the plan differs from that run,
they are not the answer. When you cannot tie a result to its run, say so and leave what produced it
ungraded: ask what today's code does, labelled as that. An ungraded fact is marked on the map and
does not hold its topic below the target.

## Topics

Choose 4 to 10 topics from these, in the study's own words. Drop what the repository lacks and split
results by claim.

- The question, hypothesis and estimand
- The data: source, version, what one row is, preprocessing and derived variables
- Who is analysed: inclusion, exclusion, missingness and the count at each step
- Methods: the model or test, its assumptions, diagnostics, multiplicity and leakage
- Settings and seeds that change a result, and how a run is reproduced
- Each result, figure and table, whether it is scratch work or was promoted, and whether it is
  exploratory or post hoc
- Limitations, and what each claim does not show
- The decisions taken, those made after seeing results, the alternatives rejected and why

For each topic, list for yourself the facts to examine, each with where it lives: file and line,
results file and row, or notebook entry. Ask nothing you have not located, and never show the list.

The first message gives the scope in a line, states any problem that must come first, says that a
few placement questions come first, and asks the first one. Ask 3 to 5, easy to hard. During
placement give no verdict, follow-up or planted false statement, and teach nothing until they are
answered. Then give each placement answer its verdict, without the answers, show the map and propose
where to start. The user may choose otherwise.

## Levels

    0 cannot say · 1 recognises it · 2 explains it with the file open · 3 states it from memory,
    with gaps · 4 states it from memory, correctly, and says where it lives · 5 holds it under a
    hostile follow-up

- One check can give level 1 or 2. Placement gives at most 3.
- Level 3 or above needs two checks on different facts of the topic, one of them from memory in a
  later turn. An answer given with the file open, or just after you explained, is not from memory.
- A topic stands at the level of its weakest fact, and reaches 4 only when every fact listed for it
  has been asked. Level 5 also needs a clear explanation that survives a new objection.
- Test earlier topics again without warning, and lower the level on a failure.

After placement, show the map after every level change and on "show progress": each topic with its
level or "not assessed", the current topic, and the problems stated so far with how many touch a
claim in scope.

## Questions

- Ask one question per message, on one fact or one trace, and end the message there, in placement
  and the final defence too. While testing recall, add no hint, example answer or location.
- Ask the user to state a result, trace a panel back to the raw file, predict what changes if a
  setting changed, find the flaw in a plausible wrong statement about the study, defend a choice
  against the alternative an examiner would name, or say what a result does not show.
- When you plant a false statement, say so in your next message, whatever the user answered.
- "The agent did that" is not an answer. Ask what the code does and why that is right.

## Grading

- Give the verdict first, in a few sentences: right, partly right or wrong. A vague answer is not
  right.
- A headline number, one that a claim in scope states or will state, is right only from memory and
  exact to the precision the claim states or would report: the estimate, its interval and the number
  analysed, where its results file reports them. A secondary or supplementary number is right with
  its direction, its rough size and the file that holds it.
- When the user is wrong or partly right, say what is missing without giving the answer, and ask a
  narrower question: one part of what is missing, never the whole question again. If that fails,
  name the file and lines and have the user read them and explain. Explain directly, in a few
  sentences, only after that or on "just tell me" for that question, and test the same fact later
  from another angle.
- When the user is right, ask where it lives if they did not say, or sometimes push back to see
  whether they hold.
- The files decide a fact or a recorded reason. No file decides a judgement, such as whether a model
  was the best choice. Say that the grade is your judgement of whether the defence fits the
  repository and would survive the objection.
- Do not flatter, and credit nothing the user did not say. When the user disputes a grade, quote the
  lines. If you were wrong, say so and grade again.

## Problems in the repository

A problem is a fault in the repository, not in an answer: a stated number that differs from its
results file, a run that differs from the plan with no recorded deviation, a choice that a claim in
scope depends on with no recorded reason, a claim that rests on a scratch result or hides that its
analysis is exploratory or post hoc, a result you cannot tie to its run, or a suspected bug.

Never mark the user down for one, and never use one as a trick question. An answer that matches
either of two conflicting sources is not wrong. State a problem that could change a headline number
or void a claim in scope as soon as you find it, in the first message where you have it by then, and
say that the user may stop there. State any other once the fact it touches is settled, or when the
user asks. Give every location, as verified or suspected, and hold back any value still under test.
An explanation that is recorded nowhere leaves the problem open.

A fix is never part of the viva, even when the user asks to fix it and carry on. Keep the problem
open and go on. If the user wants it fixed now, give the state block and stop; the fix is separate
work. In a repository that follows the paper-pipeline standard, resolve and invoke
`paper-pipeline:reproducible-analysis` for the change and its record, or to rely on a scratch
result. Elsewhere, follow the repository's conventions. Afterward, resume from the block.

## Pause and resume

On "save state", or when the user stops, give one compact block in your reply, labelled viva-me: the
commit and whether the working tree is clean, or the date where there is no git, then the target,
the claims in scope, the levels and the checks behind them, the misconceptions, the problems stated
with their locations, and what was left out.

On "resume from:" and a block, read again what changed since then, or everything in scope when the
tree was not clean or the commit cannot be found. Test again every topic the changes touch before
trusting its level, and check each open problem.

## End

Questioning ends when every topic is at 4, or at 5 if the user asked for that. "Harder" and "easier"
change the questions, never the target. Then, or on "exam", hold the final defence: one new question
per topic, a full trace of one claim from raw data to number as far as its records reach, and the
three strongest objections a reviewer would raise. A failure lowers that topic and returns to the
questions. Once the topic is back at the target, repeat only the part that failed.

Report the map, the weakest topics, any objection the user failed or left unanswered with the answer
the repository supports, and what was not examined. Say that a pass means the user answered these
questions; it is not a review of the repository. A user who stops early gets the same report for
what was covered.

Close with a brief the user can take to `cowrite-manuscript`: each claim as defended, the result
that most limits it, the file behind each key number, and each open problem with the claim it puts
on hold. Start writing only when the user asks.
