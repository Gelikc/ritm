// Network bridge only. Parsing, classification and ranking run in Python.
export const dynamic = "force-dynamic";
const sources=[{name:"РИА Новости",url:"https://ria.ru/export/rss2/archive/index.xml"},{name:"Коммерсантъ",url:"https://www.kommersant.ru/RSS/news.xml"},{name:"Ведомости",url:"https://www.vedomosti.ru/rss/news"},{name:"Наука и жизнь",url:"https://www.nkj.ru/rss/"},{name:"Хабр",url:"https://habr.com/ru/rss/articles/?fl=ru"}];
export async function GET(){
 const results=await Promise.allSettled(sources.map(async source=>{
  const response=await fetch(source.url,{signal:AbortSignal.timeout(14000),headers:{"User-Agent":"RitmNews/2.0 RSS reader","Accept":"application/rss+xml, application/xml, text/xml"}});
  if(!response.ok)throw Error(source.name);
  const xml=await response.text();if(xml.length>4000000)throw Error("RSS too large");
  return {source:source.name,xml};
 }));
 return Response.json({feeds:results.flatMap(r=>r.status==="fulfilled"?[r.value]:[]),failed:results.flatMap((r,i)=>r.status==="rejected"?[sources[i].name]:[])},{headers:{"Cache-Control":"public, max-age=300"}});
}
