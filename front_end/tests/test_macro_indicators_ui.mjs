import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const context = {window:{}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/macro-indicators.js',import.meta.url),'utf8'),context);
const bars = [
  {date:'2026-10-29',open:100,high:104,low:99,close:102,prev_close:100},
  {date:'2026-10-30',open:102,high:106,low:101,close:105,prev_close:102},
  {date:'2026-11-02',open:105,high:108,low:104,close:107,prev_close:105},
];
const original = JSON.stringify(bars);
const monthly = context.window.MacroIndicators.aggregate(bars,'month');
assert.equal(monthly.length,2);
assert.equal(monthly[0].open,100);
assert.equal(monthly[0].high,106);
assert.equal(monthly[0].close,105);
assert.equal(monthly[0].prev_close,100);
assert.equal(monthly[0].change,5);
assert.equal(context.window.MacroIndicators.aggregate(bars,'week').length,2);
assert.equal(JSON.stringify(bars),original,'Grouping cannot alter stored daily observations');
const yields=[{date:'2026-10-29',close:-.01,prev_close:null},
  {date:'2026-10-30',close:0,prev_close:-.01},
  {date:'2026-11-02',close:.01,prev_close:0}];
const yieldMonthly=context.window.MacroIndicators.aggregate(yields,'month','yield');
assert.equal(yieldMonthly[1].prev_close,0);
assert.equal(yieldMonthly[1].change_bp,1,'A 0.01 percentage-point yield change is one basis point');
assert.equal(yieldMonthly[1].change_pct,null);
assert.equal('open' in yieldMonthly[1],false);
const premiumMonthly=context.window.MacroIndicators.aggregate([
  {date:'2026-10-30',close:-2,prev_close:-3},
  {date:'2026-11-02',close:1,prev_close:-2},
  {date:'2026-11-03',close:2,prev_close:1},
],'month','premium');
assert.equal(premiumMonthly[1].change,4);
assert.equal(premiumMonthly[1].change_pct,null);
assert.equal('high' in premiumMonthly[1],false);
const holdingMonthly=context.window.MacroIndicators.aggregate([
  {date:'2026-11-02',close:100,prev_close:99},
  {date:'2026-11-03',close:101,prev_close:100},
],'month','holding');
assert.ok(Math.abs(holdingMonthly[0].change_pct-(101/99-1)*100)<1e-10);
const signedIndex=context.window.MacroIndicators.aggregate([
  {date:'2026-11-02',close:-1,prev_close:-2},
  {date:'2026-11-03',close:0,prev_close:-1},
],'month','value');
assert.equal(signedIndex[0].change,2);
assert.equal(signedIndex[0].change_pct,null);

const html = fs.readFileSync(new URL('../static/index.html',import.meta.url),'utf8');
assert.ok(html.includes('id="indicator-nav"'));
assert.ok(html.includes('id="indicator-workspace"'));
assert.ok(html.includes('data-indicator="dxy"'));
assert.ok(html.includes('data-indicator="us10y_real"'));
assert.ok(html.includes('data-indicator="us10y"'));
assert.ok(html.includes('data-indicator="g8"'));
for (const id of ['acm_tp10','us30y','breakeven10y','gpr','ofr_fsi','vix','spdr']) {
  assert.ok(html.includes(`data-indicator="${id}"`));
  assert.ok(context.window.MacroIndicators.definitions[id]);
}
for (const id of ['cn_gold_reserves','us_epu','cn_house_yoy','usd_reserve_share','gold_reserve_share','marshall_k','gold_physical_ratio']) {
  assert.ok(html.includes(`data-indicator="${id}"`));
  assert.ok(['monthly','quarterly'].includes(context.window.MacroIndicators.definitions[id].frequency));
}
for (const id of ['sofr_iorb','gvz','cftc_gold_net','comex_gold_stock','shfe_au_warrant','comex_basis','fed_cycle','fed_total_assets','gold_ratios','economic_calendar']) {
  assert.ok(html.includes(`data-indicator="${id}"`));
  assert.ok(context.window.MacroIndicators.definitions[id]);
}
assert.ok(!html.includes('indicator-frequency-label'));
assert.equal((html.match(/data-indicator="/g)||[]).length,28);
const source = fs.readFileSync(new URL('../static/app.js',import.meta.url),'utf8');
const node = {addEventListener(){}};
const app = {document:{querySelector(){return node;},querySelectorAll(){return [];},addEventListener(){}},
  localStorage:{getItem(){return null;},setItem(){}},
  window:{location:{protocol:'http:'},scrollTo(){},MacroIndicators:context.window.MacroIndicators,
    OilContracts:{families:[{id:'CME',contracts:[{id:'wti-main'},{id:'gc-main'}]}]}},
};
vm.createContext(app);
vm.runInContext(source.replace(/\ninitialize\(\);\s*$/,`
render = () => {};
closeMenu = () => {};
state.config = {categories:[{id:'macro'}]};
window.testIndicators = {selectIndicator,selectContract,selectResearch,changeCategory,showOverview,snapshot:()=>JSON.stringify(state)};
`),app);
const controller = app.window.testIndicators;
const state = ()=>JSON.parse(controller.snapshot());
controller.selectIndicator('dxy');assert.equal(state().indicatorId,'dxy');assert.equal(state().researchSection,'');
controller.selectIndicator('us10y_real');assert.equal(state().indicatorId,'us10y_real');
controller.selectIndicator('us10y');assert.equal(state().indicatorId,'us10y');
controller.selectIndicator('g8');assert.equal(state().indicatorId,'g8');
controller.selectIndicator('economic_calendar');assert.equal(state().indicatorId,'economic_calendar');
controller.selectIndicator('gold_ratios');assert.equal(state().indicatorId,'gold_ratios');
let before = controller.snapshot();controller.selectIndicator('unknown');assert.equal(controller.snapshot(),before);
controller.selectContract('gc-main','CME');assert.equal(state().indicatorId,'');
controller.selectIndicator('dxy');controller.changeCategory('macro');assert.equal(state().indicatorId,'');assert.equal(state().category,'macro');
controller.selectIndicator('dxy');controller.selectResearch('trading-return','model-server');assert.equal(state().indicatorId,'');
controller.selectIndicator('dxy');controller.showOverview();assert.equal(state().indicatorId,'');
console.log('Dollar index and yield aggregation, units and section navigation passed.');
