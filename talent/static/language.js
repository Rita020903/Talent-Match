/* Offline locale adapter. Every preview can run independently of the portfolio server.
 * Keep business data, option values, user input and quoted source material intact. */
(() => {
  'use strict';
  const KEY = 'rita_ui_lang';
  const data = window.PortfolioEnglish || {};
  const labels = new Map(Object.entries(data.labels || {}));
  const patterns = data.patterns || [];
  const chinese = /[\u3400-\u9fff]/;
  const skip = 'script, style, code:not([data-i18n]), [translate="no"], [data-verbatim], [contenteditable="true"]';
  const attrs = ['aria-label','title','alt','placeholder','aria-description','data-name','data-label'];
  const originals = new WeakMap();
  const entries = [...labels.keys()].filter(k => chinese.test(k)).sort((a,b) => b.length-a.length);
  const fragments = entries.length ? new RegExp(entries.map(k=>k.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|'),'gu') : null;

  function stored() {
    try {
      const lang = document.cookie.split('; ').find(v=>v.startsWith(KEY+'='))?.split('=')[1];
      return lang || localStorage.getItem(KEY);
    } catch { return null; }
  }
  function persist(lang) {
    try { localStorage.setItem(KEY,lang); } catch {}
    if (/^https?:$/.test(location.protocol)) {
      try { document.cookie = KEY+'='+lang+'; path=/; max-age=31536000; SameSite=Lax'; } catch {}
    }
  }
  const requested = new URLSearchParams(location.search).get('lang');
  let english = (/^(zh|en)$/.test(requested) ? requested : stored()) !== 'zh';
  function translate(s, useEnglish=english) {
    if (!useEnglish || typeof s !== 'string' || !s) return s;
    const original = s.trim();
    if (!original) return s;
    let text = labels.get(original) ?? labels.get(original.replace(/\s+/g,' '));
    if (text === undefined) {
      text = original;
      for (const [re, replacement] of patterns) text = text.replace(re,replacement);
      if (chinese.test(text) && fragments) text=text.replace(fragments, part=>labels.get(part));
    }
    if (text === original) return s;
    const start = s.indexOf(original);
    return s.slice(0,start)+text+s.slice(start+original.length);
  }
  function localize(node,key,current,put) {
    let record=originals.get(node);
    let source=current;
    if (record?.[key]?.output===current) source=record[key].source;
    const output=translate(source);
    if (output!==source) {
      if (!record) originals.set(node,record=Object.create(null));
      record[key]={source,output};
    } else if (record) delete record[key];
    if (current!==output) put(output);
  }
  function visit(node) {
    if (node.nodeType===3) {
      const parent=node.parentElement;
      if (!parent || parent.tagName==='TEXTAREA' || !node.data.trim() || parent.closest(skip)) return;
      if (parent.tagName==='OPTION' && !parent.hasAttribute('value')) parent.value=parent.textContent;
      localize(node,'#',node.data,v=>node.data=v);
    } else if (node.nodeType===1 && !node.closest(skip)) {
      for (const key of attrs) if (node.hasAttribute(key))
        localize(node,key,node.getAttribute(key),v=>node.setAttribute(key,v));
      for (const child of node.childNodes) visit(child);
    }
  }

  const observer=new MutationObserver(records=>{
    const roots=new Set();
    for (const record of records) {
      if (record.type==='childList') for (const child of record.addedNodes) roots.add(child);
      else roots.add(record.target);
    }
    for (const node of roots) if (node.isConnected && !roots.has(node.parentNode)) visit(node);
  });
  function refresh(){
    document.documentElement.lang=english?'en':'zh-CN';
    for(const group of document.querySelectorAll('.language-switch')) {
      group.setAttribute('aria-label',english?'Interface language':'界面语言');
      for(const b of group.querySelectorAll('button[data-locale]')) {
        b.setAttribute('aria-pressed',String((b.dataset.locale==='en')===english));
      }
    }
    for(const link of document.querySelectorAll('a[data-en][data-zh]'))
      link.setAttribute('href',english?link.dataset.en:link.dataset.zh);
    visit(document.documentElement);
  }
  function set(lang,save=true) {
    if (!['zh','en'].includes(lang)) return;
    const changed=(lang==='en')!==english;
    english=lang==='en';
    if (save) persist(lang);
    if (new URLSearchParams(location.search).has('lang') && save) {
      try {
        const url=new URL(location.href);
        url.searchParams.delete('lang');
        history.replaceState(history.state,'',url);
      } catch {}
    }
    refresh();
    if(changed) window.dispatchEvent(new CustomEvent('langchange',{detail:{lang}}));
  }
  window.Lang={get en(){return english},t:s=>translate(s),english:s=>translate(s,true),refresh,set};
  for(const group of document.querySelectorAll('.language-switch')) {
    group.setAttribute('translate','no');
    group.setAttribute('role','group');
    group.innerHTML='<button type="button" lang="en" data-locale="en" aria-label="English">EN</button><button type="button" lang="zh-CN" data-locale="zh" aria-label="中文">中文</button>';
    group.addEventListener('click',event=>{
      const button=event.target.closest('[data-locale]');
      if(button){ event.stopPropagation(); set(button.dataset.locale); }
    });
  }
  refresh();
  observer.observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:attrs});
  window.addEventListener('storage',e=>{if(e.key===KEY && e.newValue) set(e.newValue,false)});
  window.addEventListener('pageshow',e=>{if(e.persisted && stored()) set(stored(),false)});
})();
