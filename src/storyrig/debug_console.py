# ruff: noqa: E501

from __future__ import annotations

from fastapi.responses import HTMLResponse


def debug_console_page() -> HTMLResponse:
    """A lightweight browser inspector for render-job diagnostics."""
    return HTMLResponse("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>StoryRig · Debug Console</title>
<style>
:root{color-scheme:dark;font-family:Inter,ui-sans-serif,system-ui,sans-serif;background:#0d1119;color:#edf2fb}
*{box-sizing:border-box}body{margin:0;padding:28px 18px 60px}main{max-width:1400px;margin:auto}
a{color:#9db8ff}header{display:flex;justify-content:space-between;align-items:center;gap:20px;flex-wrap:wrap}
h1{font-size:clamp(1.8rem,4vw,2.8rem);letter-spacing:-.04em;margin:0}p,.muted{color:#9ba8bd;line-height:1.55}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:22px 0}
select,button{background:#1a2332;color:#edf2fb;border:1px solid #3a4960;border-radius:9px;padding:10px 12px;font:inherit}
button{cursor:pointer}button:hover{border-color:#8daeff}
.layout{display:grid;grid-template-columns:minmax(250px,340px) minmax(0,1fr);gap:16px}
.panel{background:#151d29;border:1px solid #2c394c;border-radius:13px;padding:16px;min-width:0}
.job{display:block;width:100%;text-align:left;margin:7px 0;background:#111925}
.job[aria-current=true]{border-color:#8daeff;background:#1c2a40}
.job strong,.job small{display:block}.job small{color:#9ba8bd;margin-top:5px}
.pill{display:inline-block;border:1px solid #3b4b62;border-radius:99px;padding:3px 8px;font-size:.75rem;color:#b8c8e4}
.stage{border:1px solid #34445a;border-radius:10px;margin:9px 0;overflow:hidden}
.stage summary{padding:12px;cursor:pointer;display:flex;justify-content:space-between;gap:10px}
.stage pre{margin:0;padding:12px;background:#0b1018;color:#cbd8ed;overflow:auto;max-height:360px;font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere}
.ok{color:#8ee0ad}.bad{color:#ff9c9c}.empty{padding:30px;text-align:center;color:#9ba8bd}
@media(max-width:850px){.layout{grid-template-columns:1fr}}
</style></head><body><main>
<header><div><h1>Render Debug Console</h1><p>Follow a render from saved project inputs to the final encoded video.</p></div><a href="/">← StoryRig home</a></header>
<div class="toolbar"><button id="refresh">Refresh jobs</button><label class="muted"><input id="auto" type="checkbox" checked> Live refresh every 2 seconds</label><span id="status" class="muted">Loading…</span></div>
<div class="layout"><section class="panel"><h2>Recent render jobs</h2><div id="jobs" class="muted">Loading jobs…</div></section>
<section class="panel"><div id="summary" class="muted">Select a render job to inspect its pipeline.</div><div id="events"></div></section></div>
</main><script>
const jobsEl=document.getElementById("jobs"),summaryEl=document.getElementById("summary"),eventsEl=document.getElementById("events"),statusEl=document.getElementById("status");
let selected=null,refreshing=false;
function esc(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function loadJobs(){
 if(refreshing)return;refreshing=true;
 try{
  const response=await fetch("/api/v1/render-jobs/recent?limit=40",{cache:"no-store"});
  if(!response.ok)throw new Error("Could not load render jobs ("+response.status+").");
  const data=await response.json();
  jobsEl.innerHTML=data.jobs.length?data.jobs.map(job=>'<button class="job" data-id="'+esc(job.id)+'" aria-current="'+(job.id===selected)+'"><strong>'+esc(job.kind.toUpperCase())+' · '+esc(job.status)+'</strong><small>'+esc(job.id)+'<br>'+esc(job.created_at)+'</small></button>').join(""):'<div class="empty">No render jobs found.</div>';
  jobsEl.querySelectorAll("[data-id]").forEach(button=>button.addEventListener("click",()=>{selected=button.dataset.id;loadJobs();loadTrace();}));
  statusEl.textContent="Updated "+new Date().toLocaleTimeString();
  if(!selected&&data.jobs.length){selected=data.jobs[0].id;loadJobs();loadTrace();}
 }catch(error){statusEl.textContent=error.message;}finally{refreshing=false;}
}
async function loadTrace(){
 if(!selected)return;
 try{
  const [jobResponse,traceResponse]=await Promise.all([
   fetch("/api/v1/render-jobs/"+encodeURIComponent(selected),{cache:"no-store"}),
   fetch("/api/v1/render-jobs/"+encodeURIComponent(selected)+"/diagnostics",{cache:"no-store"})
  ]);
  if(!jobResponse.ok||!traceResponse.ok)throw new Error("Could not load this render's diagnostics.");
  const job=await jobResponse.json(),trace=await traceResponse.json();
  summaryEl.innerHTML='<h2>Job '+esc(job.id)+'</h2><p><span class="pill">'+esc(job.status)+'</span> '+esc(job.kind)+' · '+esc(job.progress==null?"progress unavailable":Math.round(job.progress*100)+"%")+'</p><p>Created: '+esc(job.created_at)+'<br>Updated: '+esc(job.updated_at)+'</p>'+(job.error?'<p class="bad">'+esc(job.error)+'</p>':'');
  const events=trace.events||[];
  eventsEl.innerHTML=events.length?'<h3>Pipeline events ('+events.length+')</h3>'+events.map((event,index)=>'<details class="stage" '+(index===events.length-1?'open':'')+'><summary><span><strong>'+esc(event.stage)+'</strong> <span class="'+(event.status==="failed"?"bad":"ok")+'">· '+esc(event.status)+'</span></span><small>'+esc(event.timestamp)+'</small></summary><pre>'+esc(JSON.stringify(event.details,null,2))+'</pre></details>').join(""):'<div class="empty">No diagnostics captured for this job. New render submissions record compact stage diagnostics automatically.</div>';
 }catch(error){summaryEl.textContent=error.message;}
}
document.getElementById("refresh").addEventListener("click",()=>{loadJobs();loadTrace();});
loadJobs();setInterval(()=>{if(document.getElementById("auto").checked){loadJobs();loadTrace();}},2000);
</script></body></html>""")
