import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

let dialog = '';
const context = {window:{}, document:{querySelector:() => null},
  mountOverlay:html => {dialog = html;}, icon:() => '', closeOverlay:() => {}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/time.js', import.meta.url), 'utf8'), context);
const source = fs.readFileSync(new URL('../static/trading-return.js', import.meta.url), 'utf8');
vm.runInContext(source.replace('window.TradingReturn =', `
  window.leakageTest = {markup:memoryLeakageMarkup, open:openExperimentCase,
    configure(api) {options = {api};}};
  window.TradingReturn =`), context);
const helper = context.window.leakageTest;
const trace = {case_id:'example-case', trading_environment_id:'env-v3',
  public_analysis:{analysis_document:'公开分析'}, conversation:[], final_answer:{buy_long:1},
  memory_leakage_check:{status:'completed', model:'gpt-6.1-sol', news_count:2,
    result:{'example-case':[{'EIA 库存下降 420 万桶':4},{'<script>bad</script>':2}]}}};
const html = helper.markup(trace);
assert.ok(html.includes('记忆泄漏检查 Agent') && html.includes('4 / 5') && html.includes('2 / 5'));
assert.ok(html.includes('EIA 库存下降 420 万桶') && html.includes('查看保存的 JSON'));
assert.ok(html.includes('检查模型 · gpt-6.1-sol') && html.includes('核对新闻 · 2 条'));
assert.ok(html.includes('&lt;script&gt;bad&lt;/script&gt;') && !html.includes('<script>bad</script>'));
assert.ok(html.includes('不代表已证实记忆泄漏'));
const clean = helper.markup({...trace, memory_leakage_check:{status:'completed', result:{'example-case':[]}}});
assert.ok(clean.includes('未发现无来源的具体数据。'));
for (const status of ['failed','not_available','not_checked','running']) {
  const pending = helper.markup({...trace, memory_leakage_check:{status, message:'尚无检查结论', result:{'example-case':[]}}});
  assert.ok(pending.includes('尚无检查结论'));
  assert.ok(!pending.includes('未发现无来源的具体数据。'));
  assert.ok(pending.includes('空数组不作结论'));
}
assert.ok(helper.markup({case_id:'old', trading_environment_id:'env-v3'}).includes('尚未检查'));
assert.ok(helper.markup({case_id:'old', trading_environment_id:'env-v2'}).includes('尚未检查'));
assert.equal(helper.markup({case_id:'old', trading_environment_id:'env-v1'}), '');
assert.ok(helper.markup({...trace, trading_environment_id:'future-agent-env'}).includes('4 / 5'));
let requests = 0;
helper.configure(async path => { requests++; assert.ok(path.endsWith('/cases/example-case/trace')); return trace; });
await helper.open('run-fixture','example-case');
assert.equal(requests, 1);
assert.ok(dialog.includes('模型输入') && dialog.includes('公开分析过程') && dialog.includes('最终输出'));
assert.ok(dialog.includes('memory-leakage-check') && dialog.includes('EIA 库存下降 420 万桶'));
console.log(JSON.stringify({full_case_record:'passed', per_finding_scores:'passed', failed_not_clean:'passed', absent_not_clean:'passed', exact_json:'passed', escaping:'passed', non_v3_with_agent:'passed'}));
