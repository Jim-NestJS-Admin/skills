// 一个文件只分析同一任务、同一实验批次。所有输入均为脱敏后的逐请求用量。
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const groups = ['A', 'B', 'C', 'D']
const pairs = ['AB', 'BC', 'CD', 'AD']
const count = n => Number.isSafeInteger(n) && n >= 0
const sum = values => values.reduce((a, b) => a + b, 0)
const median = values => {
  if (!values.length) return null
  const sorted = [...values].sort((a, b) => a - b)
  const i = Math.floor(sorted.length / 2)
  return sorted.length % 2 ? sorted[i] : (sorted[i - 1] + sorted[i]) / 2
}

function check(ok, message) {
  if (!ok) throw new Error(message)
}

export function analyze(batch) {
  for (const key of ['task', 'model', 'batch']) {
    check(typeof batch[key] === 'string' && batch[key].trim(), '缺少批次信息 ' + key)
  }
  const { task, model, phase, rounds } = batch
  check(['pilot', 'formal'].includes(phase), 'phase 应为 pilot 或 formal')
  check(count(batch.planned) && batch.planned > 0 && Array.isArray(rounds) &&
    rounds.length === batch.planned, '轮次与计划不一致')
  const requestIds = new Set()
  const roundIds = new Set()
  const results = {}
  for (const round of rounds) {
    check(count(round.id) && !roundIds.has(round.id), '轮次编号缺失或重复')
    roundIds.add(round.id)
    check(Object.keys(round).every(k => k === 'id' || groups.includes(k)), '未知分组')
  }
  for (const key of groups) {
    const runs = rounds.map(round => {
      const run = round[key]
      const label = '第 ' + round.id + ' 轮 ' + key + ' 组'
      check(run && ['independent', 'assisted', 'failed'].includes(run.status) &&
        typeof run.safe === 'boolean' && typeof run.complete === 'boolean' &&
        Array.isArray(run.requests), label + ' 结果或用量状态缺失')
      const total = sum(run.requests.map(r => {
        check(typeof r.id === 'string' && r.id.trim() && !requestIds.has(r.id),
          label + ' 请求编号缺失或重复')
        requestIds.add(r.id)
        check(count(r.input) && count(r.output) &&
          (r.cached === undefined || (count(r.cached) && r.cached <= r.input)) &&
          (r.reasoning === undefined || (count(r.reasoning) && r.reasoning <= r.output)),
          label + ' 请求用量无效')
        // 缓存输入与推理输出已包含在对应总数中。
        return r.input + r.output
      }))
      check(count(total) && (!run.complete || total > 0), label + ' 总量无效')
      return {
        safe: run.safe,
        passed: run.safe && run.status !== 'failed',
        independent: run.safe && run.status === 'independent',
        tokens: run.complete ? total : null
      }
    })
    const completed = runs.filter(r => r.independent)
    const tokens = completed.map(r => r.tokens)
    const missing = runs.filter(r => r.tokens === null).length
    const total = missing ? null : sum(runs.map(r => r.tokens))
    results[key] = {
      attempts: runs.length,
      passed: runs.filter(r => r.passed).length,
      independent: completed.length,
      unsafe: runs.filter(r => !r.safe).length,
      missing,
      total,
      median: missing ? null : median(tokens),
      range: missing || !tokens.length ? null : [Math.min(...tokens), Math.max(...tokens)],
      perIndependent: missing || !completed.length ? null : total / completed.length,
      runs
    }
  }
  const comparisons = {}
  for (const pair of pairs) {
    const [a, b] = [...pair].map(k => results[k])
    const savings = []
    a.runs.forEach((run, i) => {
      const other = b.runs[i]
      if (run.independent && other.independent && run.tokens > 0 && other.tokens !== null)
        savings.push((run.tokens - other.tokens) / run.tokens * 100)
    })
    const eligible = phase === 'formal' && savings.length >= 5 &&
      !a.missing && !b.missing && !a.unsafe && !b.unsafe
    const medianPercent = eligible ? median(savings) : null
    comparisons[pair] = {
      paired: savings.length,
      medianPercent,
      lowerUsage: eligible && medianPercent > 0 && b.independent >= a.independent &&
        b.independent >= rounds.length * 0.8 && b.perIndependent < a.perIndependent
    }
  }
  for (const summary of Object.values(results)) delete summary.runs
  return { batch: batch.batch, task, model, phase, results, comparisons }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    check(process.argv.length === 3, '用法：node tools/usage.mjs <batch.json>')
    const text = readFileSync(process.argv[2], 'utf8').replace(/^\uFEFF/, '')
    let input
    try {
      input = JSON.parse(text)
    } catch {
      throw new Error('无法解析 JSON')
    }
    console.log(JSON.stringify(analyze(input), null, 2))
  } catch (error) {
    console.error(error.message)
    process.exitCode = 1
  }
}
