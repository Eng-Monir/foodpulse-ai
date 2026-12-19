'use strict';
const $ = sel => document.querySelector(sel);
const $$ = sel => [...document.querySelectorAll(sel)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = date => String(date).split('-').reverse().join('/');
const pct = (a,b) => b ? Math.round(100*a/b) : 0;
const ntf = new Intl.NumberFormat('pt-BR');
let dataset = null, view='dashboard', editing=null;

async function api(path, method='GET', payload=null) {
  const opts={method,headers:{}};
  if(payload!==null){opts.headers['Content-Type']='application/json';opts.body=JSON.stringify(payload)}
  const res=await fetch(path, opts);
  const data=await res.json();
  if(!res.ok)throw new Error(data.error || `Erro ${res.status}`);
  return data;
}
function toast(s){ const node=$('#toast');node.textContent=s;node.classList.add('show');clearTimeout(window.toastTimer);window.toastTimer=setTimeout(()=>node.classList.remove('show'),4300);}
async function load(){try{dataset=await api('/api/dashboard');draw();}catch(err){toast('Erro ao carregar dados: '+err.message)}}
function navigate(name){
  view=name;
  $$('.view').forEach(el=>el.classList.toggle('hidden',el.id!==`view-${name}`));
  $$('.navitem').forEach(btn=>btn.classList.toggle('active',btn.dataset.view===name));
  const meta={dashboard:['Visão geral','Entenda seus clientes. Priorize o que realmente importa.'],reviews:['Avaliações','Todos os comentários, em um só lugar.'],insights:['Insights & ações','Transformando evidências em decisões.'],about:['Sobre o projeto','Um case técnico para portfólio profissional.']}[name];
  $('#page-title').textContent=meta[0];$('#page-subtitle').textContent=meta[1];$('#breadcrumbs').textContent='WORKSPACE / '+meta[0].toUpperCase();
  window.scrollTo({top:0,behavior:'smooth'});
  if(name==='reviews' && dataset)renderTable();
}
function metric(label,value,detail,icon){return `<div class="stat"><div class="stat-top"><span>${label}</span><span class="stat-icon">${icon}</span></div><strong>${value}</strong><small>${detail}</small></div>`}
function draw(){if(!dataset)return;
  $('#stats').innerHTML=[
    metric('Total de avaliações',ntf.format(dataset.total),'Todas as fontes cadastradas','☷'),
    metric('Sentimento positivo',`${pct(dataset.positive,dataset.total)}%`,`${dataset.positive} comentários positivos`,'↗'),
    metric('Nota média',dataset.average.toLocaleString('pt-BR',{minimumFractionDigits:1}),'Escala de 1 a 5 estrelas','☆'),
    metric('Casos prioritários',ntf.format(dataset.urgent),'Conforme notas e termos críticos','⚑')
  ].join('');
  drawChart();drawTopics();drawActions();drawInsights();renderTable();
  const ai=$('#ai-button');ai.disabled=!dataset.ai_available;ai.title=dataset.ai_available?'Usa o modelo local configurado':'Configure FOODPULSE_OLLAMA_MODEL e inicie o Ollama';
  ai.textContent=dataset.ai_available?'✦ Analisar com IA real':'✦ IA real não configurada';
}
function drawChart(){
  const trend=dataset.trend.slice(-6),max=Math.max(1,...trend.map(x=>x.total));
  $('#trend').innerHTML=trend.length?trend.map(x=>`<div class="trend-col" title="${esc(x.month)}: ${x.total} avaliações"><div class="trend-bars"><i class="positive" style="height:${Math.max(3,x.positive/max*135)}px"></i><i class="negative" style="height:${Math.max(3,x.negative/max*135)}px"></i></div><small>${esc(x.month.slice(5))}/${esc(x.month.slice(2,4))}</small></div>`).join(''):'<p class="muted">Nenhum registro.</p>';
  const p=pct(dataset.positive,dataset.total),neutral=pct(dataset.neutral,dataset.total),n=pct(dataset.negative,dataset.total);
  $('#donut').style.background=`conic-gradient(#23bca4 0 ${p}%,#f7ce7d ${p}% ${p+neutral}%,#f18890 ${p+neutral}% 100%)`;
  $('#donut-center').innerHTML=`${dataset.total}<small>avaliações</small>`;
  $('#sentiment-list').innerHTML=[['Positivo',dataset.positive,'#23bca4'],['Neutro',dataset.neutral,'#efc675'],['Negativo',dataset.negative,'#f18890']].map(([label,num,c])=>`<div class="sentiment-row"><span><i class="lg" style="background:${c}"></i>${label}</span><b>${pct(num,dataset.total)}%</b></div>`).join('');
}
function drawTopics(){let topics=dataset.topics.slice(0,6),max=Math.max(1,...topics.map(x=>x.count));
  $('#topic-bars').innerHTML=topics.length?topics.map(x=>`<div><div class="topic-label"><span>${esc(x.name)}</span><span>${x.count}</span></div><div class="track"><span style="width:${x.count/max*100}%"></span></div></div>`).join(''):'<p class="muted">Nenhum tema identificado.</p>';
}
function drawActions(){
  $('#action-preview').innerHTML=dataset.actions.length?dataset.actions.slice(0,3).map((x,i)=>`<div class="mini-action"><span class="num">${i+1}</span><div><b>${esc(x.topic)} · ${x.count} reclamação(ões)</b><p>${esc(x.recommendation)}</p></div></div>`).join(''):'<p class="muted">Não há reclamações classificadas no momento.</p>';
}
function drawInsights(){
  $('#action-cards').innerHTML=dataset.actions.length?dataset.actions.map((x,i)=>`<article class="action-card"><div class="action-top"><span class="eyebrow">PRIORIDADE ${String(i+1).padStart(2,'0')}</span><span class="pill negative">${x.count} comentário(s) negativo(s)</span></div><h3>${esc(x.topic)}</h3><p>${esc(x.recommendation)}</p><strong class="small">Evidências rastreáveis</strong>${x.evidence.map(e=>`<div class="evidence"><b>#${e.id}</b> “${esc(e.text)}”</div>`).join('')}</article>`).join(''):'<div class="panel"><p class="muted">Sem reclamações suficientes para recomendações.</p></div>';
  const main=dataset.actions[0];
  $('#executive').innerHTML=`<div class="executive-stat"><span>Total analisado</span><strong>${dataset.total}</strong></div><div class="executive-stat"><span>Feedback negativo</span><strong>${pct(dataset.negative,dataset.total)}%</strong></div><div class="executive-stat"><span>Nota média</span><strong>${dataset.average.toLocaleString('pt-BR',{minimumFractionDigits:1})}/5</strong></div><div class="executive-stat"><span>Assunto crítico predominante</span><strong>${esc(main?main.topic:'—')}</strong></div><div class="executive-stat"><span>Itens com prioridade</span><strong>${dataset.urgent}</strong></div><div style="margin-top:24px"><button class="btn outline" id="download-report">↓ Baixar relatório HTML</button></div>`;
  $('#download-report').addEventListener('click',downloadReport);
}
function renderTable(){if(!dataset)return;
  let term=($('#search').value||'').toLocaleLowerCase(),sent=$('#filter-sentiment').value,topic=$('#filter-topic').value,channel=$('#filter-channel').value;
  const known=[...new Set(dataset.reviews.map(r=>r.topic))].sort();
  if($('#filter-topic').options.length!==known.length+1){const prev=topic;$('#filter-topic').innerHTML='<option value="">Todos os temas</option>'+known.map(s=>`<option>${esc(s)}</option>`).join('');$('#filter-topic').value=prev;topic=$('#filter-topic').value;}
  const list=dataset.reviews.filter(r=>(!term || r.text.toLocaleLowerCase().includes(term)) && (!sent || r.sentiment===sent) && (!topic || r.topic===topic) && (!channel || r.channel===channel));
  $('#result-count').textContent=`Exibindo ${list.length} de ${dataset.total} avaliações`;
  $('#review-rows').innerHTML=list.length?list.map(r=>{
    const cls={Positivo:'positive',Neutro:'neutral',Negativo:'negative'}[r.sentiment];
    return `<tr><td title="${esc(r.text)}"><div class="review-text">${esc(r.text)}</div><small>${esc(r.channel)}</small></td><td>${'★'.repeat(r.rating)}<span style="color:#bdc6cf">${'☆'.repeat(5-r.rating)}</span></td><td><span class="pill ${cls}">${r.sentiment}</span></td><td>${esc(r.topic)}</td><td>${fmt(r.date)}</td><td><button class="tinybtn" data-edit="${r.id}" aria-label="Editar avaliação ${r.id}">Editar</button><button class="tinybtn" data-delete="${r.id}" aria-label="Excluir avaliação ${r.id}">Excluir</button></td></tr>`;
  }).join(''):'<tr><td colspan="6" class="muted">Nenhuma avaliação encontrada.</td></tr>';
  $$('[data-edit]').forEach(el=>el.addEventListener('click',()=>openModal(dataset.reviews.find(r=>r.id===Number(el.dataset.edit)))));
  $$('[data-delete]').forEach(el=>el.addEventListener('click',()=>erase(Number(el.dataset.delete))));
}
function openModal(item=null){
  editing=item?.id??null;
  $('#modal-title').textContent=editing?'Editar avaliação':'Nova avaliação';
  $('#review-id').value=editing??'';$('#review-text').value=item?.text??'';$('#review-rating').value=item?.rating??3;
  $('#review-channel').value=item?.channel??'Aplicativo';$('#review-date').value=item?.date??new Date().toISOString().slice(0,10);
  $('#modal-bg').classList.remove('hidden');$('#review-text').focus();
}
function closeModal(){$('#modal-bg').classList.add('hidden');}
async function save(e){e.preventDefault();const item={text:$('#review-text').value,rating:Number($('#review-rating').value),channel:$('#review-channel').value,date:$('#review-date').value};
  try{await api(editing?`/api/reviews/${editing}`:'/api/reviews',editing?'PATCH':'POST',item);closeModal();await load();toast(editing?'Avaliação atualizada.':'Avaliação adicionada.');}catch(e){toast(e.message)}
}
async function erase(id){if(!confirm(`Excluir a avaliação #${id}?`))return;try{await api(`/api/reviews/${id}`,'DELETE');await load();toast('Avaliação excluída.');}catch(e){toast(e.message)}}
async function importFile(e){const file=e.target.files?.[0];if(!file)return;if(file.size>1024*1024){toast('O arquivo deve ter até 1 MB.');return;}
  try{const value=await file.text(),result=await api('/api/import','POST',{csv:value});await load();toast(`${result.imported} avaliações importadas com sucesso.`);}catch(err){toast('Importação não concluída: '+err.message)}finally{e.target.value=''}
}
function downloadReport(){
 const date=new Date().toLocaleDateString('pt-BR');
 const lines=dataset.actions.map(x=>`<li><strong>${esc(x.topic)} (${x.count}):</strong> ${esc(x.recommendation)}<ul>${x.evidence.map(e=>`<li>Avaliação #${e.id}: ${esc(e.text)}</li>`).join('')}</ul></li>`).join('');
 const text=`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Relatório FoodPulse AI</title><style>body{font-family:Arial,sans-serif;max-width:850px;margin:45px auto;padding:20px;color:#1b3040;line-height:1.6}h1{color:#0e9881}h2{margin-top:34px}small{color:#627c8e}li{margin-bottom:10px}@media print{body{margin:0}}</style></head><body><h1>FoodPulse AI — Relatório de Feedback</h1><p>Gerado em ${date}. Projeto de demonstração, com dados fictícios.</p><h2>Indicadores</h2><p><b>${dataset.total}</b> avaliações · Nota média <b>${dataset.average}/5</b> · ${dataset.positive} positivas · ${dataset.negative} negativas · ${dataset.urgent} prioritárias.</p><h2>Recomendações com evidências</h2><ol>${lines||'<li>Nenhuma recomendação gerada.</li>'}</ol><h2>Metodologia e limitações</h2><p>Análise aproximada baseada em palavras-chave e notas. Este relatório não prova ganhos operacionais, redução de custos ou impactos de negócio. Revisão humana é recomendada.</p><small>FoodPulse AI | Projeto de portfólio independente</small></body></html>`;
 const url=URL.createObjectURL(new Blob([text],{type:'text/html;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='foodpulse-relatorio.html';a.click();URL.revokeObjectURL(url);toast('Relatório preparado para download.');
}
async function aiAnalysis(){if(!dataset.ai_available)return toast('Configure o Ollama e FOODPULSE_OLLAMA_MODEL primeiro.');
 if(!confirm('A análise enviará até 5 avaliações ao Ollama nesta máquina. Revise os resultados. Continuar?'))return;
 const btn=$('#ai-button');btn.disabled=true;btn.textContent='Analisando...';$('#ai-result').classList.add('hidden');$('#ai-output').innerHTML='';
 try{const result=await api('/api/ai/analyze','POST',{});const html=`<div class="disclosure"><b>IA generativa local</b> · ${esc(result.model)} · ${result.count} avaliações processadas via Ollama local. Revise resultados manualmente.</div><h4>Resumo</h4><p>${esc(result.summary)}</p><h4>Ações sugeridas</h4>${result.actions.map(a=>`<div class="mini-action"><div><p>${esc(a.recommendation)}</p><small>${a.source==='rule'?'Regra de apoio (não gerada pelo modelo)':'Sugestão do modelo'} · Referências: ${a.evidence_ids.map(x=>'#'+x).join(', ')}</small></div></div>`).join('')||'<p>Nenhuma ação válida; revise os comentários manualmente.</p>'}`;
 $('#ai-output').innerHTML=html;$('#ai-result').classList.remove('hidden');toast('Análise generativa concluída.');}
 catch(e){toast(e.message)}finally{btn.disabled=false;btn.textContent='✦ Analisar com IA real'}
}
function setup(){
 $$('.navitem').forEach(el=>el.addEventListener('click',()=>navigate(el.dataset.view)));
 $$('[data-go]').forEach(el=>el.addEventListener('click',()=>navigate(el.dataset.go)));
 $('#new-review').addEventListener('click',()=>openModal());$('#modal-close').addEventListener('click',closeModal);$('#modal-cancel').addEventListener('click',closeModal);
 $('#modal-bg').addEventListener('click',e=>{if(e.target.id==='modal-bg')closeModal()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal()});
 $('#review-form').addEventListener('submit',save);
 ['search','filter-sentiment','filter-topic','filter-channel'].forEach(id=>$('#'+id).addEventListener(id==='search'?'input':'change',renderTable));
 $('#import-file').addEventListener('change',importFile);
 $('#reset-demo').addEventListener('click',async()=>{if(!confirm('Restaurar o conjunto de demonstração? Isso apagará TODAS as avaliações cadastradas.'))return;try{await api('/api/demo/reset','POST',{});await load();toast('Dados fictícios restaurados.')}catch(e){toast(e.message)}});
 $('#ai-button').addEventListener('click',aiAnalysis);
 load();
}
setup();

document.getElementById('ml-predict').addEventListener('click',async()=>{
  const out=document.getElementById('ml-output');
  try{const r=await api('/api/ml/predict','POST',{text:document.getElementById('ml-input').value});out.textContent='Predição: '+r.sentiment+' (modelo experimental, dados sintéticos).';}
  catch(e){out.textContent=e.message;}
});
document.getElementById('ml-eval').addEventListener('click',async()=>{
  const out=document.getElementById('ml-output');
  try{const r=await api('/api/ml/evaluate');out.textContent='Avaliação sintética: '+r.correct+'/'+r.test_examples+' acertos ('+(r.accuracy*100).toFixed(1)+'%). Treinamento: '+r.training_examples+' exemplos. Precisão macro: '+(r.macro.precision*100).toFixed(1)+'%; recall macro: '+(r.macro.recall*100).toFixed(1)+'%; F1 macro: '+(r.macro.f1*100).toFixed(1)+'%. Não mede desempenho em produção.';}
  catch(e){out.textContent=e.message;}
});
