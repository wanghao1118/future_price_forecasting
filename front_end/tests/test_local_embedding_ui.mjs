import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const read = file => fs.readFileSync(new URL(file, import.meta.url), 'utf8');
const fields = {
  'trading-return-question': {value: 'What happened to oil?'}, 'trading-return-cutoff': {value:'2026-10-10T12:00'},
  'trading-return-keywords': {value:'oil refinery output'}, 'trading-return-family': {value:'WTI'},
  'trading-return-limit': {value:'3'}, 'trading-return-output': {}, 'trading-return-run-test': {}
};
const context = {window:{},document:{getElementById(id){return fields[id];}}};
vm.createContext(context);
vm.runInContext(read('../static/time.js'),context);
vm.runInContext(read('../static/trading-return.js').replace('window.TradingReturn =', `
  window.hooks={configure(next,api){catalog=next;options={api};},mcpCards,mcpDescription,mcpTestForm,runMcpTest,experimentForm};
  window.TradingReturn =`),context);
const hooks = context.window.hooks;
const service = JSON.parse(read('../../mcp/loca_lembedding_search/manifest.json')).public_contract;
let sent;
hooks.configure({mcp:[service],models:[],environments:[]},async (url, opts) => {
  assert.equal(url,'/api/trading-return/mcp-test');
  sent=JSON.parse(opts.body);
  return {status:'ok',time_gate:{model:'gpt-6.1-sol',checked:1},results:[
    {source_name:'fixture',title:'Refineries',body:'<img src=x>',published_at:'2026-10-09T00:00:00Z',chunk_number:2,similarity:0.91}
  ]};
});
assert.match(hooks.mcpCards(), /Local Embedding Search/);
assert.match(hooks.mcpDescription(service), /BGE-M3/);
assert.match(hooks.mcpTestForm(service), /语义查询/);
assert.match(hooks.experimentForm(), /value="loca_lembedding_search"/);
await hooks.runMcpTest({preventDefault(){}},service);
assert.equal(sent.query,'oil refinery output');
assert.equal(sent.family,'WTI');
assert.equal(sent.server,'loca_lembedding_search');
assert.ok(!('keywords' in sent));
const html=fields['trading-return-output'].innerHTML;
assert.ok(html.includes('0.9100') && html.includes('第 2 段') && html.includes('&lt;img src=x&gt;'));
assert.ok(!html.includes('<img'));
