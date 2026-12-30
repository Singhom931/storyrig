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
.inspector{margin-top:16px}.inspect-controls{display:flex;gap:9px;flex-wrap:wrap;align-items:center}.inspect-controls input{width:110px;background:#0d1521;color:#edf2fb;border:1px solid #3a4960;border-radius:8px;padding:10px}.frame-view{margin-top:12px;background:#0b1018;border:1px solid #34445a;border-radius:10px;min-height:240px;display:grid;place-items:center;overflow:auto}.frame-view img{display:block;max-width:100%;max-height:680px}.camera{font:12px ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;color:#cbd8ed}.ok{color:#8ee0ad}.bad{color:#ff9c9c}.empty{padding:30px;text-align:center;color:#9ba8bd}
@media(max-width:850px){.layout{grid-template-columns:1fr}}
</style></head><body><main>
<header><div><h1>Render Debug Console</h1><p>Follow a render from saved project inputs to the final encoded video.</p></div><a href="/">← StoryRig home</a></header>
<div class="toolbar"><button id="refresh">Refresh jobs</button><label class="muted"><input id="auto" type="checkbox" checked> Live refresh every 2 seconds</label><span id="status" class="muted">Loading…</span></div>
<div class="layout"><section class="panel"><h2>Recent render jobs</h2><div id="jobs" class="muted">Loading jobs…</div></section>
<section class="panel"><div id="summary" class="muted">Select a render job to inspect its pipeline.</div><div id="events"></div><section class="inspector"><h2>Frame inspector</h2><p class="muted">Render one selected frame through the same timeline sampler used by export. This is on-demand and does not add work to normal renders.</p><div class="inspect-controls"><label>Scene <select id="inspectScene"><option value="">Select a scene</option></select></label><label>Scene time (s) <input id="inspectTime" type="number" min="0" step="0.1" value="0"></label><button id="inspectButton" disabled>Inspect SVG frame</button><button id="rasterButton" disabled>Inspect production PNG</button><button id="mp4Button" disabled>Inspect encoded MP4 frame</button></div><p id="inspectStatus" class="muted">Select a completed render job.</p><div id="frameView" class="frame-view"><span class="muted">SVG frame preview appears here.</span></div><pre id="cameraInfo" class="camera"></pre></section></section></div>
</main><script>
const jobsEl=document.getElementById("jobs"),summaryEl=document.getElementById("summary"),eventsEl=document.getElementById("events"),statusEl=document.getElementById("status");
let selected=null,refreshing=false,frameUrl=null;
function esc(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function loadJobs(){
 if(refreshing)return;refreshing=true;
 try{
  const response=await fetch("/api/v1/render-jobs/recent?limit=40",{cache:"no-store"});
  if(!response.ok)throw new Error("Could not load render jobs ("+response.status+").");
  const data=await response.json();
  const jobs=Array.isArray(data.jobs)?data.jobs:[];
  jobsEl.innerHTML=jobs.length?jobs.map(job=>{
   const id=String(job?.id??"");
   const kind=String(job?.kind??"render").toUpperCase();
   const state=String(job?.status??"unknown");
   return '<button class="job" data-id="'+esc(id)+'" aria-current="'+(id===selected)+'"><strong>'+esc(kind)+' · '+esc(state)+'</strong><small>'+esc(id||"Job ID unavailable")+'<br>'+esc(job?.created_at??"Date unavailable")+'</small></button>';
  }).join(""):'<div class="empty">No render jobs found.</div>';
  jobsEl.querySelectorAll("[data-id]").forEach(button=>button.addEventListener("click",()=>{selected=button.dataset.id;loadJobs();loadTrace();}));
  statusEl.textContent="Updated "+new Date().toLocaleTimeString()+" · "+jobs.length+" jobs";
  if(!selected&&jobs.length){selected=jobs[0].id;loadTrace();}
 }catch(error){
  const message=error instanceof Error?error.message:String(error);
  jobsEl.innerHTML='<div class="empty bad">Unable to display render jobs: '+esc(message)+'</div>';
  statusEl.textContent="Job list error";
 }finally{refreshing=false;}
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
  const composition=events.find(event=>event.stage==="scene_composition"&&event.status==="ready");
  const scenes=composition?.details?.scenes||[];
  const sceneSelect=document.getElementById("inspectScene");
  sceneSelect.innerHTML='<option value="">Select a scene</option>'+scenes.map(scene=>'<option value="'+esc(scene.scene_id)+'">'+esc(scene.scene_id)+'</option>').join("");
  document.getElementById("inspectButton").disabled=!scenes.length||!["completed","failed"].includes(job.status);document.getElementById("rasterButton").disabled=!scenes.length||!["completed","failed"].includes(job.status);document.getElementById("mp4Button").disabled=job.kind!=="mp4"||job.status!=="completed"||!scenes.length;
  document.getElementById("inspectStatus").textContent=scenes.length?"Choose a scene and local timestamp.":"Scene metadata is unavailable for this job (older jobs may not have it).";
  eventsEl.innerHTML=events.length?'<h3>Pipeline events ('+events.length+')</h3>'+events.map((event,index)=>'<details class="stage" '+(index===events.length-1?'open':'')+'><summary><span><strong>'+esc(event.stage)+'</strong> <span class="'+(event.status==="failed"?"bad":"ok")+'">· '+esc(event.status)+'</span></span><small>'+esc(event.timestamp)+'</small></summary><pre>'+esc(JSON.stringify(event.details,null,2))+'</pre></details>').join(""):'<div class="empty">No diagnostics captured for this job. New render submissions record compact stage diagnostics automatically.</div>';
 }catch(error){summaryEl.textContent=error.message;}
}
document.getElementById("inspectButton").addEventListener("click",async()=>{
 const sceneId=document.getElementById("inspectScene").value,time=Number(document.getElementById("inspectTime").value),status=document.getElementById("inspectStatus");
 if(!selected||!sceneId||!Number.isFinite(time)||time<0)return;
 status.textContent="Rendering diagnostic frame…";
 try{
  const url="/api/v1/render-jobs/"+encodeURIComponent(selected)+"/inspect-frame?scene_id="+encodeURIComponent(sceneId)+"&time_seconds="+encodeURIComponent(time);
  const response=await fetch(url,{cache:"no-store"});
  const data=await response.json();
  if(!response.ok)throw new Error(data.detail||"Frame inspection failed.");
  if(frameUrl)URL.revokeObjectURL(frameUrl);
  frameUrl=URL.createObjectURL(new Blob([data.svg],{type:"image/svg+xml"}));
  const image=document.createElement("img");image.alt="Rendered SVG frame at "+data.local_time_seconds+" seconds";image.src=frameUrl;
  const view=document.getElementById("frameView");view.replaceChildren(image);
  document.getElementById("cameraInfo").textContent="Resolved camera state\\n"+JSON.stringify(data.camera_state,null,2)+"\\n\\nWorld-space viewport\\n"+JSON.stringify(data.camera_viewport,null,2)+"\\n\\nCharacter positions\\n"+JSON.stringify(data.character_positions,null,2);
  status.textContent="Frame rendered at scene time "+data.local_time_seconds+"s (timeline time "+data.timeline_time_seconds+"s).";
 }catch(error){status.textContent=error.message;}
});
document.getElementById("rasterButton").addEventListener("click",async()=>{
 const sceneId=document.getElementById("inspectScene").value,time=Number(document.getElementById("inspectTime").value),status=document.getElementById("inspectStatus");
 if(!selected||!sceneId||!Number.isFinite(time)||time<0)return;
 status.textContent="Rasterizing with the configured production backend…";
 try{
  const url="/api/v1/render-jobs/"+encodeURIComponent(selected)+"/inspect-frame?scene_id="+encodeURIComponent(sceneId)+"&time_seconds="+encodeURIComponent(time)+"&output_format=png";
  const response=await fetch(url,{cache:"no-store"});
  if(!response.ok){const data=await response.json();throw new Error(data.detail||"Production raster inspection failed.");}
  const blob=await response.blob();
  if(frameUrl)URL.revokeObjectURL(frameUrl);
  frameUrl=URL.createObjectURL(blob);
  const image=document.createElement("img");image.alt="Production-rasterized PNG frame at "+time+" seconds";image.src=frameUrl;
  document.getElementById("frameView").replaceChildren(image);
  const backend=response.headers.get("X-StoryRig-Raster-Backend")||"unknown";
  const renderer=response.headers.get("X-StoryRig-Raster-Renderer")||"unknown";
  const cache=response.headers.get("X-StoryRig-Raster-Cache")||"unknown";
  document.getElementById("cameraInfo").textContent="Production raster\nBackend: "+backend+"\nRenderer: "+renderer+"\nCache: "+cache+"\nPNG bytes: "+blob.size;
  status.textContent="Production PNG rendered at "+time+"s. Compare this with the SVG frame; this uses the same raster backend as MP4 export.";
 }catch(error){status.textContent=error.message;}
});
document.getElementById("mp4Button").addEventListener("click",async()=>{
 const sceneId=document.getElementById("inspectScene").value,time=Number(document.getElementById("inspectTime").value),status=document.getElementById("inspectStatus");
 if(!selected||!sceneId||!Number.isFinite(time)||time<0)return;
 status.textContent="Extracting this timestamp from the final encoded MP4…";
 try{
  const url="/api/v1/render-jobs/"+encodeURIComponent(selected)+"/inspect-frame?scene_id="+encodeURIComponent(sceneId)+"&time_seconds="+encodeURIComponent(time)+"&output_format=mp4";
  const response=await fetch(url,{cache:"no-store"});
  if(!response.ok){const data=await response.json();throw new Error(data.detail||"Encoded MP4 frame extraction failed.");}
  const blob=await response.blob();
  if(frameUrl)URL.revokeObjectURL(frameUrl);
  frameUrl=URL.createObjectURL(blob);
  const image=document.createElement("img");image.alt="Frame decoded from final MP4 at "+time+" seconds";image.src=frameUrl;
  document.getElementById("frameView").replaceChildren(image);
  document.getElementById("cameraInfo").textContent="Final encoded MP4 frame\nSource: "+(response.headers.get("X-StoryRig-Frame-Source")||"unknown")+"\nPNG bytes: "+blob.size;
  status.textContent="Decoded from the final MP4 at timeline time "+time+"s. Compare against the production PNG.";
 }catch(error){status.textContent=error.message;}
});
document.getElementById("refresh").addEventListener("click",()=>{loadJobs();loadTrace();});
loadJobs();setInterval(()=>{if(document.getElementById("auto").checked){loadJobs();loadTrace();}},2000);
</script></body></html>""", headers={"Cache-Control": "no-store, no-cache, must-revalidate", "Pragma": "no-cache", "Expires": "0"})
