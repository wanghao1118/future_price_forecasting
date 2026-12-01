(function (global) {
  'use strict';

  // A display offset only: stored instants, trading dates and cutoff comparisons
  // keep their original values. Never infer a timezone for an unzoned source.
  const offset = 8 * 60 * 60 * 1000;
  const label = 'UTC+8';
  const zoned = /^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})$/i;
  const dateOnly = /^\d{4}-\d{2}-\d{2}$/;
  function parse(value) {
    if (value == null || value === '' || typeof value === 'string' && !zoned.test(value)) return null;
    const result = new Date(value);
    return Number.isFinite(result.valueOf()) ? result : null;
  }
  function input(value, milliseconds = false) {
    const point = parse(value);
    return point ? new Date(point.valueOf() + offset).toISOString().slice(0, milliseconds ? 23 : 16) : '';
  }
  function clock(value, seconds = false) {
    const point = parse(value);
    return point ? new Date(point.valueOf() + offset).toISOString().slice(0, seconds ? 19 : 16).replace('T', ' ') : null;
  }
  function iso(value) {
    const point = parse(value);
    return point ? new Date(point.valueOf() + offset).toISOString().slice(0, 23) + '+08:00' : null;
  }
  function fromInput(value) {
    if (!value) return '';
    if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,3})?)?$/.test(value)) throw new Error('请输入有效的 UTC+8 日期时间');
    const point = parse(value + '+08:00');
    if (!point || input(point, true).slice(0, value.length) !== value) throw new Error('请输入有效的 UTC+8 日期时间');
    return point.toISOString();
  }
  function dateKey(value = Date.now()) {
    return typeof value === 'string' && dateOnly.test(value) ? value : input(value).slice(0, 10);
  }
  function format(value, seconds = false) {
    if (value == null || value === '') return '—';
    if (dateOnly.test(String(value))) return `${value}（仅日期）`;
    const result = clock(value, seconds);
    return result ? `${result} ${label}` : `${value}（时区待核实）`;
  }

  // Convert explicit timestamps inside question/prompt text, including the UTC
  // range notation used by frozen benchmark questions. Protect converted tokens
  // so a prefix and a suffix cannot apply the offset twice.
  function text(value) {
    let result = String(value ?? '');
    const tokens = [];
    const protect = content => `\u0000OILTIME${tokens.push(content) - 1}\u0000`;
    result = result.replace(/\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})\b/gi,
      stamp => protect(format(stamp, /:\d{2}:\d{2}/.test(stamp))));
    const stamp = '\\d{4}-\\d{2}-\\d{2}[T ]\\d{2}:\\d{2}(?::\\d{2})?';
    const zone = 'UTC(?:[+-]\\d{1,2}(?::\\d{2})?)?';
    const range = `(${stamp})(?:\\s*(→|—|–|至)\\s*(${stamp}))?`;
    const convert = (start, separator, end, timezone) => {
      const match = timezone.match(/^UTC(?:([+-])(\d{1,2})(?::(\d{2}))?)?$/);
      const suffix = match[1] ? `${match[1]}${match[2].padStart(2, '0')}:${match[3] || '00'}` : 'Z';
      const first = clock(start.replace(' ', 'T') + suffix, start.length > 16);
      const last = end ? clock(end.replace(' ', 'T') + suffix, end.length > 16) : null;
      if (!first || end && !last) return null;
      return `${first}${end ? ` ${separator} ${last}` : ''} ${label}`;
    };
    // SC questions put one UTC prefix before several semicolon-separated
    // night/day sessions. That prefix applies to every segment in the list.
    const bareRange = `${stamp}(?:\\s*(?:→|—|–|至)\\s*${stamp})?`;
    const annotatedRange = `${bareRange}(?:[（(][^）)\\n]*[）)])?`;
    result = result.replace(new RegExp(`\\b(${zone})\\s+(${annotatedRange}(?:[；;]\\s*${annotatedRange})+)(?:\\s+${zone})?`, 'g'),
      (whole, timezone, sequence) => protect(sequence.replace(new RegExp(stamp, 'g'),
        point => convert(point, null, null, timezone)?.replace(` ${label}`, '') || point) + ` ${label}`));
    result = result.replace(new RegExp(`\\b(${zone})\\s+${range}(?:\\s+${zone})?`, 'g'),
      (whole, timezone, start, separator, end) => protect(convert(start, separator, end, timezone) || whole));
    result = result.replace(new RegExp(`${range}\\s*(${zone})\\b`, 'g'),
      (whole, start, separator, end, timezone) => protect(convert(start, separator, end, timezone) || whole));
    result = result.replace(new RegExp(`\\b${zone}\\s+(?=\\u0000OILTIME)`, 'g'), '');
    return result.replace(/\u0000OILTIME(\d+)\u0000/g, (_, index) => tokens[Number(index)]);
  }
  function record(value) {
    if (typeof value === 'string') return iso(value) || text(value);
    if (Array.isArray(value)) return value.map(record);
    if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, record(item)]));
    return value;
  }
  global.OilTime = {label, parse, input, fromInput, clock, iso, dateKey, format, text, record};
})(window);
