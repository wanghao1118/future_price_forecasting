import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const elements = Object.fromEntries(Object.entries({
  'indicator-search-contract':' SC2701 ', 'indicator-search-start':'2026-11-16',
  'indicator-search-end':'2026-11-20', 'indicator-search-cutoff':'2026-11-21T12:00',
  'indicator-search-period':'1d', 'indicator-search-limit':'10', 'indicator-search-offset':'0',
  'trading-return-run-test':'', 'trading-return-output':''
}).map(([id,value]) => [id,{value,textContent:'',innerHTML:'',className:''}]));
const context = {window:{}, document:{getElementById:id=>elements[id]}, URLSearchParams};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/time.js',import.meta.url),'utf8'),context);
const source = fs.readFileSync(new URL('../static/trading-return.js',import.meta.url),'utf8');
vm.runInContext(source.replace('window.TradingReturn =', `window.indicatorHooks={
  configure(v,api){catalog=v;options={api};},configureApi(api){catalog=null;options={api};},
  load:loadCatalog,cards:mcpCards,description:mcpDescription,form:mcpTestForm,run:runMcpTest,open:openMcpDialog
};window.TradingReturn =`),context);
const hooks=context.window.indicatorHooks;
const extensions=JSON.parse(fs.readFileSync(new URL('../static/mcp-extensions.json',import.meta.url),'utf8')).mcp;
const service=extensions.find(row=>row.id==='indicator-search');
assert.equal(service.name,'Indicator Search');
assert.equal(service.experiment_selectable,true);
let received;
hooks.configure({mcp:[service]},async (path, options)=>{
  received={path,body:JSON.parse(options.body)};
  return {status:'ok',returned_count:1,rows:[{date:'2026-11-16',close:105}],time_gate:{status:'passed'}};
});
assert.ok(hooks.cards().includes('Indicator Search'));
const description=hooks.description(service);
assert.ok(description.includes('Time Gate Agent'));
assert.ok(description.includes('K 线'));
assert.ok(description.includes('mcp/indicator_search/main.py'));
const form=hooks.form(service);
for(const id of Object.keys(elements)) assert.ok(form.includes(id));
assert.ok(!form.includes('trading-return-question'));
assert.ok(!form.includes('macro-factors-search-name'));
let prevented=false;
await hooks.run({preventDefault(){prevented=true;}},service);
assert.ok(prevented);
assert.equal(received.path,'/api/trading-return/mcp-test');
assert.deepEqual(received.body,{server:'indicator-search',contract_name:'SC2701',start_date:'2026-11-16',
  end_date:'2026-11-20',data_cutoff:'2026-11-21T04:00:00.000Z',period:'1d',limit:10,offset:0});
assert.equal(elements['trading-return-run-test'].disabled,false);
assert.ok(elements['trading-return-output'].innerHTML.includes('105'));
assert.ok(elements['trading-return-output'].innerHTML.includes('审核通过'));
hooks.configure({mcp:[service]},async ()=>{throw new Error('审核连接失败');});
await hooks.run({preventDefault(){}},service);
assert.equal(elements['trading-return-run-test'].disabled,false);
assert.equal(elements['trading-return-output'].textContent,'审核连接失败');
const calls=[];
hooks.configureApi(async path=>{calls.push(path);return path==='/api/trading-return'?{mcp:[]}:{mcp:extensions};});
const recovered=await hooks.load();
assert.equal(recovered.mcp.filter(row=>row.id==='indicator-search').length,1);
assert.ok(calls.includes('/mcp-extensions.json'));
let destination;
context.window.location={assign(url){destination=url;}};
hooks.open(service);
assert.equal(destination,'http://localhost:18768/?mcp=indicator-search');
console.log('Indicator Search catalog, form submission, UTC conversion, failure feedback and legacy entry passed');
