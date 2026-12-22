"use strict";
(() => {
  const one = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
  function switchView(key, prefix, selection){
    all("[data-"+key+"]").forEach(button=>{
      const id=button.dataset[key], active=id===selection;
      button.setAttribute("aria-pressed",String(active));
      document.getElementById(prefix+id).hidden=!active;
    });
  }
  all("[data-mode]").forEach(b=>b.onclick=()=>switchView("mode","plot-",b.dataset.mode));
  all("[data-join]").forEach(b=>b.onclick=()=>switchView("join","join-",b.dataset.join));
  if(one("[data-show-mid]")) one("[data-show-mid]").onclick=()=>switchView("mode","plot-","mid");
  if(one(".toc")){
    const links=all(".toc a");
    const highlight=()=>{
      let current=links.filter(a=>one(a.hash).getBoundingClientRect().top<130).pop() || links[0];
      if(window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-2)current=links.at(-1);
      links.forEach(a=>a===current ? a.setAttribute("aria-current","location"):a.removeAttribute("aria-current"));
    };
    window.addEventListener("scroll",highlight,{passive:true});
    window.addEventListener("resize",highlight);
    highlight();
  }
  document.documentElement.classList.add('enhanced');
})();
