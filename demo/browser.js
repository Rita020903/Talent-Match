/* Connect this static demo to the same Python handlers as the local app.
   Form data, API calls and downloads stay in the tab. */
(() => {
  "use strict";
  const loader = document.querySelector("#demo-loading");
  const label = document.querySelector("#demo-label");
  const message = document.querySelector("#demo-message");
  const retry = document.querySelector("#demo-retry");
  const setup = document.querySelector("#demo-setup").dataset;
  const originalFetch = window.fetch.bind(window);
  const pending = new Map();
  let seq = 0, worker, failed = false, phase = "loading";
  const copy = {
    loading:["Opening the demo…","正在打开在线演示…"],
    engine:["Loading Python and SQLite…","正在加载 Python 和 SQLite…"],
    examples:["Preparing sample data…","正在准备模拟数据…"],
    ready:["Demo · resets on reload","演示 · 刷新重置"],
    error:["Could not start the demo. Check the connection or run the local version.","演示加载失败。请检查网络连接，或下载本机版。"],
    retry:["Try again","重试"],
    about:["Sample data stays in this tab. Reload to start over.","模拟数据仅保留在当前页面，刷新后重新开始。"],
    source:["Source code ↗","查看源码 ↗"]
  };
  function show() {
    const tr = k => copy[k][window.Lang?.en===false ? 1 : 0];
    label.textContent = tr("ready");
    label.title = tr("about");
    message.textContent = tr(phase);
    retry.textContent = tr("retry");
    loader.querySelector("a").textContent = tr("source");
    loader.querySelector("small").textContent = tr("about");
  }
  function fatal() {
    failed = true;
    clearTimeout(timer);
    worker?.terminate();
    phase = "error";
    loader.hidden = false;
    retry.hidden = false;
    loader.classList.add("failed");
    show();
    for (const {reject} of pending.values()) reject(new Error("Demo unavailable"));
    pending.clear();
  }
  retry.onclick = () => location.reload();
  window.addEventListener("langchange",show);
  show();
  const timer = setTimeout(fatal, 100000);

  function encoded(text) {
    const bytes = new TextEncoder().encode(text);
    let value = "";
    for (let i=0; i<bytes.length; i+=32768)
      value+=String.fromCharCode(...bytes.subarray(i,i+32768));
    return btoa(value);
  }
  function api(url, options={}) {
    return new Promise((resolve,reject) => {
      if (failed) return reject(new Error("Demo unavailable"));
      const id=++seq;
      const body = encoded(options.body || "");
      pending.set(id,{resolve,reject});
      worker.postMessage({id,method:options.method||"GET",url:url.pathname+url.search,body});
    });
  }
  function isAPI(url) {
    return url.origin===location.origin && url.pathname.startsWith("/api/");
  }
  window.fetch = (input, options={}) => {
    const url = new URL(input instanceof Request ? input.url : input, location.href);
    if (!isAPI(url)) return originalFetch(input,options);
    return window.demoHook ? window.demoHook(url,options,api) : api(url,options);
  };

  document.addEventListener("click", async event => {
    const anchor=event.target.closest("a[href]");
    if (!anchor) return;
    const url=new URL(anchor.href);
    if (!isAPI(url)) return;
    event.preventDefault();
    try {
      const response=await api(url);
      if (!response.ok) throw new Error("Download unavailable");
      const link=document.createElement("a");
      link.href=URL.createObjectURL(await response.blob());
      link.download=response.headers.get("X-Filename") || url.searchParams.get("file") || anchor.download || "export.csv";
      link.click();
      setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    } catch {
      window.alert(window.Lang.en ? "Download failed. Refresh the data and try again." : "下载失败。请更新数据后重试。");
    }
  },true);
  try {
    const script = new URL(document.currentScript.src);
    worker = new Worker(new URL("worker.js" + script.search, script));
    worker.onerror=fatal;
    worker.onmessage = ({data}) => {
      if (data.phase) {
        phase=data.phase;
        show();
        if (phase==="ready") {
          clearTimeout(timer);
          loader.hidden=true;
        }
        return;
      }
      if (!data.id) return fatal();
      const op=pending.get(data.id);
      pending.delete(data.id);
      if (!op) return;
      if (data.failure) return op.reject(new Error("Request failed"));
      const result=data.result;
      const headers={"Content-Type":result.mime};
      if (result.filename) headers["X-Filename"]=result.filename.replace(/[^\x20-\x7e]/g,"_");
      op.resolve(new Response(result.body,{status:result.status,headers}));
    };
    worker.postMessage({config:{pkg:setup.pkg, files:setup.files.split(" "), audio:setup.audio==="yes"}});
  } catch { fatal(); }
})();
