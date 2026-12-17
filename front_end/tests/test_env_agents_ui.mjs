import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {execFileSync} from 'node:child_process';

const catalog = JSON.parse(execFileSync('python3', ['-c', 'import json; from front_end.trading_return import catalog; print(json.dumps(catalog()))'], {encoding:'utf8'}));
let dialog = '';
const context = {
  window:{}, document:{querySelector:() => ({querySelectorAll:() => []})},
  mountOverlay:html => {dialog = html;}, icon:() => '',
};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/time.js', import.meta.url), 'utf8'), context);
const source = fs.readFileSync(new URL('../static/trading-return.js', import.meta.url), 'utf8');
vm.runInContext(source.replace('window.TradingReturn =', `
  window.envAgentTest = {description:environmentDescription, examples:environmentExamples, open:openEvaluatorDialog,
    metrics:experimentDetailMetricMarkup, direction:directionEvaluationMarkup, search:searchEvaluationMarkup, gaps:dataEvaluationMarkup, form:experimentForm, configure(value) {catalog=value;}};
  window.TradingReturn =`), context);
for (const env of catalog.environments) {
  const detail = context.window.envAgentTest.description(env);
  assert.equal((detail.match(/data-env-agent=/g) || []).length, env.id === 'env-v9' ? 4 : env.kind === 'trading' ? 3 : 2);
  assert.ok(detail.includes('题目生成 Agent') && detail.includes('评估 Agent'));
  assert.ok(detail.includes('跨题依赖与结算顺序'));
  const examples = context.window.envAgentTest.examples(env);
  assert.ok(examples.includes('截止时间：{}'));
  assert.ok(examples.includes('截止时间：2026-11-18T14:30:00+08:00'));
  assert.ok(examples.includes('非真实评估结果'));
  if (env.id === 'env-v2') assert.ok(examples.includes('5002776'));
  context.window.envAgentTest.open(env);
  assert.ok(dialog.includes(`ENV SERVER · ${env.agents.length} AGENTS`));
  assert.ok(dialog.includes('data-evaluator-tab="examples"'));
  assert.ok(!dialog.includes('data-evaluator-tab="test"'));
  assert.ok(!dialog.includes('<form') && !dialog.includes('运行 Env'));
  assert.ok(!dialog.includes('env-test'));
  assert.ok(context.window.envAgentTest.description({...env, description:'<script>unsafe</script>'}).includes('&lt;script&gt;unsafe&lt;/script&gt;'));
}
context.window.envAgentTest.configure(catalog);
const experimentForm = context.window.envAgentTest.form();
assert.ok(experimentForm.includes('<option value="env-v3">Env v3</option>'));
assert.ok(experimentForm.includes('<option value="env-v4">Env v4</option>'));
assert.ok(experimentForm.includes('<option value="env-v5">Env v5</option>'));
assert.ok(experimentForm.includes('<option value="env-v7">Env v7</option>'));
assert.ok(experimentForm.includes('<option value="env-v8">Env v8</option>'));
assert.ok(experimentForm.includes('<option value="env-v9">Env v9</option>'));
assert.ok(experimentForm.includes('Env v4 / v5 还要求数据有据可查，未查到则明确未知'));
assert.ok(experimentForm.includes('Env v5 的非指标信息还必须来自新闻或五年内未变化的常识'));
for (const label of ['Backtesting v2', 'Backtesting v3', 'Backtesting v4', 'Backtesting v5']) {
  assert.ok(experimentForm.includes(`<span>${label}</span>`), `Setup exposes ${label}`);
}
assert.ok(!experimentForm.includes('Backtesting v2 · SC'));
assert.ok(!experimentForm.includes('<span>backtestingv3</span>'));
assert.ok(!experimentForm.includes('<span>backtestingv4</span>'));
const v3 = catalog.environments.find(item => item.id === 'env-v3');
assert.deepEqual(v3.output_schema.direction.values, ['long', 'short', 'flat']);
assert.equal(v3.output_schema.buy_long, undefined);
assert.ok(context.window.envAgentTest.description(v3).includes('trading-rules-v0.2.html'));
assert.ok(context.window.envAgentTest.description(v3).includes('记忆泄漏检查 Agent'));
const v4 = catalog.environments.find(item => item.id === 'env-v4');
assert.deepEqual(v4.output_schema, v3.output_schema);
assert.deepEqual(v4.rules, v3.rules);
assert.ok(context.window.envAgentTest.description(v4).includes('没有查到或资料未提供的数据就是不知道'));
assert.ok(context.window.envAgentTest.examples(v4).includes('新闻数据依据约束'));
const v5 = catalog.environments.find(item => item.id === 'env-v5');
assert.deepEqual(v5.output_schema, v4.output_schema);
assert.deepEqual(v5.rules, v4.rules);
assert.ok(context.window.envAgentTest.description(v5).includes('五年内没有发生变化的常识性信息'));
assert.ok(context.window.envAgentTest.examples(v5).includes('非指标信息约束'));
const v7 = catalog.environments.find(item => item.id === 'env-v7');
assert.deepEqual(v7.rules, v5.rules);
assert.deepEqual(v7.output_schema.direction, v5.output_schema.direction);
assert.deepEqual(v7.output_schema.next_day_direction.values, ['up','down','flat']);
assert.ok(context.window.envAgentTest.examples(v7).includes('next_day_direction'));
assert.ok(context.window.envAgentTest.description(v7).includes('每题只计一次'));
const v8 = catalog.environments.find(item => item.id === 'env-v8');
assert.deepEqual(v8.output_schema,v7.output_schema);
assert.deepEqual(v8.rules,v7.rules);
assert.equal(v8.agents.length,3);
assert.ok(context.window.envAgentTest.description(v8).includes('Rubric'));
const v9 = catalog.environments.find(item => item.id === 'env-v9');
assert.deepEqual(v9.output_schema,v8.output_schema);
assert.deepEqual(v9.rules,v8.rules);
assert.equal(v9.agents[3].role,'data_eval');
assert.ok(context.window.envAgentTest.description(v9).includes('Data Eval Agent'));
const metrics = ['AU','WTI'].flatMap(family => ['risk-base','risk-stress','fixed-base','fixed-stress'].map(path => ({
  metric:'trading_environment', environment_id:'env-v3', family, path, count:1, total:1,
  profit:936, final_equity:5000936, total_return_pct:0.01872, max_drawdown_pct:0, max_single_day_loss:0,
  cumulative_fees:24, cumulative_slippage:40, trading_days:1, eligible_for_ranking:false,
})));
const metricHtml = context.window.envAgentTest.metrics({metrics});
const dollarHtml = context.window.envAgentTest.metrics({metrics:[{...metrics[0],currency:'USD'}]});
assert.ok(dollarHtml.includes('净收益 936.00 美元'));
assert.ok(dollarHtml.includes('当前资金 5000936.00 美元'));
const v2DollarHtml = context.window.envAgentTest.metrics({metrics:[{...metrics[0], environment_id:'env-v2', currency:'USD'}]});
assert.ok(v2DollarHtml.includes('收益 936.00 美元') && v2DollarHtml.includes('当前资金 5000936.00 美元'));
assert.equal((metricHtml.match(/data-v3-ledger=/g) || []).length, 8);
assert.equal((context.window.envAgentTest.metrics({metrics:metrics.map(row => ({...row,environment_id:'env-v4'}))}).match(/data-v3-ledger=/g) || []).length, 8);
assert.equal((context.window.envAgentTest.metrics({metrics:metrics.map(row => ({...row,environment_id:'env-v5'}))}).match(/data-v3-ledger=/g) || []).length, 8);
const forecast = {metric:'next_day_direction',environment_id:'env-v7',scope:'family',family:'WTI',correct:1,count:2,total:3,failed:0,pending:1};
const v7Metrics = context.window.envAgentTest.metrics({metrics:[...metrics.map(row => ({...row,environment_id:'env-v7'})),forecast,{...forecast,scope:'overall',family:'ALL'}]});
assert.equal((v7Metrics.match(/data-v3-ledger=/g) || []).length, 8);
assert.equal((v7Metrics.match(/data-next-day-direction-summary/g) || []).length, 1);
assert.ok(v7Metrics.includes('次日涨跌方向准确率 50.00%'));
assert.ok(v7Metrics.includes('正确 1 / 已评估 2 · 总题数 3'));
assert.ok(!v7Metrics.includes('总题数 6'),'Overall summary must not count family + overall rows twice');
const searchMetric={metric:'search_rubric',environment_id:'env-v8',scope:'overall',family:'ALL',search_score:72.5,count:2,total:3,failed:0,unavailable:1,pending:0,coverage:2/3};
const v8Metrics=context.window.envAgentTest.metrics({metrics:[...metrics.map(row=>({...row,environment_id:'env-v8'})),{...forecast,environment_id:'env-v8'},searchMetric]});
assert.equal((v8Metrics.match(/data-v3-ledger=/g)||[]).length,8);
assert.ok(v8Metrics.includes('次日涨跌方向准确率 50.00%'));
assert.ok(v8Metrics.includes('搜索 Rubric 均分 72.50 / 100'));
assert.ok(v8Metrics.includes('无法评分 1'));
assert.ok(!v8Metrics.includes('每题平均数据缺口'));
const dataMetric = {metric:'data_gap', environment_id:'env-v9', scope:'overall', average_gap_count:0.5,
  count:2, total:3, failed:1, summary:'库存数据：缺少1次<script>'};
const v9Metrics = context.window.envAgentTest.metrics({metrics:[...metrics.map(row=>({...row,environment_id:'env-v9'})),forecast,searchMetric,dataMetric]});
assert.equal((v9Metrics.match(/data-v3-ledger=/g)||[]).length,8);
assert.ok(v9Metrics.includes('搜索 Rubric 均分') && v9Metrics.includes('次日涨跌方向准确率'));
assert.ok(v9Metrics.includes('每题平均数据缺口 0.50 项') && v9Metrics.includes('库存数据：缺少1次&lt;script&gt;'));
assert.ok(context.window.envAgentTest.metrics({metrics:[{...dataMetric,average_gap_count:null}]}).includes('每题平均数据缺口 —'));
const comment = context.window.envAgentTest.gaps({comment:'数据缺口 1 项，缺口数据：库存。',data_evaluation:{status:'graded',
  gaps:[{name:'库存', strategy_quote:'<script>', intent_quote:'oil stocks', time_basis:'历史周报', reason:'无返回'}]}});
assert.ok(comment.includes('数据缺口 1 项') && comment.includes('oil stocks') && comment.includes('历史周报'));
assert.ok(comment.includes('&lt;script&gt;') && !comment.includes('<script>'));
assert.equal(context.window.envAgentTest.gaps({}), '');
assert.ok(context.window.envAgentTest.search({search_evaluation:{status:'graded',score:0,items:[]}}).includes('0 / 100'));
assert.ok(context.window.envAgentTest.search({search_evaluation:{status:'not_applicable',score:null,reason:'no_matching_current_search_rubric'}}).includes('未评分'));
assert.ok(context.window.envAgentTest.search({search_evaluation:{status:'failed',score:null,message:'<script>unsafe</script>'}}).includes('&lt;script&gt;unsafe&lt;/script&gt;'));
assert.ok(context.window.envAgentTest.metrics({metrics:[{...forecast,count:0,correct:0}]}).includes('次日涨跌方向准确率 —'));
const gradeHtml = context.window.envAgentTest.direction({direction_evaluation:{status:'graded',predicted:'up',actual:'up',correct:true,current_close:500,target_close:501}});
assert.ok(gradeHtml.includes('模型预测：上涨') && gradeHtml.includes('预测正确'));
assert.ok(gradeHtml.includes('当前收盘 500') && gradeHtml.includes('次日收盘 501'));
assert.ok(context.window.envAgentTest.direction({direction_evaluation:{status:'pending',predicted:'down'}}).includes('尚未评估'));
assert.ok(metricHtml.includes('AU · 固定一手 · 压力滑点') && metricHtml.includes('WTI · 标准风险仓位 · 基准滑点'));
const pendingHtml = context.window.envAgentTest.metrics({metrics:[{...metrics[0], count:0}]});
assert.ok(pendingHtml.includes('等待行情或结算参数，不计净收益') && !pendingHtml.includes('净收益 936'));
console.log(JSON.stringify({two_agents:'passed', dependency_details:'passed', generated_examples:'passed', no_env_test_ui:'passed', html_escaping:'passed'}));
