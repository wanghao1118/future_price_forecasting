(function (global) {
  'use strict';

  const labels = {day:'日', week:'周', month:'月',quarter:'季',event:'次'};
  const nativePeriod = {daily:'day',weekly:'week',monthly:'month',quarterly:'quarter',event:'event'};
  const nativeLabel = {daily:'日频',weekly:'周频',monthly:'月频',quarterly:'季频',event:'事件'};
  const definitions = {
    dxy:{name:'G1 美元指数',code:'DINIW.FX',unit:'点',kind:'ohlc'},
    us10y_real:{name:'G2 美国 10 年 TIPS 实际收益率',code:'10Y TIPS',unit:'%',kind:'yield'},
    us10y:{name:'G2 美国 10 年 TIPS 名义收益率',code:'US 10Y',unit:'%',kind:'yield'},
    acm_tp10:{name:'G3 美国 10 年 ACM 期限溢价',code:'ACMTP10',unit:'%',kind:'yield',factor:'G3',description:'ACM 模型 · 期限溢价（%）'},
    us30y:{name:'G3 美国 30 年国债收益率',code:'US 30Y',unit:'%',kind:'yield',factor:'G3'},
    breakeven10y:{name:'G4 美国 10 年盈亏平衡通胀率',code:'T10YIE',unit:'%',kind:'yield',factor:'G4',description:'美国 10 年盈亏平衡通胀率（%）'},
    gpr:{name:'G5 地缘政治风险指数',code:'GPR',unit:'点',kind:'index',factor:'G5',description:'GPR 日值 · 发布方按周更新'},
    ofr_fsi:{name:'G6 OFR 金融压力指数',code:'OFR FSI',unit:'点',kind:'value',factor:'G6',description:'全球 OFR FSI 总指数 · 指数点位'},
    vix:{name:'G6 VIX 波动率指数',code:'VIX',unit:'点',kind:'index',factor:'G6',description:'VIX 日值 · 指数点位'},
    g8:{name:'G8 人民币',code:'G8',unit:'人民币/美元',kind:'factor',description:'美元兑人民币 · 沪金溢价'},
    spdr:{name:'B1 SPDR 黄金持仓',code:'SPDR GOLD',unit:'吨',kind:'holding',factor:'B1',description:'SPDR 黄金 ETF 持有量（吨）'},
    cn_gold_reserves:{name:'B5 中国央行黄金储备',code:'PBOC GOLD',unit:'万盎司',kind:'level',factor:'B5',frequency:'monthly',description:'月频 · 实物黄金持仓'},
    us_epu:{name:'B8 美国经济政策不确定性',code:'US EPU',unit:'点',kind:'index',factor:'B8',frequency:'monthly',description:'月频 · 美国 EPU 新闻指数'},
    cn_house_yoy:{name:'R6 70城新建商品住宅价格同比',code:'CN HOUSE YOY',unit:'%',kind:'percentage',factor:'R6',frequency:'monthly',description:'月频 · 新建商品住宅价格同比增速'},
    usd_reserve_share:{name:'R1 美元外储占比（COFER）',code:'COFER USD',unit:'%',kind:'percentage',factor:'R1',frequency:'quarterly',description:'季频 · IMF COFER 全球美元份额'},
    gold_reserve_share:{name:'R2 全球央行黄金储备占比',code:'WORLD GOLD SHARE',unit:'%',kind:'percentage',factor:'R2',frequency:'quarterly',description:'季频 · 全球官方黄金占总储备比重'},
    marshall_k:{name:'R3 马歇尔 K 值',code:'MARSHALL K',unit:'百分点',kind:'value',factor:'R3',frequency:'quarterly',description:'季频 · M2 与名义 GDP 同比增速之差'},
    gold_physical_ratio:{name:'R4 全球黄金实物供需比',code:'PHYSICAL / MINE',unit:'倍',kind:'value',factor:'R4',frequency:'quarterly',description:'季频 · 实物投资需求 / 矿产金供应'},
    sofr_iorb:{name:'G7 美元流动性',code:'SOFR − IORB',unit:'bp',kind:'value',factor:'G7',frequency:'daily',native:true,description:'SOFR 与 IORB 利差'},
    gvz:{name:'G9 黄金波动率',code:'GVZ',unit:'点',kind:'index',factor:'G9',frequency:'daily',native:true,description:'Cboe 黄金 ETF 波动率指数'},
    cftc_gold_net:{name:'B2 CFTC 黄金非商业净多头',code:'CFTC 088691',unit:'张',kind:'level',factor:'B2',frequency:'weekly',native:true,description:'Legacy Futures Only · 黄金非商业净持仓'},
    comex_gold_stock:{name:'B3 COMEX 黄金库存',code:'COMEX GOLD STOCK',unit:'吨',kind:'level',factor:'B3',frequency:'daily',native:true,description:'COMEX 黄金总库存'},
    shfe_au_warrant:{name:'B3 上期所黄金仓单',code:'SHFE AU WARRANT',unit:'吨',kind:'level',factor:'B3',frequency:'daily',native:true,description:'上期所黄金仓单 · B3 替代数据'},
    comex_basis:{name:'B4 黄金期现升水',code:'GC.1 − LONDON SPOT',unit:'美元/金衡盎司',kind:'value',factor:'B4',frequency:'daily',native:true,description:'COMEX 第一近月期货 − 伦敦现货'},
    fed_cycle:{name:'B6 美联储周期',code:'FOMC',unit:'%',kind:'percentage',factor:'B6',frequency:'event',native:true,description:'FOMC 正式决定 · 目标区间与点阵图'},
    fed_total_assets:{name:'B7 美联储总资产',code:'FED TOTAL ASSETS',unit:'十亿美元',kind:'level',factor:'B7',frequency:'weekly',native:true,description:'所有联储银行总资产'},
    gold_ratios:{name:'R5 黄金避险比价',code:'GOLD RATIOS',unit:'个',kind:'value',factor:'R5',frequency:'daily',native:true,description:'金银比 · 金油比 · 金铜比 · 过去 5 年均值'},
    economic_calendar:{name:'美国事件日历',code:'CPI / NFP / FOMC',unit:'事件',kind:'calendar',description:'CPI · 非农就业 · FOMC 利率决定'},
  };
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const format = value => Number.isFinite(value) ? value.toFixed(2) : '—';
  const signed = value => Number.isFinite(value) ? `${value > 0 ? '+' : ''}${value.toFixed(2)}` : '—';
  const stamp = day => Date.parse(`${day}T00:00:00Z`);

  function aggregate(bars, period, kind = 'ohlc') {
    if (period === 'day') return bars;
    const groups = new Map();
    for (const bar of bars) {
      const date = new Date(stamp(bar.date));
      const key = period === 'month' ? bar.date.slice(0,7) :
        new Date(date.valueOf() - ((date.getUTCDay() + 6) % 7) * 86400000).toISOString().slice(0,10);
      const previous = groups.get(key);
      if (!previous) groups.set(key, {...bar});
      else if (kind !== 'ohlc') groups.set(key,{...bar,prev_close:previous.prev_close});
      else groups.set(key, {...bar, open:previous.open, high:Math.max(previous.high,bar.high),
        low:Math.min(previous.low,bar.low), prev_close:previous.prev_close});
    }
    return [...groups.values()].map(bar => kind !== 'ohlc' ? {...bar,
      change:Number.isFinite(bar.prev_close) ? bar.close - bar.prev_close : null,
      change_bp:kind === 'yield' && Number.isFinite(bar.prev_close) ? (bar.close - bar.prev_close) * 100 : null,
      change_pct:['fx','index','holding'].includes(kind) && bar.prev_close > 0 ? (bar.close / bar.prev_close - 1) * 100 : null} : {...bar,
      change:bar.prev_close ? bar.close - bar.prev_close : null,
      change_pct:bar.prev_close ? (bar.close / bar.prev_close - 1) * 100 : null});
  }

  class IndicatorChart {
    constructor(container, {id = 'dxy'} = {}) {
      this.container = container;
      this.id = id;
      this.spec = definitions[id];
      if (!this.spec) throw new Error('未知指标');
      this.metric = id === 'g8' ? 'premium' : null;
      this.isSlow = !!this.spec.native || ['monthly','quarterly'].includes(this.spec.frequency);
      this.viewId = 'value';
      this.chartSpec = this.spec;
      this.period = this.isSlow ? nativePeriod[this.spec.frequency] : 'day';
      this.count = this.isSlow && this.spec.frequency!=='daily' ? 24 : 60;
      this.payload = null;
      this.hover = null;
      this.destroyed = false;
      this.controller = null;
      this.container.innerHTML = `<section class="market-panel macro-indicator-panel${id === 'g8' ? ' g8-indicator-panel' : ''}" aria-label="${escape(this.spec.name)}走势">
        <header class="market-header"><div class="market-identity"><h2 class="market-contract-title">${escape(this.spec.name)}</h2><div class="market-meta">${escape(this.spec.description || `${this.spec.code} · ${this.spec.kind === 'yield' ? '收益率（%）' : '指数点位'}`)}</div></div></header>
        ${this.spec.factor ? `<div class="macro-reference-panel"><div class="macro-reference-score" aria-live="polite">正在计算参考分…</div><details><summary>计算与计分规则</summary><p data-factor-rule></p><p>${this.isSlow ? '按来源原始统计频率计算，来源发布日期及历史修订限制见下方说明。' : '采用已完成观测的日频参考分。周、月视图不改变计分频率；来源发布日期及历史可用时间的限制见下方说明。'}</p></details>${this.isSlow ? '<div class="slow-view-controls" role="group" aria-label="指标与计算输入"></div>' : ''}</div>` : ''}
        ${id === 'g8' ? `<div class="g8-method"><div class="g8-factor" aria-live="polite">正在计算日频参考分…</div><div class="g8-formula">沪金溢价 = 上金所 Au99.99 − 伦敦金 × 美元兑人民币 ÷ 31.1035</div><details><summary>计算与计分规则</summary><p>首选美元兑人民币日涨跌幅：≥ +0.15% 记 +1；≤ −0.15% 记 −1，其余记 0。首选变化缺失时，才采用同日溢价变化：扩大 ≥ 1 元/克记 +1；收窄 ≥ 1 元/克记 −1，其余记 0。两项都缺失时不计分。</p><p>三项只按共同观测日期计算溢价，不填补数据。各市场日值不是同一时刻的报价；日频参考分排除当日更新中的数据，周、月视图不改变计分频率。</p></details><div class="g8-series-controls" role="group" aria-label="G8 图表"><button type="button" data-g8-metric="fx" aria-pressed="false">美元兑人民币</button><button type="button" data-g8-metric="premium" aria-pressed="true">沪金溢价</button></div></div>` : ''}
        ${id === 'g8' ? '<p class="g8-freshness" role="status" hidden></p>' : ''}
        <div class="quote-summary"><div class="quote-main"><div class="quote-price">—</div><div class="quote-change">正在读取数据…</div></div><div class="quote-metrics"></div></div>
        <div class="chart-toolbar"><div class="period-controls" role="group" aria-label="${escape(this.spec.name)}周期">${this.isSlow ? '<span data-native-frequency>原始统计频率</span>' : Object.entries({day:'日',week:'周',month:'月'}).map(([id,label])=>`<button type="button" data-macro-period="${id}" aria-pressed="${id === this.period}">${label}</button>`).join('')}</div>
        <div class="range-controls" role="group" aria-label="${escape(this.spec.name)}显示范围">${(this.isSlow ? [12,24,60,0] : [30,60,120,0]).map(count=>`<button type="button" data-macro-count="${count}" aria-pressed="${count === this.count}">${this.isSlow ? count ? count + ' 期' : '全部' : count || '2026 年以来'}</button>`).join('')}</div>
        <button class="chart-refresh" type="button" data-macro-refresh>更新数据</button></div>
        <div class="chart-readout" aria-live="polite">正在抓取${escape(this.spec.name)}历史数据…</div>
        <div class="chart-stage"><canvas class="chart-canvas" tabindex="0" role="img" aria-label="${escape(this.spec.name)}历史走势，单位为${escape(this.spec.unit)}；左右方向键查看数据。"></canvas><div class="chart-status" role="status">正在读取数据…</div></div>
        <footer class="chart-footer"><span class="macro-source">来源：NeoData</span><span>悬停或使用左右方向键查看数值</span></footer></section>`;
      this.canvas = container.querySelector('canvas');
      this.stage = container.querySelector('.chart-stage');
      this.status = container.querySelector('.chart-status');
      this.click = event => {
        const period = event.target.closest('[data-macro-period]');
        const count = event.target.closest('[data-macro-count]');
        const metric = event.target.closest('[data-g8-metric]');
        const slowView = event.target.closest('[data-slow-view]');
        if (period) this.period = period.dataset.macroPeriod;
        else if (count) this.count = Number(count.dataset.macroCount);
        else if (metric) this.metric = metric.dataset.g8Metric;
        else if (slowView) this.viewId = slowView.dataset.slowView;
        else if (event.target.closest('[data-macro-refresh]')) {this.load(true);return;}
        else return;
        this.hover = null;this.update();
      };
      this.pointer = event => {
        if (!this.plot || !this.points?.length) return;
        const fraction = Math.max(0,Math.min(1,(event.clientX - this.canvas.getBoundingClientRect().left - this.plot.left) / this.plot.width));
        const target = this.plot.first + fraction * this.plot.span;
        this.hover = this.points.reduce((best, bar, index) => Math.abs(stamp(bar.date) - target) < Math.abs(stamp(this.points[best].date) - target) ? index : best, 0);
        this.draw();
      };
      this.leave = () => {this.hover = null;this.draw();};
      this.key = event => {
        if (!this.points?.length || !['ArrowLeft','ArrowRight','Escape'].includes(event.key)) return;
        event.preventDefault();
        this.hover = event.key === 'Escape' ? null : Math.max(0,Math.min(this.points.length - 1,
          (this.hover ?? this.points.length - 1) + (event.key === 'ArrowLeft' ? -1 : 1)));
        this.draw();
      };
      container.addEventListener('click',this.click);
      this.canvas.addEventListener('pointermove',this.pointer);
      this.canvas.addEventListener('pointerleave',this.leave);
      this.canvas.addEventListener('keydown',this.key);
      this.resize = new ResizeObserver(()=>this.draw());
      this.resize.observe(this.stage);
      this.load();
    }

    async load(refresh = false) {
      this.controller?.abort();
      const controller = new AbortController();this.controller = controller;
      const button = this.container.querySelector('[data-macro-refresh]');
      button.disabled = true;this.status.hidden = false;this.status.textContent = `正在读取${this.spec.name}…`;
      try {
        const response = await fetch(`/api/indicators/${encodeURIComponent(this.id)}${refresh ? '?refresh=1' : ''}`,{signal:controller.signal});
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || '指标读取失败');
        if (payload.indicator?.id !== this.id || payload.indicator.unit !== this.spec.unit || !Array.isArray(payload.bars) || !(payload.bars.length || this.isSlow && payload.views?.some(view=>Array.isArray(view.bars) && view.bars.length))) throw new Error('指标数据格式无效');
        if (this.destroyed || controller !== this.controller) return;
        this.payload = payload;this.status.hidden = true;this.update();
      } catch(error) {
        if (error.name === 'AbortError' || this.destroyed || controller !== this.controller) return;
        this.status.hidden = false;this.status.textContent = error.message || '指标读取失败，请重试';
        if (!this.payload) this.container.querySelector('.quote-change').textContent = '数据暂不可用';
      } finally {
        if (!this.destroyed && controller === this.controller) button.disabled = false;
      }
    }

    update() {
      this.container.querySelectorAll('[data-macro-period]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.macroPeriod === this.period)));
      this.container.querySelectorAll('[data-macro-count]').forEach(button=>button.setAttribute('aria-pressed',String(Number(button.dataset.macroCount) === this.count)));
      if (!this.payload) return;
      const isG8 = this.id === 'g8';
      this.chartSpec = isG8 ? (this.metric === 'premium' ? {name:'沪金溢价',kind:'premium',unit:'元/克',digits:2} :
        {name:'美元兑人民币',kind:'fx',unit:'人民币/美元',digits:4}) : this.spec;
      let slowView;
      if (this.isSlow) {
        slowView = this.payload.views.find(view=>view.id === this.viewId && view.bars.length) || this.payload.views.find(view=>view.bars.length);
        if (!slowView) throw new Error('没有可展示的原始统计期');
        this.viewId = slowView.id;this.chartSpec = slowView;
        this.period = nativePeriod[slowView.frequency];
        this.container.querySelector('[data-native-frequency]').textContent = `${nativeLabel[slowView.frequency]}原始观测`;
        this.container.querySelector('.market-meta').textContent = `${slowView.name} · ${slowView.unit}`;
        this.container.querySelector('.slow-view-controls').innerHTML = this.payload.views.length > 1 ? this.payload.views.map(view=>`<button type="button" data-slow-view="${escape(view.id)}" aria-pressed="${view.id === this.viewId}" ${view.bars.length ? '' : 'disabled'}>${escape(view.name)}</button>`).join('') : '';
      }
      const spec = this.chartSpec;
      const yieldSeries = spec.kind === 'yield';
      const observations = this.isSlow ? slowView.bars : isG8 ? this.payload.series[this.metric] : this.payload.bars;
      if (this.spec.factor) {
        const reference = this.payload.reference;
        const score = Number.isFinite(reference?.score) ? `${reference.score > 0 ? '+' : ''}${reference.score}` : '缺失';
        this.container.querySelector('.macro-reference-score').textContent = this.id==='gvz' ? `G9 门槛 K ${reference?.threshold_increment === 1 ? '+1' : reference?.threshold_increment === 0 ? '不变' : '待计算'} · ${reference?.date || '观测不足'} · 不计方向分` : `${reference?.factor || this.spec.factor} ${reference?.role === '背景分' ? '背景' : reference?.role || ''}参考分 ${score} · ${reference?.period || reference?.date || '观测不足'}${reference?.role === '替代' ? ' · 首选缺失时采用' : ''}`;
        this.container.querySelector('[data-factor-rule]').textContent = this.payload.rule || '';
      }
      if (isG8) {
        this.container.querySelector('.market-meta').textContent = `G8 · ${spec.name}（${spec.unit}）`;
        this.container.querySelectorAll('[data-g8-metric]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.g8Metric === this.metric)));
        const factor = this.payload.latest_factor;
        const score = Number.isFinite(factor?.score) ? `${factor.score > 0 ? '+' : ''}${factor.score}` : '缺失';
        const basis = {fx:'汇率首选',premium:'溢价替代',missing:'数据缺失'}[factor?.basis] || '数据缺失';
        const inputValue = factor?.basis === 'fx' && Number.isFinite(factor.fx_change_pct) ? ` ${factor.fx_change_pct > 0 ? '+' : ''}${factor.fx_change_pct.toFixed(4)}%` : factor?.basis === 'premium' ? ` ${signed(factor.premium_change)} 元/克` : '';
        this.container.querySelector('.g8-factor').textContent = `日频参考分 ${score} · ${factor?.date || '日期缺失'} · ${basis}${inputValue} · 权重 1`;
        const freshness = this.payload.freshness;
        const warning = this.container.querySelector('.g8-freshness');
        warning.hidden = !freshness?.pending_dates?.length;
        warning.textContent = warning.hidden ? '' : `伦敦金数据滞后：溢价截至 ${freshness.premium_as_of || '缺失'}，尚缺 ${freshness.pending_dates.join('、')} 的伦敦金日值。汇率与上金所已更新，等待同日数据后自动计算。`;
      }
      if (!observations?.length) {
        this.points = [];this.canvas.getContext('2d').clearRect(0,0,this.canvas.width,this.canvas.height);
        this.status.hidden = false;this.status.textContent = '三项来源没有共同有效日期，沪金溢价暂无数据。';
        this.container.querySelector('.quote-price').textContent = '—';
        this.container.querySelector('.quote-change').textContent = '数据缺失';
        this.container.querySelector('.quote-metrics').innerHTML = '';
        this.container.querySelector('.chart-readout').textContent = '可切换到美元兑人民币查看首选数据。';
        this.canvas.setAttribute('aria-label','沪金溢价暂无数据');
        this.renderSource(observations || []);return;
      }
      this.status.hidden = true;
      const all = this.isSlow ? observations : aggregate(observations,this.period,spec.kind);
      this.points = this.count ? all.slice(-this.count) : all;
      const latest = all.at(-1);
      this.container.querySelector('.quote-price').textContent = this.value(latest.close) + (this.isSlow ? spec.unit === '%' ? '%' : ' ' + spec.unit : yieldSeries ? '%' : spec.kind === 'premium' ? ' 元/克' : spec.kind === 'holding' ? ' 吨' : '');
      const change = this.container.querySelector('.quote-change');
      change.textContent = this.isSlow ? `${signed(latest.change)} ${spec.kind === 'percentage' ? '百分点' : spec.unit} · 较上${labels[this.period]}${Number.isFinite(latest.change_pct) && ['level','index'].includes(spec.kind) ? `（${signed(latest.change_pct)}%）` : ''}` : yieldSeries ? `${signed(latest.change_bp)} bp · ${this.period === 'day' ? '较上一观测日' : labels[this.period] + '变化'}` :
        spec.kind === 'premium' ? `${signed(latest.change)} 元/克 · ${labels[this.period]}变化${this.period === 'day' && Number.isFinite(latest.reference_score) ? ` · 溢价替代分 ${latest.reference_score > 0 ? '+' : ''}${latest.reference_score}` : ''}` :
        spec.kind === 'fx' ? `${signed(latest.change_pct)}% · ${labels[this.period]}变化${latest.is_current_date ? ' · 当日更新中' : ''}` :
        spec.kind === 'value' ? `${signed(latest.change)} ${spec.unit} · ${labels[this.period]}变化` :
        ['index','holding'].includes(spec.kind) ? `${signed(latest.change)} ${spec.unit} (${signed(latest.change_pct)}%) · ${labels[this.period]}变化` :
        `${signed(latest.change)} (${signed(latest.change_pct)}%) · ${labels[this.period]}变化`;
      change.className = `quote-change ${latest.change > 0 ? 'up' : latest.change < 0 ? 'down' : ''}`;
      this.container.querySelector('.quote-metrics').innerHTML = this.isSlow ?
        [['统计期',latest.period],['前期值',`${this.value(latest.prev_close)} ${spec.unit}`],['来源发布日期',latest.published_date || '未提供'],...(latest.details || []).map(([name,value,unit])=>[name,`${Number.isFinite(value) ? value.toFixed(unit === '倍' ? 4 : unit === '个' ? 0 : 2) : '—'} ${unit}`])].map(([name,value])=>`<div class="quote-metric"><span>${escape(name)}</span><strong>${escape(value)}</strong></div>`).join('') : spec.kind === 'premium' ?
        [['溢价日期',latest.date],['上金所（元/克）',format(latest.inputs.shanghai)],['伦敦金（美元/盎司）',format(latest.inputs.london)],['美元兑人民币',latest.inputs.usdcny.toFixed(4)]].map(([label,value])=>`<div class="quote-metric"><span>${escape(label)}</span><strong>${escape(value)}</strong></div>`).join('') :
        spec.kind === 'fx' ? `<div class="quote-metric"><span>汇率日期</span><strong>${escape(latest.date)}</strong></div><div class="quote-metric"><span>前收汇率</span><strong>${this.value(latest.prev_close)}</strong></div>` : yieldSeries ?
        `<div class="quote-metric"><span>数据日期</span><strong>${escape(latest.date)}</strong></div><div class="quote-metric"><span>前次收益率</span><strong>${format(latest.prev_close)}%</strong></div>` :
        ['index','value','holding'].includes(spec.kind) ? [['数据日期',latest.date],['前次观测',`${this.value(latest.prev_close)} ${spec.unit}`]].map(([label,value])=>`<div class="quote-metric"><span>${escape(label)}</span><strong>${escape(value)}</strong></div>`).join('') :
        [['开盘',latest.open],['最高',latest.high],['最低',latest.low],['前收',latest.prev_close]].map(([label,value])=>`<div class="quote-metric"><span>${label}</span><strong>${format(value)}</strong></div>`).join('');
      if (this.spec.factor && !this.isSlow) {
        const metrics = [['来源发布日期',latest.published_date || '未提供']];
        if (this.id === 'gpr') metrics.push(['60 日均值',format(latest.mean60)],['样本标准差',format(latest.std60)]);
        if (this.id === 'spdr') metrics.push(['5 日持仓变化',`${signed(latest.change_5d_pct)}%`],['5 日基准日期',latest.baseline_5d_date || '观测不足']);
        this.container.querySelector('.quote-metrics').insertAdjacentHTML('beforeend',metrics.map(([label,value])=>`<div class="quote-metric"><span>${escape(label)}</span><strong>${escape(value)}</strong></div>`).join(''));
      }
      this.renderSource(observations);
      this.draw();
    }

    value(value) {return Number.isFinite(value) ? value.toFixed(this.chartSpec.digits ?? 2) : '—';}

    renderSource(observations) {
      const originals = this.payload.source.original_sources?.length ? ` / ${escape(this.payload.source.original_sources.join('、'))}` : '';
      const sourceName = this.payload.indicator.name.replace(/^G\d+\s+/,'') !== this.spec.name.replace(/^G\d+\s+/,'') ? ` 数据口径：${this.payload.indicator.name}。` : '';
      const dates = observations.length ? `${observations[0].date} 至 ${observations.at(-1).date}` : '观测日期缺失';
      const componentDates = this.id === 'g8' ? `<br>${['fx','shanghai','london'].map(key=>`${escape(this.payload.components[key].name || {fx:'美元兑人民币',shanghai:'上金所',london:'伦敦金'}[key])}：${escape(this.payload.components[key].data_as_of || '缺失')}`).join(' · ')}` : '';
      const sourceURL = this.payload.source.url?.startsWith('https://') ? this.payload.source.url : 'https://neodata.tencent.com/';
      this.container.querySelector('.macro-source').innerHTML = `来源：<a href="${escape(sourceURL)}" target="_blank" rel="noopener">${escape(this.payload.source.name)}</a>${originals} · ${escape(this.payload.indicator.code)} · ${escape(dates)} · ${observations.length} 条${this.isSlow ? nativeLabel[this.chartSpec.frequency]+'观测' : this.chartSpec.kind === 'ohlc' ? '日线' : '日频观测'}${componentDates}<br>抓取 ${escape(global.OilTime.format(this.payload.fetched_at,true))}${this.payload.cache?.stale ? ' · 刷新失败，显示历史缓存' : ''} · ${escape(this.payload.notes.join(' ') + sourceName)}`;
    }

    draw() {
      if (this.destroyed || !this.points?.length) return;
      const width = this.stage.clientWidth,height = this.stage.clientHeight;
      if (!width || !height) return;
      const ratio = global.devicePixelRatio || 1;
      this.canvas.width = Math.round(width * ratio);this.canvas.height = Math.round(height * ratio);
      const ctx = this.canvas.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,width,height);
      const style = getComputedStyle(document.documentElement);
      const color = name => style.getPropertyValue(name).trim();
      const left = 22,right = Math.max(25,width - 70),top = 28,bottom = height - 42;
      const low = Math.min(...this.points.map(bar=>bar.close)),high = Math.max(...this.points.map(bar=>bar.close));
      const pad = Math.max((high - low) * .12,.1),minimum = low - pad,span = high - low + pad * 2;
      const first = stamp(this.points[0].date),timeSpan = Math.max(86400000,stamp(this.points.at(-1).date) - first);
      const x = bar => left + (stamp(bar.date) - first) / timeSpan * (right - left);
      const y = value => bottom - (value - minimum) / span * (bottom - top);
      this.plot = {left,width:right-left,first,span:timeSpan};
      ctx.font = '13px system-ui';ctx.textAlign = 'left';
      for (let tick = 0;tick <= 4;tick++) {
        const value = minimum + span * tick / 4,line = y(value);
        ctx.strokeStyle = color('--line');ctx.lineWidth = 1;ctx.beginPath();ctx.moveTo(left,line);ctx.lineTo(right,line);ctx.stroke();
        ctx.fillStyle = color('--secondary');ctx.fillText(this.value(value) + (['yield','percentage'].includes(this.chartSpec.kind) ? '%' : ''),right + 10,line + 4);
      }
      const ticks = Math.min(width < 500 ? 3 : 5,this.points.length);
      for (let tick = 0;tick < ticks;tick++) {
        const index = ticks === 1 ? 0 : Math.round(tick * (this.points.length - 1) / (ticks - 1));
        ctx.textAlign = tick === 0 ? 'left' : tick === ticks - 1 ? 'right' : 'center';
        ctx.fillText(this.isSlow ? this.points[index].period : this.points[index].date.slice(5),x(this.points[index]),height - 15);
      }
      ctx.strokeStyle = color('--accent');ctx.lineWidth = 2;ctx.lineJoin = 'round';ctx.beginPath();
      this.points.forEach((bar,index)=>index ? ctx.lineTo(x(bar),y(bar.close)) : ctx.moveTo(x(bar),y(bar.close)));ctx.stroke();
      const selected = this.points[this.hover ?? this.points.length - 1];
      ctx.fillStyle = color('--accent');ctx.beginPath();ctx.arc(x(selected),y(selected.close),4,0,Math.PI * 2);ctx.fill();
      if (this.hover !== null) {
        ctx.strokeStyle = color('--muted');ctx.lineWidth = 1;ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(x(selected),top);ctx.lineTo(x(selected),bottom);ctx.stroke();ctx.setLineDash([]);
      }
      this.container.querySelector('.chart-readout').textContent = this.isSlow ?
        `${selected.period} · ${this.chartSpec.name} ${this.value(selected.close)} ${this.chartSpec.unit} · 变化 ${signed(selected.change)} ${this.chartSpec.kind === 'percentage' ? '百分点' : this.chartSpec.unit} · 来源发布日期 ${selected.published_date || '未提供'}` : this.chartSpec.kind === 'premium' ?
        `${selected.date} · 溢价 ${format(selected.close)} 元/克 = ${format(selected.inputs.shanghai)} − ${format(selected.inputs.london)} × ${selected.inputs.usdcny.toFixed(4)} ÷ 31.1035 · 变化 ${signed(selected.change)} 元/克${this.period === 'day' && selected.london_published_date ? ` · 伦敦数据发布日 ${selected.london_published_date}` : ''}` :
        this.chartSpec.kind === 'fx' ? `${selected.date} · 美元兑人民币 ${this.value(selected.close)} · 变化 ${signed(selected.change_pct)}%${selected.is_current_date ? ' · 当日更新中' : ''}` : this.chartSpec.kind === 'yield' ?
        `${selected.date} · ${this.spec.name} ${format(selected.close)}% · 变化 ${signed(selected.change_bp)} bp` :
        ['index','value','holding'].includes(this.chartSpec.kind) ? `${selected.date} · ${this.spec.name} ${this.value(selected.close)} ${this.chartSpec.unit} · 变化 ${signed(selected.change)} ${this.chartSpec.unit}${selected.published_date ? ` · 来源发布日期 ${selected.published_date}` : ''}` :
        `${selected.date} · ${this.spec.name} ${format(selected.close)} 点 · 开 ${format(selected.open)} · 高 ${format(selected.high)} · 低 ${format(selected.low)}${selected.is_current_date ? ' · 当日更新中' : ''}`;
      this.canvas.setAttribute('aria-label',`${this.chartSpec.name}${this.period==='event'?'事件':labels[this.period]+'线'}走势，${this.points[0].date}至${this.points.at(-1).date}，${this.points.length}个观测点，最新${this.value(this.points.at(-1).close)}${this.chartSpec.unit}。左右方向键查看数据。`);
    }

    destroy() {
      this.destroyed = true;this.controller?.abort();this.resize.disconnect();
      this.container.removeEventListener('click',this.click);
      this.canvas.removeEventListener('pointermove',this.pointer);
      this.canvas.removeEventListener('pointerleave',this.leave);
      this.canvas.removeEventListener('keydown',this.key);
    }
  }
  class CalendarPanel {
    constructor(container) {
      this.container=container;this.scope='upcoming';this.type='all';this.date='';this.controller=null;this.destroyed=false;
      container.innerHTML=`<section class="market-panel macro-calendar-panel" aria-label="美国事件日历"><header class="market-header"><div><h2 class="market-contract-title">美国事件日历</h2><p class="market-meta">CPI · 非农就业 · FOMC 利率决定</p></div><button type="button" class="chart-refresh" data-calendar-refresh>更新日历</button></header><div class="calendar-window"><h3>AU 持仓时段日程核对</h3><div class="calendar-toolbar"><label>AU 交易日 <input type="date" data-calendar-date aria-label="AU 交易日"></label><button type="button" data-calendar-check>核对持仓时段</button></div><div data-calendar-window aria-live="polite">正在读取日程…</div></div><div class="calendar-toolbar"><div class="slow-view-controls" role="group" aria-label="日程范围"><button type="button" data-calendar-scope="upcoming" aria-pressed="true">即将公布</button><button type="button" data-calendar-scope="past" aria-pressed="false">历史日程</button><button type="button" data-calendar-scope="all" aria-pressed="false">全部</button></div><label>事件 <select data-calendar-type aria-label="事件类型"><option value="all">全部事件</option><option value="CPI">CPI</option><option value="NFP">非农就业</option><option value="FOMC">FOMC</option></select></label></div><div class="calendar-status" role="status">正在读取日历…</div><div class="calendar-table-shell"><table class="calendar-table"><thead><tr><th>事件</th><th>北京时间（UTC+8）</th><th>美东时间</th><th>来源</th></tr></thead><tbody data-calendar-events></tbody></table></div><details class="calendar-pending"><summary>公布时分待核验的会议</summary><div data-calendar-pending></div></details><footer class="chart-footer"><span class="calendar-source"></span></footer></section>`;
      this.click=event=>{
        const scope=event.target.closest('[data-calendar-scope]');
        if(scope){this.scope=scope.dataset.calendarScope;this.render();}
        else if(event.target.closest('[data-calendar-refresh]'))this.load(true);
        else if(event.target.closest('[data-calendar-check]')){this.date=container.querySelector('[data-calendar-date]').value;this.load();}
      };
      this.change=event=>{if(event.target.matches('[data-calendar-type]')){this.type=event.target.value;this.render();}};
      container.addEventListener('click',this.click);container.addEventListener('change',this.change);this.load();
    }
    async load(refresh=false) {
      this.controller?.abort();const controller=new AbortController();this.controller=controller;
      const status=this.container.querySelector('.calendar-status');status.hidden=false;status.textContent='正在读取日历…';
      const query=new URLSearchParams();if(refresh)query.set('refresh','1');if(this.date)query.set('trading_date',this.date);
      this.container.querySelector('[data-calendar-refresh]').disabled=true;
      try {
        const response=await fetch('/api/indicators/economic_calendar'+(query.size?'?'+query:''),{signal:controller.signal});const data=await response.json();
        if(!response.ok)throw new Error(data.error || '日历读取失败');
        if(data.indicator?.id!=='economic_calendar'||!Array.isArray(data.events))throw new Error('日历数据格式无效');
        if(this.destroyed||this.controller!==controller)return;
        this.payload=data;this.date=data.holding_window?.trading_date || this.date;this.container.querySelector('[data-calendar-date]').value=this.date;status.hidden=true;this.render();
      } catch(error) {if(error.name!=='AbortError'&&!this.destroyed){status.hidden=false;status.textContent=error.message;}}
      finally {if(!this.destroyed&&this.controller===controller)this.container.querySelector('[data-calendar-refresh]').disabled=false;}
    }
    render() {
      if(!this.payload)return;const data=this.payload,now=Date.now();
      this.container.querySelectorAll('[data-calendar-scope]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.calendarScope===this.scope)));
      let events=data.events.filter(e=>(this.type==='all'||e.kind===this.type)&&(this.scope==='all'||(this.scope==='upcoming'?Date.parse(e.scheduled_at)>=now:Date.parse(e.scheduled_at)<now)));
      if(this.scope==='past')events=[...events].reverse();
      const date=value=>global.OilTime.format(value,true);
      this.container.querySelector('[data-calendar-events]').innerHTML=events.length?events.map(e=>`<tr><td><strong>${escape(e.name)}</strong></td><td>${escape(date(e.scheduled_at))}</td><td>${escape(e.eastern_time.slice(0,16).replace('T',' '))} ${escape(e.eastern_time.slice(-6)==='-04:00'?'EDT':'EST')}</td><td><a href="${escape(e.source_url)}" target="_blank" rel="noopener">${escape(e.kind==='FOMC'?'Federal Reserve':'BLS')}</a></td></tr>`).join(''):'<tr><td colspan="4">此范围没有已核验的公布时间。</td></tr>';
      const w=data.holding_window;
      this.container.querySelector('[data-calendar-window]').innerHTML=w?`<strong>${w.threshold_increment===1?'持仓时段有重要事件 · 门槛 K +1':w.threshold_increment===0?'已核验日程无上述事件 · 门槛 K 不加':'日程覆盖待确认 · 暂不判断门槛'}</strong><p>入场 ${escape(date(w.entry_at))} → 出场 ${escape(date(w.exit_at))}<br>信息截止 ${escape(date(w.cutoff_at))}</p>${w.events.length?'<p>'+w.events.map(e=>escape(e.name)+' · '+escape(date(e.scheduled_at))).join('<br>')+'</p>':''}`:'该日期的 AU 交易时段尚未核验。';
      const pending=data.pending_events || [];this.container.querySelector('.calendar-pending').hidden=!pending.length;
      this.container.querySelector('[data-calendar-pending]').innerHTML=pending.map(e=>`<p>${escape(e.date)} · FOMC · ${escape(e.reason)}</p>`).join('');
      const counts=data.coverage.counts;
      this.container.querySelector('.calendar-source').textContent=`已核验 ${data.events.length} 次公布（CPI ${counts.CPI}、非农 ${counts.NFP}、FOMC ${counts.FOMC}） · 抓取 ${date(data.fetched_at)}${data.cache?.stale?' · 刷新失败，显示历史缓存':''}。 ${data.notes.join(' ')}`;
    }
    destroy(){this.destroyed=true;this.controller?.abort();this.container.removeEventListener('click',this.click);this.container.removeEventListener('change',this.change);}
  }
  global.MacroIndicators = {definitions,aggregate,mount:(container,options)=>options?.id==='economic_calendar'?new CalendarPanel(container):new IndicatorChart(container,options)};
})(window);
