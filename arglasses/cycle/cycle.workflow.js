export const meta = {
  name: 'arglasses-cycle',
  description: 'One arglasses improvement cycle in a single call: plan, every item (scouts, worker, 3-lens red team, fixer), integrate and audit',
  whenToUse: 'Unattended runs. For more agents at once, run the split form instead (see CYCLE.md): plan.workflow.js, then one item.workflow.js per item concurrently, then integrate.workflow.js. args: {cycle, today, max_items, reserved, build_tracks, repo}',
  phases: [
    { title: 'Plan', detail: 'plan.workflow.js' },
    { title: 'Items', detail: 'item.workflow.js per item (shares this run\'s concurrency cap)' },
    { title: 'Integrate', detail: 'integrate.workflow.js' },
  ],
}

const A = args || {}
if (A.cycle === undefined) throw new Error('args.cycle is required')
const REPO = A.repo || '/home/user/windshield-ARHUD'
const DIR = `${REPO}/arglasses/cycle`
const base = { cycle: A.cycle, today: A.today, repo: REPO }

phase('Plan')
const plan = await workflow({ scriptPath: `${DIR}/plan.workflow.js` }, { ...base, max_items: A.max_items || 4, reserved: A.reserved || [], build_tracks: A.build_tracks || [] })

phase('Items')
const results = (await parallel(plan.items.map(item => () =>
  workflow({ scriptPath: `${DIR}/item.workflow.js` }, { ...base, item })))).filter(Boolean)
log(`${results.length}/${plan.items.length} items finished`)

phase('Integrate')
const out = await workflow({ scriptPath: `${DIR}/integrate.workflow.js` }, { ...base, rationale: plan.rationale, deferred: plan.deferred, results, side_lanes: A.side_lanes || [] })

return { cycle: A.cycle, plan: { rationale: plan.rationale, items: plan.items.map(i => ({ id: i.id, role: i.role, title: i.title })) }, results, integ: out.integ, audit: out.audit }
