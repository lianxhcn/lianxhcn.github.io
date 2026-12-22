"use strict";
(()=>{
const one=(s,el=document)=>el.querySelector(s), all=(s,el=document)=>[...el.querySelectorAll(s)];
const menu=all('[data-pick]'), views=all('[data-view]'), scopes=all('[data-scope]');
const q=one('#q'),qd=one('#qd'),status=one('.feedback'),idx=one('#directory');
let view='chapters',scope='all',active='coffee',search='';
function mark(key){
  for(const a of all('nav [data-nav]')) a.dataset.nav===key ? a.setAttribute('aria-current','page') : a.removeAttribute('aria-current');
}
const norm=s=>s.normalize('NFKC').toLowerCase().replace(/\s+/g,'');
function choose(k){
  if (!menu.some(a=>a.dataset.pick===k)) return;
  active=k;
  for(const a of menu){
    const selected=a.dataset.pick===active;
    selected?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current');
    one(a.hash).hidden=!selected;
  }
}
let part='',role='全部';
const navKeys=['chapters','datasets','labs'];
const partButtons=all('[data-partno]'),roleButtons=all('[data-type]');
const parse=()=>{
 const raw=search.normalize('NFKC').toLowerCase().trim();
 const cn=['','一','二','三','四','五','六','七','八','九','十','十一','十二','十三','十四','十五','十六','十七','十八','十九','二十','二十一','二十二','二十三','二十四','二十五'];
 let chapter='';
 const val=raw.replace(/(?:第\s*([零一二三四五六七八九十]+)\s*章|(?:第\s*|ch\s*|^)(\d{1,2})\s*(?:章|$)|(?:^|\s)(\d{1,2})章)/i,(_,txt,x,y)=>{
   chapter=String(txt?cn.indexOf(txt):Number(x||y));return ' ';
 });
 return {chapter,terms:val.split(/\s+/).filter(Boolean).map(norm)};
};
function resetFilters(){part='';role='全部';scope='all'}
function show(prefer=false){
 const {chapter,terms}=parse();
 function filter(s){
   return all(s).filter(e=>{
     const text=norm(e.dataset.tags+' '+e.textContent);
     const chs=(e.dataset.grade||'').split(',');
     const match=(!chapter||chs.includes(chapter))&&terms.every(t=>text.includes(t));
     const family=e.closest('[data-family]')?.dataset.family;
     const valid=match&&(!family||scope==='all'||family===scope)&&
       (s!=='.chapterrow'||((!part||part===e.dataset.division)&&(role==='全部'||role===e.dataset.role)));
     e.hidden=!valid;return valid;
   });
 }
 const c=filter('.chapterrow'),d=filter('.source'),l=filter('.labrow');
 const network=one('#network-note');
 network.hidden=!!((part&&part!=='5')||role!=='全部'||(chapter&&chapter!=='24')||!terms.every(t=>norm(network.textContent).includes(t)));
 const has={chapters:c.length+Number(!network.hidden),datasets:d.length,labs:l.length};
 if(prefer&&search.trim()&&!has[view])view=navKeys.find(x=>has[x])||view;
 for(const a of views){
   const selected=a.dataset.view===view;
   selected?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current');
   one(a.hash).hidden=!selected;
 }
 for(const group of all('.family'))group.hidden=!one('.source:not([hidden])',group);
 for(const b of scopes)b.setAttribute('aria-pressed',String(b.dataset.scope===scope));
 for(const b of partButtons)b.setAttribute('aria-pressed',String(b.dataset.partno===part));
 for(const b of roleButtons)b.setAttribute('aria-pressed',String(b.dataset.type===role));
 one('#tally').textContent=new Set(c.map(x=>x.dataset.grade)).size+' 章 · '+c.length+' 个题目';
 status.hidden=!search.trim();
 one('span',status).textContent='匹配 '+c.length+' 个题目、'+d.length+' 项资料、'+l.length+' 套实验';
 one('.empty').hidden=!!has[view];
 if(search.trim()&&d.length===1)d[0].open=true;
}
for(const b of partButtons)b.onclick=()=>{part=b.dataset.partno===part?'':b.dataset.partno;show()};
for(const b of roleButtons)b.onclick=()=>{role=b.dataset.type;show()};
one('#reset-empty').onclick=one('#restore').onclick=()=>{resetFilters();edit('')};
function edit(v){
  search=v;if(!v)resetFilters();scope='all';q.value=v;qd.value=v;show(true);
}
const jump=(elem)=>elem.scrollIntoView({block:'start',behavior:'instant'});
function route(shouldScroll){
  const id=location.hash.slice(1);
  if(navKeys.includes(id)||id==='directory'){
    if(id!=='directory')view=id;
    show();mark(view);if(shouldScroll)jump(idx);
  }else if(id.startsWith('src-')&&document.getElementById(id)?.classList.contains('source')){
    view='datasets';edit('');mark(view);const dst=document.getElementById(id);dst.open=true;
    if(shouldScroll)jump(dst);
  }else if(id.startsWith('read-')||id==='local'){
    if(id.startsWith('read-'))choose(id.slice(5));
    mark('local');if(shouldScroll)jump(one('#local'));
  }else mark('top');
}
function navigate(hash,scroll=true){
  if(location.hash!==hash)history.pushState(null,'',hash);
  route(scroll);
}
for(const a of all('a[href*="#"]')){
  const key=a.hash;
  if(!key || a.pathname!==location.pathname || a.host!==location.host || !/^#(local|read-.+|src-.+|chapters|datasets|labs)$/.test(key))continue;
  a.addEventListener('click',e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault();
    if(a.closest('nav,.quick,.exitlinks'))edit('');
    navigate(key,!a.matches('[data-pick],[data-view]'));
    if(a.matches('[data-pick]')&&one('#local').getBoundingClientRect().top<0)jump(one('#local'));
  });
}
window.addEventListener('popstate',()=>route(true));
window.addEventListener('hashchange',()=>route(true));
one('#lookup').addEventListener('submit',e=>{
  e.preventDefault();resetFilters();view='chapters';edit(q.value);
  if(search.trim()&&all('.source:not([hidden])').length===1&&!parse().chapter&&!/习题|综合案例|选做|^SQL$/i.test(search))view='datasets';
  navigate('#'+view);
});
qd.addEventListener('input',()=>{edit(qd.value);mark(view);if(location.hash!=='#'+view)history.replaceState(null,'','#'+view)});
q.addEventListener('input',()=>{if(!q.value)edit('')});
q.addEventListener('search',()=>{if(!q.value)edit('')});
one('#clear').onclick=()=>{edit('');qd.focus({preventScroll:true})};
for(const b of scopes)b.addEventListener('click',()=>{scope=b.dataset.scope;show()});
for(const module of all('[data-switcher]')){
  for(const b of all('[data-switch]',module))b.addEventListener('click',()=>{
    for(const item of all('[data-switch]',module)) item.setAttribute('aria-pressed',String(item===b));
    for(const part of all('[data-part]',module))part.hidden=part.dataset.part!==b.dataset.switch;
  });
}
for(const question of all('.quiz')){
  for(const b of all('button',question))b.addEventListener('click',()=>{
    for(const x of all('button',question))x.setAttribute('aria-pressed',String(x===b));
    const reply=one('[role=status]',question);reply.hidden=false;
    one('b',reply).textContent=b.textContent===question.dataset.answer?'判断正确。':'再想一想。';
  });
}
choose(active);show();route(false);document.documentElement.classList.add('enhanced');
if(location.hash)window.addEventListener('load',()=>route(true),{once:true});
})();
