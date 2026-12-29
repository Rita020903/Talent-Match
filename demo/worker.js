/* Each tab runs its own Python interpreter and an in-memory filesystem.
   Only public program files and pinned runtime dependencies are fetched. */
"use strict";

const cdn = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
const step = phase => postMessage({ phase });
let python, run;
let queue = Promise.resolve();

async function start(config) {
  const sources = Promise.all(config.files.map(async name => {
    const response = await fetch(new URL("../" + name + self.location.search, self.location), { credentials:"omit" });
    if (!response.ok) throw new Error("Missing file: " + name);
    return [name, new Uint8Array(await response.arrayBuffer())];
  }));
  if (config.audio) importScripts("./adapter-worker.js" + self.location.search);
  importScripts(cdn + "pyodide.js");
  step("engine");
  python = await loadPyodide({ indexURL: cdn, packages:["sqlite3"] });
  step("examples");
  const root = python.FS.cwd();
  python.FS.mkdirTree(root + "/demo");
  python.FS.mkdirTree(root + "/" + config.pkg);
  for (const [name, content] of await sources) python.FS.writeFile(root + "/" + name, content);
  python.runPython("from demo.dispatch import initialize, dispatch");
  const initialize = python.globals.get("initialize");
  try { initialize(config.pkg); } finally { initialize.destroy(); }
  run = python.globals.get("dispatch");
  step("ready");
}

async function reply(message) {
  const {id, method, url, body} = message;
  await self.beforeDemoRequest?.(url.split("?")[0]);
  const result = JSON.parse(run(method, url, body));
  const bin = atob(result.body);
  const bytes = new Uint8Array(bin.length);
  for (let i=0; i<bin.length; i++) bytes[i]=bin.charCodeAt(i);
  result.body=bytes.buffer;
  postMessage({ id, result }, [result.body]);
}

self.onmessage = ({data}) => {
  // Serialize mutations and lazy initialization, including speech generation.
  queue = queue.then(() => data.config ? start(data.config) : reply(data))
    .catch(error => {
      console.error(error);
      postMessage({id:data.id, failure:true});
    });
};
