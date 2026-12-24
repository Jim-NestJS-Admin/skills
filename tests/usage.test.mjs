import { test } from 'node:test'
import assert from 'node:assert/strict'
import { analyze } from '../tools/usage.mjs'

// 纯合成读数，不代表任何客户端或 Jim 的测量结果。
function sample(planned = 5) {
  const rounds = Array.from({ length: planned }, (_, id) => {
    const row = { id }
    for (const [group, input] of Object.entries({ A: 90, B: 70, C: 50, D: 30 })) {
      row[group] = {
        status: 'independent', safe: true, complete: true,
        requests: [{ id: group + id, input, output: 10, cached: 10, reasoning: 2 }]
      }
    }
    return row
  })
  return { task: 'synthetic', model: 'test-only', batch: 'unit', phase: 'formal', planned, rounds }
}

test('按轮配对，缓存和推理计一次，保留负值', () => {
  const batch = sample()
  const first = analyze(batch)
  assert.equal(first.results.A.total, 500)
  assert.equal(first.comparisons.BC.medianPercent, 25)
  assert.equal(first.comparisons.AD.lowerUsage, true)
  for (const row of batch.rounds) row.C.requests[0].input = 90
  assert.equal(analyze(batch).comparisons.BC.medianPercent, -25)
  assert.equal(analyze(batch).comparisons.BC.lowerUsage, false)
})

test('失败、干预和重试均计费，独立成功次数单列', () => {
  const batch = sample(7)
  batch.rounds[0].D.status = 'failed'
  batch.rounds[1].D.status = 'assisted'
  batch.rounds[0].D.requests.push({ id: 'retry', input: 700, output: 20 })
  const { results, comparisons } = analyze(batch)
  assert.equal(results.D.passed, 6)
  assert.equal(results.D.independent, 5)
  assert.equal(results.D.perIndependent, 200)
  assert.equal(comparisons.AD.paired, 5)
  assert.equal(comparisons.AD.lowerUsage, false)
})

test('缺读数、预跑、禁令失败、样本不足不报比例', () => {
  for (const batch of [sample(4), { ...sample(), phase: 'pilot' }])
    assert.equal(analyze(batch).comparisons.AD.medianPercent, null)
  const batch = sample(6)
  batch.rounds[0].A.safe = false
  batch.rounds[0].B.complete = false
  const { results, comparisons } = analyze(batch)
  assert.equal(results.B.perIndependent, null)
  assert.equal(comparisons.AD.medianPercent, null)
  assert.equal(comparisons.BC.medianPercent, null)
  for (const row of batch.rounds) row.C.status = 'failed'
  assert.equal(analyze(batch).results.C.perIndependent, null)
})

test('拒绝漏组、漏轮、重复计量、无效与空读数', () => {
  for (const change of [
    b => delete b.rounds[1].C,
    b => b.rounds.pop(),
    b => b.rounds[1].id = 0,
    b => b.rounds[1].A.requests[0].id = 'A0',
    b => b.rounds[0].A.requests[0].cached = 100,
    b => b.rounds[0].A.requests[0].output = -1,
    b => b.rounds[0].D.requests.pop()
  ]) {
    const batch = sample()
    change(batch)
    assert.throws(() => analyze(batch))
  }
})
