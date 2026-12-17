(() => {
  'use strict';
  const esc = v => String(v ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const time = v => { if (!v) return 'Unknown'; const d=new Date(v); return Number.isNaN(d.valueOf()) ? esc(v) : `${d.toLocaleString('en-GB',{timeZone:'Asia/Shanghai',hour12:false})} UTC+08:00`; };
  const tags = row => `<span class="requirement-tags">${(row.requirement_tags || []).map(tag=>`<span class="requirement-tag">${esc(tag)}</span>`).join('')}</span>`;
  const safeLink = value => {try {const u=new URL(value);return ['https:','http:'].includes(u.protocol)?u.href:'';} catch {return '';}};
  const taskNames={'03':'EIA 发布证据','08':'SC 仓单日期与报道','09':'炼厂样本与开工率','11':'SC 费用与交易规则'};
  const api = path => fetch(path,{cache:'no-store'});
  const fieldNames={contract:'合约',delivery_month:'交割月',open:'开盘价',high:'最高价',low:'最低价',close:'收盘价',settlement:'结算价',volume:'成交量',open_interest:'持仓量',last_trading_date:'最后交易日',volume_rank_all_months:'全月份成交量排名',metadata_as_of:'合约资料查询时间',account_type:'账户类别',actual_selected_contract:'实际所选合约',reduction_deadline:'账户减仓截止日',expiry_state:'到期状态',expiry_evidence:'到期日证据',market_state:'交易状态',exact_source_publication_time:'来源准确发布时刻',missing_fields:'缺失字段'};
  const indicatorNames={oil_sc_monthly_market:'SC 分月合约行情与选月字段',oil_brent_monthly_market:'Brent 分月合约行情',oil_wti_monthly_market:'WTI 分月合约行情',oil_wti_selection_panel:'WTI 全月份成交量与到期面板',oil_brent_selection_panel:'Brent 全月份成交量与到期面板',oil_middle_east_actual_loadings:'中东原油实际日装船量（固定口径）',oil_global_onshore_commercial_stocks:'全球陆上商业原油周库存（排除战略与水上库存）'};
  const indicatorName = row => indicatorNames[row.id]||row.name;
  const display = value => value===null||value===undefined||value===''?'<span class="macro-unknown">缺失 / 未核实</span>':typeof value==='boolean'?(value?'是':'否'):Array.isArray(value)?value.map(v=>esc(fieldNames[v]||v)).join('、')||'无':typeof value==='object'?(value.evidence_sources?value.evidence_sources.map((s,i)=>safeLink(s.url)?`<a href="${esc(safeLink(s.url))}" target="_blank" rel="noopener noreferrer">官方依据 ${i+1}</a>`:'').join(' · '):esc(JSON.stringify(value))):esc(({exchange_only:'仅交易所',within_verified_last_trading_date:'未超过已核实的最后交易日','closing settlement':'收盘结算'})[value]||value);
  const evidenceNames={report_date:'报告日期',statistical_period_end:'统计期末',release_upper_bound_at:'最晚已公开时间（报道证据）',article_published_at:'文章发表时间',exact_first_release:'准确首发已核实',original_release_version_verified:'原始发布版本已核实',value_release_at_article_time_verified:'文章时点的仓单数值发布已核实',warrant_quantity_crosschecked:'仓单数值已交叉核验',exact_exchange_first_release:'交易所准确首发已核实',exact_publication_time_verified:'准确发布时间已核实',publication_timestamp_unknown:'发布时间未知',quoted_period_end:'引用统计期',quoted_utilization_percent:'引用开工率（%）',same_named_value_match:'同名数值一致',juyuan_crosswalk_verified:'与聚源样本对应已核实',fixed_refinery_roster_verified:'固定炼厂名单已核实',effective_date:'生效日期',effective_boundary:'生效时点 / 交易时段',contracts:'适用合约',contract_scope:'适用范围',price_limit_percent:'涨跌停幅度（%）',hedge_margin_percent:'套保保证金（%）',general_margin_percent:'一般保证金（%）',daily_opening_limit_contracts:'单日开仓限额（手）',hedge_and_market_making_exempt:'套保与做市豁免',fee_scope:'费用范围',includes_broker_surcharge:'包含期货公司加收',complete_rule_timeline_verified:'完整规则时间线已核实',historical_account_fee_schedule_verified:'账户历史费用表已核实',account_specific_costs:'包含账户专属费用',source_is_broker_reprint:'期货公司转载',exchange_notice_date:'交易所通知日期（非转载首发）'};
  Object.assign(evidenceNames,{total_registered_warrants_barrels:'仓单总量（桶）',original_tables_captured:'原始周报附件已保存',prior_week_revision_disclosed:'来源声明上期有修订',reported_sample_size:'来源报告样本家数',source_is_exchange_original:'交易所原始公告'});
  function evidenceHTML(article){
    const e=article.structured_evidence;if(!e)return '';
    const task=article.task_number;
    const notices=[];
    if(task==='03')notices.push('报道可证明该时点数据已公开；最晚已公开时间不是 EIA 准确首发时间，原始发布及修订版本仍未核实。');
    if(task==='08')notices.push(e.records?'仓单变动日历共 '+e.records.length+' 个日期，仅有日期，缺少准确发布时刻；变动量不等于仓单库存总量。':e.value_release_at_article_time_verified?'原文包含已核对的仓单数量与报道时间，可证明最晚已公开时间；交易所准确首发时刻仍未核实。':'文章时间只证明文章发表，动态嵌入图表不能证明该时点的仓单数量或交易所首发。');
    if(task==='09')notices.push('同名数值或相关文章不能证明聚源与隆众采用相同的固定炼厂样本。');
    if(task==='11')notices.push('仅按文件明确的生效日期、合约和交易时段适用；尚未构成完整规则时间线，也不代表账户实际费用。');
    const fields=Object.entries(evidenceNames).filter(([key])=>key in e).map(([key,label])=>`<div><dt>${esc(label)}</dt><dd>${display(e[key])}</dd></div>`).join('');
    let tables='';
    if(e.fee_rows?.length){const keys=['contract','general_fee_cny_per_lot','hedge_fee_cny_per_lot','general_close_today_fee_cny_per_lot','hedge_close_today_fee_cny_per_lot'];tables+=`<h4>交易所手续费 · 元 / 手 · ${e.fee_rows.length} 个合约</h4><div class="macro-news-table-scroll"><table class="macro-news-table macro-evidence-table"><thead><tr>${['合约','一般交易','套保交易','一般平今','套保平今'].map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${e.fee_rows.map(r=>`<tr>${keys.map(k=>`<td>${display(r[k])}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;}
    if(e.records?.length){tables+=`<details><summary>查看 ${e.records.length} 个仓单变动日期（桶）</summary><div class="macro-news-table-scroll"><table class="macro-news-table macro-evidence-table"><thead><tr><th>日期</th><th>变动量</th><th>与库存差分一致</th><th>准确发布时间</th></tr></thead><tbody>${e.records.map(r=>`<tr><td>${esc(r.date)}</td><td>${display(r.change)}</td><td>${display(r.matches_native_level_change)}</td><td>未知</td></tr>`).join('')}</tbody></table></div></details>`;}
    return `<section class="detail-section macro-evidence"><h3>补充 ${esc(task)} · ${esc(taskNames[task]||'证据详情')}</h3>${notices.map(n=>`<p class="macro-evidence-note">${esc(n)}</p>`).join('')}<dl class="detail-fields">${fields}</dl>${tables}</section>`;
  }
  function seriesHTML(data,spec){
    data={...data,limit:data.limit||Math.max(1,data.rows.length),offset:data.offset??Math.max(0,data.total-data.rows.length)};
    const coverage=data.period_coverage||{},market=spec.schema==='oil_supplement'&&Boolean(spec.output_fields?.length);
    const columns=market?['contract','open',...(spec.family==='SC'?['high','low','close']:[]),'settlement','volume',...(spec.family==='SC'?['open_interest','volume_rank_all_months']:[]),'last_trading_date']:[];
    const cells=r=>market?columns.map(k=>`<td>${display(r[k]??r.dimensions?.[k])}${r.field_units?.[k]?`<small>${esc(r.field_units[k])}</small>`:''}</td>`).join(''):`<td><strong>${display(r.value)}</strong><small>${esc(r.unit)}</small>${r.record_origin?`<small>${esc(r.record_origin)}</small>`:''}</td>`;
    const rowDetails=r=>`<details><summary>字段与时间</summary><dl class="macro-row-fields"><dt>来源</dt><dd>${esc(r.source||'未知')}</dd><dt>原始序列</dt><dd>${esc(r.source_indicator||r.indicator_id)}</dd><dt>取值字段</dt><dd>${esc(r.source_field||r.price_field||'value')}</dd>${(spec.output_fields||[]).filter(k=>!columns.includes(k)&&k!=='field_units').map(k=>`<dt>${esc(fieldNames[k]||k)}</dt><dd>${display(r[k])}</dd>`).join('')}<dt>来源发布</dt><dd>${r.publisher_reported_at?time(r.publisher_reported_at):r.source_publish_date?esc(r.source_publish_date)+'（仅日期）':'未知'}</dd><dt>首次本地观察</dt><dd>${time(r.first_observed_at)}</dd><dt>本地可用</dt><dd>${time(r.available_at)}</dd><dt>版本采集</dt><dd>${time(r.version_captured_at)}</dd><dt>历史首发</dt><dd>${r.historical_first_release_verified?'已核实':'未核实'}</dd></dl></details>`;
    return `<div class="macro-news-summary">${tags(spec)}<h3>${esc(indicatorName(spec))}</h3><p>${esc(spec.scope)}</p><p>来源：${esc(spec.source||'尚未接入')} · ${esc(spec.frequency)} · ${esc(spec.unit)} · ${esc(({partial:'部分字段可用',missing:'尚无符合口径的数据',available:'已有数据',candidate:'候选口径'})[spec.coverage]||spec.coverage)}</p><p>当前范围：${esc(coverage.first_period||'无')} 至 ${esc(coverage.last_period||'无')} · ${esc(coverage.unique_period_count||0)} 个日期 · ${data.total} 条记录</p>${market?`<p>资料库共 ${spec.versioned_observation_count??data.total} 条记录。价格单位 ${esc(spec.unit)}，成交量 / 持仓量单位手。缺失值保持未知，来源明确的 0 保留为 0。</p>`:''}${spec.gap_detail?.length?`<div class="macro-gap-note"><strong>尚存缺口</strong><ul>${spec.gap_detail.map(g=>`<li>${esc(g)}</li>`).join('')}</ul></div>`:''}${coverage.unobserved_weekly_grid_dates?.length?`<p class="macro-news-error">观测周频网格缺少日期（可能为假期或错位发布）：${coverage.unobserved_weekly_grid_dates.map(esc).join('、')}</p>`:''}${coverage.off_grid_weekly_dates?.length?`<p>偏离主要发布星期的日期：${coverage.off_grid_weekly_dates.map(esc).join('、')}</p>`:''}${Object.keys(data.field_coverage||{}).length?`<details><summary>当前筛选范围的字段覆盖</summary><div class="macro-field-coverage">${Object.entries(data.field_coverage).map(([k,v])=>`<span>${esc(fieldNames[k]||k)}：${v.present} 可用 / ${v.missing} 缺失</span>`).join('')}</div></details>`:''}<p class="macro-evidence-note">当前档案视图；采集时间不能倒推为历史可用时间。模型查询仍按各自的历史截止时间核验。</p><code>${esc(spec.id)}</code></div>${data.rows.length?`<div class="macro-news-table-scroll"><table class="macro-news-table"><thead><tr><th>统计日期</th>${market?columns.map(k=>`<th>${esc(fieldNames[k])}</th>`).join(''):'<th>数值 / 单位</th>'}<th>完整字段 / 时间证据</th></tr></thead><tbody>${data.rows.map(r=>`<tr><td>${esc(r.period_end)}${!market&&Object.keys(r.dimensions||{}).length?`<small>${esc(Object.values(r.dimensions).join(' · '))}</small>`:''}</td>${cells(r)}<td>${rowDetails(r)}</td></tr>`).join('')}</tbody></table></div><div class="pagination" ${data.archive_api_version===2?'':'hidden'}><span>第 ${data.offset+1}–${Math.min(data.offset+data.rows.length,data.total)} 条，共 ${data.total} 条 · 每个日期及维度保留最新已知版本</span><div class="pagination-right"><button type="button" data-factor-prev ${data.offset===0?'disabled':''}>上一页</button><span>${Math.floor(data.offset/data.limit)+1} / ${Math.max(1,Math.ceil(data.total/data.limit))}</span><button type="button" data-factor-next ${data.offset+data.limit>=data.total?'disabled':''}>下一页</button></div></div>`:'<p class="macro-news-empty">当前范围没有符合口径的记录。缺失不记为 0，也不以连续合约、估算或其他口径替代。</p>'}`;
  }
  function showLibrary(root, initial, token) {
    const ui={query:'',source:'',task:'',sort:'published',view:'list',page:1,size:10};
    const shared=window.NewsPresentation;
    const icon=name=>shared.icon(name);
    let data=initial, requestVersion=0, searchTimer;
    root.innerHTML=`<section class="news-workspace macro-news-library" aria-label="Macro News 新闻列表"><div class="workspace-header"><div class="section-title"><h2>事件列表</h2><span class="count-badge" data-news-count>0</span></div><div class="workspace-header-right"><span class="saved-label">本地档案</span><button class="icon-button" data-refresh aria-label="刷新 Macro News">${icon('refresh')}</button></div></div><div class="macro-supplement-notice" ${initial.supplement_count?'':'hidden'}>原油缺口补充 ${initial.supplement_count||0} 条 · 通过下方「补充任务」筛选 EIA、仓单、炼厂和 SC 规则。</div><div class="filter-bar"><label class="select-filter" ${initial.task_counts?'':'hidden'}><select name="task" aria-label="补充任务"><option value="">全部资料</option><option value="supplements">本次原油补充</option>${Object.entries(initial.task_counts||{}).sort(([a],[b])=>a.localeCompare(b)).map(([task,count])=>`<option value="${esc(task)}">补充 ${esc(task)} · ${esc(taskNames[task])}（${count}）</option>`).join('')}</select></label><label class="search-field">${icon('search')}<input type="search" name="q" placeholder="搜索标题、正文或信源…" aria-label="搜索 Macro News"><kbd>⌘ K</kbd></label><label class="select-filter source-filter"><select name="source" aria-label="筛选 Macro News 信源"><option value="">全部信源</option>${initial.source_names.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('')}</select></label></div><div class="list-toolbar"><span data-description>正在读取本地新闻…</span><div><select name="sort" aria-label="Macro News 排序方式"><option value="published">报道时间最新</option><option value="updated">最近更新</option><option value="oldest">报道时间最早</option></select><div class="view-toggle" aria-label="视图切换"><button class="active" data-view="list" aria-label="Macro News 列表视图">${icon('list')}</button><button data-view="grid" aria-label="Macro News 卡片视图">${icon('grid')}</button></div></div></div><div data-news-content aria-live="polite"></div><div class="pagination" data-news-pagination></div></section>`;
    const view=root.querySelector('.macro-news-library');
    const publication=row=>row.published_at?time(row.published_at):esc(row.publisher_reported_at||'来源发布时间未知');
    const category=row=>`${tags(row)}<span class="category-sub">${esc(row.family)} · ${esc(({article:'新闻',report:'报告',schedule:'发布日程',reference:'日期参考资料'})[row.content_kind]||'新闻')}</span>`;
    const provenance=row=>`<div class="source-name">${esc(row.source_name)}</div><span class="category-sub">本地正文已保存</span>`;
    const tableRow=row=>`<tr class="news-row" data-macro-article-id="${esc(row.id)}" tabindex="0" aria-label="查看新闻：${esc(row.title)}"><td><div class="news-title-line"><span class="news-title">${esc(row.title)}</span></div><div class="news-summary">${esc(row.summary)}</div><div class="news-metadata"><span>${esc(row.family)}</span></div></td><td>${category(row)}</td><td class="provenance-cell">${provenance(row)}</td><td><time class="publication-stamp">${publication(row)}</time>${row.publication_interval?.precision==='date_unknown_timezone'?'<span class="category-sub">仅来源日期</span>':''}</td><td><div class="row-last-cell"><span class="row-open-icon">${icon('chevron-right')}</span></div></td></tr>`;
    const card=row=>`<article class="news-card" data-macro-article-id="${esc(row.id)}" tabindex="0" aria-label="查看新闻：${esc(row.title)}"><div class="card-top">${tags(row)}</div><h3 class="news-title">${esc(row.title)}</h3><p class="news-summary">${esc(row.summary)}</p><div class="card-provenance">${provenance(row)}</div><div class="card-bottom"><span class="news-metadata">${esc(row.family)}</span><time class="publication-stamp">${publication(row)}</time></div></article>`;
    function draw(){
      if(!active||token!==generation)return;
      const pages=Math.max(1,Math.ceil(data.total/ui.size));
      view.querySelector('[data-news-count]').textContent=data.total;
      view.querySelector('[data-description]').textContent=`共 ${data.total} 条新闻 · 点击记录查看完整属性`;
      view.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===ui.view));
      view.querySelector('[data-news-content]').innerHTML=!data.items.length?'<div class="empty-state"><h3>没有找到匹配的新闻</h3><p>调整关键词或筛选条件，查找其他记录。</p></div>':ui.view==='grid'?`<div class="news-grid">${data.items.map(card).join('')}</div>`:`<div class="table-wrap"><table class="news-table"><thead><tr><th>新闻事件 / 摘要</th><th>数据需求 / 标签</th><th>信息溯源</th><th>来源报道时间</th><th></th></tr></thead><tbody>${data.items.map(tableRow).join('')}</tbody></table></div>`;
      const start=(ui.page-1)*ui.size;
      view.querySelector('[data-news-pagination]').innerHTML=`<span>${data.items.length?`显示第 ${start+1}–${Math.min(start+ui.size,data.total)} 条，共 ${data.total} 条`:'暂无记录'}</span><div class="pagination-right"><select name="size" aria-label="Macro News 每页条数">${[10,20,50].map(n=>`<option value="${n}" ${n===ui.size?'selected':''}>${n} 条 / 页</option>`).join('')}</select><button class="icon-button" data-prev aria-label="Macro News 上一页" ${ui.page===1?'disabled':''}>${icon('chevron-left')}</button><span class="page-current">${ui.page}</span><span>/ ${pages}</span><button class="icon-button" data-next aria-label="Macro News 下一页" ${ui.page>=pages?'disabled':''}>${icon('chevron-right')}</button></div>`;
    }
    async function load(){
      const request=++requestVersion;
      const query=new URLSearchParams({q:ui.query,source:ui.source,task:ui.task,sort:ui.sort,limit:ui.size,offset:(ui.page-1)*ui.size});
      try{
        const response=await api('/api/macro-news/library?'+query),result=await response.json();
        if(!response.ok)throw new Error(result.error||'新闻读取失败');
        if(request!==requestVersion||!active||token!==generation)return;
        data=result;draw();
      }catch(error){if(request===requestVersion&&active&&token===generation)view.querySelector('[data-news-content]').innerHTML=`<div class="error-banner">${esc(error.message)}</div>`;}
    }
    async function openArticle(id){
      const row=data.items.find(r=>r.id===id);if(!row)return;
      try{
        const response=await api('/api/macro-news/article?'+new URLSearchParams({id,version:row.article_version||''})),article=await response.json();
        if(!response.ok)throw new Error(article.error||'本地正文不可用');
        if(!active||token!==generation)return;
        shared.mountOverlay(`<div class="overlay"><aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="detail-title"><div class="drawer-header"><div class="drawer-heading">新闻详情</div><div class="drawer-actions"><button class="icon-button" data-close aria-label="关闭详情">${icon('close')}</button></div></div><div class="drawer-content"><h2 class="detail-title" id="detail-title">${esc(row.title)}</h2><div class="detail-source"><span>${esc(row.source_name)}</span><span>·</span><span>${esc(row.family)}</span>${safeLink(article.url)?`<a href="${esc(safeLink(article.url))}" target="_blank" rel="noopener noreferrer">查看原文 ${icon('arrow-up-right')}</a>`:''}</div><p class="detail-summary">${esc(row.summary)}</p><div class="detail-tags">${tags(row)}</div>${evidenceHTML(article)}<section class="detail-section"><h3>新闻正文 / 原始事实</h3><div class="detail-body">${esc(article.body)}</div></section><section class="detail-section"><h3>事件时间线</h3><dl class="detail-fields"><div><dt>来源报道时间</dt><dd>${publication(row)}</dd></div><div><dt>首次观察</dt><dd>${time(article.first_observed_at)}</dd></div><div><dt>本地采集可用时间</dt><dd>${time(row.available_at)}</dd></div></dl></section></div><div class="detail-footer"><span>本地档案 · Macro News</span></div></aside></div>`,'macro-news-detail');
      }catch(error){view.querySelector('[data-description]').textContent=error.message;}
    }
    view.addEventListener('input',event=>{if(event.target.name==='q'){ui.query=event.target.value.trim();ui.page=1;clearTimeout(searchTimer);searchTimer=setTimeout(load,250);}});
    view.addEventListener('change',event=>{const name=event.target.name;if(['source','task','sort','size'].includes(name)){ui[name]=name==='size'?Number(event.target.value):event.target.value;ui.page=1;load();}});
    view.addEventListener('click',event=>{
      const row=event.target.closest('[data-macro-article-id]');if(row){openArticle(row.dataset.macroArticleId);return;}
      const button=event.target.closest('button');if(!button)return;
      if(button.dataset.view){ui.view=button.dataset.view;draw();}
      else if(button.hasAttribute('data-prev')){ui.page--;load();}
      else if(button.hasAttribute('data-next')){ui.page++;load();}
      else if(button.hasAttribute('data-refresh'))load();
    });
    view.addEventListener('keydown',event=>{const row=event.target.closest('[data-macro-article-id]');if(row&&['Enter',' '].includes(event.key)){event.preventDefault();openArticle(row.dataset.macroArticleId);}});
    draw();
  }

  const factorOptions = (catalog,selected='') => '<option value="">请选择 Factor</option>'+catalog.indicators.map(r=>`<option value="${esc(r.id)}" ${r.id===selected?'selected':''}>${esc(r.family)} · ${esc(r.name)}</option>`).join('');
  function factorRowsHTML(data){
    const spec=data.indicator;
    const dimensionNames={contract:'合约',delivery_month:'交割月',country_iso2:'国家',ISO3:'国家',near_delivery_month:'近月',far_delivery_month:'远月'};
    return `<div class="factor-results-heading"><h3>${esc(spec.name)}</h3><span>共 ${data.total} 条 · 统计日期从近到远</span></div>${data.rows.length?`<div class="macro-news-table-scroll"><table class="macro-news-table factor-results-table"><thead><tr><th>统计日期</th><th>数值 / 单位</th><th>合约 / 维度</th><th>来源</th><th>时间证据</th></tr></thead><tbody>${data.rows.map(r=>`<tr><td>${esc(r.period_end)}</td><td><strong>${display(r.value)}</strong><small>${esc(r.unit)}</small></td><td>${Object.entries(r.dimensions||{}).filter(([k])=>k!=='source_series').map(([k,v])=>`<small>${esc(dimensionNames[k]||k)}：${esc(v)}</small>`).join('')||'—'}</td><td>${esc(r.source||'未知')}<details><summary>来源详情</summary><small>${esc(r.source_indicator||'')}</small><small>字段：${esc(r.source_field||'value')}</small>${r.all_months_complete===false?'<small>仅部分月份，不能作为全月份成交量排名。</small>':''}${r.official_exchange_original===false?'<small>公开归档或二次来源，交易所原件未核实。</small>':''}${r.source_field==='open'&&r.session_semantics_verified===false?'<small>源站日开盘口径；Globex 交易时段未独立核实。</small>':''}${safeLink(r.source_url)?`<a href="${esc(safeLink(r.source_url))}" target="_blank" rel="noopener noreferrer">查看来源</a>`:''}</details></td><td><details><summary>查看时间</summary><dl class="macro-row-fields"><dt>来源发布</dt><dd>${r.publisher_reported_at?time(r.publisher_reported_at):r.source_publish_date?esc(r.source_publish_date)+'（仅日期）':'未知'}</dd><dt>首次本地观察</dt><dd>${time(r.first_observed_at)}</dd><dt>本地可用</dt><dd>${time(r.available_at)}</dd><dt>版本采集</dt><dd>${time(r.version_captured_at)}</dd><dt>历史首发</dt><dd>${r.historical_first_release_verified?'已核实':'未核实'}</dd></dl></details></td></tr>`).join('')}</tbody></table></div>`:'<div class="empty-state"><h3>该因子在所选时间段暂无数据</h3><p>可调整因子或时间段重新查询。缺失数据保持未知。</p></div>'}<div class="pagination"><span>${data.rows.length?`第 ${data.offset+1}–${data.offset+data.rows.length} 条，共 ${data.total} 条`:'暂无记录'}</span><div class="pagination-right"><label>每页 <select data-factor-size aria-label="每页条数">${[20,50,100].map(n=>`<option value="${n}" ${n===data.limit?'selected':''}>${n} 条</option>`).join('')}</select></label><button type="button" data-factor-prev ${data.offset===0?'disabled':''}>上一页</button><span>${Math.floor(data.offset/data.limit)+1} / ${Math.max(1,Math.ceil(data.total/data.limit))}</span><button type="button" data-factor-next ${data.offset+data.limit>=data.total?'disabled':''}>下一页</button></div></div>`;
  }
  let lastFactor='';
  function showFactors(root,catalog,requested,token){
    const selected=catalog.indicators.find(r=>r.id===requested)?.id||lastFactor;
    root.innerHTML=`<section class="macro-news-panel factor-filter-page" aria-label="Macro Factors 筛选"><form class="macro-news-controls factor-filter-controls"><label>Factor<select name="factor" aria-label="选择 Factor" required>${factorOptions(catalog,selected)}</select></label><label>开始日期<input type="date" name="start" value="2026-01-01" required></label><label>结束日期<input type="date" name="end" value="${new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Shanghai'})}" required></label><button type="submit">查询</button></form><div class="macro-news-series" aria-live="polite"><div class="empty-state"><h3>选择 Factor 和时间段</h3><p>查询后，数据按统计日期从近到远分页展示。</p></div></div></section>`;
    const form=root.querySelector('form'),target=root.querySelector('.macro-news-series');let page=0,size=20,requestId=0;
    async function load(){
      const request=++requestId;
      if(!form.elements.factor.value)return;
      lastFactor=form.elements.factor.value;
      const query=new URLSearchParams({indicator:lastFactor,start_date:form.elements.start.value,end_date:form.elements.end.value,limit:size,offset:page*size});
      target.innerHTML='<p role="status">正在读取数据…</p>';
      try{
        const response=await api('/api/macro-factors/series?'+query),data=await response.json();
        if(!response.ok)throw new Error(data.error||'数据读取失败');
        if(!active||token!==generation||request!==requestId)return;
        target.innerHTML=factorRowsHTML(data);
      }catch(error){if(active&&token===generation&&request===requestId)target.innerHTML=`<p role="alert">${esc(error.message)}</p>`;}
    }
    function applyFilters(){
      page=0;
      if(!form.checkValidity()){++requestId;target.innerHTML='<p>请选择 Factor 和完整的时间段。</p>';return;}
      if(form.elements.start.value>form.elements.end.value){++requestId;target.innerHTML='<p role="alert">开始日期不能晚于结束日期。</p>';return;}
      load();
    }
    form.addEventListener('submit',event=>{event.preventDefault();applyFilters();});
    form.addEventListener('change',applyFilters);
    target.addEventListener('click',event=>{
      if(event.target.closest('[data-factor-prev]:not(:disabled)')){page=Math.max(0,page-1);load();}
      if(event.target.closest('[data-factor-next]:not(:disabled)')){page++;load();}
    });
    target.addEventListener('change',event=>{if(event.target.matches('[data-factor-size]')){size=Number(event.target.value);page=0;load();}});
    if(selected)load();
  }

  let generation=0, active=false;
  async function show({factorId='',mode='macro-factors'}={}) {
    active=true;const token=++generation, root=document.querySelector('#research-workspace');
    const documents=mode==='macro-news', title=documents?'Macro News':'Macro Factors';
    root.innerHTML=`<div class="macro-news-panel"><p role="status">Loading ${title}…</p></div>`;
    try {
      const response=await api(documents?'/api/macro-news/library?limit=10':'/api/macro-factors/catalog');
      if(!response.ok)throw new Error(`${title} is unavailable.`);
      const catalog=await response.json();if(!active||token!==generation)return;
      // An older experiment owner stays alive while its jobs run. Use the
      // existing same-origin gateway for fresh archive code and unchanged jobs.
      if(catalog.archive_api_version!==2&&['localhost','127.0.0.1'].includes(window.location.hostname)&&window.location.port==='8765'){
        const destination=new URL(window.location.href);destination.port='18768';destination.searchParams.set('macro',documents?'news':factorId||'factors');
        window.location.assign(destination.href);return;
      }
      if(documents){showLibrary(root,catalog,token);return;}
      showFactors(root,catalog,factorId,token);
    }catch(error){if(active&&token===generation)root.innerHTML=`<p role="alert">${esc(error.message)}</p>`;}
  }
  function hide(){active=false;++generation;}
  window.MacroNews={show,hide};
})();
