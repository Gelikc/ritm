// Runtime bootstrap and JSON transport. Domain rules live in public/logic.py.
type Runtime={globals:{set:(key:string,value:string)=>void};runPython:(code:string)=>string};
let runtime:Runtime;
let pending:Promise<void>|undefined;
export function initPython(){
 return pending??=(async()=>{
  const base="https://cdn.jsdelivr.net/pyodide/v0.29.4/full/";
  const script=document.createElement("script");script.src=base+"pyodide.js";
  await new Promise<void>((resolve,reject)=>{script.onload=()=>resolve();script.onerror=()=>reject(Error("Не удалось загрузить Python. Проверьте подключение и повторите попытку."));document.head.appendChild(script)});
  const loader=(window as unknown as {loadPyodide:(o:{indexURL:string})=>Promise<Runtime>}).loadPyodide;
  runtime=await loader({indexURL:base});
  const response=await fetch("/logic.py");if(!response.ok)throw Error("Не удалось загрузить правила приложения.");
  runtime.runPython(await response.text());
 })().catch(error=>{pending=undefined;throw error});
}
export function py<T=any>(args:Record<string,unknown>):T{
 runtime.globals.set("_request",JSON.stringify(args));
 const data=JSON.parse(runtime.runPython("dispatch(_request)"));
 if(data.error)throw Error(data.error);
 return data.result as T;
}
