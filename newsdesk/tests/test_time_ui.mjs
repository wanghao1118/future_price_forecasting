import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source = name => fs.readFileSync(new URL(`../static/${name}`, import.meta.url), 'utf8');
const context = {window: {location: {protocol: 'http:'}}, localStorage: {getItem() {return null;}}, document: {}};
vm.createContext(context);
vm.runInContext(source('time.js'), context);
const time = context.window.OilTime;
const originalZone = process.env.TZ;
try {
  for (const zone of ['UTC', 'America/Los_Angeles', 'Asia/Shanghai']) {
    process.env.TZ = zone;
    assert.equal(time.format('2026-12-31T20:30:45Z', true), '2027-01-01 04:30:45 UTC+8');
    assert.equal(time.format('2026-11-03T15:00:00+08:00'), '2026-11-03 15:00 UTC+8');
    assert.equal(time.format('2026-11-03T10:00:00-05:00'), '2026-11-03 23:00 UTC+8');
    assert.equal(time.input('2026-11-03T23:59:12.123Z', true), '2026-11-04T07:59:12.123');
    assert.equal(time.fromInput('2026-11-04T07:59:12.123'), '2026-11-03T23:59:12.123Z');
    assert.equal(time.fromInput('2026-01-01T00:00'), '2025-12-31T16:00:00.000Z');
    assert.equal(time.dateKey('2026-11-03T17:00:00Z'), '2026-11-04');
    assert.equal(time.dateKey('2026-11-03'), '2026-11-03');
    assert.equal(time.format('2026-11-03T12:30:00'), '2026-11-03T12:30:00（时区待核实）');
    assert.equal(time.format('2026-11-03'), '2026-11-03（仅日期）');
    assert.throws(() => time.fromInput('2026-02-30T12:00'));
    assert.throws(() => time.fromInput('2026-11-03T25:00'));
  }
} finally {
  if (originalZone === undefined) delete process.env.TZ;
  else process.env.TZ = originalZone;
}

const prose = '已知 UTC+0 2026-11-02 23:00 → 2026-11-03 22:00；截止 2026-11-03 21:30 UTC+0。';
assert.equal(time.text(prose), '已知 2026-11-03 07:00 → 2026-11-04 06:00 UTC+8；截止 2026-11-04 05:30 UTC+8。');
assert.equal(time.text('2026-12-31T20:30:45Z'), '2027-01-01 04:30:45 UTC+8');
assert.equal(time.text('UTC+0 2026-12-31T20:30:45Z'), '2027-01-01 04:30:45 UTC+8');
assert.equal(time.text(time.text(prose)), time.text(prose), 'Display text is not shifted twice');
assert.equal(time.text('已知 UTC+0 2026-11-02 13:00 → 2026-11-02 18:30（夜盘）；2026-11-03 01:00 → 2026-11-03 02:15（日盘）；2026-11-03 05:30 → 2026-11-03 07:00（日盘）（交易日 2026-11-03）'),
  '已知 2026-11-02 21:00 → 2026-11-03 02:30（夜盘）；2026-11-03 09:00 → 2026-11-03 10:15（日盘）；2026-11-03 13:30 → 2026-11-03 15:00（日盘） UTC+8（交易日 2026-11-03）');
assert.equal(time.text('交易日 2026-11-03；时区未确认 2026-11-03 12:00'), '交易日 2026-11-03；时区未确认 2026-11-03 12:00');
const stored = {at: '2026-12-31T20:30:45Z', trading_date: '2026-12-31', nested: [prose]};
const snapshot = JSON.stringify(stored);
assert.equal(time.record(stored).at, '2027-01-01T04:30:45.000+08:00');
assert.equal(JSON.stringify(stored), snapshot, 'Display copies never mutate frozen records');

vm.runInContext(source('contracts.js').replace('global.OilContracts =', 'global.chartTimeTest = {dateLabel, sessionText}; global.OilContracts ='), context);
const chart = context.window.chartTimeTest;
assert.equal(chart.dateLabel(Date.parse('2026-11-03T23:00:00Z'), '1h', true), '2026-11-04 07:00');
assert.equal(chart.dateLabel(Date.parse('2026-11-03T00:00:00Z'), '1d', true), '2026-11-03', 'Daily bar dates remain exchange identifiers');
const session = {timezone: 'UTC', trading_date: '2026-11-03', kind: 'regular_schedule',
  start_utc: '2026-11-02T23:00:00Z', end_utc: '2026-11-03T22:00:00Z',
  label: '2026-11-02 23:00 → 2026-11-03 22:00（UTC+0；起于前一日）'};
assert.equal(chart.sessionText(session), 'UTC+8 · 日K常规交易时段：2026-11-03 07:00 → 2026-11-04 06:00（起于当日，止于次日）');
const split = {...session, segments: [{start_utc: '2026-11-02T13:00:00Z', end_utc: '2026-11-02T18:30:00Z', label: '夜盘'}]};
// More than one segment is required for the split-session path.
split.segments.push({start_utc: '2026-11-03T01:00:00Z', end_utc: '2026-11-03T07:00:00Z', label: '日盘'});
assert.ok(chart.sessionText(split).includes('夜盘 前一日(2026-11-02) 21:00–当日(2026-11-03) 02:30'));

vm.runInContext(source('app.js').replace(/\ninitialize\(\);\s*$/, '\nwindow.newsTimeTest = {publicationParts, toDisplayDatetime};\n'), context);
const news = context.window.newsTimeTest;
const item = {published_at: '2026-11-03T17:10:12Z', ingestion: {publication_precision: 'second'}};
assert.equal(news.publicationParts(item).full, '2026-11-04 01:10:12 UTC+8');
assert.equal(news.toDisplayDatetime(item.published_at), '2026-11-04T01:10:12.000');
assert.equal(news.publicationParts({...item, ingestion: {publication_precision: 'date', published_date: '2026-11-03'}}).full, '2026.11.03（仅日期）');
assert.ok(news.publicationParts({...item, ingestion: {timezone_status: 'unverified_timezone', source_published_at: '2026-11-03 12:00'}}).full.includes('未换算时区'));

class FixedDate extends Date {
  constructor(...args) {super(...(args.length ? args : ['2026-11-03T17:00:00Z']));}
  static now() {return Date.parse('2026-11-03T17:00:00Z');}
}
const filterContext = {window: {location: {protocol: 'http:'}}, Date: FixedDate,
  localStorage: {getItem() {return null;}}, document: {}};
vm.createContext(filterContext);
vm.runInContext(source('time.js'), filterContext);
vm.runInContext(source('app.js').replace(/\ninitialize\(\);\s*$/, '\nstate.time = "today"; window.matchToday = matchesTimeFilter;\n'), filterContext);
assert.equal(filterContext.window.matchToday({published_at: '2026-11-03T16:00:00Z'}), true, 'Today starts at midnight UTC+8');
assert.equal(filterContext.window.matchToday({published_at: '2026-11-03T15:59:59Z'}), false);

const fields = Object.fromEntries(Object.entries({
  'trading-return-question': '测试题目', 'trading-return-keywords': 'oil',
  'trading-return-cutoff': '2026-11-04T00:15', 'trading-return-family': 'WTI', 'trading-return-limit': '5',
}).map(([key, value]) => [key, {value}]));
fields['trading-return-run-test'] = {};
fields['trading-return-output'] = {};
let submitted;
const mcpContext = {window: {}, document: {getElementById: id => fields[id]}, Date: FixedDate};
vm.createContext(mcpContext);
vm.runInContext(source('time.js'), mcpContext);
vm.runInContext(source('trading-return.js').replace('window.TradingReturn =', 'window.mcpTimeTest = {nowCutoff, runMcpTest, configure(value) {options = value;}}; window.TradingReturn ='), mcpContext);
const mcp = mcpContext.window.mcpTimeTest;
assert.equal(mcp.nowCutoff(), '2026-11-04T00:30');
mcp.configure({api: async (path, request) => {
  assert.equal(path, '/api/trading-return/mcp-test');
  submitted = JSON.parse(request.body);
  return {status: 'no_results', cutoff: submitted.cutoff};
}});
await mcp.runMcpTest({preventDefault() {}}, {id: 'local-search'});
assert.equal(submitted.cutoff, '2026-11-03T16:15:00.000Z', 'The displayed UTC+8 cutoff submits the same instant to retrieval');
assert.ok(fields['trading-return-output'].innerHTML.includes('2026-11-04T00:15:00.000+08:00'));
console.log(JSON.stringify({utc8_conversion: 'passed', input_roundtrip: 'passed', host_timezone_independence: 'passed', question_text: 'passed', trading_dates: 'passed', session_day_rollover: 'passed', news_precision: 'passed', news_midnight_filter: 'passed', mcp_cutoff_submission: 'passed', frozen_records: 'preserved'}));
