'use strict';
const data = window.RESULTS.datasets;
let dataset = 'pi-spatial', filter = 'all';
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const p = n => n < .001 ? n.toExponential(3) : n.toFixed(4);
const delta = t => 100 * (t.edited - t.baseline) / t.n;
const signed = n => (n > 0 ? '+' : '') + n.toFixed(1);
const names = {lift_pot:'双臂提锅',click_alarmclock:'点击闹钟',click_bell:'点击铃铛',put_object_cabinet:'放物入柜',handover_mic:'递麦克风',pick_dual_bottles:'双瓶抓取',pick_diverse_bottles:'多样瓶抓取',place_cans_plasticbox:'罐子放入塑料盒',put_bottles_dustbin:'瓶子放入垃圾桶',handover_block:'交接积木',place_dual_shoes:'摆放双鞋',place_a2b_left:'物体从A到B（左）',turn_switch:'拨动开关'};
$('.weight-matrix').innerHTML = '<i></i>'.repeat(70);

function summary() {
  const d = data[dataset], change = delta(d);
  let verdict = '正向点估计，双侧检验未达到0.05阈值；尚不足以确认稳定提升。';
  if(dataset === 'pi-long') verdict = '两组均为0/100，没有观察到Long改善。零成功也不证明所有可能干预均无效。';
  if(dataset === 'pi-cal') verdict = '校准用于诊断与候选选择，不能作为独立泛化证明。';
  if(dataset === 'qwen-full') verdict = '整体差值95%区间 [−3.24, −1.88] pp。目标收益保留，但全量表现下降。';
  const displayDelta = dataset==='qwen-full' ? change.toFixed(2) : signed(change);
  $('#summary').innerHTML = `<div class="summary-chart"><h3>${esc(d.title)}</h3><p class="scope">${esc(d.scope)} · 每模型${d.n}回合</p>${[['原模型',d.baseline,''],['编辑后',d.edited,'edited-bar']].map(([name,n,cls])=>`<div class="overall-row"><span>${name}</span><span class="overall-track"><i class="${cls}" style="width:${100*n/d.n}%"></i></span><strong>${(100*n/d.n).toFixed(2)}%</strong></div>`).join('')}<div class="summary-pairs"><span>新增成功 <b>${d.wins}</b></span><span>丢失成功 <b>${d.losses}</b></span><span>${d.baseline} → ${d.edited}</span></div></div><div class="summary-effect"><span class="tiny-label">编辑后 − 原模型 / 成功率差</span><strong class="${change<0?'negative':''}">${displayDelta} <small>个百分点</small></strong><div class="p-value">双侧精确 McNemar p = ${p(d.p)}</div><p>${verdict}</p></div>`;
}
function render() {
  const d = data[dataset], term = $('#search').value.trim().toLowerCase();
  let rows = d.tasks.filter(t => {
    const change = t.edited-t.baseline;
    return (filter==='all'||filter==='gain'&&change>0||filter==='loss'&&change<0||filter==='same'&&change===0) && (!term || [t.task,t.label,names[t.task]||''].join(' ').toLowerCase().includes(term));
  });
  if($('#sort').value==='delta') rows.sort((a,b)=>Math.abs(delta(b))-Math.abs(delta(a)));
  $('#result-count').textContent = `显示 ${rows.length} / ${d.tasks.length} 项 · 每模型${d.n}回合`;
  $('#task-list').innerHTML = rows.length ? rows.map(t => {
    const change = delta(t), qwen = dataset==='qwen-full';
    const label = names[t.task] || (qwen ? t.task.replaceAll('_',' ') : '任务 '+t.task.split('/')[1].padStart(2,'0'));
    const note = qwen ? `Holm校正（全部50项）p=${p(t.adjusted_p)}。${t.adjusted_p<.05?'本批次有校正后的差异支持。':'未达到校正后0.05阈值。'}` : '任务级p值为探索性描述，不将逐项点估计当作稳定收益。';
    return `<details class="task-row"><summary><span class="task-label"><strong>${esc(label)}</strong><small>${esc(qwen?t.task:t.label)}</small></span><span class="task-bars">${[['',t.baseline],['edit-fill',t.edited]].map(([c,n])=>`<span class="paired-bar"><span class="track"><i class="${c}" style="width:${100*n/t.n}%"></i></span><code>${n}/${t.n}</code></span>`).join('')}</span><span class="task-delta ${change>0?'gain':change<0?'loss':''}">${signed(change)}<small> pp</small></span></summary><div class="task-expanded"><strong>${esc(t.task)} · ${t.n}对场景</strong><br>新增成功 ${t.wins}，丢失成功 ${t.losses}；两组均成功 ${t.baseline-t.losses}，两组均失败 ${t.n-t.baseline-t.wins}。<br>精确双侧McNemar p=${p(t.p)}。${note}<br>点击标题或按Enter可收起。</div></details>`;
  }).join('') : '<p class="empty">没有匹配的任务。请调整搜索词或筛选条件。</p>';
}
document.querySelectorAll('[data-dataset]').forEach(b=>b.addEventListener('click',()=>{
  dataset=b.dataset.dataset;
  document.querySelectorAll('[data-dataset]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  filter='all'; $('#search').value=''; $('#sort').value='id';
  document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.filter==='all')));
  summary(); render();
}));
document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{
  filter=b.dataset.filter;
  document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
  render();
}));
$('#search').addEventListener('input',render);
$('#sort').addEventListener('change',render);
summary(); render();
