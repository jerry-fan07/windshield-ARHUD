export const meta = {
  name: 'arglasses-cycle',
  description: 'One recursive improvement cycle for the AR work glasses program: plan, execute, red-team, integrate, score',
  whenToUse: 'Run repeatedly to improve arglasses/ designs, research, simulator and evidence. args: {cycle, today, max_items, reserved}',
  phases: [
    { title: 'Plan', detail: 'one planner picks work items from the scorecard gaps and backlog' },
    { title: 'Execute', detail: 'one worker per item, disjoint files' },
    { title: 'Red team', detail: 'one adversarial reviewer per item, pipelined behind its worker' },
    { title: 'Integrate', detail: 'tests, simulator, scorer, cycle log, STATE.md, backlog.md' },
  ],
}

const A = args || {}
const CYCLE = A.cycle
const TODAY = A.today || 'unknown'
const MAX_ITEMS = A.max_items || 3
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const PAD = String(CYCLE).padStart(3, '0')
if (CYCLE === undefined) throw new Error('args.cycle is required')

const BRIEF = `You are part of a multi-agent program that designs and builds physical AR glasses for hands-busy, error-intolerant work: wet lab bench work and aircraft maintenance. The glasses carry a proactive AI that knows the procedure, watches the work through head-mounted sensors, gives just-in-time cues and catches errors before they become irreversible. Two tracks: LoFi (complete build <= $1,000) and HiFi (<= $10,000).
The program lives in ${ROOT}. Read ${ROOT}/README.md and ${ROOT}/CYCLE.md first: CYCLE.md holds the rules you must follow (disjoint file ownership, every number with a source, no score gaming, safety invariants, tests green). This is cycle ${CYCLE}; today is ${TODAY}. Your training data is older than today: for any product, price or availability fact, search the web (load WebSearch with ToolSearch "select:WebSearch" if needed; load WebFetch the same way to read primary pages). Never invent a number, product or URL; mark unknowns ASSUMED with what would replace them. In design params prefer citing a data record field (src: data/<file>.yaml#<id>.<spec_key>; see designs/README.md): the linter python3 -m calc.sources checks the record exists and the value matches, and any source that fails it grades zero. Do not run git commit, push, checkout or reset. Run Python from ${ROOT} (for example: cd ${ROOT} && python3 -m pytest -q).`

const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    rationale: { type: 'string', description: 'why these items, citing scorecard gap ids and backlog ids' },
    items: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', description: 'short kebab-case id, unique' },
          role: { type: 'string', enum: ['researcher', 'designer-lofi', 'designer-hifi', 'engineer', 'analyst', 'builder'] },
          title: { type: 'string' },
          backlog_ids: { type: 'array', items: { type: 'string' } },
          targets: { type: 'array', items: { type: 'string' }, description: 'requirement ids or model constants this should move' },
          owned_files: { type: 'array', items: { type: 'string' }, description: 'paths relative to arglasses/ that this item alone may create or modify' },
          read_first: { type: 'array', items: { type: 'string' } },
          instructions: { type: 'string', description: 'complete, specific instructions for the worker' },
          acceptance: { type: 'string', description: 'how the red team will check it is done' },
          expected_effect: { type: 'string' },
        },
        required: ['id', 'role', 'title', 'owned_files', 'instructions', 'acceptance', 'expected_effect'],
      },
    },
  },
  required: ['rationale', 'items'],
}

const WORK_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' } },
    claims: {
      type: 'array',
      items: {
        type: 'object',
        properties: { claim: { type: 'string' }, source: { type: 'string' }, file: { type: 'string' } },
        required: ['claim', 'source'],
      },
      description: 'every decision-relevant fact or number you introduced, with its source',
    },
    rule_changes: { type: 'array', items: { type: 'string' }, description: 'any change to requirements targets/weights or sim model constants, with source' },
    open_questions: { type: 'array', items: { type: 'string' } },
    followups: { type: 'array', items: { type: 'string' }, description: 'new backlog items, each actionable' },
    done: { type: 'boolean', description: 'true if the acceptance check is met' },
  },
  required: ['summary', 'files_changed', 'claims', 'open_questions', 'followups', 'done'],
}

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          claim: { type: 'string' },
          verdict: { type: 'string', enum: ['confirmed', 'refuted', 'unverifiable'] },
          evidence: { type: 'string' },
          fix_applied: { type: 'string' },
        },
        required: ['claim', 'verdict', 'evidence'],
      },
    },
    gaming_or_safety_issues: { type: 'array', items: { type: 'string' } },
    fixes_made: { type: 'array', items: { type: 'string' } },
    issues_left: { type: 'array', items: { type: 'string' }, description: 'problems you could not fix within the item files; each becomes a backlog item' },
    acceptance_met: { type: 'boolean' },
    quality: { type: 'integer', minimum: 1, maximum: 5 },
  },
  required: ['verdicts', 'gaming_or_safety_issues', 'fixes_made', 'issues_left', 'acceptance_met', 'quality'],
}

const INTEG_SCHEMA = {
  type: 'object',
  properties: {
    tests_pass: { type: 'boolean' },
    score_before: { type: 'object', description: '{lofi: {score, claimed, evidence}, hifi: {...}} from the last history line' },
    score_after: { type: 'object' },
    summary: { type: 'string', description: '3-6 sentences: what changed and why the score moved' },
    reverted: { type: 'array', items: { type: 'string' } },
    next_focus: { type: 'array', items: { type: 'string' } },
    commit_message: { type: 'string', description: 'one line, starts with "arglasses: cycle N - "' },
  },
  required: ['tests_pass', 'score_before', 'score_after', 'summary', 'reverted', 'next_focus', 'commit_message'],
}

// ---------------------------------------------------------------- 1 PLAN
phase('Plan')
const plan = await agent(`${BRIEF}

ROLE: PLANNER for cycle ${CYCLE}. Do not modify any file.
Read: ${ROOT}/STATE.md, ${ROOT}/backlog.md, ${ROOT}/eval/scorecard.md (note its "Largest weighted gaps" lines, labelled performance or evidence), the most recent ${ROOT}/cycles/cycle-*.md, ${ROOT}/research/INDEX.md, ${ROOT}/requirements/requirements.yaml, both ${ROOT}/designs/*/params.yaml and ${ROOT}/assistant/sim/model.yaml. List the tree (find ${ROOT} -type f | grep -v __pycache__) to know what exists.
Choose exactly ${MAX_ITEMS} work items following "Choosing work" in CYCLE.md: rank by (expected score gain + risk retired) / effort. Use the largest weighted gaps of BOTH tracks. Prefer items a single agent can finish in one session with web research and file edits. Give each item:
- owned_files: exact paths relative to arglasses/ (new or existing). Items must not share any file. Never assign STATE.md, backlog.md, cycles/ or eval/ (integrator-only), nor any path listed in backlog.md "In progress (side lane)"${A.reserved && A.reserved.length ? ' (now: ' + A.reserved.join(', ') + ')' : ''}. A designer item owns its track's design.md/params.yaml/bom.csv; an engineer item owns specific assistant/ files and their tests; an analyst item owns requirements.yaml or assistant/sim/model.yaml or calc/ files; a researcher owns research/<slug>.md and data/<slug>.yaml.
- instructions: complete and specific (the worker sees only this item and the shared brief): which gap or backlog id, what to find or change, which sources to look for, which numbers must end with {v, src}, which checks to run.
- acceptance: concrete and checkable by a skeptical reviewer.
Return via StructuredOutput.`, { label: 'planner', phase: 'Plan', schema: PLAN_SCHEMA })

if (!plan || !plan.items || !plan.items.length) throw new Error('planner returned no items')

// disjoint ownership, enforced here rather than trusted
const owned = new Set()
const RESERVED = ['STATE.md', 'backlog.md']
// args.reserved: path prefixes held by side-lane agents running outside this workflow (listed in backlog.md "In progress")
const RESERVED_PREFIX = ['cycles/', 'eval/', ...(A.reserved || [])]
const items = []
for (const it of plan.items) {
  const files = (it.owned_files || []).map(f => f.replace(/^\.?\/?(arglasses\/)?/, ''))
  const clash = files.filter(f => owned.has(f) || RESERVED.includes(f) || RESERVED_PREFIX.some(p => f.startsWith(p)))
  if (clash.length) { log(`dropped item ${it.id}: owns ${clash.join(', ')} already taken or reserved`); continue }
  files.forEach(f => owned.add(f))
  items.push({ ...it, owned_files: files })
  if (items.length >= MAX_ITEMS) break
}
log(`cycle ${CYCLE}: ${items.length} items: ${items.map(i => `${i.id} (${i.role})`).join(', ')}`)

// ---------------------------------------------------------------- 2+3 EXECUTE then RED TEAM, pipelined per item
const results = await pipeline(items,
  (it) => agent(`${BRIEF}

ROLE: WORKER (${it.role}) for cycle ${CYCLE}, item "${it.id}": ${it.title}
Targets: ${(it.targets || []).join(', ') || 'see instructions'}. Backlog: ${(it.backlog_ids || []).join(', ') || 'none'}.
You may create or modify ONLY these files (paths under ${ROOT}/): ${it.owned_files.join(', ')}. Read anything.
Read first: ${(it.read_first || []).join(', ') || 'whatever the instructions need'}.

INSTRUCTIONS:
${it.instructions}

ACCEPTANCE (a skeptical red-team reviewer will check this): ${it.acceptance}

Before finishing: run cd ${ROOT} && python3 -m calc.sources and fix every error in your files; validate any YAML you wrote (python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" FILE); if you touched Python, run cd ${ROOT} && python3 -m pytest -q and make it pass; if you changed a design, run cd ${ROOT} && python3 -m assistant.sim.run --tier <tier> --runs 100 && python3 -m eval.score --quiet && sed -n 1,12p eval/scorecard.md to see the effect (the integrator reruns these; you are only checking). List every decision-relevant claim with its source in the return value. Return via StructuredOutput.`,
    { label: `work:${it.id}`, phase: 'Execute', schema: WORK_SCHEMA, agentType: 'general-purpose' }),
  (work, it) => agent(`${BRIEF}

ROLE: RED TEAM for cycle ${CYCLE}, item "${it.id}": ${it.title}. Your job is to find what is wrong, not to agree.
The worker could modify only: ${it.owned_files.join(', ')}. Acceptance: ${it.acceptance}
The worker reports:
${JSON.stringify(work, null, 1)}

Do this:
0. Run cd ${ROOT} && python3 -m calc.sources (machine check of data references and URLs) and git diff --stat.
1. Read every changed file. For each claim, check the source actually says it: open the primary page or search for it. Pick the claims that move a score or a design decision first. A claim you cannot confirm from a source is "unverifiable"; a claim a source contradicts is "refuted". When unsure, do not confirm.
2. Recompute any arithmetic (optics, budgets, mass, runtime, latency sums, prices x quantities).
3. Look for score gaming: optimistic values without sources, sources that do not say what is claimed, requirement or sim-model changes without a source, simulator/scorer edits that favour one design. Look for safety-invariant violations (CYCLE.md rule 5).
4. Fix what you can inside the item's own files: correct a refuted number and its source, or downgrade it to ASSUMED/UNVERIFIED with what would replace it. Do not touch any other file. If you touched Python, make cd ${ROOT} && python3 -m pytest -q pass.
5. Anything you cannot fix becomes an entry in issues_left, written as an actionable backlog item.
Return via StructuredOutput.`,
    { label: `redteam:${it.id}`, phase: 'Red team', schema: REVIEW_SCHEMA, agentType: 'general-purpose' })
    .then(review => ({ item: { id: it.id, role: it.role, title: it.title, owned_files: it.owned_files, targets: it.targets, backlog_ids: it.backlog_ids }, work, review })),
)
const done = results.filter(Boolean)
log(`${done.length}/${items.length} items executed and reviewed`)

// ---------------------------------------------------------------- 4 INTEGRATE
phase('Integrate')
const integ = await agent(`${BRIEF}

ROLE: INTEGRATOR for cycle ${CYCLE}. You own ${ROOT}/STATE.md, ${ROOT}/backlog.md, ${ROOT}/cycles/cycle-${PAD}.md and the eval outputs.
Plan rationale: ${plan.rationale}
Results (worker reports and red-team reviews):
${JSON.stringify(done, null, 1)}

Do this, in order:
1. cd ${ROOT} && python3 -m pytest -q. If it fails, make the smallest fix; if a change cannot be fixed, revert just that file with git checkout -- <file> (the only git command you may run besides status/diff/log) and record it in "reverted".
2. Read the last line of eval/history.jsonl (the score before). Then run: python3 -m calc.sources (fix or list any errors), python3 research/make_index.py, python3 -m assistant.sim.run --runs 300 && python3 -m eval.score --cycle ${CYCLE} --log --quiet. Read eval/scorecard.md.
3. Write ${ROOT}/cycles/cycle-${PAD}.md with these sections: Summary; Items (for each: role, what changed, red-team verdict counts confirmed/refuted/unverifiable, fixes, quality); Scores (before -> after per tier: score, claimed, evidence; explain each move, and call an honest regression what it is); Rule changes (requirement targets/weights or sim model constants changed, with sources; "none" if none); Issues left; Next focus.
4. Rewrite ${ROOT}/STATE.md: date and cycle, the score table, the 6 largest weighted gaps per tier from the scorecard, the top risks to the program (technical, safety, schedule), and what the next cycle should attack and why. Keep it under 120 lines.
5. Update ${ROOT}/backlog.md: mark items this cycle finished as done (move them to the Done section with the cycle number), add every worker followup, open question worth answering and red-team issue_left as a new item (id B-<next number>, role, one-line acceptance), merge duplicates, and re-rank the Ready section by expected score gain per effort.
Do not commit. Return via StructuredOutput (score_before and score_after as {lofi:{score,claimed,evidence}, hifi:{...}}).`,
  { label: 'integrator', phase: 'Integrate', schema: INTEG_SCHEMA, agentType: 'general-purpose' })

return { cycle: CYCLE, plan: { rationale: plan.rationale, items: items.map(i => ({ id: i.id, role: i.role, title: i.title })) }, results: done.map(r => ({ id: r.item.id, done: r.work && r.work.done, review: r.review && { acceptance_met: r.review.acceptance_met, quality: r.review.quality, refuted: (r.review.verdicts || []).filter(v => v.verdict === 'refuted').length, unverifiable: (r.review.verdicts || []).filter(v => v.verdict === 'unverifiable').length, confirmed: (r.review.verdicts || []).filter(v => v.verdict === 'confirmed').length, issues_left: r.review.issues_left } })), integ }
