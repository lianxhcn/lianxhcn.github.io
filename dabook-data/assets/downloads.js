"use strict";
if(location.protocol==='file:'){
  document.addEventListener("click",ev=>{
    const a=ev.target.closest("a[download]");
    if(!a||ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;
    const f=a.getAttribute('href').split('files/')[1],buf=window.localLab?.[f];
    if(!buf)return;
    ev.preventDefault();
    const save=document.createElement('a');
    save.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(buf),x=>x.charCodeAt(0))],{type:'application/octet-stream'}));
    save.download=f.split('/').at(-1);
    document.body.append(save);save.click();save.remove();
    setTimeout(()=>URL.revokeObjectURL(save.href),10000);
  });
}
document.querySelectorAll('.interactive').forEach(widget=>{
  widget.querySelectorAll('button[data-choice]').forEach(btn=>{
    btn.onclick=()=>{
      widget.querySelectorAll('[data-choice]').forEach(b=>b.setAttribute('aria-pressed',String(btn===b)));
      widget.querySelectorAll('[data-chart]').forEach(el=>el.hidden=el.dataset.chart!==btn.dataset.choice);
    };
  });
});
