export const meta = {
  name: 'arglasses-verify',
  description: 'Verify the UNVERIFIED and recalled values of one research note and its data file against primary sources, then audit the changes',
  whenToUse: 'Side lane: one run per research slug, several at once. args: {slug, today, focus, repo}',
  phases: [
    { title: 'Verify', detail: 'two verifiers split the note: records cited by designs/requirements first' },
    { title: 'Audit', detail: 'an independent checker re-opens a sample of the changed sources and reverts wrong edits' },
  ],
}

const A = args || {}
const SLUG = A.slug
if (!SLUG) throw new Error('args.slug is required')
const TODAY = A.today || 'unknown'
const REPO = A.repo || '/home/user/windshield-ARHUD'
const ROOT = `${REPO}/arglasses`
const NOTE = `research/${SLUG}.md`
const DATA = `data/${SLUG}.yaml`
const HEAD = `Read ${ROOT}/cycle/BRIEF.md first and follow it (especially the web-search ration and the list of hosts curl can reach). Today is ${TODAY}. The program is ${ROOT}.`

const VER = {
  type: 'object',
  properties: {
    checked: { type: 'array', items: { type: 'object', properties: {
      where: { type: 'string', description: 'record id + spec key, or note section/row' },
      before: { type: 'string' }, after: { type: 'string' },
      outcome: { type: 'string', enum: ['confirmed', 'corrected', 'not_found', 'unreachable'] },
      source: { type: 'string', description: 'URL actually read, with page/table/section' } }, required: ['where', 'outcome', 'source'] } },
    searches_used: { type: 'integer' },
    hosts_wanted: { type: 'array', items: { type: 'string' }, description: 'refused hosts that would have verified something, with what' },
    notes: { type: 'string' },
  },
  required: ['checked', 'searches_used', 'hosts_wanted', 'notes'],
}
const AUD = {
  type: 'object',
  properties: {
    sampled: { type: 'integer' },
    upheld: { type: 'integer' },
    reverted_or_fixed: { type: 'array', items: { type: 'string' } },
    lint_ok: { type: 'boolean' },
    summary: { type: 'string' },
  },
  required: ['sampled', 'upheld', 'reverted_or_fixed', 'lint_ok', 'summary'],
}

const HALVES = [
  ['A', `Take the FIRST half of the work: every value in ${DATA} and ${NOTE} that is cited anywhere in designs/*/params.yaml, designs/*/bom.csv, requirements/requirements.yaml or assistant/sim/model.yaml (grep for "${SLUG}"), then the records in the first half of ${DATA} by order.`],
  ['B', `Take the SECOND half: the records in the second half of ${DATA} by order, then the note's findings tables that have no data record. Skip anything cited by designs/requirements/sim model (verifier A does those).`],
]
const focus = A.focus ? `\nExtra focus for this note: ${A.focus}` : ''

phase('Verify')
const ver = await parallel(HALVES.map(([k, part]) => () => agent(`${HEAD}

ROLE: VERIFIER ${k} for research note ${NOTE} and data file ${DATA}. You may edit ONLY these two files, and only the values, src/tag fields and source lists you verify; verifier ${k === 'A' ? 'B' : 'A'} edits the same files at the same time, so make small, targeted edits (Edit tool, exact old/new strings), never rewrite either file wholesale, and re-read a passage right before you edit it.
The note and records were written in a session whose web search was exhausted: many values are recalled from memory and tagged UNVERIFIED (or marked "rec", "recalled", "M"). Your job is to check them against primary sources.
${part}${focus}
For each value: find the primary source (paper, standard, regulation, datasheet, vendor page). Use at most 10 web searches in total, only to locate where a fact lives; then read it with curl on an allowed host (pdftotext for PDFs; api.crossref.org/works/<doi> to confirm a citation's title, authors, year and venue). Then:
- confirmed: put the exact URL (deep link, page or table if possible) in src, and drop UNVERIFIED;
- corrected: change the value to what the source says, cite it, and keep a short "was X (recalled)" note in the record's notes;
- not_found / unreachable: keep UNVERIFIED and append to the src why (for example "host refused: www.example.org").
Never upgrade a value without having read the source yourself. Keep record ids stable. Validate the YAML after every few edits: python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" ${ROOT}/${DATA}. At the end run cd ${ROOT} && python3 -m calc.sources (fix errors in your two files). Return via StructuredOutput.`,
  { label: `verify:${SLUG}:${k}`, phase: 'Verify', schema: VER, agentType: 'general-purpose' })))
const checked = ver.filter(Boolean).flatMap(v => v.checked || [])
log(`${SLUG}: ${checked.length} values checked: ${['confirmed', 'corrected', 'not_found', 'unreachable'].map(o => `${checked.filter(c => c.outcome === o).length} ${o}`).join(', ')}`)

phase('Audit')
const audit = await agent(`${HEAD}

ROLE: VERIFICATION AUDITOR for ${NOTE} and ${DATA}. You may edit only those two files. Be skeptical.
Two verifiers report these checks:
${JSON.stringify(checked, null, 1)}
1. Pick a sample of at least 10 "confirmed" or "corrected" checks (all of them if fewer), favouring values that designs or requirements cite (grep for "${SLUG}" in designs/, requirements/, assistant/sim/model.yaml). Re-open each source yourself (curl on an allowed host; at most 6 web searches) and check the value, unit and product/variant match exactly.
2. Revert or fix any wrong edit (restore UNVERIFIED with the reason if the source does not say it).
3. Append a section "## Verification log (${TODAY})" at the end of ${NOTE}: counts by outcome, the sample you audited and its result, the hosts the verifiers wanted (${JSON.stringify(ver.filter(Boolean).flatMap(v => v.hosts_wanted || []))}), and what remains UNVERIFIED.
4. Validate the YAML and run cd ${ROOT} && python3 -m calc.sources and python3 -m pytest -q eval (report lint_ok).
Return via StructuredOutput.`,
  { label: `audit:${SLUG}`, phase: 'Audit', schema: AUD, agentType: 'general-purpose' })

return { slug: SLUG, counts: ['confirmed', 'corrected', 'not_found', 'unreachable'].reduce((o, k) => ({ ...o, [k]: checked.filter(c => c.outcome === k).length }), {}), searches: ver.filter(Boolean).reduce((n, v) => n + (v.searches_used || 0), 0), hosts_wanted: ver.filter(Boolean).flatMap(v => v.hosts_wanted || []), audit }
