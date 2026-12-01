import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const context = {window:{}, document:{}};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('../static/time.js', import.meta.url),'utf8'), context);
const source = fs.readFileSync(new URL('../static/trading-return.js', import.meta.url),'utf8');
vm.runInContext(source.replace('window.TradingReturn =', `window.jointTest = {
  configure(value) {catalog=value;}, cards:mcpCards, description:mcpDescription, form:mcpTestForm
}; window.TradingReturn =`), context);
const service = {id:'neodata-local-search',name:'Neodata + Local News',description:'联合新闻',prompt:'keywords + question + cutoff_utc'};
context.window.jointTest.configure({mcp:[service],time_gate:{model:'gpt-6.1-sol'}});
assert.ok(context.window.jointTest.cards().includes('data-mcp-card="neodata-local-search"'));
const description = context.window.jointTest.description(service);
assert.ok(description.includes('SQLite 新闻库 + Neodata MCP'));
assert.ok(description.includes('时间由代码严格检查'));
assert.ok(description.includes('答案泄漏核验'));
const form = context.window.jointTest.form(service);
for(const id of ['question','keywords','cutoff']) assert.ok(form.includes('trading-return-' + id));
assert.ok(form.includes('AIHub gpt-6.1-sol'));
console.log('Joint news MCP card, description, and test inputs passed');
