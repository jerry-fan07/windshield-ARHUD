export const meta = {
  name: 'arglasses-integrate',
  description: 'Integrate one arglasses cycle: tests, simulator, scorer, cycle log, STATE.md, backlog.md; then an audit of the integration',
  whenToUse: 'Step 3 of a split cycle, after every item workflow finished. args: {cycle, today, rationale, deferred, results, side_lanes, repo} or, with files, {cycle, today, plan_file, results_file, side_lanes_file}',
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
// File mode (keeps launch arguments small): plan_file holds the plan result {rationale, deferred, items},
// results_file the list of item.workflow results, side_lanes_file the side-lane summaries.
const FILES_TXT = [A.plan_file && `The plan (rationale, deferred items, every item's full spec) is in ${A.plan_file}.`,
  A.results_file && `The item results (one object per item: status, report path, quality, counts, summary, rule_changes, issues_left, followups) are in ${A.results_file}. Read the whole file.`,
  A.side_lanes_file && `Side lanes that landed this cycle (outside the item workflows) are summarised in ${A.side_lanes_file}; read it and the files it names.`].filter(Boolean).join('\n')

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
${FILES_TXT ? FILES_TXT + '\nEach item\'s full report (claims, red-team verdicts per lens, fixes, issues left, follow-ups) is the file named in its "report" field, relative to ' + ROOT + '; READ EVERY REPORT.\n' : ''}${A.rationale ? `Plan rationale: ${A.rationale}\n` : ''}${A.deferred ? `Deferred by the planner: ${JSON.stringify(A.deferred)}\n` : ''}${RESULTS.length ? `Item results (each item's full report, with claims, red-team verdicts per lens, fixes and issues left, is in the file named in "report"; READ EVERY REPORT):\n${JSON.stringify(RESULTS, null, 1)}\n` : ''}${SIDE.length ? `Side lanes that landed this cycle (outside the item workflows; read their files and reports):\n${JSON.stringify(SIDE, null, 1)}\n` : ''}
Do this, in order:
1. cd ${ROOT} && unset ARGLASSES_OUT && python3 -m pytest -q. If it fails, make the smallest fix; if a change cannot be fixed, revert just that file with git checkout -- <file> (the only git write you may run) and record it in "reverted".
2. Read the last line of eval/history.jsonl (the score before). Then run: python3 -m calc.sources (fix or list errors), python3 research/make_index.py, python3 -m assistant.sim.run --runs 300, then the unscored real-timeline report (P16; it writes DRYRUN files and changes no score until its switch): for each tier, python3 -m assistant.replay.captaincook --score-json --tier <tier> (P16 item 2, once the replay-r-ai-7 item has landed; before that, run --feed design --variant D --seed 7 and compute the value as P16.md item 1 says). Only then python3 -m eval.score --cycle ${CYCLE} --log --quiet && python3 -m eval.export_dashboard (the replay must run before eval.score, or the R-AI-7 row prints 'replay not run'; run eval.score --log once only, since every --log run appends a history line). Read eval/scorecard.md. The corpus is cached outside the repo; if the cache is missing, run once with --fetch, and if the fetch is refused, say so in the cycle log and go on. Report replay_asks_per_hour with its 95% interval next to R-AI-7 in the cycle log. Per P16.md it becomes scored one cycle after replay-r-ai-7 lands, never later than the cycle-6 integration. If eval.score --log refuses a simulator file (P19), rerun python3 -m assistant.sim.run --runs 300 and eval.score once; never log a refused card. Once assistant.replay.captaincook has paired_guard (P18(c)), apply it to each item that moved a replay value and to the integration's total change against the previous integration's logged value and by_f, and record refutations under Rule changes. If an accepted src carries 'corpus-chosen: captaincook4d/select' (P21), log a series break in the cycle log and the history note.
3. Write ${ROOT}/cycles/cycle-${PAD}.md with sections: Summary; Items (per item: role, what changed, red-team verdict counts confirmed/refuted/unverifiable, fixes, quality, link to cycles/c${PAD}/<id>.md); Side lanes (if any); Scores (before -> after per tier: score, claimed, evidence; explain each move from the scorecard rows, and call an honest regression what it is); Rule changes (requirement targets/weights/zeros or sim model constants changed, each with its source; "none" if none); Issues left; Next focus.
4. Rewrite ${ROOT}/STATE.md: date and cycle, the score table, the 6 largest weighted gaps per tier from the scorecard, the top risks (technical, safety, schedule), the build status of each track (what could be ordered today), and what the next cycle should attack and why. Under 120 lines.
5. Update ${ROOT}/backlog.md: move finished items to Done with the cycle number; add every follow-up, worthwhile open question and issue left from the reports as a new item (id B-<next free number>, role, one-line acceptance); merge duplicates; keep the "In progress (side lane)" section accurate (remove lanes that landed); re-rank Ready by expected score gain per effort. Critique findings (process rule, cycle-5 critique proposal 13): for each of cycles/c${PAD}/critique.md and cycles/c${String(CYCLE + 1).padStart(3, '0')}/critique.md that exists, every row of its ranked findings table gets either a backlog id (new, or an existing one whose acceptance you extend), tagged in the row text as 'critique c<NNN> #<rank>', or a one-line written rejection with its reason under a 'Critique findings not adopted' heading in the cycle log. Rank goal-blocking findings (a blocker that stops a physical first article or a real catch) in the top 10 of Ready.
Do not commit. Return via StructuredOutput (score_before and score_after as {lofi:{score,claimed,evidence}, hifi:{...}}).`,
  { label: 'integrator', phase: 'Integrate', schema: INTEG, agentType: 'general-purpose' })

phase('Audit')
const audit = await agent(`${HEAD}

ROLE: INTEGRATION AUDITOR for cycle ${CYCLE}. You may edit only ${ROOT}/STATE.md, ${ROOT}/backlog.md and ${ROOT}/cycles/cycle-${PAD}.md, and only to correct them.
The integrator reports: ${JSON.stringify(integ, null, 1)}
${FILES_TXT}
Check, and fix what is wrong:
1. Every number in cycles/cycle-${PAD}.md and STATE.md (scores, claimed, evidence, gaps) matches eval/scorecard.md and the last line of eval/history.jsonl, and "before" matches the previous history line.
2. Every item report in cycles/c${PAD}/ is summarised in the cycle log with the right verdict counts, and every "Issues left" and "Follow-ups" entry of every report appears in backlog.md (merged duplicates are fine) with a unique, never-reused id; and every ranked finding of each existing critique file (cycles/c${PAD}/critique.md, cycles/c${String(CYCLE + 1).padStart(3, '0')}/critique.md) has a backlog id tagged 'critique c<NNN> #<rank>' or a written rejection in the cycle log.
3. Rule changes listed in the reports appear under "Rule changes" in the cycle log with their sources; and git diff ${A.base_ref || 'HEAD'} -- requirements/requirements.yaml assistant/sim/ assistant/procedures/ assistant/procedure.py assistant/replay/ assistant/engine.py calc/ eval/score.py cycle/refused_hosts.txt data/error-base-rates.yaml assistant/authoring/eval.py shows no rule change that is not listed there (CYCLE.md Rule 3: a procedure-set change, or a changed numeric constant or default in assistant/sim/*.py, is a rule change and needs its entry with the private-sim before/after run; in data/error-base-rates.yaml only the rate-* records count, P27(d); assistant/authoring/eval.py, P31)${A.base_ref ? ` (${A.base_ref} is the commit before this cycle's items; the item work is already committed)` : ''}.
4. STATE.md is under 120 lines and says what could be ordered today for each track.
5. cd ${ROOT} && unset ARGLASSES_OUT && python3 -m pytest -q passes.
6. Simulator rerun (P19 item 5): cd ${ROOT} && export ARGLASSES_OUT=$(mktemp -d) && python3 -m assistant.sim.run --runs 300; compare each tier's "summary" in $ARGLASSES_OUT/sim_<tier>.json with eval/sim_<tier>.json. A mismatch fails the audit (ok=false; name the tier and the differing keys); you may not rewrite eval/ yourself.
7. Grade rises, owned flags and listed leaves (P24(d),(e); P32 clause 7; P36(c)): if python3 -m calc.sources --help lists --raised-since, run python3 -m calc.sources --raised-since ${A.base_ref || 'HEAD'} and make sure the cycle log lists the rises under Rule changes or Issues left; list every designs/*/bom.csv owned change from false to true in git diff ${A.base_ref || 'HEAD'} and flag it unless README.md or a STATE.md user decision names the item as held. Make sure the cycle log lists every power.worn.* leaf change in git diff ${A.base_ref || 'HEAD'} -- designs/*/params.yaml and, once calc.sources prints them, every P36(c) WARN on a DECLARED true leaf.
8. Scope check (P33(a), P35(a)): requirements/requirements.yaml has no R-WER-6, R-ENV-1 or R-SAF-6 row, and no path in calc.metrics.READS starts with wear.rx, rx, safety.hazloc, env. or operating_temp; any hit fails the audit (ok=false; name it).
Return via StructuredOutput.`,
  { label: 'audit', phase: 'Audit', schema: AUDIT, agentType: 'general-purpose' })

return { cycle: CYCLE, integ, audit }
