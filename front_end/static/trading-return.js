'use strict';

/* Trading Return / Base Server workbench.  The page is intentionally kept in
 * its own module so the existing benchmark and news screens remain isolated. */
(function () {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  let options = null;
  let catalog = null;
  let experiments = null;
  let experimentAgent = null;
  let experimentDetail = null;
  let experimentDetailPending = null;
  let experimentDetailSignature = '';
  let experimentDetailTab = 'backtest';
  let experimentDetailPage = 1;
  let active = false;
  let currentSubsection = '';
  let catalogPending = null;
  let experimentsPending = null;
  const experimentLayoutKey = 'future-signal.experiment-cards.v1';
  const experimentPageSizes = [5, 10, 20, 50, 0];
  let experimentLayoutLoaded = false;
  let experimentOrder = [];
  let experimentPageSize = 10;
  let experimentPage = 1;
  let experimentDragId = null;
  let experimentPageSizeBusy = false;
  let experimentSortMessage = '拖动左侧手柄排序；选择“全部”可跨页调整。';
  const deletingExperiments = new Set();
  const bmkCache = new Map();
  const bmkPending = new Map();
  let bmkPage = 1;
  let bmkFamily = 'SC';
  let bmkCountdownTimer = null;
  let bmkRefreshTimer = null;

  function root() { return document.getElementById('research-workspace'); }
  function mcpLabel(id, fallback = id) { const version = /^neodata-local-search-v([234])$/.exec(id); return version ? `Combined Search MCP v${version[1]}` : id === 'neodata-local-search' ? '2 Source Combined Search' : fallback; }
  function pretty(value) { return JSON.stringify(window.OilTime.record(value), null, 2); }
  function nowCutoff() { return window.OilTime.input(Date.now() - 30 * 60 * 1000); }
  function statusBadge(status) {
    const label = {ready:'可测试',ok:'可用',error:'不可用',unavailable:'不可用',no_results:'无结果',skipped:'未执行',not_run:'未执行'}[status] || status || '待测试';
    return `<span class="trading-return-status ${esc(status || 'pending')}">${esc(label)}</span>`;
  }
  function modelCards() {
    const rows = catalog?.models || [];
    if (!rows.length) return '<div class="trading-return-empty">暂无 AIHub 模型目录。</div>';
    return rows.map(row => `<article class="trading-return-card model-card" data-model-card="${esc(row.id)}">
      <div class="trading-return-card-main"><div class="trading-return-card-kicker">${esc(row.family || 'AIHub')}</div><h3>${esc(row.id)}</h3><p>AIHub · ${esc(row.family || '通用模型')} · 可用于模型服务和 time gate agent。</p></div>
      <div class="trading-return-card-actions"><span class="trading-return-card-status" data-model-status="${esc(row.id)}">${statusBadge(row.status)}</span><button type="button" class="button secondary" data-model-test="${esc(row.id)}">测试模型</button></div>
    </article>`).join('');
  }
  function mcpCards() {
    const rows = catalog?.mcp || [];
    if (!rows.length) return '<div class="trading-return-empty">暂无 MCP 服务目录。</div>';
    return rows.map(row => `<article class="trading-return-card mcp-card" data-mcp-card="${esc(row.id)}" tabindex="0" role="button" aria-label="打开 ${esc(row.name)} MCP 服务">
      <div class="trading-return-card-main"><div class="trading-return-card-kicker">MCP SERVICE</div><h3>${esc(row.name)}</h3><p>${esc(row.description)}</p></div>
      <div class="trading-return-card-actions"><span class="trading-return-inline-label">${row.transport === 'stdio' ? '查看说明与接入' : '查看说明与测试'}</span><span class="trading-return-open">›</span></div>
    </article>`).join('');
  }
  function render() {
    const target = root();
    if (!target || !active) return;
    if (!catalog) {
      target.innerHTML = `<div class="trading-return-loading"><div class="spinner"></div>正在读取 Trading Return 服务目录…</div>`;
      return;
    }
    if (experimentDetail) {
      renderExperimentDetail(target);
      return;
    }
    const gate = catalog.time_gate || {};
    if (currentSubsection === 'model-server') {
      target.innerHTML = `<div class="trading-return-page"><section class="trading-return-section" aria-labelledby="model-server-heading"><div class="trading-return-section-heading"><div><h3 id="model-server-heading">AIHub Models</h3><p>${rowsLabel(catalog.models?.length || 0)} · provider: AIHub</p></div><span class="trading-return-gate-label">time gate · ${esc(gate.model || 'gpt-6.1-sol')}</span></div><div class="trading-return-card-list">${modelCards()}</div></section></div>`;
      bindModelEvents();
    } else if (currentSubsection === 'evaluator-server') {
      renderEvaluatorPage(target);
    } else if (currentSubsection === 'mcp-server') {
      target.innerHTML = `<div class="trading-return-page"><section class="trading-return-section" aria-labelledby="mcp-server-heading"><div class="trading-return-section-heading"><div><h3 id="mcp-server-heading">MCP Services</h3><p>${rowsLabel(catalog.mcp?.length || 0)} · click a card to inspect</p></div><span class="trading-return-gate-label">UTC+8 截止时间</span></div><div class="trading-return-card-list">${mcpCards()}</div></section></div>`;
      bindMcpEvents();
    } else if (currentSubsection === 'experiment-leaderboard') {
      renderExperimentLeaderboard(target);
    } else if (currentSubsection === 'experiment-setup') {
      renderExperimentSetup(target);
    } else {
      renderBmkPage(target);
    }
  }
  function rowsLabel(count) { return `${count} ${count === 1 ? 'item' : 'items'}`; }
  function renderEvaluatorPage(target) {
    const environments = catalog.environments || (catalog.evaluator ? [catalog.evaluator] : []);
    target.innerHTML = `<div class="trading-return-page"><section class="trading-return-section" aria-labelledby="evaluator-server-heading"><div class="trading-return-section-heading"><div><h3 id="evaluator-server-heading">Env Server</h3><p>题目生成与评估 Agent 管理出题和结算；交易环境另含记忆泄漏检查 Agent；Env v7 评估次日涨跌方向准确率，Env v8 增加逐题搜索 Rubric 评分。Env v9 在传入策略时还会逐题评估数据缺口。</p></div><span class="trading-return-gate-label">出题 · 结算 · 分析检查</span></div><div class="trading-return-card-list">${environments.map(environment => `<article class="trading-return-card evaluator-card" data-evaluator-card="${esc(environment.id)}" tabindex="0" role="button" aria-label="打开 ${esc(environment.name)} 环境"><div class="trading-return-card-main"><div class="trading-return-card-kicker">ENVIRONMENT</div><h3>${esc(environment.name)}</h3><p>${esc(environment.description || '')}</p><div class="env-agent-labels">${(environment.agents || []).map(agent => `<span>${esc(agent.name)}</span>`).join('')}</div><div class="experiment-card-meta"><span>${esc(environment.kind === 'trading' ? '先结算上一题，再生成下一题' : '独立出题，预测锁定后评分')}</span><span>${esc(environment.metric_description || '')}</span></div></div><div class="trading-return-card-actions"><span class="trading-return-inline-label">查看详情与题目示例</span><span class="trading-return-open">›</span></div></article>`).join('')}</div></section></div>`;
    target.querySelectorAll('[data-evaluator-card]').forEach(card => {
      const environment = environments.find(row => row.id === card.dataset.evaluatorCard);
      const open = () => openEvaluatorDialog(environment);
      card.addEventListener('click', open);
      card.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); } });
    });
  }
  function environmentAgentMarkup(agent) {
    return `<article class="env-agent-card" data-env-agent="${esc(agent.id)}"><div class="env-agent-heading"><h4>${esc(agent.name)}</h4><span>${esc(agent.execution)}</span></div><p>${esc(agent.description)}</p><dl><div><dt>接收</dt><dd>${(agent.inputs || []).map(esc).join('；')}</dd></div><div><dt>产出</dt><dd>${(agent.outputs || []).map(esc).join('；')}</dd></div></dl><details><summary>查看 Agent 职责约束</summary><pre class="trading-return-prompt">${esc(agent.prompt)}</pre></details></article>`;
  }
  function environmentDescription(environment) {
    return `<div class="trading-return-dialog-copy"><h3>${esc(environment.kind === 'trading' ? '日频交易环境' : '日频预测环境')}</h3><p>${esc(environment.description)}</p><div class="env-agents">${(environment.agents || []).map(environmentAgentMarkup).join('')}</div><h4>协作流程</h4><ol class="env-workflow">${(environment.workflow || []).map(step => `<li>${esc(step)}</li>`).join('')}</ol><div class="env-dependency"><h4>跨题依赖与结算顺序</h4><p>${esc(environment.dependency_description)}</p></div><dl class="trading-return-dialog-facts"><div><dt>评估指标</dt><dd>${esc(environment.metric_description)}</dd></div><div><dt>时间规则</dt><dd>截止时间由 Env 沿用宿主检索边界，以 UTC+8 展示。</dd></div></dl><h4>模型输出契约</h4><pre class="trading-return-prompt">${esc(environment.injection_prompt || '')}</pre>${environment.rules_document_url ? `<p><a href="${esc(environment.rules_document_url)}" target="_blank" rel="noopener">查看交易台规则 v0.2 原文</a></p>` : ''}<p class="env-implementation-note">${esc(environment.implementation_note)}</p></div>`;
  }
  function environmentExamples(environment) {
    const sample = environment.question_example;
    if (!sample) return '<div class="trading-return-empty">暂未提供题目示例。</div>';
    return `<div class="trading-return-dialog-copy env-example"><h3>题目示例</h3><p class="env-example-label">${esc(sample.label)}</p><h4>BMK 基础题目</h4><pre class="trading-return-prompt env-question-example">${esc(sample.base_template)}</pre><h4>题目生成 Agent 注入后的完整题目</h4><p>${esc(sample.generation_note)}</p><pre class="trading-return-prompt env-question-example">${esc(sample.generated_question)}</pre><h4>被测模型输出示例</h4><pre class="trading-return-prompt">${esc(pretty(sample.model_output))}</pre><p class="env-example-footnote">目标日真实行情由评估 Agent 在输出锁定后读取，不包含在以上题目中。</p></div>`;
  }
  function openEvaluatorDialog(environment) {
    if (!environment) return;
    mountOverlay(`<div class="overlay"><section class="modal trading-return-dialog evaluator-dialog" role="dialog" aria-modal="true" aria-labelledby="trading-return-evaluator-title"><div class="modal-header"><div><div class="trading-return-dialog-kicker">ENV SERVER · ${Number(environment.agents?.length || 0)} AGENTS</div><h2 id="trading-return-evaluator-title">${esc(environment.name)}</h2></div><button class="icon-button" data-close aria-label="关闭 ${esc(environment.name)} 详情">${icon('close')}</button></div><div class="trading-return-tabs" role="tablist"><button type="button" class="trading-return-tab active" data-evaluator-tab="description" role="tab" aria-selected="true">说明</button><button type="button" class="trading-return-tab" data-evaluator-tab="examples" role="tab" aria-selected="false">题目示例</button></div><div class="trading-return-dialog-body"><section data-evaluator-panel="description">${environmentDescription(environment)}</section><section data-evaluator-panel="examples" hidden>${environmentExamples(environment)}</section></div></section></div>`, 'trading-return-evaluator');
    const overlay = document.querySelector('.evaluator-dialog');
    overlay.querySelectorAll('[data-evaluator-tab]').forEach(tab => tab.addEventListener('click', () => {
      const selected = tab.dataset.evaluatorTab;
      overlay.querySelectorAll('[data-evaluator-tab]').forEach(item => { const on = item === tab; item.classList.toggle('active', on); item.setAttribute('aria-selected', String(on)); });
      overlay.querySelectorAll('[data-evaluator-panel]').forEach(panel => { panel.hidden = panel.dataset.evaluatorPanel !== selected; });
      overlay.querySelector('.trading-return-dialog-body').scrollTop = 0;
    }));
  }
  function bmkMode() { return currentSubsection === 'bmk-live' ? 'live' : 'backtest'; }
  const bmkSections = ['bmk-backtesting','bmk-backtesting-v2','bmk-backtestingv3','bmk-backtestingv4','bmk-backtestingv5','bmk-backtestingv6','bmk-live'];
  const bmkDetails = {
    'backtesting-v1': {title:'Backtesting v1', family:'WTI', description:'Backtesting v1 · 原冻结题库中的 WTI 题目与答案，保留日期、行情及时间窗口。'},
    'backtesting-v2': {title:'Backtesting v2', family:'SC', description:'Backtesting v2 · 原冻结题库中的 SC 题目与答案，保留日期、行情及时间窗口。'},
    backtestingv3: {title:'Backtesting v3', family:'Brent', description:'Backtesting v3 · 原冻结题库中的 Brent 题目与答案，保留日期、行情及时间窗口。'},
    backtestingv4: {title:'Backtesting v4', family:'SC', description:'Backtesting v4 · SC 主连 · 2026-10-24 至 2026-11-24（含首尾）；输入日与目标日均在区间内。'},
    backtestingv5: {title:'Backtesting v5', family:'AU', description:'Backtesting v5 · AU 主连 · 2026-08-01 至 2026-09-30（含首尾）；输入日与目标日均在区间内。'},
    backtestingv6: {title:'Backtesting v6', family:'GC', description:'Backtesting v6 · CME / COMEX 黄金 GC 主连 · 2026-08-01 至 2026-09-30（含首尾）；输入日与目标日均在区间内。'},
  };
  function bmkCacheKey() { return ({'bmk-backtesting':'backtesting-v1','bmk-backtesting-v2':'backtesting-v2','bmk-backtestingv3':'backtestingv3','bmk-backtestingv4':'backtestingv4','bmk-backtestingv5':'backtestingv5','bmk-backtestingv6':'backtestingv6'})[currentSubsection] || bmkMode(); }
  function bmkDate(value) { return value ? esc(String(value).slice(0,10).replaceAll('-','.')) : '—'; }
  function bmkNumber(value, digits = 2) { return value !== null && value !== undefined && Number.isFinite(Number(value)) ? Number(value).toFixed(digits) : '—'; }
  function bmkCountdown(deadline) {
    const remaining = Date.parse(deadline || '') - Date.now();
    if (!Number.isFinite(remaining) || remaining <= 0) return '待结算';
    const seconds = Math.floor(remaining / 1000), days = Math.floor(seconds / 86400), hours = Math.floor((seconds % 86400) / 3600), minutes = Math.floor((seconds % 3600) / 60), secs = seconds % 60;
    return `${days ? `${days}天 ` : ''}${String(hours).padStart(2,'0')}:${String(minutes).padStart(2,'0')}:${String(secs).padStart(2,'0')}`;
  }
  function bmkSettlement(item) {
    if (item.actual || item.settlement_status === 'settled' || item.live_status === 'settled' || item.forecast_status === 'settled') return {label:'已结算',className:'settled'};
    const deadline = item.time_windows?.forecast?.end_utc || item.display_time_windows?.forecast?.end_utc || item.forecast_deadline || item.live_deadline_at;
    return {label:bmkCountdown(deadline),className:'pending',deadline};
  }
  function bmkSettlementDeadline(item) { return item.time_windows?.forecast?.end_utc || item.display_time_windows?.forecast?.end_utc || item.forecast_deadline || item.live_deadline_at; }
  function bmkNextGenerationAt(item) {
    const end = bmkSettlementDeadline(item);
    if (!end) return '';
    let parsed = Date.parse(end);
    if (!Number.isFinite(parsed)) return '';
    while (parsed <= Date.now()) parsed += 24 * 60 * 60 * 1000;
    return new Date(parsed).toISOString();
  }
  function bmkFamilyName(family) { return ({WTI:'WTI',Brent:'Brent',SC:'SC'})[family] || family; }
  function bmkQuestionText(value) { return window.OilTime.text(value || '未记录题目').replace(/请预测[\s\S]*?返回这四项具体结果。/, '请预测下一交易日的行情表现。'); }
  function bmkUpcomingMarkup(questions) {
    if (bmkMode() !== 'live') return '';
    const families = bmkFamily === 'all' ? ['WTI','Brent','SC'] : [bmkFamily];
    const cards = families.map(family => {
      const rows = questions.filter(item => item.family === family).sort((a,b) => String(b.target_date || '').localeCompare(String(a.target_date || '')));
      const current = rows.find(item => item.is_current && !bmkSettlement(item).className.includes('settled'));
      const latest = rows[0];
      if (current) {
        const deadline = bmkSettlementDeadline(current);
        const nextAt = bmkNextGenerationAt(current);
        return `<article class="trading-return-upcoming-card"><div><span class="trading-return-card-kicker">${esc(bmkFamilyName(family))}</span><h4>待结算题目</h4><p>${esc(bmkQuestionText(current.question))}</p></div><span class="trading-return-status pending" ${deadline ? `data-bmk-countdown="${esc(deadline)}" data-bmk-countdown-prefix="距结算 "` : ''}>${deadline ? `距结算 ${bmkCountdown(deadline)}` : '等待结算时间'}</span></article><article class="trading-return-upcoming-card"><div><span class="trading-return-card-kicker">${esc(bmkFamilyName(family))}</span><h4>即将生成题目</h4><p>当前日 K 完成后自动生成下一交易日题目。</p></div><span class="trading-return-status pending" ${nextAt ? `data-bmk-countdown="${esc(nextAt)}" data-bmk-countdown-prefix="距生成 "` : ''}>${nextAt ? `距生成 ${bmkCountdown(nextAt)}` : '等待行情同步'}</span></article>`;
      }
      const nextAt = latest ? bmkNextGenerationAt(latest) : '';
      return `<article class="trading-return-upcoming-card"><div><span class="trading-return-card-kicker">${esc(bmkFamilyName(family))}</span><h4>即将生成题目</h4><p>完整日 K 到齐后自动生成下一交易日题目。</p></div><span class="trading-return-status pending" ${nextAt ? `data-bmk-countdown="${esc(nextAt)}" data-bmk-countdown-prefix="距生成 "` : ''}>${nextAt ? `距生成 ${bmkCountdown(nextAt)}` : '等待行情同步'}</span></article>`;
    }).join('');
    return `<section class="trading-return-upcoming" aria-label="实盘题目状态">${cards}</section>`;
  }
  function bmkQuestionCard(item) {
    const live = bmkMode() === 'live', settlement = live ? bmkSettlement(item) : {label:'已核验',className:'settled'};
    const answer = esc(item.answer || '次日行情：待结算');
    return `<article class="trading-return-bmk-card"><div class="trading-return-bmk-card-head"><div><span class="trading-return-card-kicker">${esc(item.family || '')} · ${esc(item.contract_code || item.contract_id || '')}</span><h3>${bmkDate(item.input_date)} → ${bmkDate(item.actual_target_date || item.target_date)}</h3></div><span class="trading-return-status ${settlement.className}" ${settlement.deadline ? `data-bmk-countdown="${esc(settlement.deadline)}"` : ''}>${esc(settlement.label)}</span></div><p class="trading-return-bmk-question">${esc(bmkQuestionText(item.question))}</p><div class="trading-return-bmk-answer"><p>${answer}</p></div><div class="trading-return-bmk-meta"><span>${live ? '收盘后同步发布 · UTC+8' : (bmkDetails[bmkCacheKey()]?.title || 'Backtesting v1') + ' · Env Server 动态输出'}</span><span>${esc(item.case_id || '')}</span></div></article>`;
  }
  function renderBmkPage(target) {
    const key = bmkCacheKey(), cached = bmkCache.get(key), details = bmkDetails[key], title = bmkMode() === 'live' ? 'Live Trading' : details?.title || 'Backtesting v1';
    if (!cached) { target.innerHTML = '<div class="trading-return-loading"><div class="spinner"></div>正在读取 BMK 题目…</div>'; loadBmk(); return; }
    if (details) bmkFamily = details.family;
    else if (!['WTI','Brent','SC','all'].includes(bmkFamily)) bmkFamily = 'SC';
    const allQuestions = cached.questions || [], selectedQuestions = bmkFamily === 'all' ? allQuestions : allQuestions.filter(item => item.family === bmkFamily), liveCurrent = bmkMode() === 'live' ? selectedQuestions.filter(item => item.is_current && !bmkSettlement(item).className.includes('settled')) : [], questions = bmkMode() === 'live' ? selectedQuestions.filter(item => !liveCurrent.includes(item)) : selectedQuestions, pageSize = 10, pages = Math.max(1, Math.ceil(questions.length / pageSize)); bmkPage = Math.max(1, Math.min(bmkPage,pages));
    const shown = questions.slice((bmkPage - 1) * pageSize, bmkPage * pageSize);
    const summary = cached.summary || {};
    const selector = details ? `<span class="trading-return-gate-label">${esc(details.family)} · ${esc(({WTI:'NYMEX 原油',Brent:'ICE 原油',SC:'上海原油',AU:'上海黄金',GC:'CME / COMEX 黄金'})[details.family] || details.family)}</span>` : `<select id="trading-return-bmk-family" aria-label="切换市场"><option value="WTI" ${bmkFamily === 'WTI' ? 'selected' : ''}>WTI</option><option value="Brent" ${bmkFamily === 'Brent' ? 'selected' : ''}>Brent</option><option value="SC" ${bmkFamily === 'SC' ? 'selected' : ''}>SC</option></select>`;
    const download = `<a class="button secondary" href="/api/trading-return/bmk/questions?mode=${bmkMode()}${details ? '&bmk=' + key : ''}&download=1" download>下载题目</a>`;
    const heading = bmkMode() === 'live' ? `<div class="trading-return-section-heading bmk-live-controls"><div></div><div class="trading-return-bmk-actions">${selector}${download}<button type="button" class="button secondary" data-bmk-refresh>刷新</button></div></div>` : `<div class="trading-return-section-heading"><div><h3>${title}</h3><p>${esc(details?.description || 'Backtesting v1 题库与结算记录。')}</p></div><div class="trading-return-bmk-actions">${selector}<span class="trading-return-gate-label">${Number(summary.total_questions || questions.length)} 题</span>${download}<button type="button" class="button secondary" data-bmk-refresh>刷新</button></div></div>`;
    const missingDates = summary.selection?.unverified_missing_weekdays || [];
    const coverageNote = details && summary.coverage_status === 'partial' ? `<p class="trading-return-empty bmk-coverage-note">区间数据尚未齐全：${missingDates.length ? '缺少完整日线 ' + esc(missingDates.join('、')) + '。' : '部分相邻交易日未通过行情或时段核验。'}当前仅收录可核验题目。</p>` : '';
    target.innerHTML = `<div class="trading-return-page"><section class="trading-return-section bmk-section">${heading}${coverageNote}${bmkUpcomingMarkup(allQuestions)}<div class="trading-return-bmk-card-list">${shown.length ? shown.map(bmkQuestionCard).join('') : '<div class="trading-return-empty">暂无历史题目。</div>'}</div><div class="trading-return-pagination"><span>显示 ${questions.length ? (bmkPage - 1) * pageSize + 1 : 0}–${Math.min(bmkPage * pageSize, questions.length)} / ${questions.length}</span><div><button type="button" class="button secondary" data-bmk-page="previous" ${bmkPage <= 1 ? 'disabled' : ''}>上一页</button><span>${bmkPage} / ${pages}</span><button type="button" class="button secondary" data-bmk-page="next" ${bmkPage >= pages ? 'disabled' : ''}>下一页</button></div></div></section></div>`;
    target.querySelector('[data-bmk-refresh]')?.addEventListener('click', () => loadBmk(true));
    target.querySelector('#trading-return-bmk-family')?.addEventListener('change', event => { bmkFamily = event.target.value; bmkPage = 1; render(); });
    target.querySelectorAll('[data-bmk-page]').forEach(button => button.addEventListener('click', () => { bmkPage += button.dataset.bmkPage === 'next' ? 1 : -1; render(); }));
  }
  async function loadBmk(force = false) {
    if (!active || !bmkSections.includes(currentSubsection)) return;
    const key = bmkCacheKey(), existing = bmkCache.get(key);
    if (!force && existing && Date.now() - existing.loadedAt < 10000) { render(); return; }
    if (bmkPending.has(key)) return;
    const live = bmkMode() === 'live';
    const questionsUrl = `/api/trading-return/bmk/questions?mode=${live ? 'live' : 'backtest'}${bmkDetails[key] ? '&bmk=' + key : ''}`;
    bmkPending.set(key,true);
    try { const questionData = await options.api(questionsUrl); bmkCache.set(key,{summary:questionData.summary || {total_questions:questionData.total || questionData.items?.length || 0},questions:questionData.items || [],loadedAt:Date.now()}); bmkPage = 1; render(); }
    catch (error) { const target = root(); if (target) target.innerHTML = `<div class="trading-return-empty"><h3>BMK 题目读取失败</h3><p>${esc(error.message)}</p><button type="button" class="button secondary" data-bmk-refresh>重试</button></div>`; target?.querySelector('[data-bmk-refresh]')?.addEventListener('click',() => loadBmk(true)); }
    finally { bmkPending.delete(key); }
  }
  function updateBmkCountdowns() { if (!active || currentSubsection !== 'bmk-live') return; root()?.querySelectorAll('[data-bmk-countdown]').forEach(node => { node.textContent = `${node.dataset.bmkCountdownPrefix || ''}${bmkCountdown(node.dataset.bmkCountdown)}`; }); }
  function bindModelEvents() {
    document.querySelectorAll('[data-model-test]').forEach(button => button.addEventListener('click', async event => {
      event.stopPropagation();
      const model = button.dataset.modelTest;
      const status = document.querySelector(`[data-model-status="${CSS.escape(model)}"]`);
      button.disabled = true; button.textContent = '测试中…';
      if (status) status.innerHTML = statusBadge('running');
      try {
        const result = await options.api('/api/trading-return/model-test', {method:'POST', body:JSON.stringify({model})});
        if (status) status.innerHTML = statusBadge(result.status);
        button.textContent = result.status === 'ok' ? '再次测试' : '重试测试';
        options.toast?.(`${model}：${result.message || '测试完成'}`, result.status !== 'ok');
      } catch (error) {
        if (status) status.innerHTML = statusBadge('error');
        button.textContent = '重试测试';
        options.toast?.(error.message, true);
      } finally { button.disabled = false; }
    }));
  }
  function bindMcpEvents() {
    document.querySelectorAll('[data-mcp-card]').forEach(card => {
      const open = () => openMcpDialog((catalog.mcp || []).find(row => row.id === card.dataset.mcpCard));
      card.addEventListener('click', open);
      card.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); } });
    });
  }
  function mcpDescription(service) {
    if (service.id === 'loca_lembedding_search') return `<div class="trading-return-dialog-copy">
      <div class="trading-return-dialog-kicker">LOCAL NEWS · BGE-M3</div><h3>按语义查找新闻段落</h3>
      <p>${esc(service.description)}</p><dl class="trading-return-dialog-facts">
      <div><dt>输入</dt><dd>英文 query 和返回段数。实验由宿主固定题目、新闻快照及截止时间。</dd></div>
      <div><dt>检索</dt><dd>核验首发及修订时间，在合规段落中按 1,024 维向量的余弦相似度排序。</dd></div>
      <div><dt>审核</dt><dd>逐段复核时点，再由 gpt-6.1-sol 排除答案泄漏与无关内容。</dd></div>
      <div><dt>引用</dt><dd>每段保留新闻 ID、段落 ID、发布时间、来源和正文字符范围。</dd></div></dl>
      <h4>模型调用说明</h4><pre class="trading-return-prompt">${esc(service.prompt)}</pre></div>`;

    if (service.id === 'indicator-search') return `<div class="trading-return-dialog-copy"><div class="trading-return-dialog-kicker">INDICATOR SEARCH</div><h3>Indicator Search</h3><p>${esc(service.description)}</p><dl class="trading-return-dialog-facts"><div><dt>输入</dt><dd>contract_name + start_date + end_date + data_cutoff</dd></div><div><dt>输出</dt><dd>按时间排序的开盘、最高、最低、收盘、成交量及持仓量列表；缺值保留 null。</dd></div><div><dt>时间审核</dt><dd>区间合法性 → 完整 K 线边界检查 → 独立 gpt-6.1-sol Time Gate Agent 逐条审核。</dd></div><div><dt>历史口径</dt><dd>复用现有具体月份合约行情；历史值可在截止后回溯获取，不保证原始发布版本或严格 PIT。周/月 K 线必须整周期位于查询区间内。</dd></div></dl><h4>调用说明</h4><pre class="trading-return-prompt">${esc(service.prompt)}</pre><h4>MCP 客户端接入配置</h4><pre class="trading-return-prompt">${esc(JSON.stringify({mcpServers:{[service.id]:service.client_config}},null,2))}</pre><p>${esc(service.experiment_note || '')}</p></div>`;
    if (service.transport === 'stdio') {
      const summary = service.catalog_summary || {};
      const config = {mcpServers:{[service.id]:service.client_config}};
      return `<div class="trading-return-dialog-copy"><div class="trading-return-dialog-kicker">MARKET DATA MCP · STDIO</div><h3>${esc(service.name)}</h3><p>${esc(service.description)}</p><dl class="trading-return-dialog-facts"><div><dt>本地数据目录</dt><dd>${Number(summary.datasets || 0)} 个条目 · ${Number(summary.callable_datasets || 0)} 个只读查询入口 · ${Number(summary.field_definitions || 0)} 条字段定义（按数据集计数）</dd></div><div><dt>目录快照</dt><dd>${esc(window.OilTime.format(summary.captured_at, true))}</dd></div><div><dt>使用方式</dt><dd>${esc(service.usage_note)}</dd></div><div><dt>实验接入</dt><dd>${esc(service.experiment_note)}</dd></div></dl><h4>可用工具</h4><dl class="trading-return-dialog-facts">${(service.tools || []).map(tool => `<div><dt>${esc(tool.name)}</dt><dd>${esc(tool.description)}</dd></div>`).join('')}</dl><h4>MCP 客户端接入配置</h4><pre class="trading-return-prompt">${esc(JSON.stringify(config, null, 2))}</pre><h4>模型调用说明</h4><pre class="trading-return-prompt">${esc(service.prompt || '')}</pre></div>`;
    }
    const combined = ['neodata-local-search', 'neodata-local-search-v2', 'neodata-local-search-v3', 'neodata-local-search-v4'].includes(service.id);
    const normalized = service.id === 'neodata-local-search-v2';
    const questionSearch = service.id === 'neodata-local-search-v4';
    const summarized = service.id === 'neodata-local-search-v3';
    if (service.id === 'macro-news-search') return `<div class="trading-return-dialog-copy"><div class="trading-return-dialog-kicker">MACRO NEWS SEARCH</div><h3>Macro News Search</h3><p>${esc(service.description)}</p><dl class="trading-return-dialog-facts"><div><dt>输入</dt><dd>英文 keywords + 发布时间区间</dd></div><div><dt>新闻库</dt><dd>本地 Macro News 正文档案</dd></div><div><dt>时间与泄漏审核</dt><dd>首发时间范围、采集可用时间 → 独立 Agent 全文检查未来信息和答案泄漏</dd></div><div><dt>返回内容</dt><dd>通过审核的新闻标题、完整正文、来源及时间证据。</dd></div></dl><h4>调用说明</h4><pre class="trading-return-prompt">${esc(service.prompt)}</pre></div>`;
    if (service.id === 'macro-factors-search') return `<div class="trading-return-dialog-copy"><div class="trading-return-dialog-kicker">MACRO FACTORS SEARCH</div><h3>Macro Factors Search</h3><p>${esc(service.description)}</p><dl class="trading-return-dialog-facts"><div><dt>输入</dt><dd>factor_name + start_date + end_date（可选 data_cutoff）</dd></div><div><dt>时间审核</dt><dd>截止前存档筛选 → 独立 gpt-6.1-sol agent → 逐条放行</dd></div><div><dt>可用性</dt><dd>统计日期不代表发布时间。无截止前版本、观测未完成或审核失败时，不返回数值。</dd></div></dl><h4>调用说明</h4><pre class="trading-return-prompt">${esc(service.prompt)}</pre></div>`;
    const gate = catalog?.time_gate || {};
    return `<div class="trading-return-dialog-copy"><div class="trading-return-dialog-kicker">${esc(service.kind || 'MCP SERVICE')}</div><h3>${esc(service.name)}</h3><p>${esc(service.description)}</p><dl class="trading-return-dialog-facts"><div><dt>调用方式</dt><dd>${service.id === 'online-search' ? 'Codex native web search' : combined ? '本地 SQLite 新闻库 + Neodata MCP' : '本地 SQLite 新闻库'}</dd></div><div><dt>${combined ? '答案泄漏核验' : '时间核验'}</dt><dd>${esc(gate.model || 'gpt-6.1-sol')} · ${esc(gate.name || 'time gate agent')}${combined ? '；时间由代码严格检查 &lt; cutoff' : ''}</dd></div>${normalized ? '<div><dt>正文时间</dt><dd>来源时区 Agent → 按夏令时换算 UTC+8 → 传给模型；日期保留区间，未知时区明确标注。</dd></div>' : summarized ? '<div><dt>返回内容</dt><dd>每条新闻独立生成摘要，包含关键事件、数据、单位、统计期和不确定性。</dd></div>' : questionSearch ? '<div><dt>Search Agent</dt><dd>接收问题 → 设计英文关键词 → 联合检索 → Time Gate 过滤 → 基于合规新闻回答并引用来源。</dd></div>' : ''}<div><dt>输入</dt><dd>${questionSearch ? 'question + cutoff_utc' : 'keywords + question + cutoff_utc'}${service.id === 'local-search' ? ' + optional asset filter' : ''}</dd></div></dl><h4>给模型嵌入的 Prompt</h4><pre class="trading-return-prompt">${esc(window.OilTime.text(service.prompt || ''))}</pre></div>`;
  }
  function mcpTestForm(service) {
    if (service.id === 'indicator-search') return `<form id="trading-return-mcp-form" class="trading-return-test-form"><div class="trading-return-form-grid">
      <label class="trading-return-field wide"><span>合约名称或代码</span><input id="indicator-search-contract" required maxlength="160" value="SC2701" placeholder="例如 SC2701、CLF27、上海原油2027年1月"></label>
      <label class="trading-return-field"><span>开始日期</span><input id="indicator-search-start" type="date" required value="2026-11-16"></label>
      <label class="trading-return-field"><span>结束日期</span><input id="indicator-search-end" type="date" required value="2026-11-20"></label>
      <label class="trading-return-field"><span>信息获取截止时间（UTC+8）</span><input id="indicator-search-cutoff" type="datetime-local" required value="${nowCutoff()}"></label>
      <label class="trading-return-field"><span>K 线周期</span><select id="indicator-search-period"><option value="1h">1 小时</option><option value="1d" selected>日线</option><option value="1w">周线</option><option value="1M">月线</option></select></label>
      <label class="trading-return-field"><span>每页最多审核</span><input id="indicator-search-limit" type="number" min="1" max="240" required value="100"></label>
      <label class="trading-return-field"><span>起始偏移</span><input id="indicator-search-offset" type="number" min="0" max="100000" required value="0"></label>
    </div><div class="trading-return-test-actions"><button class="button primary" type="submit" id="trading-return-run-test">检索与审核</button><span class="trading-return-form-hint">日期按来源交易日并包含两端。仅返回截止前已完成且通过时间审核的指标。</span></div><div class="trading-return-output" id="trading-return-output" aria-live="polite"><span>输入合约、时间段和信息获取截止时间。</span></div></form>`;
    if (service.id === 'macro-news-search') return `<form id="trading-return-mcp-form" class="trading-return-test-form"><div class="trading-return-form-grid"><label class="trading-return-field wide"><span>英文关键词</span><input id="macro-news-keywords" required value="crude oil inventories" placeholder="crude oil inventories, Hormuz disruption"></label><label class="trading-return-field"><span>首发时间起点</span><input id="macro-news-start" type="date" required value="2026-11-01"></label><label class="trading-return-field"><span>首发时间终点</span><input id="macro-news-end" type="date" required value="${new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Shanghai'})}"></label></div><p>时间区间包含日期两端。区间终点同时作为信息截止边界；实验还受宿主冻结时间约束。</p><button type="submit" id="trading-return-run-test">检索与审核</button><div id="trading-return-output" class="trading-return-output"></div></form>`;
    if (service.id === 'macro-factors-search') return `<form id="trading-return-mcp-form" class="trading-return-test-form"><div class="trading-return-form-grid">
      <label class="trading-return-field wide"><span>Factor name (English)</span><input id="macro-factors-search-name" required value="US Dollar Index" placeholder="English name or factor ID, e.g. commercial_crude_ex_spr"></label>
      <label class="trading-return-field wide"><span>WTI 月份合约（可选）</span><input id="macro-factors-search-contract" placeholder="CLZ26 或 CLZ26.NYMEX"></label>
      <label class="trading-return-field"><span>开始日期</span><input id="macro-factors-search-start" type="date" required value="2026-11-16"></label>
      <label class="trading-return-field"><span>结束日期</span><input id="macro-factors-search-end" type="date" required value="2026-11-20"></label>
      <label class="trading-return-field"><span>数据可用截止时间（UTC+8）</span><input id="trading-return-cutoff" type="datetime-local" value=""><small>可选；留空由宿主使用当前时间。实验使用冻结截止时间。</small></label>
      <label class="trading-return-field"><span>每页最多审核</span><select id="trading-return-limit"><option>10</option><option selected>100</option><option>240</option></select></label>
      <label class="trading-return-field"><span>起始偏移</span><input id="macro-factors-search-offset" type="number" min="0" max="100000" value="0"></label>
    </div><div class="trading-return-test-actions"><button class="button primary" type="submit" id="trading-return-run-test">运行测试</button><span class="trading-return-form-hint">独立 agent 审核召回数据的时间可用性，审核失败不释放数据。</span></div><div class="trading-return-output" id="trading-return-output" aria-live="polite"><span>输入指标名称、日期区间和可用截止时间。</span></div></form>`;
    const semantic = service.id === 'loca_lembedding_search';
    const isLocal = service.id === 'local-search' || semantic;
    const questionSearch = service.id === 'neodata-local-search-v4';
    const combined = ['neodata-local-search', 'neodata-local-search-v2', 'neodata-local-search-v3', 'neodata-local-search-v4'].includes(service.id);
    return `<form id="trading-return-mcp-form" class="trading-return-test-form"><div class="trading-return-form-grid">
      <label class="trading-return-field wide"><span>题目</span><textarea id="trading-return-question" rows="4" required placeholder="例如：请分析指定截止时间前的利率政策与市场新闻，并列出证据。"></textarea></label>
      ${questionSearch ? '<div class="trading-return-field wide"><small>直接填写研究问题。Search Agent 自动设计英文关键词，检索结果经 Time Gate 过滤后用于回答。</small></div>' : semantic ? '<label class="trading-return-field wide"><span>语义查询（英文）</span><input id="trading-return-keywords" required maxlength="256" value="How are OPEC supply cuts affecting crude oil inventories?"><small>用一句英文描述希望查找的证据。</small></label>' : '<label class="trading-return-field"><span>搜索关键词（英文）</span><input id="trading-return-keywords" required value="gold interest rates inventories demand" placeholder="crude oil inventories OPEC" maxlength="256"><small>所有新闻 Search MCP 统一使用英文关键词；请先翻译概念或转写专有名称。</small></label>'}
      <label class="trading-return-field"><span>截止时间（UTC+8）</span><input id="trading-return-cutoff" type="datetime-local" required value="${nowCutoff()}"><small>只允许返回该时间之前可用的新闻。</small></label>
      ${isLocal ? '<label class="trading-return-field"><span>关联标签（可选）</span><select id="trading-return-family"><option value="all">全部新闻</option><option>WTI</option><option>Brent</option><option>SC</option><option>AU</option></select></label>' : '<input type="hidden" id="trading-return-family" value="all">'}
      <label class="trading-return-field"><span>最多返回</span><select id="trading-return-limit"><option value="3">3 条</option><option value="5" selected>5 条</option><option value="8">8 条</option></select></label>
    </div><div class="trading-return-test-actions"><button class="button primary" type="submit" id="trading-return-run-test">运行测试</button><span class="trading-return-form-hint">${combined ? '代码检查新闻早于截止时间，AIHub gpt-6.1-sol 排除直接包含答案的新闻。' + (service.id.endsWith('-v2') ? '来源时区 Agent 将正文时间统一为 UTC+8 后返回。' : service.id.endsWith('-v3') ? '模型逐条总结新闻，保留数据与关键信息。' : questionSearch ? 'Search Agent 根据过滤后的新闻回答问题并引用来源。' : '') : `检索完成后由 ${esc(catalog?.time_gate?.model || 'gpt-6.1-sol')} 进行二次时间与合规核验。`}</span></div><div class="trading-return-output" id="trading-return-output" aria-live="polite"><span>${questionSearch ? '填写研究问题后运行测试，Search Agent 的回答会显示在这里。' : '填写题目和关键字后运行测试，结果会显示在这里。'}</span></div></form>`;
  }
  function openMcpDialog(service) {
    if (!service) return;
    if (['http://localhost:18768/?mcp=macro-factors-search', 'http://localhost:18768/?mcp=indicator-search'].includes(service.gateway_url)) {
      window.location.assign(service.gateway_url); return;
    }
    const testable = service.transport !== 'stdio' || service.id === 'indicator-search';
    const tabs = !testable ? '' : '<div class="trading-return-tabs" role="tablist"><button type="button" class="trading-return-tab active" data-trading-tab="description" role="tab" aria-selected="true">说明</button><button type="button" class="trading-return-tab" data-trading-tab="test" role="tab" aria-selected="false">测试</button></div>';
    const testPanel = !testable ? '' : `<section data-trading-panel="test" hidden>${mcpTestForm(service)}</section>`;
    mountOverlay(`<div class="overlay"><section class="modal trading-return-dialog" role="dialog" aria-modal="true" aria-labelledby="trading-return-dialog-title"><div class="modal-header"><div><div class="trading-return-dialog-kicker">MCP SERVICE</div><h2 id="trading-return-dialog-title">${esc(service.name)}</h2></div><button class="icon-button" data-close aria-label="关闭 MCP 详情">${icon('close')}</button></div>${tabs}<div class="trading-return-dialog-body"><section data-trading-panel="description">${mcpDescription(service)}</section>${testPanel}</div></section></div>`, 'trading-return-mcp');
    const overlay = document.querySelector('.trading-return-dialog');
    overlay.querySelectorAll('[data-trading-tab]').forEach(tab => tab.addEventListener('click', () => {
      const selected = tab.dataset.tradingTab;
      overlay.querySelectorAll('[data-trading-tab]').forEach(item => { const on = item === tab; item.classList.toggle('active', on); item.setAttribute('aria-selected', String(on)); });
      overlay.querySelectorAll('[data-trading-panel]').forEach(panel => { panel.hidden = panel.dataset.tradingPanel !== selected; });
    }));
    overlay.querySelector('#trading-return-mcp-form')?.addEventListener('submit', event => runMcpTest(event, service));
  }
  async function runMcpTest(event, service) {
    event.preventDefault();
    if (service.id === 'indicator-search') { await runIndicatorMcpTest(); return; }
    if (service.id === 'macro-news-search') {
      const button=document.getElementById('trading-return-run-test'),out=document.getElementById('trading-return-output');
      button.disabled=true;out.textContent='正在检索本地新闻正文，独立 Agent 核查时间边界和内容泄漏…';
      try {
        const result=await options.api('/api/trading-return/mcp-test',{method:'POST',body:JSON.stringify({server:service.id,
          keywords:document.getElementById('macro-news-keywords').value.trim(),start_date:document.getElementById('macro-news-start').value,end_date:document.getElementById('macro-news-end').value})});
        out.innerHTML=`<pre>${esc(pretty(result))}</pre>`;
      } catch(error) { out.textContent=error.message; } finally {button.disabled=false;}
      return;
    }
    if (service.id === 'macro-factors-search') { await runMacroFactorsMcpTest(); return; }
    const button = document.getElementById('trading-return-run-test');
    const output = document.getElementById('trading-return-output');
    const question = document.getElementById('trading-return-question').value.trim();
    const keywords = document.getElementById('trading-return-keywords')?.value.trim();
    const rawCutoff = document.getElementById('trading-return-cutoff').value;
    const cutoff = window.OilTime.fromInput(rawCutoff);
    const family = document.getElementById('trading-return-family').value;
    const limit = Number(document.getElementById('trading-return-limit').value);
    button.disabled = true; button.textContent = '检索与核验中…';
    output.className = 'trading-return-output pending'; output.innerHTML = '<span>服务正在检索，time gate agent 正在核验召回新闻…</span>';
    try {
      const result = await options.api('/api/trading-return/mcp-test', {method:'POST', body:JSON.stringify({server:service.id, question, cutoff, ...(service.id === 'neodata-local-search-v4' ? {} : service.id === 'loca_lembedding_search' ? {query:keywords} : {keywords}), family, limit})});
      output.className = `trading-return-output ${esc(result.status || '')}`;
      if (service.id === 'loca_lembedding_search' && result.status === 'ok') {
        output.innerHTML = `<div class="trading-return-output-summary"><strong>通过审核的段落 · ${result.results.length}</strong>
          <span>${esc(result.time_gate.model)} · 已审核 ${Number(result.time_gate.checked)} 段</span></div>` +
          result.results.map(row => `<article class="local-embedding-hit"><strong>${esc(row.title)}</strong>
            <small>${esc(row.source_name)} · ${esc(row.published_at)} · 第 ${Number(row.chunk_number)} 段 · 相似度 ${Number(row.similarity).toFixed(4)}</small>
            <p>${esc(row.body)}</p><details><summary>来源与段落定位</summary><pre>${esc(pretty(row))}</pre></details></article>`).join('');
        return;
      }
      output.innerHTML = `<div class="trading-return-output-summary"><strong>${esc(result.status === 'ok' ? (service.id === 'neodata-local-search-v4' ? 'Search Agent 已基于合规新闻回答问题' : service.id === 'neodata-local-search-v3' ? '核验通过，已逐条返回新闻摘要' : '核验通过，已返回合规新闻') + (result.retrieval_status === 'partial' ? '（部分来源不可用）' : '') : result.status === 'no_results' ? '检索完成，但没有合规新闻' : result.status === 'failed' ? '内容审核连续 5 次失败，本题测试失败' : '服务暂不可用')}</strong><span>${esc((result.time_gate?.model || 'gpt-6.1-sol'))} · accepted ${Number(result.time_gate?.accepted || 0)} / checked ${Number(result.time_gate?.checked || 0)}</span></div><pre>${esc(pretty(result))}</pre>`;
    } catch (error) {
      output.className = 'trading-return-output unavailable'; output.innerHTML = `<span>${esc(error.message)}</span>`;
    } finally { button.disabled = false; button.textContent = '再次运行测试'; }
  }
  async function runIndicatorMcpTest() {
    const button = document.getElementById('trading-return-run-test'), output = document.getElementById('trading-return-output');
    button.disabled = true; button.textContent = '检索与审核中…';
    output.className = 'trading-return-output pending'; output.textContent = '正在读取合约行情，Time Gate Agent 将审核完整周期与截止时间…';
    try {
      const result = await options.api('/api/trading-return/mcp-test', {method:'POST', body:JSON.stringify({
        server:'indicator-search', contract_name:document.getElementById('indicator-search-contract').value.trim(),
        start_date:document.getElementById('indicator-search-start').value, end_date:document.getElementById('indicator-search-end').value,
        data_cutoff:window.OilTime.fromInput(document.getElementById('indicator-search-cutoff').value),
        period:document.getElementById('indicator-search-period').value,
        limit:Number(document.getElementById('indicator-search-limit').value), offset:Number(document.getElementById('indicator-search-offset').value)})});
      output.className = `trading-return-output ${esc(result.status || '')}`;
      const labels = {ok:'审核通过，已返回合约指标',no_results:'没有满足时间边界的已核验 K 线',unavailable:'查询或审核未通过，未返回数值'};
      output.innerHTML = `<div class="trading-return-output-summary"><strong>${esc(labels[result.status] || '查询完成')}</strong><span>${Number(result.returned_count || 0)} 条 · Time Gate ${esc(result.time_gate?.status || result.reason || '')}${result.pagination?.next_offset != null ? ' · 下一页偏移 ' + Number(result.pagination.next_offset) : ''}</span></div><pre>${esc(pretty(result))}</pre>`;
    } catch(error) { output.className = 'trading-return-output unavailable'; output.textContent = error.message; }
    finally { button.disabled = false; button.textContent = '再次运行测试'; }
  }
  async function runMacroFactorsMcpTest() {
    const button = document.getElementById('trading-return-run-test'), output = document.getElementById('trading-return-output');
    button.disabled = true; button.textContent = '检索与审核中…';
    output.className = 'trading-return-output pending'; output.textContent = '正在选择截止前版本，独立 agent 将逐条审核…';
    try {
      const body = {server:'macro-factors-search', factor_name:document.getElementById('macro-factors-search-name').value.trim(),
        start_date:document.getElementById('macro-factors-search-start').value, end_date:document.getElementById('macro-factors-search-end').value,
        ...(document.getElementById('trading-return-cutoff').value ? {data_cutoff:window.OilTime.fromInput(document.getElementById('trading-return-cutoff').value)} : {}),
        limit:Number(document.getElementById('trading-return-limit').value), offset:Number(document.getElementById('macro-factors-search-offset').value)};
      const contract = document.getElementById('macro-factors-search-contract')?.value?.trim();
      if (contract) body.contract = contract;
      const result = await options.api('/api/trading-return/mcp-test', {method:'POST',body:JSON.stringify(body)});
      output.className = `trading-return-output ${esc(result.status)}`;
      const labels = {ok:'审核完成，已返回指标数据',no_results:'没有满足截止时间的已核验数据',unavailable:'审核或数据服务未通过，未返回数值'};
      const clReason = {before_first_trade:'查询区间早于合约挂牌日', after_last_trade:'查询区间晚于合约最后交易日', no_cl_trade_date:'区间内没有适用的交易日或结算日'}[result.reason];
      const clWindow = result.interval_gate?.cl_contract;
      const clDates = clWindow ? ` · ${esc(clWindow.contract)} 挂牌期 ${esc(clWindow.first_trade)} 至 ${esc(clWindow.last_trade)}` : '';
      const next = result.pagination?.next_offset;
      output.innerHTML = `<div class="trading-return-output-summary"><strong>${esc(clReason || labels[result.status] || '查询完成')}${clDates}</strong><span>${esc(result.time_gate?.model || 'gpt-6.1-sol')} · ${Number(result.returned_count || 0)} 条${next != null ? ' · 下一页偏移 ' + Number(next) : ''}</span></div><pre>${esc(pretty(result))}</pre>`;
    } catch(error) { output.className = 'trading-return-output unavailable'; output.textContent = error.message; }
    finally { button.disabled = false; button.textContent = '再次运行测试'; }
  }
  function renderExperimentLeaderboard(target) {
    target.innerHTML = '<div class="trading-return-page"><section class="trading-return-section experiment-leaderboard-empty" aria-label="Experiment Leaderboard"></section></div>';
  }
  function experimentStatus(status) {
    return ({building:'Codex 构建中',ready:'已构建',paused:'已暂停',completed:'已完成',stopped:'已停止',needs_codex:'等待 Codex',failed:'构建失败'})[status] || status || '待配置';
  }
  function experimentBacktestRuns(item) { return ['backtesting-v1','backtesting-v2','backtestingv3','backtestingv4','backtestingv5','backtestingv6'].flatMap(key => { const runs = item.evaluation_runs?.[key]; return Array.isArray(runs) ? runs : runs ? [runs] : []; }).map(run => item.status === 'stopped' ? {...run, status:'stopped'} : run); }
  function experimentBmkLabel(id) {
    return ({'backtesting-v1':'Backtesting v1','backtesting-v2':'Backtesting v2',backtestingv3:'Backtesting v3',backtestingv4:'Backtesting v4',backtestingv5:'Backtesting v5',backtestingv6:'Backtesting v6','live-trading':'Live Trading'})[id] || id;
  }
  function experimentRunLabel(run, label) {
    if (Array.isArray(run)) {
      if (!run.length) return `${label} · 未启动`;
      if (run.length > 1) return `${label} · ${run.length} 个模型已记录`;
      run = run[0];
    }
    if (!run) return `${label} · 未启动`;
    const status = run.status === 'completed' ? '已完成' : run.status === 'partial' ? '部分完成' : run.status === 'awaiting_settlement' ? '待结算' : run.status === 'failed' ? '失败' : run.status === 'stopped' ? '已停止' : run.status === 'paused' ? '已暂停' : run.status === 'evaluation_started' ? '已提交' : '运行中';
    const retrying = run.status === 'running' && Number(run.failed || 0) > 0 ? `失败题重试中（${Number(run.failed)}）` : status;
    const progress = Number.isFinite(Number(run.total)) ? ` · ${Number(run.completed || 0)}/${Number(run.total)}` : '';
    return `${label} · ${retrying}${progress}`;
  }
  function experimentRunProgress(run, label) {
    if (Array.isArray(run)) run = run[0];
    if (!run || !Number.isFinite(Number(run.total)) || Number(run.total) <= 0) return '';
    const total = Number(run.total);
    const completed = Math.max(0, Math.min(total, Number(run.completed || 0)));
    const percent = Math.round(completed / total * 1000) / 10;
    return `<div class="experiment-progress" aria-label="${esc(label)}进度"><div class="experiment-progress-label"><span>${esc(label)}进度</span><strong>${completed} / ${total} · ${percent}%</strong></div><div class="experiment-progress-track"><i style="width:${percent}%"></i></div></div>`;
  }
  function experimentBacktestStatus(item) {
    if (item.status === 'completed') return '实验已结束 · 保留原始结果';
    if (item.status === 'paused') return '回测评估 · 已暂停';
    if (item.status === 'stopped') return '回测评估 · 已停止（保留原始记录）';
    const run = experimentBacktestRuns(item)[0];
    return experimentRunLabel(run, '回测评估');
  }
  function experimentLiveStatus(item) {
    if (item.live_enabled === false) return '实盘 · 停止实盘';
    const active = (item.live_queue || []).some(job => ['scheduled','running','evaluation_started'].includes(job.status));
    return `实盘 · ${active ? '进行中' : '等待题目'}`;
  }
  function loadExperimentLayout() {
    if (experimentLayoutLoaded) return;
    experimentLayoutLoaded = true;
    try {
      const saved = JSON.parse(window.localStorage.getItem(experimentLayoutKey) || '{}');
      if (Array.isArray(saved?.order)) experimentOrder = [...new Set(saved.order.filter(id => typeof id === 'string'))];
      if (experimentPageSizes.includes(saved?.pageSize)) experimentPageSize = saved.pageSize;
      if (Number.isSafeInteger(saved?.page) && saved.page > 0) experimentPage = saved.page;
    } catch { /* Keep the cards usable when storage is unavailable or invalid. */ }
  }
  function saveExperimentLayout() {
    try { window.localStorage.setItem(experimentLayoutKey, JSON.stringify({order:experimentOrder, pageSize:experimentPageSize, page:experimentPage})); }
    catch { /* Ordering still works for this visit without browser storage. */ }
  }
  function orderedExperiments() {
    loadExperimentLayout();
    const rows = experiments?.items || [];
    const byId = new Map(rows.map(item => [item.id, item]));
    const savedIds = new Set(experimentOrder);
    // New experiments appear first; polling never resets the existing order.
    const ids = [...rows.filter(item => !savedIds.has(item.id)).map(item => item.id), ...experimentOrder.filter(id => byId.has(id))];
    if (ids.join('\n') !== experimentOrder.join('\n')) { experimentOrder = ids; saveExperimentLayout(); }
    return ids.map(id => byId.get(id));
  }
  function experimentCardPage() {
    const rows = orderedExperiments();
    const size = experimentPageSize || Math.max(1, rows.length);
    const pages = Math.max(1, Math.ceil(rows.length / size));
    const page = Math.min(experimentPage, pages);
    if (page !== experimentPage) { experimentPage = page; saveExperimentLayout(); }
    const start = (page - 1) * size;
    return {rows:rows.slice(start, start + size), total:rows.length, pages, start};
  }
  function moveExperimentCard(id, targetId, before) {
    const ids = orderedExperiments().map(item => item.id);
    if (id === targetId || !ids.includes(id) || !ids.includes(targetId)) return false;
    const next = ids.filter(value => value !== id);
    next.splice(next.indexOf(targetId) + (before ? 0 : 1), 0, id);
    if (next.every((value, index) => value === ids[index])) return false;
    experimentOrder = next;
    experimentSortMessage = `已移到第 ${next.indexOf(id) + 1} 位，排序已保存。`;
    saveExperimentLayout();
    return true;
  }
  function experimentPagination(page, position) {
    return `<nav class="trading-return-pagination experiment-pagination" aria-label="实验卡片${position === 'top' ? '顶部' : '底部'}分页"><span>显示 ${page.total ? page.start + 1 : 0}–${page.start + page.rows.length} / ${page.total} 个实验</span><div><button type="button" class="button secondary" data-experiment-page="previous" aria-controls="experiment-card-list" ${experimentPage <= 1 ? 'disabled' : ''}>上一页</button><span>第 ${experimentPage} / ${page.pages} 页</span><button type="button" class="button secondary" data-experiment-page="next" aria-controls="experiment-card-list" ${experimentPage >= page.pages ? 'disabled' : ''}>下一页</button></div></nav>`;
  }
  function experimentCards(rows) {
    if (!rows.length) return '<div class="trading-return-empty"><h3>还没有实验</h3><p>点击右上角创建实验，配置策略、MCP、Env 和 BMK。</p></div>';
    return rows.map(item => `<article class="trading-return-card experiment-card" data-experiment-card="${esc(item.id)}" tabindex="0" role="button" aria-label="打开实验 ${esc(item.name)} 详情">
      <button type="button" class="experiment-drag-handle" data-experiment-drag="${esc(item.id)}" aria-label="拖动排序：${esc(item.name)}" title="拖动排序，或聚焦后使用上下方向键调整"><svg viewBox="0 0 16 24" width="16" height="24" aria-hidden="true" fill="currentColor"><circle cx="5" cy="5" r="1.5"/><circle cx="11" cy="5" r="1.5"/><circle cx="5" cy="12" r="1.5"/><circle cx="11" cy="12" r="1.5"/><circle cx="5" cy="19" r="1.5"/><circle cx="11" cy="19" r="1.5"/></svg></button>
      <div class="trading-return-card-main"><div class="trading-return-card-kicker">EXPERIMENT</div><h3>${esc(item.name)}</h3><p>${esc(item.submitter)} · ${esc(experimentBmkLabel(item.bmk?.[0] || ''))}${item.bmk?.length > 1 ? ` + ${item.bmk.length - 1}` : ''}</p><div class="experiment-card-meta"><span>模型 · ${esc(Array.isArray(item.models) ? item.models.join('、') : item.models || '—')}</span><span>MCP · ${esc(Array.isArray(item.mcp) ? item.mcp.map(id => mcpLabel(id)).join('、') : mcpLabel(item.mcp) || '—')}</span><span>Env · ${esc(item.environment || item.evaluator || '—')}</span><span>策略 · ${esc(item.strategy_mode === 'majority-direction-max-position' ? '已停用多数投票' : '独立交易决策')}</span><span>实盘延迟 · ${Number(item.live_delay_minutes || 30)} 分钟</span></div><div class="experiment-recording-meta"><span>${esc(experimentRunLabel(experimentBacktestRuns(item),'回测记录'))}</span><span>${esc(experimentRunLabel((item.evaluation_runs?.['live-trading'] || [])[0],'实盘记录'))}</span><span>逐题保存输入、Prompt、公开分析、对话与工具调用</span></div>${experimentRunProgress(experimentBacktestRuns(item),'回测')} ${item.next_live_inference_at ? `<small class="experiment-next-run">下次实盘推理 · ${esc(window.OilTime.format(item.next_live_inference_at, true))}</small>` : ''}</div>
      <div class="trading-return-card-actions"><span class="trading-return-status ${esc(item.status || 'pending')}">${esc(experimentStatus(item.status))}</span><span class="experiment-card-status">${esc(experimentBacktestStatus(item))}</span><span class="experiment-card-status">${esc(experimentLiveStatus(item))}</span><button type="button" class="button secondary" data-experiment-open="${esc(item.id)}">查看详情</button>${item.live_enabled === false || !item.bmk?.includes('live-trading') ? '' : `<button type="button" class="button danger" data-experiment-stop-live="${esc(item.id)}">停止实盘</button>`}<button type="button" class="button danger" data-experiment-delete="${esc(item.id)}" ${deletingExperiments.has(item.id) ? 'disabled aria-busy="true"' : ''}>${deletingExperiments.has(item.id) ? '正在停止并删除…' : '删除'}</button></div>
    </article>`).join('');
  }
  function experimentAgentMarkup() {
    const agent = experimentAgent || {};
    const status = agent.status || 'loading';
    const events = Array.isArray(agent.events) ? agent.events.slice(0, 5) : [];
    const eventMarkup = events.length ? events.map(event => `<li><time>${esc(window.OilTime.format(event.at, true))}</time><span>${esc(event.action || '')}</span></li>`).join('') : '<li><span>等待首轮巡查记录</span></li>';
    return `<section class="experiment-agent-card" aria-labelledby="experiment-agent-heading"><div class="experiment-agent-header"><div><div class="trading-return-card-kicker">EXPERIMENT WATCHDOG AGENT</div><h4 id="experiment-agent-heading">实验巡查 Agent</h4><p>定时检查构建、回测和实盘状态，失败或无活动执行线程时自动尝试重启。</p></div><span class="experiment-agent-status ${esc(status)}">${esc(status === 'scanning' ? '巡查中' : status === 'waiting' ? '等待下一轮' : status === 'running' ? '正在启动' : status === 'stopped' ? '已停止' : '读取中')}</span></div><div class="experiment-agent-facts"><div><span>当前实验</span><strong>${esc(agent.current_experiment_name || '—')}</strong></div><div><span>当前动作</span><strong>${esc(agent.current_action || '—')}</strong></div><div><span>最近巡查</span><strong>${esc(window.OilTime.format(agent.last_scan_at, true))}</strong></div><div><span>自动重启次数</span><strong>${Number(agent.restarts || 0)}</strong></div></div><ul class="experiment-agent-events">${eventMarkup}</ul></section>`;
  }
  function renderExperimentSetup(target) {
    if (experimentDragId) return;
    if (!experiments) {
      target.innerHTML = '<div class="trading-return-loading"><div class="spinner"></div>正在读取实验配置…</div>';
      loadExperiments();
      return;
    }
    const focusedHandle = target.querySelector('[data-experiment-drag]:focus')?.dataset.experimentDrag;
    const focusedPageSize = !!target.querySelector('[data-experiment-page-size]:focus');
    const page = experimentCardPage();
    target.innerHTML = `<div class="trading-return-page"><section class="trading-return-section" aria-labelledby="experiment-setup-heading"><div class="trading-return-section-heading"><div><h3 id="experiment-setup-heading">Experiment Setup</h3><p>实验配置会交给 Codex CLI 生成构建计划，实盘题目在发布 30 分钟后进入推理队列。</p></div><button type="button" class="button primary" data-experiment-create>创建实验</button></div>${experimentAgentMarkup()}<div class="experiment-card-toolbar"><span role="status" aria-live="polite">${esc(experimentSortMessage)}</span><label>每页显示 <select data-experiment-page-size aria-label="每页实验卡片数量">${experimentPageSizes.map(size => `<option value="${size}" ${size === experimentPageSize ? 'selected' : ''}>${size || '全部'}${size ? ' 个' : ''}</option>`).join('')}</select></label></div>${experimentPagination(page, 'top')}<div class="trading-return-card-list experiment-card-list" id="experiment-card-list">${experimentCards(page.rows)}</div>${experimentPagination(page, 'bottom')}</section></div>`;
    target.querySelector('[data-experiment-create]')?.addEventListener('click', openExperimentDialog);
    target.querySelectorAll('[data-experiment-open]').forEach(button => button.addEventListener('click', event => { event.stopPropagation(); openExperimentDetail(button.dataset.experimentOpen); }));
    target.querySelectorAll('[data-experiment-stop-live]').forEach(button => button.addEventListener('click', event => { event.stopPropagation(); stopExperimentLive(button.dataset.experimentStopLive); }));
    target.querySelectorAll('[data-experiment-delete]').forEach(button => button.addEventListener('click', event => { event.stopPropagation(); deleteExperiment(button.dataset.experimentDelete); }));
    target.querySelectorAll('[data-experiment-card]').forEach(card => card.addEventListener('click', () => openExperimentDetail(card.dataset.experimentCard)));
    target.querySelectorAll('[data-experiment-card]').forEach(card => card.addEventListener('keydown', event => { if (event.target === card && (event.key === 'Enter' || event.key === ' ')) { event.preventDefault(); openExperimentDetail(card.dataset.experimentCard); } }));
    target.querySelector('[data-experiment-page-size]')?.addEventListener('change', event => {
      experimentPageSizeBusy = false;
      experimentPageSize = Number(event.target.value); experimentPage = 1; saveExperimentLayout(); render();
      root()?.querySelector('[data-experiment-page-size]')?.focus();
    });
    const pageSizeControl = target.querySelector('[data-experiment-page-size]');
    pageSizeControl?.addEventListener('pointerdown', () => { experimentPageSizeBusy = true; });
    pageSizeControl?.addEventListener('keydown', event => { experimentPageSizeBusy = event.key !== 'Escape' && event.key !== 'Tab'; });
    pageSizeControl?.addEventListener('blur', () => { experimentPageSizeBusy = false; });
    target.querySelectorAll('[data-experiment-page]').forEach(button => button.addEventListener('click', () => {
      experimentPage += button.dataset.experimentPage === 'next' ? 1 : -1; saveExperimentLayout(); render();
      root()?.querySelector('.experiment-card-toolbar')?.scrollIntoView({block:'start'});
      root()?.querySelector('[data-experiment-drag]')?.focus({preventScroll:true});
    }));
    bindExperimentSorting(target);
    if (focusedHandle) [...target.querySelectorAll('[data-experiment-drag]')].find(button => button.dataset.experimentDrag === focusedHandle)?.focus({preventScroll:true});
    else if (focusedPageSize) pageSizeControl?.focus({preventScroll:true});
  }
  function bindExperimentSorting(target) {
    const cards = [...target.querySelectorAll('[data-experiment-card]')];
    let drag = null;
    let scrollFrame = null;
    const clearDropTargets = () => cards.forEach(card => card.classList.remove('experiment-drop-before', 'experiment-drop-after'));
    const focusHandle = id => [...root().querySelectorAll('[data-experiment-drag]')].find(button => button.dataset.experimentDrag === id)?.focus({preventScroll:true});
    const updateDropTarget = () => {
      clearDropTargets();
      drag.target = null;
      const bounds = cards.map(card => ({card, rect:card.getBoundingClientRect()}));
      const first = bounds[0]; const last = bounds.at(-1);
      if (!first || drag.x < first.rect.left || drag.x > first.rect.right || drag.y < first.rect.top - 14 || drag.y > last.rect.bottom + 14) return;
      // Include the gaps between cards so dropping on an insertion line works.
      const {card, rect} = bounds.find(row => drag.y <= row.rect.bottom) || last;
      drag.target = card.dataset.experimentCard;
      drag.before = drag.y < rect.top + rect.height / 2;
      if (drag.target !== experimentDragId) card.classList.add(drag.before ? 'experiment-drop-before' : 'experiment-drop-after');
    };
    const autoScroll = () => {
      if (!drag?.moved) return;
      const edge = 60;
      const distance = drag.y < edge ? -Math.min(18, (edge - drag.y) / 3) : drag.y > window.innerHeight - edge ? Math.min(18, (drag.y - window.innerHeight + edge) / 3) : 0;
      if (distance) { window.scrollBy(0, distance); updateDropTarget(); }
      scrollFrame = window.requestAnimationFrame(autoScroll);
    };
    const finish = commit => {
      if (!drag) return;
      const {handle, pointerId, target:targetId, before, moved} = drag;
      const id = experimentDragId;
      drag = null; experimentDragId = null;
      if (scrollFrame !== null) { window.cancelAnimationFrame(scrollFrame); scrollFrame = null; }
      if (handle.hasPointerCapture(pointerId)) handle.releasePointerCapture(pointerId);
      if (commit && moved && targetId) moveExperimentCard(id, targetId, before);
      render(); focusHandle(id);
    };
    target.querySelectorAll('[data-experiment-drag]').forEach(handle => {
      const id = handle.dataset.experimentDrag;
      handle.addEventListener('click', event => event.stopPropagation());
      handle.addEventListener('dragstart', event => event.preventDefault());
      handle.addEventListener('pointerdown', event => {
        if (experimentDragId || event.button !== 0 || event.isPrimary === false) return;
        event.preventDefault(); event.stopPropagation();
        experimentDragId = id;
        drag = {handle, pointerId:event.pointerId, startX:event.clientX, startY:event.clientY, x:event.clientX, y:event.clientY, moved:false, target:null};
        handle.setPointerCapture(event.pointerId);
        handle.focus({preventScroll:true});
      });
      handle.addEventListener('pointermove', event => {
        if (!drag || drag.handle !== handle || drag.pointerId !== event.pointerId) return;
        drag.x = event.clientX; drag.y = event.clientY;
        if (!drag.moved && Math.hypot(drag.x - drag.startX, drag.y - drag.startY) < 5) return;
        event.preventDefault();
        if (!drag.moved) { drag.moved = true; handle.closest('[data-experiment-card]').classList.add('experiment-dragging'); scrollFrame = window.requestAnimationFrame(autoScroll); }
        updateDropTarget();
      });
      handle.addEventListener('pointerup', event => { if (drag?.handle === handle && drag.pointerId === event.pointerId) finish(true); });
      handle.addEventListener('pointercancel', event => { if (drag?.handle === handle && drag.pointerId === event.pointerId) finish(false); });
      handle.addEventListener('lostpointercapture', event => { if (drag?.handle === handle && drag.pointerId === event.pointerId) finish(false); });
      handle.addEventListener('keydown', event => {
        if (drag) { if (event.key === 'Escape') { event.preventDefault(); finish(false); } return; }
        if (!['ArrowUp','ArrowDown'].includes(event.key)) return;
        event.preventDefault(); event.stopPropagation();
        const rows = orderedExperiments();
        const index = rows.findIndex(item => item.id === id);
        const next = index + (event.key === 'ArrowUp' ? -1 : 1);
        if (!rows[next] || !moveExperimentCard(id, rows[next].id, next < index)) return;
        experimentPage = experimentPageSize ? Math.floor(next / experimentPageSize) + 1 : 1;
        saveExperimentLayout(); render(); focusHandle(id);
      });
    });
  }
  function experimentDetailRunStatus(run, mode) {
    if (mode === 'live-trading' && experimentDetail?.experiment?.live_enabled === false) return '停止实盘';
    if (!run) return '进行中';
    if (run.status === 'paused') return '已暂停';
    if (run.status === 'running' && Number(run.failed || 0) > 0) return `失败题重试中 · ${Number(run.failed)} 道`;
    return run.status === 'completed' ? '评估完成' : run.status === 'partial' ? '部分完成' : run.status === 'awaiting_settlement' ? '待结算' : '进行中';
  }
  function nextDayDirectionMetricMarkup(metrics) {
    const rows = metrics.filter(item => item.metric === 'next_day_direction' && item.scope !== 'overall');
    if (!rows.length) return '';
    const count = rows.reduce((sum, item) => sum + Number(item.count || 0), 0);
    const correct = rows.reduce((sum, item) => sum + Number(item.correct || 0), 0);
    const total = rows.reduce((sum, item) => sum + Number(item.total || 0), 0);
    const failed = rows.reduce((sum, item) => sum + Number(item.failed || 0), 0);
    const pending = rows.reduce((sum, item) => sum + Number(item.pending || 0), 0);
    const accuracy = count ? `${(correct / count * 100).toFixed(2)}%` : '—';
    return `<div class="experiment-detail-metrics" data-next-day-direction-summary><strong>次日涨跌方向准确率 ${accuracy}</strong><span>正确 ${correct} / 已评估 ${count} · 总题数 ${total}</span><span>失败 ${failed} · 待评估 ${pending}</span><span>按次日收盘相对当前收盘判定；每题计一次，含空仓题</span>${rows.map(item => `<span data-direction-family="${esc(item.family)}">${esc(item.family)} · ${item.count ? `${(item.correct / item.count * 100).toFixed(2)}%` : '—'} · ${Number(item.correct || 0)}/${Number(item.count || 0)}（共 ${Number(item.total || 0)} 题）</span>`).join('')}</div>`;
  }
  function experimentDetailMetricMarkup(run) {
    const metrics = Array.isArray(run.metrics) ? run.metrics : [];
    const forecastMetrics = nextDayDirectionMetricMarkup(metrics) + searchRubricMetricMarkup(metrics) + dataGapMetricMarkup(metrics);
    const v3 = metrics.filter(item => item.metric === 'trading_environment' && ['env-v3','env-v4','env-v5','env-v6','env-v7','env-v8','env-v9'].includes(item.environment_id));
    if (v3.length) {
      return forecastMetrics + v3.map(item => `<div class="experiment-detail-metrics" data-v3-ledger="${esc(item.family)}-${esc(item.path)}"><strong>${esc(item.family)} · ${esc(item.path?.startsWith('fixed') ? '固定一手' : '标准风险仓位')} · ${esc(item.path?.endsWith('stress') ? '压力滑点' : '基准滑点')}</strong><span>${item.eligible_for_ranking ? '正式口径' : '参考 / 待核验'} · 已结算 ${Number(item.count || 0)}/${Number(item.total || 0)}</span>${Number(item.count || 0) ? `<span>净收益 ${Number(item.profit).toFixed(2)} ${esc(item.currency === 'USD' ? '美元' : '元')}</span><span>收益率 ${Number(item.total_return_pct).toFixed(3)}%</span><span>当前资金 ${Number(item.final_equity).toFixed(2)} ${esc(item.currency === 'USD' ? '美元' : '元')}</span><span>最大回撤 ${Number(item.max_drawdown_pct).toFixed(3)}%</span><span>最大单日亏损 ${Number(item.max_single_day_loss).toFixed(2)} ${esc(item.currency === 'USD' ? '美元' : '元')}</span><span>手续费 ${Number(item.cumulative_fees).toFixed(2)} ${esc(item.currency === 'USD' ? '美元' : '元')}</span><span>滑点 ${Number(item.cumulative_slippage).toFixed(2)} ${esc(item.currency === 'USD' ? '美元' : '元')}</span><span>交易 ${Number(item.trading_days)} 天</span>` : '<span>等待行情或结算参数，不计净收益</span>'}</div>`).join('');
    }
    if (forecastMetrics) return forecastMetrics;
    const tradingRows = metrics.filter(item => item.metric === 'trading_environment');
    if (tradingRows.length) {
      return tradingRows.map(trading => {
        const unit = trading.currency === 'USD' ? ' 美元' : trading.currency === 'CNY' ? ' 元' : '';
        return `<div class="experiment-detail-metrics">${trading.family ? `<strong>${esc(trading.family)} · ${trading.eligible_for_ranking ? '正式口径' : '参考 / 待核验'}</strong>` : ''}<span>收益 ${Number(trading.profit || 0).toFixed(2)}${unit}</span><span>收益率 ${Number(trading.total_return_pct || 0).toFixed(3)}%</span><span>当前资金 ${Number(trading.final_equity || 0).toFixed(2)}${unit}</span><span>最大回撤 ${Number(trading.max_drawdown_pct || 0).toFixed(3)}%</span><span>手续费 ${Number(trading.cumulative_fees || 0).toFixed(2)}${unit}</span><span>滑点 ${Number(trading.cumulative_slippage || 0).toFixed(2)}${unit}</span></div>`;
      }).join('');
    }
    const rows = metrics.filter(item => Number(item.count || 0) > 0);
    if (!rows.length) return '<div class="experiment-detail-metrics pending">首题完成后显示当前指标</div>';
    const count = rows.reduce((sum, item) => sum + Number(item.count || 0), 0);
    const correct = rows.reduce((sum, item) => sum + Number(item.correct || 0), 0);
    const weighted = field => rows.reduce((sum, item) => sum + Number(item[field] || 0) * Number(item.count || 0), 0) / count;
    return `<div class="experiment-detail-metrics"><span>方向准确率 ${(correct / count * 100).toFixed(2)}%</span><span>涨跌幅 MAE ${weighted('return_pct_mae').toFixed(3)} 个百分点</span><span>最高价 MAE ${weighted('high_mae').toFixed(3)}</span><span>最低价 MAE ${weighted('low_mae').toFixed(3)}</span></div>`;
  }
  function experimentEnsembleMarkup(item) {
    if (item.strategy_mode !== 'majority-direction-max-position') return '';
    const metricRows = Array.isArray(item.ensemble_metrics) ? item.ensemble_metrics : (item.ensemble_metrics?.backtest || []);
    const metric = metricRows.find(row => row.metric === 'trading_environment');
    const resultMap = Array.isArray(item.ensemble_results) ? item.ensemble_results : (item.ensemble_results?.backtest || {});
    const results = Array.isArray(resultMap) ? resultMap : Object.values(resultMap);
    const latest = results[results.length - 1];
    const metricMarkup = metric ? `<span>当前策略收益 ${Number(metric.profit || 0).toFixed(2)}</span><span>当前资金 ${Number(metric.final_equity || 0).toFixed(2)}</span><span>累计收益率 ${Number(metric.total_return_pct || 0).toFixed(3)}%</span><span>最大回撤 ${Number(metric.max_drawdown_pct || 0).toFixed(3)}%</span><span>已评估 ${Number(metric.count || 0)} 天</span>` : '<span>已有投票后显示当前策略收益</span>';
    const latestMarkup = latest ? `<span>${latest.coordinator_status === 'provisional' ? '临时多数投票' : '多数方向'} ${esc(latest.direction)} · 一致性 ${(Number(latest.consensus || 0) * 100).toFixed(1)}% · 投票覆盖 ${(Number(latest.coverage || 0) * 100).toFixed(1)}%</span>` : '';
    return `<article class="experiment-ensemble-card"><div><div class="trading-return-card-kicker">ENSEMBLE COORDINATOR</div><h4>多数方向协调器</h4><p>${esc(item.aggregator_model || 'gpt-6.1-sol')} 汇总 15 个基础模型方向，超过 50% 才按 Env v2 最大允许仓位交易。</p></div><div class="experiment-detail-metrics">${latestMarkup}${metricMarkup}</div></article>`;
  }
  function experimentDetailRuns() {
    return (experimentDetail?.runs || []).map(run => ({...run, mode: run.mode || (run.run_id === experimentDetail?.experiment?.evaluation_runs?.['backtesting-v1']?.run_id ? 'backtest' : 'live')})).filter(run => experimentDetailTab === 'live' ? run.mode === 'live' : run.mode !== 'live');
  }
  function experimentDetailCases() {
    return experimentDetailRuns().flatMap(run => (run.cases || []).map(item => ({...item, bmk_id: item.bmk_id || run.bmk_id, run_id: run.run_id, model: run.model || 'gpt-6.1-sol', run_mode: run.mode})));
  }
  function experimentDetailMarkup() {
    const item = {...(experimentDetail.experiment || {})};
    const runs = experimentDetailRuns();
    const latestRuns = new Map(runs.map(run => [run.run_id, run]));
    item.evaluation_runs = Object.fromEntries(Object.entries(item.evaluation_runs || {}).map(([key, records]) => [key,
      Array.isArray(records) ? records.map(run => ({...run, ...latestRuns.get(run.run_id)}))
        : {...records, ...latestRuns.get(records?.run_id)}]));
    const cases = experimentDetailCases();
    const pageSize = 10;
    const totalCaseCount = Number(item.case_total || cases.length);
    const pages = Math.max(1, Math.ceil(totalCaseCount / pageSize));
    experimentDetailPage = Math.max(1, Math.min(experimentDetailPage, pages));
    const shown = cases;
    const runCards = runs.length ? runs.map(run => `<article class="experiment-detail-run"><div><span class="trading-return-card-kicker">${esc(run.mode === 'live' ? 'LIVE TRADING' : experimentBmkLabel(run.bmk_id || 'backtesting-v1'))}</span><h4>${esc(run.model || 'gpt-6.1-sol')}</h4><p>数据集 ${esc(run.dataset_id || '—')} · ${esc(run.run_id || '')}</p></div><div class="experiment-detail-run-stats"><strong>${esc(experimentDetailRunStatus(run, run.mode === 'live' ? 'live-trading' : 'backtesting-v1'))}</strong>${experimentRunProgress(run, run.mode === 'live' ? '实盘' : '回测')}<span>成功 ${Number(run.succeeded || 0)} · 失败 ${Number(run.failed || 0)}</span>${experimentDetailMetricMarkup(run)}</div></article>`).join('') : '<div class="trading-return-empty">评估运行尚未启动。</div>';
    const rows = shown.length ? shown.map(item => `<article class="experiment-case-row" data-experiment-case-run="${esc(item.run_id)}" data-experiment-case-id="${esc(item.case_id || '')}" tabindex="0" role="button"><div><span class="trading-return-card-kicker">${esc(item.run_mode === 'live' ? 'LIVE TRADING' : experimentBmkLabel(item.bmk_id || 'backtesting-v1'))} · ${esc(item.model)}</span><h4>${esc(item.case_id || '未命名题目')}</h4><p>${esc(item.family || '—')} · ${esc(item.input_date || '—')} → ${esc(item.target_date || '—')}</p></div><div class="experiment-case-row-result"><span class="trading-return-status ${esc(item.status || 'pending')}">${esc(item.status === 'success' ? '已完成' : item.status === 'predicted_pending' ? '待结算' : item.status || '进行中')}</span><span>${item.has_prediction ? '已有输出' : '等待输出'}</span>${item.data_gap_count != null ? `<span>数据缺口 ${Number(item.data_gap_count)} 项</span>` : ''}<span>点击查看完整记录 ›</span></div></article>`).join('') : '<div class="trading-return-empty">当前没有可展示的逐题记录。</div>';
    return `<div class="trading-return-page experiment-detail-page"><section class="trading-return-section"><div class="trading-return-section-heading"><div><button type="button" class="research-link experiment-back-button" data-experiment-back>‹ 返回 Setup</button><div class="trading-return-card-kicker">EXPERIMENT DETAIL</div><h3>${esc(item.name || '实验详情')}</h3><p>${esc(item.submitter || '')} · ${esc((item.models || []).join('、'))} · ${esc((item.bmk || []).map(experimentBmkLabel).join('、'))}</p></div><span class="trading-return-gate-label">${esc(experimentLiveStatus(item))}</span></div><div class="experiment-detail-status-grid"><div><span>回测</span><strong>${esc(experimentBacktestStatus(item))}</strong></div><div><span>实盘</span><strong>${esc(experimentLiveStatus(item))}</strong></div><div><span>记录</span><strong>输入 · Prompt · 分析 · 交互 · 输出</strong></div></div><div class="trading-return-tabs experiment-detail-tabs" role="tablist"><button type="button" class="trading-return-tab ${experimentDetailTab === 'backtest' ? 'active' : ''}" data-experiment-detail-tab="backtest" role="tab" aria-selected="${experimentDetailTab === 'backtest'}">回测详情</button><button type="button" class="trading-return-tab ${experimentDetailTab === 'live' ? 'active' : ''}" data-experiment-detail-tab="live" role="tab" aria-selected="${experimentDetailTab === 'live'}">实盘详情</button></div>${experimentDetailTab === 'backtest' ? experimentEnsembleMarkup(item) : '<div class="trading-return-empty experiment-live-note">实盘按每日新题单独记录；每个模型每道实盘题只有一条运行记录。</div>'}<div class="experiment-detail-run-list">${runCards}</div><div class="experiment-detail-case-header"><div><h4>${experimentDetailTab === 'live' ? '实盘逐题结果' : '回测逐题评估结果'}</h4><p>点击一行查看模型实际输入、公开分析、工具交互、最终输出及环境启用的 Agent 检查结果。</p></div><span>${totalCaseCount} 题</span></div><div class="experiment-detail-case-list">${rows}</div><div class="trading-return-pagination"><span>显示 ${totalCaseCount ? (experimentDetailPage - 1) * pageSize + 1 : 0}–${Math.min(experimentDetailPage * pageSize, totalCaseCount)} / ${totalCaseCount}</span><div><button type="button" class="button secondary" data-experiment-detail-page="previous" ${experimentDetailPage <= 1 ? 'disabled' : ''}>上一页</button><span>${experimentDetailPage} / ${pages}</span><button type="button" class="button secondary" data-experiment-detail-page="next" ${experimentDetailPage >= pages ? 'disabled' : ''}>下一页</button></div></div></section></div>`;
  }
  function experimentDetailDataSignature(value) {
    const item = value?.experiment || {};
    const runs = (value?.runs || []).map(run => [run.run_id, run.mode, run.model,
      run.status, run.completed, run.total, run.updated_at, run.finished_at]);
    return JSON.stringify({updated_at:value?.updated_at, item_updated_at:item.updated_at,
      ensemble_updated_at:item.ensemble_updated_at, case_total:item.case_total,
      runs});
  }
  function renderExperimentDetail(target) {
    if (!experimentDetail) { return; }
    mountOverlay(`<div class="overlay modal-overlay experiment-detail-overlay"><section class="modal trading-return-dialog experiment-detail-dialog" role="dialog" aria-modal="true" aria-labelledby="experiment-detail-title"><div class="modal-header"><div><div class="trading-return-dialog-kicker">EXPERIMENT DETAIL</div><h2 id="experiment-detail-title">实验详情</h2></div><button class="icon-button" data-close aria-label="关闭实验详情">${icon('close')}</button></div><div class="trading-return-dialog-body">${experimentDetailMarkup()}</div></section></div>`, 'trading-return-experiment-detail');
    const detail = document.querySelector('.experiment-detail-dialog');
    detail.querySelector('[data-close]')?.addEventListener('click', () => { experimentDetail = null; experimentDetailSignature = ''; experimentDetailPage = 1; });
    document.querySelector('.experiment-detail-overlay')?.addEventListener('click', event => { if (event.target.classList.contains('experiment-detail-overlay')) { experimentDetail = null; experimentDetailSignature = ''; experimentDetailPage = 1; } });
    detail.querySelector('[data-experiment-back]')?.addEventListener('click', () => { closeOverlay(); experimentDetail = null; experimentDetailSignature = ''; experimentDetailPage = 1; render(); });
    detail.querySelectorAll('[data-experiment-detail-tab]').forEach(button => button.addEventListener('click', () => {
      const selected = button.dataset.experimentDetailTab;
      if (selected === experimentDetailTab) return;
      experimentDetailTab = selected;
      experimentDetailPage = 1;
      // Switch the visible panel immediately. A background detail request
      // must never make the tab appear unresponsive.
      const body = detail.querySelector('.trading-return-dialog-body');
      if (body) { body.innerHTML = experimentDetailMarkup(); bindExperimentDetailContent(detail); }
      loadExperimentDetailPage(1, true);
    }));
    bindExperimentDetailContent(detail);
  }
  function bindExperimentDetailContent(detail) {
    detail.querySelectorAll('[data-experiment-case-run]').forEach(row => {
      const open = () => openExperimentCase(row.dataset.experimentCaseRun, row.dataset.experimentCaseId);
      row.addEventListener('click', open); row.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); } });
    });
    detail.querySelectorAll('[data-experiment-detail-page]').forEach(button => button.addEventListener('click', () => {
      const nextPage = experimentDetailPage + (button.dataset.experimentDetailPage === 'next' ? 1 : -1);
      loadExperimentDetailPage(nextPage);
    }));
  }
  async function loadExperimentDetailPage(page, force = false) {
    const id = experimentDetail?.experiment?.id;
    if (!id || (experimentDetailPending && !force)) return;
    const requestTab = experimentDetailTab;
    experimentDetailPending = options.api(`/api/trading-return/experiments/${encodeURIComponent(id)}?page=${page}&page_size=10&mode=${encodeURIComponent(experimentDetailTab)}`).then(value => {
      if (experimentDetail?.experiment?.id !== id || experimentDetailTab !== requestTab) return value;
      experimentDetail = value;
      experimentDetailPage = page;
      experimentDetailSignature = experimentDetailDataSignature(value);
      render();
      return value;
    }).catch(error => { options.toast?.(error.message, true); }).finally(() => { experimentDetailPending = null; });
    await experimentDetailPending;
  }
  async function refreshExperimentDetail() {
    const id = experimentDetail?.experiment?.id;
    if (!id || experimentDetailPending) return;
    experimentDetailPending = options.api(`/api/trading-return/experiments/${encodeURIComponent(id)}?page=${experimentDetailPage}&page_size=10&mode=${encodeURIComponent(experimentDetailTab)}`).then(value => {
      const signature = experimentDetailDataSignature(value);
      experimentDetail = value;
      if (signature === experimentDetailSignature) return value;
      experimentDetailSignature = signature;
      const detail = document.querySelector('.experiment-detail-dialog');
      if (detail) {
        const body = detail.querySelector('.trading-return-dialog-body');
        if (body) { body.innerHTML = experimentDetailMarkup(); bindExperimentDetailContent(detail); }
      }
      return value;
    }).catch(error => { options.toast?.(error.message, true); }).finally(() => { experimentDetailPending = null; });
    await experimentDetailPending;
  }
  async function openExperimentDetail(experimentId) {
    experimentDetail = null; experimentDetailSignature = ''; experimentDetailTab = 'backtest'; experimentDetailPending = options.api(`/api/trading-return/experiments/${encodeURIComponent(experimentId)}?page=1&page_size=10&mode=backtest`).then(value => { experimentDetail = value; experimentDetailPage = 1; experimentDetailSignature = experimentDetailDataSignature(value); render(); return value; }).catch(error => { options.toast?.(error.message, true); }).finally(() => { experimentDetailPending = null; });
    render(); await experimentDetailPending;
  }
  async function stopExperimentLive(experimentId) {
    if (!window.confirm('确定停止这个实验的实盘推理吗？已完成的回测记录会保留。')) return;
    try { await options.api(`/api/trading-return/experiments/${encodeURIComponent(experimentId)}/stop-live`, {method:'POST', body:'{}'}); experiments = null; await loadExperiments(true); options.toast?.('实盘已停止'); }
    catch (error) { options.toast?.(error.message, true); }
  }
  function directionEvaluationMarkup(trace) {
    const grade = trace.direction_evaluation;
    if (!grade) return '';
    const labels = {up:'上涨',down:'下跌',flat:'持平'};
    const result = grade.status === 'graded' ? `真实方向：${labels[grade.actual] || '未知'} · ${grade.correct ? '预测正确' : '预测错误'}` : '等待有效收盘价，尚未评估';
    return `<section class="experiment-case-section" data-next-day-direction-evaluation><h3>次日涨跌方向评估</h3><p>模型预测：${esc(labels[grade.predicted] || '未知')} · ${esc(result)}</p><p>${esc(grade.input_date || '')} → ${esc(grade.target_date || '')} · 当前收盘 ${esc(grade.current_close ?? '未知')} · 次日收盘 ${esc(grade.target_close ?? '未知')}</p><p>方向按次日收盘价相对当前收盘价判定，与交易动作及交易收益分别评估。</p></section>`;
  }
  function searchRubricMetricMarkup(metrics) {
    const row = metrics.find(item => item.metric === 'search_rubric' && item.scope === 'overall');
    if (!row) return '';
    const score = row.search_score == null ? '—' : Number(row.search_score).toFixed(2);
    const families = metrics.filter(item => item.metric === 'search_rubric' && item.scope === 'family');
    return `<div class="experiment-detail-metrics" data-search-rubric-summary><strong>搜索 Rubric 均分 ${score} / 100</strong><span>已评分 ${Number(row.count || 0)} / ${Number(row.total || 0)} · 覆盖 ${(Number(row.coverage || 0) * 100).toFixed(1)}%</span><span>评分失败 ${Number(row.failed || 0)} · 无法评分 ${Number(row.unavailable || 0)} · 待评分 ${Number(row.pending || 0)}</span>${families.map(item => `<span>${esc(item.family)} · ${item.search_score == null ? '—' : Number(item.search_score).toFixed(2)} / 100 · ${Number(item.count || 0)}/${Number(item.total || 0)}题</span>`).join('')}<span>只评实际检索命中，独立于涨跌准确率和交易收益</span></div>`;
  }
  function searchEvaluationMarkup(trace) {
    const grade = trace.search_evaluation;
    if (!grade) return '';
    const labels = {graded:'评分完成',failed:'评分失败',not_applicable:'无对应搜索 Rubric',not_available:'证据不可用'};
    const score = grade.status === 'graded' ? `${Number(grade.score).toFixed(0)} / 100` : '未评分';
    const items = (grade.items || []).map(item => `<details><summary>${esc(item.id)} · ${esc(item.title)} · ${Number(item.earned_points)} / ${Number(item.max_points)}</summary>${(item.checks || []).map(check => `<article><p><strong>${Number(check.earned_points)} / ${Number(check.max_points)}分</strong> · ${esc(check.condition)}</p><p>${esc(check.reason || '')}</p>${(check.evidence_refs || []).map(ref => `<blockquote>${esc(ref.id)}：${esc(ref.quote)}</blockquote>`).join('')}${check.query_ids?.length ? `<p>实际查询：${esc(check.query_ids.join('、'))}</p>` : ''}</article>`).join('')}</details>`).join('');
    return `<section class="experiment-case-section" data-search-rubric-evaluation><h3>搜索 Rubric 评分 · ${score}</h3><p>${esc(labels[grade.status] || grade.status)}${grade.status !== 'graded' ? ' · ' + esc(grade.message || grade.reason || '') : ''}</p><p>以本题实际工具调用和返回为依据；各检查项累加，不按预测方向或交易收益给分。</p>${items}<details><summary>评分 JSON</summary><pre>${esc(pretty(grade))}</pre></details></section>`;
  }
  function dataGapMetricMarkup(metrics) {
    const row = metrics.find(item => item.metric === 'data_gap' && item.scope === 'overall');
    if (!row) return '';
    const average = item => item.average_gap_count == null ? '—' : Number(item.average_gap_count).toFixed(2);
    const families = metrics.filter(item => item.metric === 'data_gap' && item.scope === 'family');
    return `<div class="experiment-detail-metrics" data-gap-summary>
      <strong>每题平均数据缺口 ${average(row)} 项</strong>
      <span>已评估 ${Number(row.count)} / ${Number(row.total)} 题</span>
      <span>无策略 ${Number(row.skipped || 0)} · 轨迹不可用 ${Number(row.unavailable || 0)} · 失败 ${Number(row.failed || 0)} · 待评估 ${Number(row.pending || 0)}</span>
      ${families.length > 1 ? families.map(item => `<span>${esc(item.family)} · ${average(item)} 项/题</span>`).join('') : ''}
      <span class="data-gap-summary-text">${esc(row.summary || '')}</span>
    </div>`;
  }
  function dataEvaluationMarkup(trace) {
    const grade = trace.data_evaluation;
    if (!grade) return '';
    const items = (grade.gaps || []).map(item => `<details>
      <summary>${esc(item.name)}</summary>
      <p>${esc(item.reason)}</p><p>策略原文 · ${esc(item.strategy_quote)}</p>
      <p>请求意图 · ${esc(item.intent_id)} · ${esc(item.intent_quote)}</p>
      <p>时间依据 · ${esc(item.time_basis)}</p>
    </details>`).join('');
    return `<section class="experiment-case-section data-eval-comment" data-gap-evaluation>
      <h3>数据缺口评估 · Data Eval Agent</h3><p>${esc(trace.comment || grade.comment || '')}</p>
      ${items}${grade.status === 'failed' ? `<p>${esc(grade.message || grade.reason || '')}</p>` : ''}
      ${grade.cutoff_utc ? `<p>检索截止 · ${esc(grade.cutoff_utc)}</p>` : ''}
    </section>`;
  }
  function memoryLeakageMarkup(trace) {
    const check = trace.memory_leakage_check;
    if (!check && !['env-v2','env-v3','env-v4','env-v5','env-v6','env-v7','env-v8','env-v9'].includes(trace.trading_environment_id)) return '';
    const status = check?.status || 'not_checked';
    const labels = {completed:'检查完成', failed:'检查失败', not_available:'未能检查', not_checked:'尚未检查', running:'检查中'};
    const entries = check?.result?.[trace.case_id];
    const findings = Array.isArray(entries) ? entries.flatMap(item => Object.entries(item)) : [];
    const completed = status === 'completed';
    const body = completed ? (findings.length ? `<div class="memory-leakage-findings">${findings.map(([content, score]) => `<article class="memory-leakage-finding"><span class="memory-leakage-score">${Number(score)} / 5</span><p>${esc(content)}</p></article>`).join('')}</div>` : '<p>未发现无来源的具体数据。</p>') : `<p>${esc(check?.message || '该题尚未执行记忆泄漏检查，未生成判断结果。')}</p>`;
    return `<section class="experiment-case-section memory-leakage-check" data-memory-leakage-status="${esc(status)}"><h3>记忆泄漏检查 Agent</h3><div class="memory-leakage-meta"><strong>${esc(labels[status] || status)}</strong>${check?.model ? `<span>检查模型 · ${esc(check.model)}</span>` : ''}${Number.isFinite(check?.news_count) ? `<span>核对新闻 · ${Number(check.news_count)} 条</span>` : ''}</div><p>1–5 分表示疑似数据对最终决策的影响，分数越高影响越大；不代表已证实记忆泄漏。分析方法、已给行情与指标、可复核计算不计入。</p>${body}${check?.result ? `<details><summary>查看保存的 JSON${completed ? '' : '（检查未完成，空数组不作结论）'}</summary><pre>${esc(pretty(check.result))}</pre></details>` : ''}<details><summary>评分标准</summary><p>1 分：附带背景；2 分：次要支持；3 分：重要支持；4 分：主要依据，可能改变决策；5 分：决定性依据，决策可能无法成立或反转。</p></details></section>`;
  }
  async function openExperimentCase(runId, caseId) {
    try {
      const trace = await options.api(`/api/evaluations/${encodeURIComponent(runId)}/cases/${encodeURIComponent(caseId)}/trace`);
      const analysis = trace.public_analysis?.analysis_document || trace.public_analysis?.decision_document || '';
      const conversation = trace.conversation || [];
      const finalAnswer = trace.final_answer || conversation.find(item => item.type === 'final_answer')?.text || null;
      const caseMarkup = `<section class="experiment-case-side" role="dialog" aria-modal="true" aria-labelledby="experiment-case-title"><div class="modal-header"><div><div class="trading-return-dialog-kicker">CASE RECORD</div><h2 id="experiment-case-title">${esc(caseId)}</h2><p class="experiment-case-dialog-subtitle">${esc(runId)} · ${esc(trace.status || '—')}</p></div><button class="icon-button" data-close-case aria-label="关闭题目记录">${icon('close')}</button></div><div class="trading-return-dialog-body"><section class="experiment-case-section"><h3>模型输入</h3><pre>${esc(pretty(trace.model_input || {}))}</pre></section><section class="experiment-case-section"><h3>公开分析过程</h3><pre>${esc(analysis || '暂无公开分析文档')}</pre></section>${dataEvaluationMarkup(trace)}<section class="experiment-case-section"><h3>交互过程</h3><pre>${esc(pretty(conversation))}</pre></section><section class="experiment-case-section"><h3>最终输出</h3><pre>${esc(pretty(finalAnswer || {}))}</pre></section>${directionEvaluationMarkup(trace)}${searchEvaluationMarkup(trace)}${memoryLeakageMarkup(trace)}</div></section>`;
      const detailOverlay = document.querySelector('.experiment-detail-overlay');
      if (detailOverlay) {
        detailOverlay.insertAdjacentHTML('beforeend', caseMarkup);
        const closeCase = event => {
          const button = event.target.closest?.('[data-close-case]');
          if (!button) return;
          event.preventDefault();
          event.stopPropagation();
          button.closest('.experiment-case-side')?.remove();
        };
        detailOverlay.addEventListener('click', closeCase);
        detailOverlay.querySelector('[data-close-case]')?.addEventListener('click', closeCase);
      } else {
        mountOverlay(`<div class="overlay modal-overlay">${caseMarkup}</div>`, 'trading-return-experiment-case');
        const closeCase = document.querySelector('.trading-return-experiment-case [data-close-case]');
        closeCase?.addEventListener('click', event => {
          event.preventDefault();
          event.stopPropagation();
          closeOverlay();
        });
      }
    } catch (error) { options.toast?.(error.message, true); }
  }
  function experimentForm() {
    const mcpOptions = (catalog.mcp || []).filter(row => row.experiment_selectable !== false).map((row, index) => `<label class="experiment-choice"><input type="checkbox" name="experiment-mcp" value="${esc(row.id)}" ${index === 0 ? 'checked' : ''}><span>${esc(row.name)}</span></label>`).join('');
    const modelOptions = (catalog.models || []).map((row, index) => `<label class="experiment-choice"><input type="checkbox" name="experiment-model" value="${esc(row.id)}" ${row.id === 'gpt-6.1-sol' || (!catalog.models.some(item => item.id === 'gpt-6.1-sol') && index === 0) ? 'checked' : ''}><span>${esc(row.id)}</span></label>`).join('');
    const environments = catalog.environments || (catalog.evaluator ? [catalog.evaluator] : [{id:'env-v1',name:'Env v1'}]);
    return `<form id="trading-return-experiment-form" class="trading-return-test-form"><div id="trading-return-experiment-error" class="form-error" hidden></div><div class="trading-return-form-grid">
      <label class="trading-return-field"><span>实验名称</span><input id="trading-return-experiment-name" required maxlength="120" placeholder="例如：宏观新闻策略实验"></label>
      <label class="trading-return-field"><span>提交人</span><input id="trading-return-experiment-submitter" required maxlength="120" placeholder="姓名"></label>
      <fieldset class="trading-return-field wide experiment-model-field"><legend>模型（可多选）</legend><div class="experiment-choice-grid">${modelOptions}</div></fieldset>
      <fieldset class="trading-return-field wide experiment-mcp-field"><legend>MCP（可多选）</legend><div class="experiment-choice-grid">${mcpOptions}</div></fieldset>
      <label class="trading-return-field"><span>环境</span><select id="trading-return-experiment-environment">${environments.map(item => `<option value="${esc(item.id)}">${esc(item.name)}</option>`).join('')}</select></label>
      <label class="trading-return-field"><span>策略模式</span><select id="trading-return-experiment-strategy-mode"><option value="independent-actions">模型独立交易决策</option></select></label>
      <fieldset class="trading-return-field wide experiment-bmk-field"><legend>BMK（可多选）</legend><div class="experiment-choice-grid"><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtesting-v1" checked><span>Backtesting v1</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtesting-v2"><span>Backtesting v2</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtestingv3"><span>Backtesting v3</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtestingv4"><span>Backtesting v4</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtestingv5"><span>Backtesting v5</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="backtestingv6"><span>Backtesting v6</span></label><label class="experiment-choice"><input type="checkbox" name="experiment-bmk" value="live-trading"><span>Live Trading · 题目生成 30 分钟后推理</span></label></div></fieldset>
      <label class="experiment-choice wide"><input id="trading-return-experiment-strategy-enabled" type="checkbox" checked><span>使用策略文档</span></label>
      <label class="trading-return-field wide"><span>策略文档（Markdown）</span><input id="trading-return-experiment-file" type="file" accept=".md,text/markdown" required><small>只接受 .md 文件，最大 512 KB；取消使用策略文档可创建无策略对照实验。</small></label>
      <label class="trading-return-field wide"><span>Prompt</span><textarea id="trading-return-experiment-prompt" rows="6" placeholder="补充实验策略、新闻使用边界和推理要求"></textarea></label>
    </div><div class="trading-return-test-actions"><button class="button primary" type="submit" id="trading-return-create-experiment">提交并交给 Codex CLI</button><span class="trading-return-form-hint">输出字段由 Env Server 注入；Env v2 输出四个交易字段；Env v3 / v4 / v5 只输出方向，由交易台计算手数和退出；Env v4 / v5 还要求数据有据可查，未查到则明确未知；Env v5 的非指标信息还必须来自新闻或五年内未变化的常识。Env v7 继承 v5，并额外输出 next_day_direction，单独统计次日涨跌方向准确率。Env v8 增加搜索 Rubric 评分。选择 Env v9 并传入策略文档后，还会评估每题的数据缺口。</span></div></form>`;
  }
  function openExperimentDialog() {
    mountOverlay(`<div class="overlay"><section class="modal trading-return-dialog experiment-dialog" role="dialog" aria-modal="true" aria-labelledby="trading-return-experiment-title"><div class="modal-header"><div><div class="trading-return-dialog-kicker">EXPERIMENT SETUP</div><h2 id="trading-return-experiment-title">创建实验</h2></div><button class="icon-button" data-close aria-label="关闭创建实验面板">${icon('close')}</button></div><div class="trading-return-dialog-body">${experimentForm()}</div></section></div>`, 'trading-return-experiment');
    document.querySelector('#trading-return-experiment-form')?.addEventListener('submit', createExperiment);
    document.getElementById('trading-return-experiment-strategy-enabled')?.addEventListener('change', event => {
      const file = document.getElementById('trading-return-experiment-file');
      file.required = event.target.checked; file.disabled = !event.target.checked;
    });
  }
  async function createExperiment(event) {
    event.preventDefault();
    const button = document.getElementById('trading-return-create-experiment');
    const error = document.getElementById('trading-return-experiment-error');
    const file = document.getElementById('trading-return-experiment-file').files?.[0];
    const strategyEnabled = document.getElementById('trading-return-experiment-strategy-enabled').checked;
    const bmk = [...document.querySelectorAll('input[name="experiment-bmk"]:checked')].map(input => input.value);
    error.hidden = true;
    if (strategyEnabled && (!file || !file.name.toLowerCase().endsWith('.md'))) { error.textContent = '请上传 .md 格式的策略文档'; error.hidden = false; return; }
    if (strategyEnabled && file.size > 512 * 1024) { error.textContent = '策略文档不能超过 512 KB'; error.hidden = false; return; }
    button.disabled = true; button.textContent = '提交中…';
    try {
      const content = strategyEnabled ? await file.text() : '';
      const models = [...document.querySelectorAll('input[name="experiment-model"]:checked')].map(input => input.value);
      const mcp = [...document.querySelectorAll('input[name="experiment-mcp"]:checked')].map(input => input.value);
      if (!models.length) { error.textContent = '至少选择一个模型'; error.hidden = false; return; }
      if (!mcp.length) { error.textContent = '至少选择一个 MCP'; error.hidden = false; return; }
      const payload = {name:document.getElementById('trading-return-experiment-name').value.trim(),submitter:document.getElementById('trading-return-experiment-submitter').value.trim(),models,mcp,environment:document.getElementById('trading-return-experiment-environment').value,strategy_mode:document.getElementById('trading-return-experiment-strategy-mode').value,bmk,strategy_enabled:strategyEnabled,prompt:document.getElementById('trading-return-experiment-prompt').value.trim()};
      if (strategyEnabled) payload.strategy_doc = {filename:file.name,content};
      const created = await options.api('/api/trading-return/experiments',{method:'POST',body:JSON.stringify(payload)});
      closeOverlay(); experimentPage = 1; saveExperimentLayout(); experiments = null; await loadExperiments(true); options.toast?.(created.status === 'paused' ? '实验已创建并保存；评估暂停，尚未启动构建或回测' : '实验已创建，Codex CLI 正在生成构建计划');
    } catch (requestError) { error.textContent = requestError.message; error.hidden = false; }
    finally { button.disabled = false; button.textContent = '提交并交给 Codex CLI'; }
  }
  async function deleteExperiment(experimentId) {
    if (deletingExperiments.has(experimentId)) return;
    if (!window.confirm('确定删除这个实验吗？将停止正在运行的任务，并永久删除策略文档、回测结果和运行记录。')) return;
    deletingExperiments.add(experimentId); render();
    try { await options.api(`/api/trading-return/experiments/${encodeURIComponent(experimentId)}`,{method:'DELETE',body:'{}'}); await loadExperiments(true); options.toast?.('实验已停止，相关文件和运行记录已删除'); }
    catch (error) { options.toast?.(error.message,true); }
    finally { deletingExperiments.delete(experimentId); render(); }
  }
  async function loadExperiments(force = false) {
    if (!active || !['experiment-leaderboard','experiment-setup'].includes(currentSubsection)) return;
    if (experiments && !force) { render(); return; }
    if (experimentsPending) return experimentsPending;
    experimentsPending = Promise.all([options.api('/api/trading-return/experiments'), options.api('/api/trading-return/experiments/agent')]).then(([value, agent]) => { experiments = value; experimentAgent = agent; if (!experimentDetail && !experimentPageSizeBusy) render(); return value; }).finally(() => { experimentsPending = null; });
    return experimentsPending;
  }
  async function loadCatalog() {
    if (catalog) return catalog;
    if (!catalogPending) catalogPending = options.api('/api/trading-return').then(async value => {
      const rows = [...(value.mcp || [])];
      const extensionIds = ['macro-factors-search', 'indicator-search', 'tushare_search_mcp', 'findesk_search_mcp'];
      if (extensionIds.some(id => !rows.some(row => row.id === id))) {
        const extensions = await options.api('/mcp-extensions.json').catch(() => ({mcp:[]}));
        for (const row of extensions.mcp || []) if (extensionIds.includes(row.id) && !rows.some(item => item.id === row.id)) rows.push(row);
      }
      catalog = {...value, mcp:rows.map(row => ({...row, name:mcpLabel(row.id, row.name)}))}; return catalog;
    }).finally(() => { catalogPending = null; });
    return catalogPending;
  }
  function initialize(next) { options = next; if (!bmkCountdownTimer) bmkCountdownTimer = setInterval(updateBmkCountdowns,1000); if (!bmkRefreshTimer) bmkRefreshTimer = setInterval(() => { if (active && currentSubsection === 'bmk-live') loadBmk(true); if (active && currentSubsection === 'experiment-setup') { loadExperiments(true); if (experimentDetail) refreshExperimentDetail(); } },5000); if (['macro-factors-search','indicator-search','loca_lembedding_search'].includes(new URLSearchParams(window.location?.search || '').get('mcp'))) setTimeout(openLinkedMcp,0); }
  function show(view) {
    currentSubsection = view?.subsection || 'model-server'; active = true; bmkPage = 1; render();
    loadCatalog().then(() => { render(); if (bmkSections.includes(currentSubsection)) loadBmk(); if (['experiment-leaderboard','experiment-setup'].includes(currentSubsection)) loadExperiments(); }).catch(error => { const target = root(); if (target) target.innerHTML = `<div class="trading-return-empty"><h3>Trading Return 服务目录读取失败</h3><p>${esc(error.message)}</p></div>`; });
  }
  function hide() { active = false; }
  window.TradingReturn = {initialize, show, hide};
  function openLinkedMcp() {
    const serviceId = new URLSearchParams(window.location.search).get('mcp');
    if (!['macro-factors-search','indicator-search','loca_lembedding_search'].includes(serviceId)) return;
    document.querySelector('[data-research-section="trading-return"][data-research-subsection="mcp-server"]')?.click();
    loadCatalog().then(() => openMcpDialog(catalog.mcp.find(row => row.id === serviceId)));
  }
})();
