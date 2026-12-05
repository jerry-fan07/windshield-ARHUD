export const meta = {
  name: 'arglasses-rule-review',
  description: 'Red-team proposed rule or requirement changes: two adversarial lenses per proposal, then a judge writes a verdict file',
  whenToUse: 'Before a planner adopts rule changes (CYCLE.md Rule 3). args: {ids: ["P1",...], source: "cycles/c003/critique.md", out_dir: "cycles/c003/rule-review", today, repo}. Run several at once with disjoint ids.',
  phases: [
    { title: 'Challenge', detail: 'gaming/integrity and goal-fidelity reviewers per proposal, in parallel' },
    { title: 'Judge', detail: 'one judge per proposal: adopt, modify or reject, with exact wording and the before/after it needs' },
  ],
}

const A = args || {}
const IDS = A.ids || []
if (!IDS.length) throw new Error('args.ids is required')
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const SRC = A.source || 'cycles/c003/critique.md'
const OUT = A.out_dir || 'cycles/c003/rule-review'
const TODAY = A.today || 'unknown'
const HEAD = `Read ${ROOT}/cycle/BRIEF.md first and follow it. Today is ${TODAY}. The program is ${ROOT}; read ${ROOT}/README.md and ${ROOT}/CYCLE.md (Rule 3: rule changes need a red-team review before adoption). The proposal you review is in ${ROOT}/${SRC}, section "Proposed new requirements or rule changes", and the finding it comes from is in that file's ranked table. Read requirements/requirements.yaml, eval/score.py, calc/sources.py, calc/metrics.py and whatever else the proposal touches. Run the scorer only in a private directory (export ARGLASSES_OUT=$(mktemp -d)); never write into eval/. At most 4 web searches.`
const REV = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['adopt', 'modify', 'reject'] },
    problems: { type: 'array', items: { type: 'object', properties: {
      problem: { type: 'string' }, severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
      evidence: { type: 'string', description: 'file:line, command and output, or URL' } }, required: ['problem', 'severity', 'evidence'] } },
    better_wording: { type: 'string', description: 'the rule text you would adopt instead, or "" if rejecting' },
    expected_effect: { type: 'string', description: 'score / evidence / behaviour change for both tiers, measured in a private run where possible' },
  },
  required: ['verdict', 'problems', 'better_wording', 'expected_effect'],
}
const LENSES = [
  ['integrity', 'GAMING AND INTEGRITY. Assume a future agent wants the highest score with the least real progress. How would it exploit the proposed rule as written? Does the rule close the loophole it targets without opening another? Is any number in it sourced, or honestly marked ASSUMED with what would replace it? Does it double-count with an existing rule? Prove exploits with a private scorer run where you can.'],
  ['goal', 'GOAL FIDELITY AND COST. Does the rule move the program toward physical glasses that help a wet-lab or hangar worker and catch errors before they become irreversible? Could it stall progress (unmeetable gate, measurement nobody can do yet, a target the pilot cannot verify), punish honest work, or shift effort to paperwork? What does it cost to implement (files, tests, re-scoring) and who owns it under CYCLE.md disjoint ownership?'],
]
const VERD = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    decision: { type: 'string', enum: ['adopt', 'adopt-modified', 'reject', 'defer'] },
    rule_text: { type: 'string', description: 'exact text to adopt (empty if reject/defer)' },
    owner_item: { type: 'string', description: 'the cycle item that implements it: role, owned files, acceptance (tests and before/after for both tiers)' },
    rationale: { type: 'string' },
    file: { type: 'string' },
  },
  required: ['id', 'decision', 'rule_text', 'owner_item', 'rationale', 'file'],
}

const results = await pipeline(IDS,
  (id) => parallel(LENSES.map(([k, lens]) => () => agent(`${HEAD}\n\nROLE: RED-TEAM REVIEWER (${k}) of proposal ${id}. STRICTLY READ-ONLY in the repository.\nLENS: ${lens}\nReturn via StructuredOutput.`, { label: `${k}:${id}`, phase: 'Challenge', schema: REV }))),
  (revs, id) => agent(`${HEAD}\n\nROLE: JUDGE of proposal ${id}. You may create exactly one file, ${ROOT}/${OUT}/${id}.md (mkdir -p ${ROOT}/${OUT}); edit nothing else.\nTwo independent red-team reviews:\n${JSON.stringify(revs.filter(Boolean), null, 1)}\nRe-check every blocker and major problem yourself before you rely on it. Decide adopt, adopt-modified, reject or defer. If adopting, give the exact rule text (tight, checkable, with sources or ASSUMED tags for any number) and the cycle item that implements it (role, owned files, acceptance with tests and before/after for both tiers). Write ${OUT}/${id}.md with: decision, rule text, owner item, the reviewers' problems and how the text answers each, and what was rejected and why. Under 80 lines. Return via StructuredOutput (file = the path you wrote).`, { label: `judge:${id}`, phase: 'Judge', schema: VERD }),
)
return results.filter(Boolean)
