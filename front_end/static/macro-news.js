(() => {
  'use strict';
  const esc = v => String(v ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const time = v => { if (!v) return 'Unknown'; const d=new Date(v); return Number.isNaN(d.valueOf()) ? esc(v) : `${d.toLocaleString('en-GB',{timeZone:'Asia/Shanghai',hour12:false})} UTC+08:00`; };
  const tags = row => `<span class="requirement-tags">${(row.requirement_tags || []).map(tag=>`<span class="requirement-tag">${esc(tag)}</span>`).join('')}</span>`;
  const safeLink = value => {try {const u=new URL(value);return ['https:','http:'].includes(u.protocol)?u.href:'';} catch {return '';}};
  function showLibrary(root, initial, token) {
    const ui={query:'',source:'',family:'',sort:'published',view:'list',page:1,size:10};
    const shared=window.NewsPresentation;
    const icon=name=>shared.icon(name);
    let data=initial, requestVersion=0, searchTimer;
    root.innerHTML=`<section class="news-workspace macro-news-library" aria-label="Macro News 新闻列表"><div class="workspace-header"><div class="section-title"><h2>事件列表</h2><span class="count-badge" data-news-count>0</span></div><div class="workspace-header-right"><span class="saved-label">本地档案</span><button class="icon-button" data-refresh aria-label="刷新 Macro News">${icon('refresh')}</button></div></div><div class="filter-bar"><label class="search-field">${icon('search')}<input type="search" name="q" placeholder="搜索标题、正文或信源…" aria-label="搜索 Macro News"><kbd>⌘ K</kbd></label><label class="select-filter source-filter"><select name="source" aria-label="筛选 Macro News 信源"><option value="">全部信源</option>${initial.source_names.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('')}</select></label><label class="select-filter">${icon('globe')}<select name="family" aria-label="筛选 Macro News 关联标签"><option value="">全部标签</option>${initial.families.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join('')}</select></label></div><div class="list-toolbar"><span data-description>正在读取本地新闻…</span><div><select name="sort" aria-label="Macro News 排序方式"><option value="published">首发时间最新</option><option value="updated">最近更新</option><option value="oldest">首发时间最早</option></select><div class="view-toggle" aria-label="视图切换"><button class="active" data-view="list" aria-label="Macro News 列表视图">${icon('list')}</button><button data-view="grid" aria-label="Macro News 卡片视图">${icon('grid')}</button></div></div></div><div data-news-content aria-live="polite"></div><div class="pagination" data-news-pagination></div></section>`;
    const view=root.querySelector('.macro-news-library');
    const publication=row=>row.published_at?time(row.published_at):esc(row.publisher_reported_at||'首发时间待核实');
    const category=row=>`${tags(row)}<span class="category-sub">${esc(row.family)} · ${esc(({article:'新闻',report:'报告',schedule:'发布日程'})[row.content_kind]||'新闻')}</span>`;
    const provenance=row=>`<div class="source-name">${esc(row.source_name)}</div><span class="category-sub">本地正文已保存</span>`;
    const tableRow=row=>`<tr class="news-row" data-macro-article-id="${esc(row.id)}" tabindex="0" aria-label="查看新闻：${esc(row.title)}"><td><div class="news-title-line"><span class="news-title">${esc(row.title)}</span></div><div class="news-summary">${esc(row.summary)}</div><div class="news-metadata"><span>${esc(row.family)}</span></div></td><td>${category(row)}</td><td class="provenance-cell">${provenance(row)}</td><td><time class="publication-stamp">${publication(row)}</time>${row.publication_interval?.precision==='date_unknown_timezone'?'<span class="category-sub">仅来源日期</span>':''}</td><td><div class="row-last-cell"><span class="row-open-icon">${icon('chevron-right')}</span></div></td></tr>`;
    const card=row=>`<article class="news-card" data-macro-article-id="${esc(row.id)}" tabindex="0" aria-label="查看新闻：${esc(row.title)}"><div class="card-top">${tags(row)}</div><h3 class="news-title">${esc(row.title)}</h3><p class="news-summary">${esc(row.summary)}</p><div class="card-provenance">${provenance(row)}</div><div class="card-bottom"><span class="news-metadata">${esc(row.family)}</span><time class="publication-stamp">${publication(row)}</time></div></article>`;
    function draw(){
      if(!active||token!==generation)return;
      const pages=Math.max(1,Math.ceil(data.total/ui.size));
      view.querySelector('[data-news-count]').textContent=data.total;
      view.querySelector('[data-description]').textContent=`共 ${data.total} 条新闻 · 点击记录查看完整属性`;
      view.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===ui.view));
      view.querySelector('[data-news-content]').innerHTML=!data.items.length?'<div class="empty-state"><h3>没有找到匹配的新闻</h3><p>调整关键词或筛选条件，查找其他记录。</p></div>':ui.view==='grid'?`<div class="news-grid">${data.items.map(card).join('')}</div>`:`<div class="table-wrap"><table class="news-table"><thead><tr><th>新闻事件 / 摘要</th><th>数据需求 / 标签</th><th>信息溯源</th><th>首发时间</th><th></th></tr></thead><tbody>${data.items.map(tableRow).join('')}</tbody></table></div>`;
      const start=(ui.page-1)*ui.size;
      view.querySelector('[data-news-pagination]').innerHTML=`<span>${data.items.length?`显示第 ${start+1}–${Math.min(start+ui.size,data.total)} 条，共 ${data.total} 条`:'暂无记录'}</span><div class="pagination-right"><select name="size" aria-label="Macro News 每页条数">${[10,20,50].map(n=>`<option value="${n}" ${n===ui.size?'selected':''}>${n} 条 / 页</option>`).join('')}</select><button class="icon-button" data-prev aria-label="Macro News 上一页" ${ui.page===1?'disabled':''}>${icon('chevron-left')}</button><span class="page-current">${ui.page}</span><span>/ ${pages}</span><button class="icon-button" data-next aria-label="Macro News 下一页" ${ui.page>=pages?'disabled':''}>${icon('chevron-right')}</button></div>`;
    }
    async function load(){
      const request=++requestVersion;
      const query=new URLSearchParams({q:ui.query,source:ui.source,family:ui.family,sort:ui.sort,limit:ui.size,offset:(ui.page-1)*ui.size});
      try{
        const response=await fetch('/api/macro-news/library?'+query),result=await response.json();
        if(!response.ok)throw new Error(result.error||'新闻读取失败');
        if(request!==requestVersion||!active||token!==generation)return;
        data=result;draw();
      }catch(error){if(active&&token===generation)view.querySelector('[data-news-content]').innerHTML=`<div class="error-banner">${esc(error.message)}</div>`;}
    }
    async function openArticle(id){
      const row=data.items.find(r=>r.id===id);if(!row)return;
      try{
        const response=await fetch('/api/macro-news/article?'+new URLSearchParams({id})),article=await response.json();
        if(!response.ok)throw new Error(article.error||'本地正文不可用');
        if(!active||token!==generation)return;
        shared.mountOverlay(`<div class="overlay"><aside class="drawer" role="dialog" aria-modal="true" aria-labelledby="detail-title"><div class="drawer-header"><div class="drawer-heading">新闻详情</div><div class="drawer-actions"><button class="icon-button" data-close aria-label="关闭详情">${icon('close')}</button></div></div><div class="drawer-content"><h2 class="detail-title" id="detail-title">${esc(row.title)}</h2><div class="detail-source"><span>${esc(row.source_name)}</span><span>·</span><span>${esc(row.family)}</span>${safeLink(article.url)?`<a href="${esc(safeLink(article.url))}" target="_blank" rel="noopener noreferrer">查看原文 ${icon('arrow-up-right')}</a>`:''}</div><p class="detail-summary">${esc(row.summary)}</p><div class="detail-tags">${tags(row)}</div><section class="detail-section"><h3>新闻正文 / 原始事实</h3><div class="detail-body">${esc(article.body)}</div></section><section class="detail-section"><h3>事件时间线</h3><dl class="detail-fields"><div><dt>首次发布时间</dt><dd>${publication(row)}</dd></div><div><dt>首次观察</dt><dd>${time(article.first_observed_at)}</dd></div><div><dt>本地采集可用时间</dt><dd>${time(row.available_at)}</dd></div></dl></section></div><div class="detail-footer"><span>本地档案 · Macro News</span></div></aside></div>`,'macro-news-detail');
      }catch(error){view.querySelector('[data-description]').textContent=error.message;}
    }
    view.addEventListener('input',event=>{if(event.target.name==='q'){ui.query=event.target.value.trim();ui.page=1;clearTimeout(searchTimer);searchTimer=setTimeout(load,250);}});
    view.addEventListener('change',event=>{const name=event.target.name;if(['source','family','sort','size'].includes(name)){ui[name]=name==='size'?Number(event.target.value):event.target.value;ui.page=1;load();}});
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

  let generation=0, active=false;
  async function show({family='WTI',mode='macro-factors'}={}) {
    active=true;const token=++generation, root=document.querySelector('#research-workspace');
    const documents=mode==='macro-news', title=documents?'Macro News':'Macro Factors';
    root.innerHTML=`<div class="macro-news-panel"><p role="status">Loading ${title}…</p></div>`;
    try {
      const response=await fetch(documents?'/api/macro-news/library?limit=10':'/api/macro-factors/catalog');
      if(!response.ok)throw new Error(`${title} is unavailable.`);
      const catalog=await response.json();if(!active||token!==generation)return;
      const requirements=documents?[]:catalog.requirements.filter(r=>family==='all'||r.family===family);
      if(documents){showLibrary(root,catalog,token);return;}
      const indicators=catalog.indicators.filter(r=>family==='all'||r.family===family);
      root.innerHTML=`<section class="macro-news-panel" aria-label="Macro Factors"><div class="macro-news-heading"><div><h2>Macro Factors · ${esc(family)}</h2><p>Grouped by the desktop data requirements · source versions retained</p></div><span>Source check: ${time(catalog.updated_at)}</span></div><form class="macro-news-controls"><label>Data requirement<select name="requirement">${requirements.map(r=>`<option value="${esc(r.tag)}">${esc(r.tag)} · ${esc(r.name)}</option>`).join('')}</select></label><label>Source series / contract<select name="indicator" aria-label="Macro Factors series"></select></label><label>From<input type="date" name="start" value="2026-01-01"></label><label>Through<input type="date" name="end" value="${new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Shanghai'})}"></label><button type="submit">Load values</button></form><div class="requirement-description"></div><div class="macro-news-series" aria-live="polite"></div><details class="macro-news-definitions"><summary>What each timestamp means</summary><dl>${Object.entries(catalog.time_fields).map(([k,v])=>`<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('')}</dl><p>Exact timestamps use UTC+08:00. Unknown publication times remain unknown. Requirement tags identify relevance; they do not certify that a candidate or proxy satisfies the required definition.</p></details></section>`;
      const form=root.querySelector('form');let requestId=0;
      async function loadSeries(){
        const request=++requestId,target=root.querySelector('.macro-news-series');
        if(!form.elements.indicator.value){target.innerHTML='<p>No numerical series matches this requirement. Event evidence and reference documents are in Macro News; missing values remain unknown.</p>';return;}
        const query=new URLSearchParams({indicator:form.elements.indicator.value,start_date:form.elements.start.value,end_date:form.elements.end.value});
        target.innerHTML='<p role="status">Loading observations…</p>';
        try{
          const response=await fetch('/api/macro-news/series?'+query),data=await response.json();
          if(!response.ok)throw new Error(data.error||'Series is unavailable.');if(!active||token!==generation||request!==requestId)return;
          const spec=indicators.find(r=>r.id===data.indicator.id)||data.indicator,coverage=data.period_coverage||{};
          target.innerHTML=`<div class="macro-news-summary">${tags(spec)}<h3>${esc(spec.name)}</h3><p>${esc(spec.scope)}</p><p>Requirement match: ${esc((spec.requirement_relation||'unmapped').replaceAll('_',' '))} · Source: ${esc(spec.source||'Not connected')} · ${esc(spec.frequency)} · ${esc(spec.unit)} · ${esc(spec.coverage)}</p><p>Observed periods: ${esc(coverage.first_period||'None')} to ${esc(coverage.last_period||'None')} · ${esc(coverage.unique_period_count||0)} distinct dates</p>${coverage.unobserved_weekly_grid_dates?.length?`<p class="macro-news-error">Dates without values on the observed weekly grid (may include holidays or shifted reporting dates): ${coverage.unobserved_weekly_grid_dates.map(esc).join(', ')}</p>`:''}${coverage.off_grid_weekly_dates?.length?`<p>Dates outside the dominant weekday: ${coverage.off_grid_weekly_dates.map(esc).join(', ')}</p>`:''}<code>${esc(spec.id)}</code></div>${data.rows.length?`<div class="macro-news-table-scroll"><table class="macro-news-table"><thead><tr><th>Statistical period</th><th>Value / unit</th><th>Source publication</th><th>First observed</th><th>Available from</th><th>Version captured</th></tr></thead><tbody>${data.rows.map(r=>`<tr><td>${esc(r.period_end)}${Object.keys(r.dimensions).length?`<small>${esc(Object.values(r.dimensions).join(' · '))}</small>`:''}</td><td><strong>${esc(r.value)}</strong><small>${esc(r.unit)}</small>${r.record_origin?`<small>${esc(r.record_origin)}</small>`:''}</td><td>${r.publisher_reported_at?time(r.publisher_reported_at):r.source_publish_date?`${esc(r.source_publish_date)}<small>Date only; exact time unknown</small>`:'Unknown'}${r.source_publish_date&&r.source_publish_date<r.period_end?'<small class="macro-news-error">Conflicting source date</small>':''}</td><td>${time(r.first_observed_at)}</td><td>${time(r.available_at)}</td><td>${time(r.version_captured_at)}<small>${r.historical_first_release_verified?'First release verified':'Historical first release unverified'}</small></td></tr>`).join('')}</tbody></table></div><p>Showing ${data.rows.length} of ${data.total} observations. Latest known version per period and dimension.</p>`:'<p class="macro-news-empty">No matching observations. Missing data is unknown, never zero. Proxy series do not fill this definition.</p>'}`;
        }catch(error){if(active&&token===generation&&request===requestId)target.innerHTML=`<p role="alert">${esc(error.message)}</p>`;}
      }
      const chooseRequirement=()=>{const r=requirements.find(r=>r.tag===form.elements.requirement.value),series=indicators.filter(x=>x.requirement_tags.includes(r.tag));
        form.elements.indicator.innerHTML=series.map(x=>`<option value="${esc(x.id)}">${esc(x.name)}${x.coverage==='missing'?' — missing':''}</option>`).join('');
        form.elements.indicator.disabled=!series.length;
        root.querySelector('.requirement-description').innerHTML=`<span class="requirement-tag">${esc(r.tag)}</span> <strong>${esc(r.name)}</strong><p>${esc(r.definition)}</p><p>清单原文（${esc(r.checklist_date)}） · ${esc(r.priority)} · ${esc(r.notes)}</p>`;loadSeries();};
      form.addEventListener('submit',e=>{e.preventDefault();loadSeries();});form.elements.requirement.addEventListener('change',chooseRequirement);form.elements.indicator.addEventListener('change',loadSeries);chooseRequirement();
    }catch(error){if(active&&token===generation)root.innerHTML=`<p role="alert">${esc(error.message)}</p>`;}
  }
  function hide(){active=false;++generation;}
  window.MacroNews={show,hide};
})();
