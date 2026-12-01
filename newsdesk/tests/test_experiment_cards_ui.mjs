import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source = fs.readFileSync(new URL('../static/trading-return.js', import.meta.url), 'utf8');
const timeSource = fs.readFileSync(new URL('../static/time.js', import.meta.url), 'utf8');
const fixtures = Array.from({length:32}, (_, i) => ({id:`exp-${i + 1}`, name:`实验 ${i + 1}`, status:'ready', models:['model'], mcp:['local-search'], bmk:['backtestingv6']}));
const storage = new Map();
function setup(savedStorage = storage) {
  let focused = null;
  class Element {
    constructor(dataset = {}) { this.dataset = dataset; this.events = {}; this.classes = new Set(); this.classList = {add:(...names) => names.forEach(name => this.classes.add(name)), remove:(...names) => names.forEach(name => this.classes.delete(name))}; }
    addEventListener(name, handler) { this.events[name] = handler; }
    emit(name, data = {}) { const event = {target:this, button:0, isPrimary:true, pointerId:1, preventDefault() {this.prevented = true;}, stopPropagation() {this.stopped = true;}, ...data}; this.events[name]?.(event); return event; }
    focus() { focused = this; }
    closest() { return this.card; }
    setPointerCapture(id) { this.pointer = id; }
    hasPointerCapture(id) { return this.pointer === id; }
    releasePointerCapture() { this.pointer = null; this.emit('lostpointercapture'); }
    getBoundingClientRect() { return {left:0, right:600, top:this.index * 100, bottom:(this.index + 1) * 100, height:100}; }
    scrollIntoView() {}
  }
  const target = {
    renders:0,
    set innerHTML(html) {
      this.html = html; this.renders++; focused = null;
      this.cards = [...html.matchAll(/data-experiment-card="([^"]+)"/g)].map((match, index) => {const card = new Element({experimentCard:match[1]}); card.index = index; return card;});
      this.handles = this.cards.map(card => {const handle = new Element({experimentDrag:card.dataset.experimentCard}); handle.card = card; return handle;});
      this.buttons = [...html.matchAll(/data-experiment-page="([^"]+)"/g)].map(match => new Element({experimentPage:match[1]}));
      this.select = new Element(); this.select.value = html.match(/<option value="([^"]+)" selected/)?.[1];
    },
    get innerHTML() { return this.html; },
    querySelectorAll(selector) { return selector === '[data-experiment-card]' ? this.cards : selector === '[data-experiment-drag]' ? this.handles : selector === '[data-experiment-page]' ? this.buttons : []; },
    querySelector(selector) {
      if (selector === '[data-experiment-drag]:focus') return this.handles?.includes(focused) ? focused : null;
      if (selector === '[data-experiment-page-size]:focus') return focused === this.select ? focused : null;
      if (selector === '[data-experiment-page-size]') return this.select;
      if (selector === '[data-experiment-drag]') return this.handles?.[0];
      return null;
    },
  };
  const state = {rows:fixtures};
  const context = {document:{getElementById:() => target}, window:{localStorage:{getItem:key => savedStorage.get(key), setItem:(key, value) => savedStorage.set(key, value)}, requestAnimationFrame:() => 1, cancelAnimationFrame:() => {}, innerHeight:1000, scrollBy:() => {}}};
  vm.createContext(context); vm.runInContext(timeSource, context);
  context.api = async path => path.endsWith('/agent') ? {} : {items:state.rows};
  vm.runInContext(source.replace('window.TradingReturn =', `
    active=true; currentSubsection='experiment-setup'; catalog={}; options={api};
    window.cardsTest={render, poll:()=>loadExperiments(true), setRows(rows){experiments={items:rows};}, page:experimentCardPage};
    window.TradingReturn =`), context);
  const test = context.window.cardsTest;
  test.setRows(state.rows); test.render();
  return {test, target, state, ids:() => target.cards.map(card => card.dataset.experimentCard), handle:id => target.handles.find(handle => handle.dataset.experimentDrag === id)};
}

let app = setup();
assert.equal(app.ids().length, 10);
assert.match(app.target.innerHTML, /显示 1–10 \/ 32 个实验/);
assert.match(app.target.innerHTML, /data-experiment-page="previous"[^>]* disabled/);
const visited = [...app.ids()];
for (let i = 0; i < 3; i++) { app.target.buttons[1].emit('click'); visited.push(...app.ids()); }
assert.deepEqual(visited, fixtures.map(row => row.id), 'Every experiment appears once across the pages');
assert.equal(app.ids().length, 2);
assert.match(app.target.innerHTML, /显示 31–32 \/ 32 个实验/);
assert.match(app.target.innerHTML, /data-experiment-page="next"[^>]* disabled/);

app.target.select.value = '5'; app.target.select.emit('change');
assert.deepEqual(app.ids(), fixtures.slice(0, 5).map(row => row.id), 'Changing page size returns to the first page');
const handle = app.handle('exp-3');
handle.emit('pointerdown', {clientX:20, clientY:250});
handle.emit('pointermove', {clientX:100, clientY:10});
assert.ok(app.target.cards[0].classes.has('experiment-drop-before'));
const renders = app.target.renders;
app.state.rows = fixtures.map(row => ({...row, submitter:'live refresh'}));
await app.test.poll();
assert.equal(app.target.renders, renders, 'Polling must not replace DOM during a drag');
handle.emit('pointerup');
assert.deepEqual(app.ids(), ['exp-3','exp-1','exp-2','exp-4','exp-5']);
assert.match(app.target.innerHTML, /live refresh/, 'The latest polled statuses render after dropping');
await app.test.poll();
assert.equal(app.ids()[0], 'exp-3', 'Server ordering must not overwrite the manual order');

app = setup();
assert.equal(app.target.select.value, '5');
assert.deepEqual(app.ids(), ['exp-3','exp-1','exp-2','exp-4','exp-5'], 'Order and page size survive a page reload');
const cancel = app.handle('exp-1');
cancel.emit('pointerdown', {clientX:20, clientY:150});
cancel.emit('pointermove', {clientX:100, clientY:10});
cancel.emit('pointercancel');
assert.equal(app.ids()[0], 'exp-3', 'Cancelling a drag does not change the saved order');
const click = app.handle('exp-1').emit('click');
assert.ok(click.stopped, 'The handle must not open experiment details');

app.handle('exp-5').emit('keydown', {key:'ArrowDown'});
assert.equal(app.ids()[0], 'exp-5', 'Keyboard movement follows the card across a page boundary');
assert.match(app.target.innerHTML, /第 2 \/ 7 页/);
app.state.rows = [{...fixtures[0], id:'new', name:'新实验'}, ...fixtures.filter(row => !['exp-2','exp-6'].includes(row.id))];
await app.test.poll();
app.target.select.value = '0'; app.target.select.emit('change');
assert.deepEqual(app.ids().slice(0,5), ['new','exp-3','exp-1','exp-4','exp-5'], 'New items appear first and deleted items disappear without losing the manual order');
assert.equal(app.ids().length, 31);
assert.match(app.target.innerHTML, /第 1 \/ 1 页/);
app.state.rows = []; await app.test.poll();
assert.match(app.target.innerHTML, /还没有实验/);
assert.match(app.target.innerHTML, /显示 0–0 \/ 0 个实验/);
assert.match(app.target.innerHTML, /第 1 \/ 1 页/);

const shrinking = setup(new Map());
shrinking.target.select.value = '5'; shrinking.target.select.emit('change');
for (let i = 0; i < 6; i++) shrinking.target.buttons[1].emit('click');
assert.match(shrinking.target.innerHTML, /第 7 \/ 7 页/);
shrinking.state.rows = fixtures.slice(0,3); await shrinking.test.poll();
assert.equal(shrinking.ids().length, 3);
assert.match(shrinking.target.innerHTML, /第 1 \/ 1 页/, 'Deleting items on the last page must not leave an empty page');

const corruptStorage = new Map([['future-signal.experiment-cards.v1','{broken']]);
assert.equal(setup(corruptStorage).ids().length, 10, 'Invalid preferences fall back to the default page size');
const blockedStorage = {get() {throw Error('storage blocked');}, set() {throw Error('storage blocked');}};
assert.equal(setup(blockedStorage).ids().length, 10);
console.log('Experiment cards: pagination, pointer sorting, cancellation, polling, persistence and keyboard movement passed.');
