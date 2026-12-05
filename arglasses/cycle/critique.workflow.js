export const meta = {
  name: 'arglasses-program-critique',
  description: 'Independent critics review the whole arglasses program against the user goal; a synthesizer writes cycles/cNNN/critique.md for the next planner',
  whenToUse: 'Before a cycle planner runs. args: {cycle: the cycle whose planner reads the critique (e.g. 5), today}. Read-only critics; one synthesizer writes one file.',
  phases: [
    { title: 'Critique', detail: 'build-reality, AI-realism, evaluation-integrity and field-use critics in parallel (read-only)' },
    { title: 'Synthesize', detail: 'merge, dedupe, rank by impact on the user goal; write one file' },
  ],
}
const ROOT = '/home/user/windshield-ARHUD/arglasses'
const A = args || {}
const CYC = A.cycle || 3
const PREV = CYC - 1
const pad = n => String(n).padStart(3, '0')
const OUTF = `cycles/c${pad(CYC)}/critique.md`
const TODAY = A.today || 'unknown'
const GOAL = 'Build physical AR glasses for wet lab work and aircraft maintenance, in two tracks (a complete LoFi build <= $1,000 and a HiFi build <= $10,000), with a proactive AI that knows the procedure, aids the work and catches errors in real time before they become irreversible.'
const COMMON = `You are reviewing a multi-agent research-and-design program that lives in ${ROOT}. Read ${ROOT}/cycle/BRIEF.md (rules for sources and web searches) and ${ROOT}/README.md first. The user's goal: ${GOAL}
Today is ${TODAY}. The program runs recursive improvement cycles; cycle ${PREV} just finished its items (its integration may be running now and rewriting STATE.md, backlog.md, eval/ and cycles/cycle-${pad(PREV)}.md, so read the committed versions with git show HEAD:arglasses/<path> if a file looks half-written). Read: STATE.md, backlog.md, the last two cycle logs (cycles/cycle-${pad(PREV - 1)}.md and, if present, cycles/cycle-${pad(PREV)}.md), cycles/c${pad(PREV)}/*.md (item reports), cycles/c${pad(PREV)}/orchestrator_notes.md, cycles/c${pad(CYC)}/proposals.md (rule questions already under review: do not repeat them), designs/lofi/design.md, designs/hifi/design.md, requirements/requirements.yaml, eval/score.py, calc/sources.py, calc/metrics.py, assistant/ (engine, sim, live, replay) and build/ as your lens needs.
STRICTLY READ-ONLY: do not edit, create or delete any file in the repository, and do not run git writes. Scratch work goes in a fresh mktemp -d directory. At most 4 web searches.
Your job is not to praise. Find what would most stop the user from getting working glasses that actually help in a lab or hangar, that the program is NOT already tracking in backlog.md (cite the backlog id when it is tracked but mis-prioritised). Every finding needs evidence (file:line, a command you ran and its output, or a source URL) and a concrete, checkable fix that one cycle item could do.`
const FIND = {
  type: 'object',
  properties: {
    lens_summary: { type: 'string' },
    findings: { type: 'array', items: { type: 'object', properties: {
      title: { type: 'string' },
      severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
      evidence: { type: 'string' },
      tracked_as: { type: 'string', description: 'backlog id if already tracked, else "untracked"' },
      fix: { type: 'string', description: 'a concrete cycle item: role, owned files, acceptance' },
    }, required: ['title', 'severity', 'evidence', 'tracked_as', 'fix'] } },
  },
  required: ['lens_summary', 'findings'],
}
const LENSES = [
  ['build-reality', 'BUILD REALITY. Could a person order the LoFi kit today and, with the repo, end up with glasses on their head that show procedure cues and catch an error in a real wet-lab or hangar task? Walk the path end to end: order sheet, delivery, assembly (mounts, cables, power), software bring-up (camera -> Pi -> phone/BLE -> G2 text), the procedure runtime, first use. Do the same for HiFi at the level of what is missing before an order. Name every gap that blocks a physical first article (missing code, missing CAD, unresolved vendor dependency, safety sign-off), and which are on nobody\'s backlog.'],
  ['ai-realism', 'AI REALISM. Does the proactive AI as specified (assistant/engine.py, assistant/sim/, the designs\' perception channels, the recent reports on live step attribution, the CaptainCook4D and EgoOops replays, base rates, alert precision, real SOPs and the guard) plausibly catch errors in real time with models and hardware available in December 2026? Check latency budgets against the compute, the alert precision at sourced base rates, alert fatigue, what happens with real (not illustrative) procedures, how procedures get authored, and whether the simulator could be systematically optimistic in ways no backlog item addresses. Name the largest gaps between the simulated R-AI rows and what a pilot would measure.'],
  ['evaluation-integrity', 'EVALUATION INTEGRITY. Is the score measuring progress toward the user goal, and can it be gamed? Read eval/score.py, calc/sources.py, calc/metrics.py, requirements/requirements.yaml and the recent reports\' rule notes and rule reviews (cycles/c*/rule-review/). Look for: requirements that reward paperwork over working hardware; evidence grades that can be raised without new information (e.g. sourcing inert constants, the B-46 issue); requirements missing for things the goal needs (e.g. comfort over a shift, setup time, procedure authoring cost, privacy/data handling in labs and hangars, regulatory acceptance); targets without sources. Run the scorer in a private ARGLASSES_OUT directory if you need numbers (export ARGLASSES_OUT=$(mktemp -d)).'],
  ['field-use', 'FIELD USE AND ACCEPTANCE. Would a wet-lab or hangar site actually let a worker wear these and act on them? Check: who may rely on a cue (aircraft maintenance: 14 CFR Part 43 and 121.371 RII sign-off, a repair station manual, an inspector; labs: biosafety level, decontamination of a head-worn device between users, glove use), data and privacy (cameras in a hangar or lab, where frames and audio go, retention), comfort over a shift (mass, heat, fit with prescription eyewear and PPE), setup and per-procedure authoring cost, failure behaviour (what the worker sees when the AI is unsure or the link drops), and what a first pilot needs from a site in writing. Name what blocks a real pilot that nobody tracks.'],
]
phase('Critique')
const crits = await parallel(LENSES.map(([k, lens]) => () => agent(`${COMMON}\n\nYOUR LENS: ${lens}\nReturn 5-12 findings, most severe first, via StructuredOutput.`, { label: `critic:${k}`, phase: 'Critique', schema: FIND })))
const got = crits.map((c, i) => c ? { lens: LENSES[i][0], ...c } : null).filter(Boolean)
log(`${got.length} critics returned ${got.reduce((n, c) => n + c.findings.length, 0)} findings`)
phase('Synthesize')
const out = await agent(`${COMMON.replace('STRICTLY READ-ONLY: do not edit, create or delete any file in the repository', 'You may create exactly one file, ' + ROOT + '/' + OUTF + ' (mkdir -p its directory); do not edit any other file')}

${LENSES.length} independent critics returned these findings:
${JSON.stringify(got, null, 1)}

Verify before you keep: for every blocker and major finding, re-check its evidence yourself (open the file:line, re-run the command) and drop or downgrade what does not hold; say which you dropped and why. Merge duplicates across lenses. Rank by impact on the user goal per unit of effort. Write ${ROOT}/${OUTF} for the cycle-${CYC} planner: a 5-sentence summary; a ranked table (rank, title, severity, lens(es), tracked_as, evidence, proposed cycle item with role / owned files / acceptance); a "Dropped on verification" list; and "Proposed new requirements or rule changes" (each needing a red-team review before adoption, per CYCLE.md). Keep it under 220 lines. Return a 3-sentence summary as plain text.`, { label: 'synthesize', phase: 'Synthesize' })
return { critics: got.map(c => ({ lens: c.lens, n: c.findings.length })), synthesis: out }
