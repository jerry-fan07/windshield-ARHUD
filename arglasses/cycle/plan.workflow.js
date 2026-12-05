export const meta = {
  name: 'arglasses-plan',
  description: 'Plan one arglasses cycle: three planners with different lenses propose items, a merger picks a disjoint set',
  whenToUse: 'Step 1 of a split cycle (then one item workflow per item, then integrate). args: {cycle, today, max_items, reserved, build_tracks, repo}',
  phases: [
    { title: 'Propose', detail: 'score-gap, build-readiness and AI-realism planners in parallel' },
    { title: 'Merge', detail: 'dedupe, rank, choose a file-disjoint set of items' },
  ],
}

const A = args || {}
const CYCLE = A.cycle
if (CYCLE === undefined) throw new Error('args.cycle is required')
const TODAY = A.today || 'unknown'
const MAX_ITEMS = A.max_items || 6
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const PAD = String(CYCLE).padStart(3, '0')
const RESERVED = ['STATE.md', 'backlog.md']
const RESERVED_PREFIX = ['cycles/', 'eval/', 'build/lofi/safety/', 'build/hifi/safety/', ...(A.reserved || [])]
// tracks that STATE.md "Build status" lists as build-triggered (CYCLE.md, Build readiness): each needs a builder-slot item
const BUILD_TRACKS = A.build_tracks || []

const HEAD = `Read ${ROOT}/cycle/BRIEF.md first and follow it. This is cycle ${CYCLE}; today is ${TODAY}. The repository root is ${REPO}; the program is ${ROOT}.`

const ITEM = {
  type: 'object',
  properties: {
    id: { type: 'string', description: 'short kebab-case id, unique within the cycle' },
    role: { type: 'string', enum: ['researcher', 'designer-lofi', 'designer-hifi', 'engineer', 'analyst', 'builder'] },
    title: { type: 'string' },
    backlog_ids: { type: 'array', items: { type: 'string' } },
    targets: { type: 'array', items: { type: 'string' }, description: 'requirement ids, scorecard gaps or model constants this should move' },
    owned_files: { type: 'array', items: { type: 'string' }, description: 'paths relative to arglasses/ that this item alone may create or modify; a trailing / owns a new directory' },
    read_first: { type: 'array', items: { type: 'string' } },
    scouts: { type: 'array', items: { type: 'string' }, description: '0-4 independent research questions that read-only scouts answer in parallel BEFORE the worker starts (e.g. one per subsystem); each must be answerable from the web or the repo in one session' },
    instructions: { type: 'string', description: 'complete, specific instructions for the worker, who sees only this item and the brief' },
    acceptance: { type: 'string', description: 'concrete and checkable by a skeptical reviewer' },
    expected_effect: { type: 'string', description: 'which score rows move and by roughly how much, or which risk is retired' },
  },
  required: ['id', 'role', 'title', 'owned_files', 'instructions', 'acceptance', 'expected_effect'],
}
const PROPOSALS = {
  type: 'object',
  properties: {
    lens_summary: { type: 'string', description: 'what this lens sees as the state of the program, citing scorecard rows and files' },
    candidates: { type: 'array', items: ITEM },
  },
  required: ['lens_summary', 'candidates'],
}
const PLAN = {
  type: 'object',
  properties: {
    rationale: { type: 'string', description: 'why these items, citing scorecard gap ids, backlog ids and the lenses' },
    items: { type: 'array', items: ITEM },
    deferred: { type: 'array', items: { type: 'string' }, description: 'good candidates not chosen this cycle and why' },
  },
  required: ['rationale', 'items', 'deferred'],
}

const CONTEXT = `Read: ${ROOT}/STATE.md, ${ROOT}/backlog.md (including "In progress (side lane)": never assign those paths), ${ROOT}/eval/scorecard.md (its "Largest weighted gaps" lines are labelled performance or evidence), the most recent ${ROOT}/cycles/cycle-*.md, ${ROOT}/research/INDEX.md, ${ROOT}/requirements/requirements.yaml, ${ROOT}/designs/*/params.yaml, ${ROOT}/designs/*/design.md if present, and ${ROOT}/assistant/sim/model.yaml. If ${ROOT}/cycles/c${PAD}/critique.md (an independent, verified program critique against the user goal), ${ROOT}/cycles/c${PAD}/rule-review.md or ${ROOT}/cycles/c${PAD}/rule-review/*.md (red-team verdicts on proposed rule changes) exist, read them first: its ranked findings carry as much weight as the scorecard gaps, and an adopted rule change becomes an item. List the tree (find ${ROOT} -type f -not -path '*/__pycache__/*' | sort) so you know what exists.
Ownership rules for every candidate: owned_files are exact paths relative to arglasses/ (new or existing; a trailing / owns a new directory). Never STATE.md, backlog.md, cycles/ or eval/ (integrator-only)${A.reserved && A.reserved.length ? `, nor the side-lane paths ${A.reserved.join(', ')}` : ''}. A designer owns its track's designs/<tier>/design.md, params.yaml, bom.csv; an engineer owns specific assistant/ files and their tests; an analyst owns requirements/requirements.yaml or assistant/sim/model.yaml or calc/ files; a researcher owns research/<slug>.md and data/<slug>.yaml; a builder owns build/<track>/... . Data files: an item that needs new data records owns a NEW data file (data/<new-slug>.yaml), never another item's data file.
Size every candidate so one agent can finish it in one session (web research plus file edits). Use scouts (0-4 read-only research questions answered in parallel before the worker starts) when the item needs facts from several independent areas, for example one scout per subsystem of a design.`

phase('Propose')
const LENSES = [
  ['score-gaps', `Your lens: SCORE GAPS. Rank by expected weighted score gain per effort over BOTH tracks. Evidence gaps (target met only on assumptions) are usually cheaper than performance gaps. ASSUMED constants in assistant/sim/model.yaml cap every simulated metric. Read eval/score.py and calc/metrics.py to know exactly how a change moves the score.`],
  ['build-and-risk', `Your lens: PATH TO PHYSICAL HARDWARE AND PROGRAM RISK. The goal is to build real glasses. What blocks a LoFi build someone could order parts for this month, and a HiFi build after it? Which single fact, if wrong, would sink a track (eye-protection fit, display brightness, camera close focus, compute power, a part that cannot be bought)? CYCLE.md "Build readiness": a track whose BOM is orderable (no lint error, no zero-graded or placeholder line, worst case within budget) is build-triggered, and every cycle then holds a builder-slot item for it that lands executable code or CAD source with tests that pass without hardware, owning only build/<track>/ paths.${BUILD_TRACKS.length ? ` Build-triggered this cycle: ${BUILD_TRACKS.join(', ')}; propose the builder-slot item for each.` : ''} Safety invariants (CYCLE.md rule 5) count as risk.`],
  ['ai-realism', `Your lens: DOES THE PROACTIVE AI REALLY CATCH ERRORS? Read requirements/use-cases.md, assistant/engine.py, assistant/sim/*.py and the procedures. Where is the simulator optimistic or blind (error classes the engine cannot see, perception channels with made-up quality, missing procedures, false alarms that would annoy a real technician)? What would make a real-world pilot credible (recorded sessions, a perception bench, authoring real SOPs into task graphs)?`],
]
const proposals = (await parallel(LENSES.map(([key, lens]) => () => agent(`${HEAD}

ROLE: PLANNER (${key}) for cycle ${CYCLE}. Do not modify any file.
${CONTEXT}
${lens}
Propose up to ${MAX_ITEMS} candidate work items from your lens, best first. Make instructions complete and specific (which gap or backlog id, what to find or change, which sources to look for, which numbers must end with {v, src}, which checks to run) and acceptance concrete. Return via StructuredOutput.`,
  { label: `plan:${key}`, phase: 'Propose', schema: PROPOSALS })))).filter(Boolean)
if (!proposals.length) throw new Error('no planner returned proposals')

phase('Merge')
const plan = await agent(`${HEAD}

ROLE: PLAN MERGER for cycle ${CYCLE}. Do not modify any file.
${CONTEXT}
Three planners with different lenses proposed candidates:
${JSON.stringify(proposals.map((p, i) => ({ lens: LENSES[i] ? LENSES[i][0] : String(i), ...p })), null, 1)}

Choose up to ${MAX_ITEMS} items for this cycle. Each item runs as its own workflow at the same time as the others, so:
- owned_files must be disjoint across the chosen items: no file in two items, and no file inside another item's owned directory.
- an item must not depend on another item of this cycle finishing first (it may read files as they are now).
Rank by (expected score gain + risk retired) / effort, and keep the mix balanced across the three lenses unless the scorecard clearly says otherwise. Merge duplicates. Tighten instructions and acceptance where a proposal is vague; keep or add scouts where an item spans several independent areas. List good candidates you did not choose under deferred, with the reason.${BUILD_TRACKS.length ? `
BUILDER SLOT (CYCLE.md "Build readiness"): build-triggered tracks this cycle: ${BUILD_TRACKS.join(', ')}. For each, choose at least one item with role builder whose owned_files all lie under build/<track>/ (never build/<track>/safety/), outside the score-per-effort ranking; an unordered kit is no reason to defer it. It must retire one named STATE.md "Build status -> Not ready" entry with executable code or CAD source plus tests that python3 -m pytest -q collects and that pass without hardware, write no MEASURED: src, and attach nothing to a rated protector unless design.md names the route. Only if every Not-ready entry for the track is marked "needs hardware or people" may you instead write "builder slot waived: <backlog id of the blocking user decision>" in the rationale.` : ''} Return via StructuredOutput.`,
  { label: 'plan:merge', phase: 'Merge', schema: PLAN })
if (!plan || !plan.items || !plan.items.length) throw new Error('merger returned no items')

// disjoint ownership, enforced here rather than trusted
const norm = f => f.replace(/^\.?\/?(arglasses\/)?/, '')
const owned = []
const items = []
const dropped = []
const isSlot = (it) => it.role === 'builder' && BUILD_TRACKS.some(t => (it.owned_files || []).length && (it.owned_files || []).map(norm).every(f => f.startsWith(`build/${t}/`)))
// builder-slot items first, so a file clash cannot drop them
const ordered = [...plan.items.filter(isSlot), ...plan.items.filter(it => !isSlot(it))]
for (const it of ordered) {
  const files = (it.owned_files || []).map(norm)
  const clash = files.filter(f => RESERVED.includes(f) || RESERVED_PREFIX.some(p => f.startsWith(p)) ||
    owned.some(o => o === f || (o.endsWith('/') && f.startsWith(o)) || (f.endsWith('/') && o.startsWith(f))))
  if (clash.length || !files.length) { dropped.push(`${it.id}: owns ${clash.join(', ') || 'nothing'}`); continue }
  owned.push(...files)
  items.push({ ...it, owned_files: files, scouts: (it.scouts || []).slice(0, 4) })
  if (items.length >= MAX_ITEMS) break
}
dropped.forEach(d => log(`dropped ${d} (reserved or taken)`))
for (const t of BUILD_TRACKS) {
  const filled = items.some(it => it.role === 'builder' && it.owned_files.every(f => f.startsWith(`build/${t}/`))) ||
    (A.reserved || []).some(p => norm(p).startsWith(`build/${t}/`)) || /builder slot waived:/.test(plan.rationale || '')
  if (!filled) throw new Error(`no builder-slot item for build-triggered track ${t} (CYCLE.md Build readiness); rerun the merge or write the waiver`)
}
log(`cycle ${CYCLE}: ${items.length} items: ${items.map(i => `${i.id} (${i.role}, ${i.scouts.length} scouts)`).join(', ')}`)

return { cycle: CYCLE, pad: PAD, rationale: plan.rationale, deferred: plan.deferred || [], dropped, items }
