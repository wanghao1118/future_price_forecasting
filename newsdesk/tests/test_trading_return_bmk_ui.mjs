import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const context = {window: {}, document: {}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/time.js', import.meta.url), 'utf8'), context);
const source = fs.readFileSync(new URL('../static/trading-return.js', import.meta.url), 'utf8');
vm.runInContext(source.replace('window.TradingReturn =', `
render = () => {};
window.bmkTest = {card:bmkQuestionCard, load:loadBmk,
  page() {const target={innerHTML:'',querySelector:()=>null,querySelectorAll:()=>[]}; renderBmkPage(target); return target.innerHTML;},
  configure(api, mode) {options={api}; active=true; currentSubsection=mode.startsWith('backtestingv') ? 'bmk-' + mode : mode === 'live' ? 'bmk-live' : mode === 'sc-v2' ? 'bmk-backtesting-v2' : 'bmk-backtesting';}
};
window.TradingReturn =`), context);
const test = context.window.bmkTest;
const fixture = {
  case_id: 'sc-template', family: 'SC', contract_code: 'SC0', input_date: '2026-11-03', target_date: '2026-11-04',
  question: '今日行情：SC0 开盘 498、最高 505、最低 497、收盘 500。\n截止时间：{}\n补充信息：{}\n要求输出：{}',
  answer: '次日行情：SC0 最高 519、最低 508、收盘 515。', actual: {direction:'up', high:519, low:508, close:515},
};
for (const mode of ['backtest', 'live', 'sc-v2', 'backtestingv3', 'backtestingv4', 'backtestingv5', 'backtestingv6']) {
  const requests = [];
  test.configure(async path => {
    requests.push(path);
    return path.includes('/bmk/questions') ? {items:[fixture]} : {total_questions:1};
  }, mode);
  await test.load();
  const page = test.page();
  const marketName = {backtest:'NYMEX 原油', 'sc-v2':'上海原油', backtestingv3:'ICE 原油', backtestingv4:'上海原油', backtestingv5:'上海黄金',backtestingv6:'CME / COMEX 黄金'}[mode];
  if (marketName) assert.ok(page.includes(marketName), 'BMK shows its actual exchange and market');
  assert.ok(requests.includes(`/api/trading-return/bmk/questions?mode=${mode.startsWith('backtestingv') ? 'backtest&bmk=' + mode : mode === 'sc-v2' ? 'backtest&bmk=backtesting-v2' : mode === 'backtest' ? 'backtest&bmk=backtesting-v1' : mode}`), 'BMK reads the dedicated template API');
  const html = test.card(fixture);
  assert.ok(html.includes(fixture.question));
  assert.ok(html.includes(`<p>${fixture.answer}</p>`));
  assert.ok(!html.includes('<small>方向</small>'), 'The former score grid is replaced by next-day market text');
  assert.equal((html.match(/截止时间：\{\}/g) || []).length, 1);
  assert.equal((html.match(/补充信息：\{\}/g) || []).length, 1);
  assert.equal((html.match(/要求输出：\{\}/g) || []).length, 1);
  assert.ok(test.card({...fixture, answer:'次日行情：<script>unsafe</script>'}).includes('&lt;script&gt;unsafe&lt;/script&gt;'));
}
console.log(JSON.stringify({backtest_template:'passed', live_template:'passed', empty_env_slots:'preserved', next_day_answer:'passed', read_only_template_api:'passed', html_escaping:'passed'}));
