export const meta = {
  name: 'arglasses-integrate',
  description: 'Integrate one arglasses cycle: tests, simulator, scorer, cycle log, STATE.md, backlog.md; then an audit of the integration',
  whenToUse: 'Step 3 of a split cycle, after every item workflow finished. args: {cycle, today, rationale, deferred, results, side_lanes, repo}',
  phases: [
    { title: 'Integrate', detail: 'tests, simulator, scorer, cycle log, STATE.md, backlog.md' },
    { title: 'Audit', detail: 'check the log and state against the scorecard and the item reports; fix inconsistencies' },
  ],
}

const A = args || {}
const CYCLE = A.cycle
if (CYCLE === undefined) throw new Error('args.cycle is required')
const TODAY = A.today || 'unknown'
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const PAD = String(CYCLE).padStart(3, '0')
const HEAD = `Read ${ROOT}/cycle/BRIEF.md first and follow it, except where this prompt gives you eval/ (you are the integrator). This is cycle ${CYCLE}; today is ${TODAY}. The program is ${ROOT}.`
const RESULTS = A.results || []
const SIDE = A.side_lanes || []

const INTEG = {
  type: 'object',
  properties: {
    tests_pass: { type: 'boolean' },
    score_before: { type: 'object', description: '{lofi: {score, claimed, evidence}, hifi: {...}} from the last history line before this cycle' },
    score_after: { type: 'object' },
    summary: { type: 'string', description: '3-6 sentences: what changed and why the score moved' },
    reverted: { type: 'array', items: { type: 'string' } },
    next_focus: { type: 'array', items: { type: 'string' } },
    commit_message: { type: 'string', description: `one line, starts with "arglasses: cycle ${CYCLE} - "` },
  },
  required: ['tests_pass', 'score_before', 'score_after', 'summary', 'reverted', 'next_focus', 'commit_message'],
}
const AUDIT = {
  type: 'object',
  properties: {
    problems_found: { type: 'array', items: { type: 'string' } },
    fixes_made: { type: 'array', items: { type: 'string' } },
    tests_pass: { type: 'boolean' },
    ok: { type: 'boolean', description: 'true if the cycle log, STATE.md and backlog.md are consistent with the scorecard and the item reports after your fixes' },
  },
  required: ['problems_found', 'fixes_made', 'tests_pass', 'ok'],
}

phase('Integrate')
const integ = await agent(`${HEAD}

ROLE: INTEGRATOR for cycle ${CYCLE}. You own ${ROOT}/STATE.md, ${ROOT}/backlog.md, ${ROOT}/cycles/cycle-${PAD}.md and eval/ (through the scripts).
Plan rationale: ${A.rationale || '(not given)'}
Deferred by the planner: ${JSON.stringify(A.deferred || [])}
Item results (each item's full report, with claims, red-team verdicts per lens, fixes and issues left, is in the file named in "report"; READ EVERY REPORT):
${JSON.stringify(RESULTS, null, 1)}
${SIDE.length ? `Side lanes that landed this cycle (outside the item workflows; read their files and reports):\n${JSON.stringify(SIDE, null, 1)}\n` : ''}
Do this, in order:
1. cd ${ROOT} && unset ARGLASSES_OUT && python3 -m pytest -q. If it fails, make the smallest fix; if a change cannot be fixed, revert just that file with git checkout -- <file> (the only git write you may run) and record it in "reverted".
2. Read the last line of eval/history.jsonl (the score before). Then run: python3 -m calc.sources (fix or list errors), python3 research/make_index.py, python3 -m assistant.sim.run --runs 300 && python3 -m eval.score --cycle ${CYCLE} --log --quiet && python3 -m eval.export_dashboard. Read eval/scorecard.md.
3. Write ${ROOT}/cycles/cycle-${PAD}.md with sections: Summary; Items (per item: role, what changed, red-team verdict counts confirmed/refuted/unverifiable, fixes, quality, link to cycles/c${PAD}/<id>.md); Side lanes (if any); Scores (before -> after per tier: score, claimed, evidence; explain each move from the scorecard rows, and call an honest regression what it is); Rule changes (requirement targets/weights/zeros or sim model constants changed, each with its source; "none" if none); Issues left; Next focus.
4. Rewrite ${ROOT}/STATE.md: date and cycle, the score table, the 6 largest weighted gaps per tier from the scorecard, the top risks (technical, safety, schedule), the build status of each track (what could be ordered today), and what the next cycle should attack and why. Under 120 lines.
5. Update ${ROOT}/backlog.md: move finished items to Done with the cycle number; add every follow-up, worthwhile open question and issue left from the reports as a new item (id B-<next free number>, role, one-line acceptance); merge duplicates; keep the "In progress (side lane)" section accurate (remove lanes that landed); re-rank Ready by expected score gain per effort.
Do not commit. Return via StructuredOutput (score_before and score_after as {lofi:{score,claimed,evidence}, hifi:{...}}).`,
  { label: 'integrator', phase: 'Integrate', schema: INTEG, agentType: 'general-purpose' })

phase('Audit')
const audit = await agent(`${HEAD}

ROLE: INTEGRATION AUDITOR for cycle ${CYCLE}. You may edit only ${ROOT}/STATE.md, ${ROOT}/backlog.md and ${ROOT}/cycles/cycle-${PAD}.md, and only to correct them.
The integrator reports: ${JSON.stringify(integ, null, 1)}
Check, and fix what is wrong:
1. Every number in cycles/cycle-${PAD}.md and STATE.md (scores, claimed, evidence, gaps) matches eval/scorecard.md and the last line of eval/history.jsonl, and "before" matches the previous history line.
2. Every item report in cycles/c${PAD}/ is summarised in the cycle log with the right verdict counts, and every "Issues left" and "Follow-ups" entry of every report appears in backlog.md (merged duplicates are fine) with a unique, never-reused id.
3. Rule changes listed in the reports appear under "Rule changes" in the cycle log with their sources; and git diff on requirements/requirements.yaml and assistant/sim/model.yaml shows no change that is not listed there.
4. STATE.md is under 120 lines and says what could be ordered today for each track.
5. cd ${ROOT} && unset ARGLASSES_OUT && python3 -m pytest -q passes.
Return via StructuredOutput.`,
  { label: 'audit', phase: 'Audit', schema: AUDIT, agentType: 'general-purpose' })

return { cycle: CYCLE, integ, audit }
