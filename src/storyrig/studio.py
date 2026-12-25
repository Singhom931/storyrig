# ruff: noqa: E501
from fastapi.responses import HTMLResponse

HTML = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>StoryRig Studio</title>
<style>
:root{color-scheme:dark;font:14px system-ui;color:#eaf0f8;background:#10151d}*{box-sizing:border-box}
body{margin:0}header{padding:16px 22px;background:#192230;border-bottom:1px solid #344154;display:flex;justify-content:space-between}
.layout{display:grid;grid-template-columns:300px 1fr;min-height:calc(100vh - 55px)}aside{padding:15px;border-right:1px solid #344154}
main{padding:22px;max-width:1500px;width:100%;margin:auto}input,select,textarea,button{font:inherit;color:inherit;background:#111a27;border:1px solid #35465d;border-radius:7px;padding:9px}
input,select,textarea{width:100%}button{cursor:pointer}button:hover{border-color:#91baff}button:disabled{opacity:.4}
.stack{display:grid;gap:9px}.projects{display:grid;gap:6px;margin:12px 0;max-height:65vh;overflow:auto}
.project{text-align:left}.project small{display:block;color:#a9b6c8}.project.active{border-color:#91baff;background:#22344b}
.toolbar,.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.toolbar{margin:15px 0}
.editors{display:grid;grid-template-columns:1fr 1fr;gap:12px}.panel{background:#192230;border:1px solid #344154;border-radius:10px;padding:14px;margin:12px 0}
textarea{min-height:420px;font:12px/1.5 ui-monospace,monospace;resize:vertical}#sceneJson{min-height:340px}#scenePreview{min-height:260px;background:#111a27;border:1px dashed #43546c;border-radius:8px;padding:10px;display:grid;place-items:center;overflow:auto}#scenePreview img{max-width:100%;height:auto;max-height:620px;object-fit:contain}h1{font-size:24px;margin:0}h2{font-size:15px;margin:0 0 10px}.muted{color:#a9b6c8}
.revision{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #344154}
#notice{padding:10px;background:#22344b;border-radius:7px;white-space:pre-wrap}.error{color:#ffaaaa}.good{color:#8ce0ac}
.empty{text-align:center;padding:70px;color:#a9b6c8}[hidden]{display:none!important}
@media(max-width:850px){.layout{grid-template-columns:1fr}aside{border:0;border-bottom:1px solid #344154}.projects{max-height:220px}.editors{grid-template-columns:1fr}textarea{min-height:280px}}
</style>
<header><b>StoryRig / Studio</b><span class="muted">Story director workspace</span></header>
<div class="layout"><aside class="stack"><h2>Projects</h2><input id="q" placeholder="Search story ID or title"><select id="status"><option value="">All statuses</option><option>pending_approval</option><option>approved</option></select>
<div class="row"><button id="refresh">Refresh</button><button id="prev">←</button><button id="next">→</button></div><div id="count" class="muted"></div><div id="list" class="projects"></div>
<div class="panel"><h2>Import package</h2><input id="file" type="file" accept="application/json"><button id="import">Import JSON</button></div></aside>
<main><div id="empty" class="empty">Choose a project or import a StoryRig JSON package.</div><section id="work" hidden>
<div class="row" style="justify-content:space-between"><div><h1 id="title"></h1><div id="meta" class="muted"></div></div><button id="export">Export JSON</button></div>
<div class="toolbar"><button id="save">Save new version</button><button id="branch">Branch</button><button id="history">Refresh history</button><button id="approve">Approve</button></div>
<div id="notice" role="status" aria-live="polite">Ready.</div>
<div class="editors"><div class="panel"><h2>Story brief JSON</h2><textarea id="brief" spellcheck="false"></textarea></div><div class="panel"><h2>Story draft JSON</h2><textarea id="draft" spellcheck="false"></textarea></div></div>
<div class="panel"><h2>Revision history</h2><div id="revisions" class="muted">Loading…</div></div>
<div class="panel stack"><h2>Approval</h2><label>Approval API key<input id="key" type="password" autocomplete="off"></label><label>Approver label<input id="approver" value="studio-reviewer"></label><span class="muted">Key remains in this tab's memory only. Approval is immutable.</span></div>
</section><section id="sceneLab" class="panel"><div class="row" style="justify-content:space-between"><div><h2>Scene composition preview</h2><div class="muted">Start with two rigged characters, edit the scene payload, then render a live SVG preview.</div></div><button id="sceneReset">Load starter scene</button></div><div class="editors"><div><textarea id="sceneJson" spellcheck="false" aria-label="Scene composition JSON"></textarea><div class="toolbar"><button id="scenePreviewButton">Render scene preview</button></div></div><div id="scenePreview" aria-live="polite"><span class="muted">Scene preview will appear here.</span></div></div></section></main></div>
<script>
(()=>{const $=id=>document.getElementById(id),api='/api/v1/director/projects',s={p:null,offset:0,limit:30,count:0,busy:false};
const say=(m,k='')=>{$('notice').textContent=m;$('notice').className=k};
async function call(url,opt={}){const r=await fetch(url,{...opt,headers:{'Content-Type':'application/json',...(opt.headers||{})}}),t=await r.text();let d={};try{d=t?JSON.parse(t):{}}catch{d={detail:t}}if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:JSON.stringify(d.detail||d));return d}
async function list(){if(s.busy)return;s.busy=true;try{const p=new URLSearchParams({limit:s.limit,offset:s.offset});if($('q').value.trim())p.set('q',$('q').value.trim());if($('status').value)p.set('status',$('status').value);const d=await call(api+'?'+p);s.count=d.count;$('count').textContent=d.count+' matching · '+(d.count? s.offset+1:0)+'–'+Math.min(s.offset+d.projects.length,d.count);$('list').replaceChildren(...d.projects.map(x=>{const b=document.createElement('button');b.className='project'+(s.p?.story_id===x.story_id?' active':'');const n=document.createElement('b'),m=document.createElement('small');n.textContent=x.brief.title;m.textContent=x.story_id+' · v'+x.version+' · '+x.status;b.append(n,m);b.addEventListener('click',()=>open(x.story_id));return b}))}catch(e){say(e.message,'error')}finally{s.busy=false}}
function render(){const p=s.p;$('empty').hidden=true;$('work').hidden=false;$('title').textContent=p.brief.title;$('meta').textContent=p.story_id+' · v'+p.version+' · '+p.status+' · '+p.updated_at;$('brief').value=JSON.stringify(p.brief,null,2);$('draft').value=JSON.stringify(p.draft,null,2);$('save').disabled=p.status==='approved';$('approve').disabled=p.status==='approved';$('approve').textContent=p.status==='approved'?'Approved':'Approve'}
async function open(id){try{s.p=(await call(api+'/'+encodeURIComponent(id))).project;render();await history();await list()}catch(e){say(e.message,'error')}}
async function history(){if(!s.p)return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/revisions');$('revisions').replaceChildren(...d.revisions.map(r=>{const line=document.createElement('div');line.className='revision';const label=document.createElement('span');label.textContent='v'+r.version+' · '+r.status+' · '+r.created_at;line.append(label);if(s.p.status!=='approved'&&r.status==='pending_approval'&&r.version!==s.p.version){const b=document.createElement('button');b.textContent='Restore';b.onclick=()=>restore(r.version);line.append(b)}return line}))}catch(e){say(e.message,'error')}}
async function save(){try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id),{method:'PUT',body:JSON.stringify({brief:JSON.parse($('brief').value),draft:JSON.parse($('draft').value),expected_version:s.p.version,updated_by:'studio-editor'})});s.p=d.project;render();await history();await list();say('Saved version '+s.p.version,'good')}catch(e){say(e.message,'error')}}
async function restore(v){if(!confirm('Restore revision '+v+' as a new version?'))return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/restore',{method:'POST',body:JSON.stringify({source_version:v,expected_version:s.p.version,restored_by:'studio-editor'})});s.p=d.project;render();await history();await list();say('Restored as version '+s.p.version,'good')}catch(e){say(e.message,'error')}}
async function branch(){const id=prompt('New story ID:',s.p.story_id+'-branch');if(!id)return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/branches',{method:'POST',body:JSON.stringify({new_story_id:id,branched_by:'studio-editor'})});await list();await open(d.project.story_id);say('Created branch '+id,'good')}catch(e){say(e.message,'error')}}
async function approve(){if(!confirm('Approve this exact version? It cannot be edited afterward.'))return;if(!$('key').value){say('Enter the approval API key.','error');return}try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/approve',{method:'POST',headers:{'X-StoryRig-Approval-Key':$('key').value},body:JSON.stringify({expected_version:s.p.version,approved_by:$('approver').value,confirmation:true})});s.p=d.project;render();await history();await list();say('Approved; '+d.scenes.length+' scenes compiled.','good')}catch(e){say(e.message,'error')}}
async function exportPkg(){try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/export'),u=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download=s.p.story_id+'.storyrig.json';a.click();URL.revokeObjectURL(u);say('Export ready.','good')}catch(e){say(e.message,'error')}}
async function importPkg(){const f=$('file').files[0];if(!f){say('Choose a JSON file first.','error');return}try{if(f.size>10*1024*1024)throw Error('Package exceeds 10 MiB.');const d=await call(api+'/import',{method:'POST',body:JSON.stringify({package:JSON.parse(await f.text()),imported_by:'studio-import'})});$('file').value='';s.offset=0;await list();await open(d.project.story_id);say('Imported as pending approval.','good')}catch(e){say(e.message,'error')}}
let scenePreviewUrl=null;
async function loadSceneStarter(){try{const d=await call('/api/v1/studio/scenes/starter');$('sceneJson').value=JSON.stringify(d.scene,null,2);$('scenePreview').textContent='Starter scene loaded. Render to preview.'}catch(e){$('scenePreview').textContent=e.message}}
async function renderScenePreview(){try{const scene=JSON.parse($('sceneJson').value);const d=await call('/api/v1/scenes/preview',{method:'POST',body:JSON.stringify(scene)});if(scenePreviewUrl)URL.revokeObjectURL(scenePreviewUrl);scenePreviewUrl=URL.createObjectURL(new Blob([d.svg],{type:'image/svg+xml'}));const img=document.createElement('img');img.alt='Rendered scene preview';img.src=scenePreviewUrl;$('scenePreview').replaceChildren(img)}catch(e){$('scenePreview').textContent=e.message}}
$('sceneReset').onclick=loadSceneStarter;$('scenePreviewButton').onclick=renderScenePreview;
let timer;$('q').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>{s.offset=0;list()},250)};$('status').onchange=()=>{s.offset=0;list()};$('refresh').onclick=list;$('prev').onclick=()=>{s.offset=Math.max(0,s.offset-s.limit);list()};$('next').onclick=()=>{if(s.offset+s.limit<s.count){s.offset+=s.limit;list()}};$('save').onclick=save;$('history').onclick=history;$('branch').onclick=branch;$('approve').onclick=approve;$('export').onclick=exportPkg;$('import').onclick=importPkg;list();loadSceneStarter()})();
</script></html>"""

def studio_page() -> HTMLResponse:
    return HTMLResponse(HTML, headers={
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src blob: data:; base-uri 'none'; frame-ancestors 'none'",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
    })
