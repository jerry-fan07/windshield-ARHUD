export const meta = {
  name: 'arglasses-item',
  description: 'Run one arglasses cycle item: parallel scouts, the worker, three red-team lenses in parallel, then a fixer',
  whenToUse: 'Step 2 of a split cycle: launch one per planned item, all at once. args: {cycle, today, item, repo} or, to keep arguments small, {cycle, today, spec_file, item: {id, role, title, owned_files, n_scouts}}',
  phases: [
    { title: 'Scout', detail: 'read-only research questions answered in parallel' },
    { title: 'Work', detail: 'the worker edits only the item files' },
    { title: 'Review', detail: 'sources, engineering and integrity lenses in parallel; report only' },
    { title: 'Fix', detail: 'apply the reviews inside the item files, re-check, write the item report' },
  ],
}

const A = args || {}
const CYCLE = A.cycle
const IT = A.item
if (CYCLE === undefined || !IT || !IT.id) throw new Error('args.cycle and args.item are required')
// spec_file mode: args.item carries only {id, role, title, owned_files, n_scouts}; the full item (targets, read_first,
// scouts, instructions, acceptance, expected_effect) is the entry with this id in the "items" list of the JSON file
// args.spec_file (the plan workflow's result, saved by the orchestrator). Keeps launch arguments small.
const SPEC = A.spec_file || null
const TODAY = A.today || 'unknown'
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const PAD = String(CYCLE).padStart(3, '0')
const REPORT = `cycles/c${PAD}/${IT.id}.md`
const FILES = IT.owned_files || []
const HEAD = `Read ${ROOT}/cycle/BRIEF.md first and follow it. This is cycle ${CYCLE}; today is ${TODAY}. The program is ${ROOT}.`
const SHOW = SPEC ? `python3 -c "import json,sys; it=[i for i in json.load(open(sys.argv[1]))['items'] if i['id']==sys.argv[2]][0]; print(json.dumps(it, indent=1))" ${SPEC} ${IT.id}` : ''
const ITEM_TXT = SPEC ? `Item "${IT.id}" (${IT.role}): ${IT.title}
Files this item owns (relative to ${ROOT}/; a trailing / owns a directory): ${FILES.join(', ')}
THE FULL ITEM SPEC (targets, backlog ids, read_first, scout questions, INSTRUCTIONS, ACCEPTANCE, expected effect) is the entry with "id": "${IT.id}" in the "items" list of ${SPEC}. Print it and read all of it before anything else, and follow it as your instructions:
  ${SHOW}` : `Item "${IT.id}" (${IT.role}): ${IT.title}
Targets: ${(IT.targets || []).join(', ') || 'see instructions'}. Backlog: ${(IT.backlog_ids || []).join(', ') || 'none'}.
Files this item owns (relative to ${ROOT}/; a trailing / owns a directory): ${FILES.join(', ')}
Read first: ${(IT.read_first || []).join(', ') || 'whatever the instructions need'}
INSTRUCTIONS:
${IT.instructions}
ACCEPTANCE: ${IT.acceptance}
EXPECTED EFFECT: ${IT.expected_effect || ''}`

const SCOUT = {
  type: 'object',
  properties: {
    answer: { type: 'string', description: 'the answer to the question, dense, with numbers and units' },
    facts: { type: 'array', items: { type: 'object', properties: { fact: { type: 'string' }, source: { type: 'string', description: 'URL, data record or file path' }, tag: { type: 'string', enum: ['', 'UNVERIFIED', 'CONFLICT'] } }, required: ['fact', 'source'] } },
    open_questions: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer', 'facts', 'open_questions'],
}
const WORK = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    claims: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, source: { type: 'string' }, file: { type: 'string' } }, required: ['claim', 'source'] }, description: 'every decision-relevant fact or number you introduced, with its source' },
    rule_changes: { type: 'array', items: { type: 'string' }, description: 'any change to requirement targets/weights/zeros or sim model constants, each with its source' },
    checks_run: { type: 'array', items: { type: 'string' }, description: 'commands you ran and their outcome' },
    open_questions: { type: 'array', items: { type: 'string' } },
    followups: { type: 'array', items: { type: 'string' }, description: 'new backlog items, each actionable with an acceptance check' },
    done: { type: 'boolean', description: 'true if the acceptance check is met' },
  },
  required: ['summary', 'files_changed', 'claims', 'open_questions', 'followups', 'done'],
}
const REVIEW = {
  type: 'object',
  properties: {
    verdicts: { type: 'array', items: { type: 'object', properties: {
      claim: { type: 'string' }, verdict: { type: 'string', enum: ['confirmed', 'refuted', 'unverifiable'] },
      evidence: { type: 'string', description: 'what the source actually says, with URL' },
      fix: { type: 'string', description: 'the exact correction to make in which file, or empty' } }, required: ['claim', 'verdict', 'evidence'] } },
    problems: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, problem: { type: 'string' }, severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
      fix: { type: 'string', description: 'the exact change to make, or what is needed if it cannot be made inside the item files' } }, required: ['problem', 'severity', 'fix'] } },
    acceptance_met: { type: 'boolean' },
    quality: { type: 'integer', minimum: 1, maximum: 5 },
  },
  required: ['verdicts', 'problems', 'acceptance_met', 'quality'],
}
const FIX = {
  type: 'object',
  properties: {
    fixes_made: { type: 'array', items: { type: 'string' } },
    rejected_review_points: { type: 'array', items: { type: 'string' }, description: 'review points you checked and judged wrong, with why' },
    counts: { type: 'object', properties: { confirmed: { type: 'integer' }, refuted: { type: 'integer' }, unverifiable: { type: 'integer' } }, required: ['confirmed', 'refuted', 'unverifiable'] },
    issues_left: { type: 'array', items: { type: 'string' }, description: 'each an actionable backlog item with an acceptance check' },
    followups: { type: 'array', items: { type: 'string' } },
    rule_changes: { type: 'array', items: { type: 'string' } },
    acceptance_met: { type: 'boolean' },
    quality: { type: 'integer', minimum: 1, maximum: 5 },
    checks: { type: 'string', description: 'outcome of calc.sources, pytest and the private sim/score check' },
    summary: { type: 'string', description: '2-4 sentences for the cycle log' },
  },
  required: ['fixes_made', 'counts', 'issues_left', 'followups', 'acceptance_met', 'quality', 'checks', 'summary'],
}

// ---------------------------------------------------------------- scouts
const scoutQs = SPEC
  ? Array.from({ length: Math.min(4, IT.n_scouts || 0) }, (_, i) => `scout question ${i + 1}: element scouts[${i}] (0-based) of the item spec printed by the command above`)
  : (IT.scouts || []).slice(0, 4)
let scouting = []
if (scoutQs.length) {
  phase('Scout')
  const res = await parallel(scoutQs.map((q, i) => () => agent(`${HEAD}

ROLE: SCOUT ${i + 1}/${scoutQs.length} for cycle ${CYCLE}. You are READ-ONLY: do not create or modify any file. Answer one question for the worker of this item:
${ITEM_TXT}

YOUR QUESTION: ${q}

Search the web (current facts; prefer datasheets, vendor spec pages, standards, peer-reviewed papers) and read the relevant repo files (research/, data/). Before any WebFetch or curl, check the host against ${ROOT}/cycle/refused_hosts.txt: never fetch a listed host (the proxy refuses it; datasheets.raspberrypi.com PDFs redirect to the refused pip.raspberrypi.com); use the search extract, tag it UNVERIFIED and say so. Check data/*.yaml first: if a record already has the fact, cite it as data/<file>.yaml#<id>.<spec_key>. Every fact needs a source; tag secondary sources UNVERIFIED and conflicts CONFLICT (give both). Say "not published" rather than guess. Return via StructuredOutput.`,
    { label: `scout:${IT.id}:${i + 1}`, phase: 'Scout', schema: SCOUT })))
  scouting = scoutQs.map((q, i) => ({ question: q, ...(res[i] || { answer: 'scout failed', facts: [], open_questions: [] }) }))
}

// ---------------------------------------------------------------- worker
phase('Work')
const work = await agent(`${HEAD}

ROLE: WORKER (${IT.role}) for cycle ${CYCLE}.
${ITEM_TXT}

You may create or modify ONLY the files this item owns. Read anything.
${scouting.length ? `Scouts researched these questions for you (verify anything decisive before relying on it):\n${JSON.stringify(scouting, null, 1)}\n` : ''}
Before finishing: run cd ${ROOT} && python3 -m calc.sources and fix every error in your files; validate any YAML you wrote; if you touched Python, run python3 -m pytest -q and make your tests pass; if you changed a design or the sim model, run the private check from BRIEF.md (ARGLASSES_OUT) and report the effect. List every decision-relevant claim with its source. Return via StructuredOutput.`,
  { label: `work:${IT.id}`, phase: 'Work', schema: WORK, agentType: 'general-purpose' })
if (!work) return { id: IT.id, status: 'worker_failed', report: null }

// ---------------------------------------------------------------- red team, three lenses, report only
phase('Review')
const LENSES = [
  ['sources', `LENS: SOURCES. For each claim (most decision-relevant first: those that move a score, a part choice or a price), open the primary source or search for it and check it says exactly what is claimed, for this exact product/variant, today (discontinued? price changed? spec for a different variant?). Check every data reference resolves to the value used (python3 -m calc.sources does the mechanical part). A claim you cannot confirm is "unverifiable"; one a source contradicts is "refuted". When unsure, do not confirm.`],
  ['engineering', `LENS: ENGINEERING. Recompute every derived number: optics (FOV, ppd, see-through contrast, focus mismatch in diopters), budgets (price x quantity, BOM total, mass on head, power and runtime, latency sums), interfaces (does this camera work with this board, this display with this driver, connectors, OS support, SDK access to raw frames?), and buildability (can a person order these parts today and assemble them; what is missing from the BOM: cables, mounts, batteries, adapters). Check the acceptance criterion literally.`],
  ['integrity', `LENS: INTEGRITY. Look for score gaming: optimistic values without sources, sources that do not say what is claimed, requirement or sim-model changes without a source or not listed as rule changes, procedure-set changes (assistant/procedures/, SETTINGS in assistant/procedure.py; CYCLE.md Rule 3) not listed as rule changes or lacking the private-sim before/after run, a procedure check key that overrides a model.yaml constant, MEASURED: citations to anything but a post-delivery measurement log (CYCLE.md "Dry runs are not measurements"), edits to the simulator or scorer that favour one design, tags dropped (ASSUMED quietly turned into a URL that does not support it). Check the safety invariants (CYCLE.md rule 5: Z87.1 eye protection kept; the assistant never signs off, closes an RII or says a step is airworthy; IR within IEC 62471 exempt). Check the worker changed only owned files (judge only the files in files_changed and the owned list; other items are editing other files at the same time). Run cd ${ROOT} && python3 -m pytest -q and report failures in the item's files.`],
]
const reviews = await parallel(LENSES.map(([key, lens]) => () => agent(`${HEAD}

ROLE: RED TEAM (${key}) for cycle ${CYCLE}. Find what is wrong; do not agree by default. You are READ-ONLY: do not modify any file; a fixer applies your findings.
${ITEM_TXT}

The worker reports:
${JSON.stringify(work, null, 1)}

${lens}
For every problem give the exact fix (file, old value, new value and source), or say what is needed if it cannot be fixed inside the item files. Return via StructuredOutput.`,
  { label: `review:${IT.id}:${key}`, phase: 'Review', schema: REVIEW, agentType: 'general-purpose' })))
const named = LENSES.map(([key], i) => ({ lens: key, ...(reviews[i] || { verdicts: [], problems: [{ problem: 'reviewer failed', severity: 'major', fix: 'rerun this lens next cycle' }], acceptance_met: false, quality: 0 }) }))

// ---------------------------------------------------------------- fixer + item report
phase('Fix')
const fix = await agent(`${HEAD}

ROLE: FIXER for cycle ${CYCLE}. You own the item's files and one report file.
${ITEM_TXT}

Worker report:
${JSON.stringify(work, null, 1)}

Three red-team lenses reviewed it (report only):
${JSON.stringify(named, null, 1)}

Do this:
1. For each refuted claim and each problem: check it yourself (a reviewer can be wrong). If it holds, apply the fix inside the item's owned files: correct the number and its source, or downgrade it to ASSUMED/UNVERIFIED with what would replace it. If a reviewer is wrong, say why under rejected_review_points. Never touch files the item does not own.
2. Re-run: cd ${ROOT} && python3 -m calc.sources (no errors in the item's files); validate YAML; python3 -m pytest -q if Python changed; the private ARGLASSES_OUT sim/score check if a design or the sim model changed.
3. Write ${ROOT}/${REPORT} (create the directory): "# Cycle ${CYCLE} item ${IT.id}: <title>" then sections: Summary; Files; Claims (table: claim | source | verdict per lens | fix); Rule changes ("none" if none); Fixes made; Rejected review points; Checks (commands and results, including the private score check numbers); Issues left (each an actionable backlog item with acceptance); Follow-ups; Open questions. This report is what the integrator reads, so make it complete.
Return via StructuredOutput.`,
  { label: `fix:${IT.id}`, phase: 'Fix', schema: FIX, agentType: 'general-purpose' })

return {
  id: IT.id, role: IT.role, title: IT.title, status: fix ? 'done' : 'fixer_failed', report: REPORT,
  done: !!(fix && fix.acceptance_met), quality: fix ? fix.quality : null, counts: fix ? fix.counts : null,
  summary: fix ? fix.summary : work.summary,
  rule_changes: fix ? (fix.rule_changes || []) : (work.rule_changes || []),
  issues_left: fix ? fix.issues_left : named.flatMap(r => (r.problems || []).map(p => p.fix)),
  followups: [...(work.followups || []), ...((fix && fix.followups) || [])],
}
