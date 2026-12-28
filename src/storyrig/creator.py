# ruff: noqa: E501

"""Prompt-first creation workspace for StoryRig."""

from fastapi.responses import HTMLResponse  # noqa: I001


HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>StoryRig Creator</title>
<style>
:root{color-scheme:dark;font:15px Inter,ui-sans-serif,system-ui;color:#edf2fa;background:#0b1018}
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:radial-gradient(ellipse at 60% -20%,#243c58 0,transparent 45%),#0b1018}
header{height:68px;padding:0 5vw;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #293548;background:#101824dd;position:sticky;top:0;z-index:5;backdrop-filter:blur(14px)}
.brand{font-weight:750;letter-spacing:.2px}.brand span{color:#85baff}nav{display:flex;gap:18px;align-items:center}a{color:#9bc5ff;text-decoration:none}a:hover{text-decoration:underline}
main{max-width:1160px;margin:0 auto;padding:52px 24px 80px}.eyebrow{color:#8bbaff;text-transform:uppercase;font-size:11px;letter-spacing:2px;font-weight:700}
h1{font-size:clamp(32px,5vw,54px);line-height:1.04;letter-spacing:-1.8px;margin:12px 0} .lead{color:#aebbd0;max-width:700px;line-height:1.7;margin:14px 0 30px}
.workspace{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(260px,.7fr);gap:18px;align-items:start}
.panel{background:#131d2a;border:1px solid #2b3a50;border-radius:16px;padding:20px;box-shadow:0 18px 55px #0002}
.panel h2{font-size:15px;margin:0 0 15px}.field{display:grid;gap:8px;margin:15px 0}.field label{font-size:12px;color:#b9c7da;font-weight:650}
textarea,input,select{width:100%;border:1px solid #35465e;border-radius:9px;background:#0c1420;color:#f2f6fc;padding:12px;font:inherit;outline:none}
textarea:focus,input:focus,select:focus{border-color:#82b8ff;box-shadow:0 0 0 3px #82b8ff20}
textarea{min-height:250px;resize:vertical;line-height:1.6}input,select{min-height:43px}
.modes{display:grid;grid-template-columns:repeat(5,1fr);gap:7px}.mode{background:#0d1623;border:1px solid #304158;border-radius:9px;padding:10px 6px;text-align:center;font-size:12px;color:#b7c6da;cursor:pointer}.mode[aria-pressed=true]{background:#203955;border-color:#80b8ff;color:#fff}
.controls{display:grid;grid-template-columns:1fr 1fr;gap:12px}.actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:18px}
button{border:1px solid #405675;border-radius:9px;padding:11px 16px;background:#1a2a3d;color:#f4f8ff;font:inherit;font-weight:650;cursor:pointer}
button.primary{background:#80b8ff;color:#0b1420;border-color:#80b8ff}button:disabled{opacity:.45;cursor:wait}
.hint,.muted{font-size:12px;color:#91a2ba;line-height:1.6}.cast-list{display:grid;gap:8px;max-height:240px;overflow:auto}.cast-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(120px,.75fr);gap:10px;align-items:center;padding:9px;border:1px solid #304158;border-radius:9px;background:#0d1623}.cast-choice{display:flex;gap:8px;align-items:center;min-width:0}.cast-choice input{width:16px;min-height:16px;flex:0 0 auto}.cast-choice span{min-width:0;overflow-wrap:anywhere}.cast-row small{display:block;color:#91a2ba;font-size:10px}.cast-row .cast-role{min-height:36px;padding:7px;font-size:12px}.cast-row .cast-role:disabled{opacity:.4}.side-list{display:grid;gap:12px}.step{display:grid;grid-template-columns:30px 1fr;gap:10px;align-items:start}.num{width:28px;height:28px;border:1px solid #425a78;border-radius:50%;display:grid;place-items:center;color:#a9ceff;font-size:12px}.step strong{display:block;font-size:13px;margin:2px 0 4px}.step p{margin:0;color:#96a8c0;font-size:12px;line-height:1.5}
#status{margin-top:14px;padding:11px 13px;border-radius:9px;background:#0d1724;color:#b7c8df;white-space:pre-wrap;line-height:1.5;min-height:42px}
#result{margin-top:18px}#result pre{max-height:440px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;background:#0b1420;border:1px solid #2b3a50;border-radius:10px;padding:14px;color:#d8e5f7;font:12px/1.6 ui-monospace,monospace}
.result-head{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap}.pill{font-size:11px;border:1px solid #3c5878;border-radius:99px;padding:4px 9px;color:#a9ceff}
footer{margin-top:22px;color:#7f91aa;font-size:11px;line-height:1.6}
@media(max-width:820px){.workspace{grid-template-columns:1fr}.modes{grid-template-columns:repeat(3,1fr)}main{padding-top:34px}}
@media(max-width:480px){header{padding:0 16px}nav{gap:10px}main{padding-left:14px;padding-right:14px}.panel{padding:15px}.controls{grid-template-columns:1fr}.modes{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<header><div class="brand">STORY<span>RIG</span> <span style="color:#91a2ba;font-weight:450">/ Creator</span></div><nav><a href="/assets">Asset library ↗</a><a href="/studio">Studio workspace ↗</a><a href="/docs">API</a></nav></header>
<main>
<div class="eyebrow">Prompt-first creative workspace</div>
<h1>Make something<br>worth watching.</h1>
<p class="lead">Start with an idea in plain language. StoryRig turns it into a structured story draft or helps develop characters, scenes, dialogue and other creative material. Your existing AI connection is used automatically.</p>
<div class="workspace">
<section class="panel">
<h2>What are we creating?</h2>
<div class="modes" role="group" aria-label="Generation type">
<button class="mode" data-mode="video" aria-pressed="true">Video story</button>
<button class="mode" data-mode="character" aria-pressed="false">Character</button>
<button class="mode" data-mode="scene" aria-pressed="false">Scene / world</button>
<button class="mode" data-mode="dialogue" aria-pressed="false">Dialogue</button>
<button class="mode" data-mode="general" aria-pressed="false">Anything</button>
</div>
<div class="field"><label for="prompt">Describe what you want</label><textarea id="prompt" maxlength="30000" placeholder="A retired star-cartographer discovers that the constellations are disappearing one by one. She travels with a nervous apprentice to find the source before the last star goes dark. Make it atmospheric, emotional, and full of strange celestial imagery."></textarea><div class="hint"><span id="count">0</span> / 30,000 characters · Be as detailed as you like.</div></div>
<div id="videoOptions">
<div class="field"><label>Saved characters for this movie</label>
<div id="savedCastList" class="cast-list"><p class="hint">Loading your reusable characters…</p></div>
<div class="actions" style="margin-top:6px"><button id="refreshCast" type="button">Refresh cast</button><a href="/character-designer">Create or edit characters ↗</a></div>
</div>
<div class="field"><label for="castPolicy">Cast policy</label>
<select id="castPolicy"><option value="selected_only">Use selected saved characters only</option><option value="include_generated">Use selected characters and generate the remaining cast</option></select>
<div class="hint">Select saved characters and assign roles. With the generated-cast policy, StoryRig creates and saves a distinct CharAI skin for every remaining story cast member before the Director writes scenes.</div>
</div>
<div class="controls">
<div class="field"><label for="duration">Target video length</label><select id="duration"><option value="30">30 seconds</option><option value="60" selected>1 minute</option><option value="90">90 seconds</option><option value="120">2 minutes</option><option value="180">3 minutes</option><option value="300">5 minutes</option></select></div>
<div class="field"><label for="scenes">Number of scenes</label><select id="scenes"><option>2</option><option selected>3</option><option>4</option><option>5</option><option>6</option><option>8</option></select></div>
</div>
<div class="hint">Video story creates a validated, editable StoryRig project draft. It does not silently approve or render the final video.</div>
</div>
<div class="actions"><button id="generate" class="primary">✦ Generate video story</button><button id="clear">Clear prompt</button></div>
<div id="status" role="status" aria-live="polite">Ready. Choose a creation type and enter your prompt.</div>
<div id="result" hidden>
<div class="result-head"><h2 id="resultTitle">Generation result</h2><span class="pill" id="resultType">Draft</span></div>
<div id="resultActions" class="actions"></div>
<details><summary style="cursor:pointer;color:#9bc5ff;margin:10px 0">View full generated JSON</summary><pre id="output"></pre></details>
</div>
<footer>StoryRig sends your prompt to the locally configured AI provider. Generated content is a draft until you review it. This page does not generate image files; visual concepts and image prompts are text outputs.</footer>
</section>
<aside class="panel side-list">
<h2>From prompt to production</h2>
<div class="step"><div class="num">01</div><div><strong>Describe the idea</strong><p>Write naturally. Include characters, mood, setting, events and the kind of result you imagine.</p></div></div>
<div class="step"><div class="num">02</div><div><strong>Generate creative material</strong><p>Build a video story draft or generate character concepts, scene ideas and dialogue.</p></div></div>
<div class="step"><div class="num">03</div><div><strong>Review in Studio</strong><p>Edit the story, inspect scenes, arrange animation and approve the production plan.</p></div></div>
<div class="step"><div class="num">04</div><div><strong>Render and export</strong><p>Use the existing StoryRig render pipeline to create an MP4 from an approved production.</p></div></div>
<div style="border-top:1px solid #2b3a50;padding-top:14px;margin-top:5px"><div class="eyebrow">Connected provider</div><p style="font-size:13px;margin:7px 0">Uses your saved StoryRig AI configuration. No API key entry is needed here.</p><a href="/studio">Open the full Studio workspace →</a></div>
</aside>
</div>
</main>
<script src="/static/charai-library-humans.js"></script>
<script>
(function(){
const $=id=>document.getElementById(id);
let mode="video";
const modeNames={video:"Video story",character:"Character concept",scene:"Scene / world concept",dialogue:"Dialogue",general:"General generation"};
const instructions={
character:"Act as a professional character designer and story development artist. Based on the user's brief, create a detailed original character concept. Include identity, silhouette, face, clothing, color palette, personality, motivations, visual details, animation considerations, and a concise image-generation prompt. Do not claim to create an image file.",
scene:"Act as a production designer and environment concept artist. Develop the requested setting with geography, architecture, atmosphere, lighting, color palette, key props, composition, and a concise image-generation prompt. Do not claim to create an image file.",
dialogue:"Act as a screenwriter. Write natural, character-specific dialogue for the described scene. Include speaker labels, emotional intent, pauses only where useful, and avoid unnecessary exposition.",
general:"You are the creative assistant inside StoryRig. Fulfil the user's request carefully and return a useful, structured result."
};
document.querySelectorAll(".mode").forEach(button=>button.addEventListener("click",()=>{
 mode=button.dataset.mode;
 document.querySelectorAll(".mode").forEach(item=>item.setAttribute("aria-pressed",String(item===button)));
 $("videoOptions").hidden=mode!=="video";
 $("generate").textContent=mode==="video"?"✦ Generate video story":"✦ Generate "+modeNames[mode].toLowerCase();
 $("status").textContent="Ready for "+modeNames[mode].toLowerCase()+".";
}));
$("prompt").addEventListener("input",()=>{$("count").textContent=$("prompt").value.length;});
$("clear").addEventListener("click",()=>{$("prompt").value="";$("count").textContent="0";$("prompt").focus();});
function setBusy(busy,label){$("generate").disabled=busy;$("clear").disabled=busy;$("generate").textContent=busy?"Generating…":label;}
async function post(path,body){
 let response;
 try{response=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});}
 catch(error){throw new Error("Could not reach the StoryRig API. Check that the local server is running, then try again.");}
 const data=await response.json().catch(()=>({detail:"The server returned an unreadable response."}));
 if(!response.ok){const detail=data.detail;throw new Error(typeof detail==="string"?detail:JSON.stringify(detail||data));}
 return data;
}
let latestResult=null;
let savedCast=[];
async function loadSavedCast(){
 const host=$("savedCastList");
 host.textContent="Loading reusable characters…";
 try{
  const response=await fetch("/api/v1/library/charai-characters");
  const data=await response.json();
  if(!response.ok)throw Error(data.detail||"Could not load the character library.");
  savedCast=data.characters||[];
  host.replaceChildren();
  if(!savedCast.length){
   const empty=document.createElement("p");empty.className="hint";
   empty.textContent="No saved CharAI characters yet. Create people, animals, or creatures in Character Studio.";
   host.append(empty);return;
  }
  savedCast.forEach(item=>{
   const definition=item.definition,row=document.createElement("div");row.className="cast-row";
   const label=document.createElement("label");label.className="cast-choice";
   const checkbox=document.createElement("input");checkbox.type="checkbox";checkbox.className="saved-cast-check";checkbox.value=definition.id;
   const text=document.createElement("span");text.textContent=definition.name;
   const meta=document.createElement("small");meta.textContent=definition.kind+" · "+definition.id;
   text.append(meta);label.append(checkbox,text);
   const role=document.createElement("input");role.className="cast-role";role.value="supporting character";role.placeholder="Story role";role.maxLength=100;role.disabled=true;role.setAttribute("aria-label","Story role for "+definition.name);
   checkbox.addEventListener("change",()=>{role.disabled=!checkbox.checked});
   row.append(label,role);host.append(row);
  });
 }catch(error){
  savedCast=[];host.textContent="Could not load saved characters: "+error.message;
 }
}
function selectedSavedCast(){
 return [...document.querySelectorAll(".saved-cast-check:checked")].map(checkbox=>{
  const item=savedCast.find(entry=>entry.definition.id===checkbox.value);
  const row=checkbox.closest(".cast-row");
  return item?{item,role:row.querySelector(".cast-role").value.trim()||"supporting character"}:null;
 }).filter(Boolean);
}
function showResult(title,type,value,actions){
 latestResult={title,type,value};
 $("result").hidden=false;$("resultTitle").textContent=title;$("resultType").textContent=type;
 $("output").textContent=typeof value==="string"?value:JSON.stringify(value,null,2);
 $("resultActions").replaceChildren();
 const copy=document.createElement("button");copy.type="button";copy.textContent="Copy JSON";
 copy.onclick=async()=>{try{await navigator.clipboard.writeText(JSON.stringify(latestResult.value,null,2));copy.textContent="Copied ✓";}catch(e){$("status").textContent="Clipboard access was blocked. Select the JSON below and copy it manually.";}};$("resultActions").append(copy);
 const download=document.createElement("button");download.type="button";download.textContent="Download JSON";
 download.onclick=()=>{const blob=new Blob([JSON.stringify(latestResult.value,null,2)],{type:"application/json"});const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download=(latestResult.value&&latestResult.value.story_id?latestResult.value.story_id:"storyrig-result")+".json";a.click();URL.revokeObjectURL(url);};$("resultActions").append(download);
 (actions||[]).forEach(item=>{const a=document.createElement("a");a.href=item.href;a.textContent=item.label;a.style.padding="10px 13px";a.style.border="1px solid #405675";a.style.borderRadius="8px";a.style.display="inline-block";$("resultActions").append(a);});
}
function charaiSchemaFrom(value){
 if(Array.isArray(value))return {type:"array",items:value.length?charaiSchemaFrom(value[0]):{}};
 if(value&&typeof value==="object"){
  const properties={};for(const [key,item] of Object.entries(value))properties[key]=charaiSchemaFrom(item);
  return {type:"object",properties,required:Object.keys(properties),additionalProperties:true};
 }
 if(typeof value==="number")return {type:Number.isInteger(value)?"integer":"number"};
 if(typeof value==="boolean")return {type:"boolean"};
 return {type:"string"};
}
async function generateAndSaveOriginalCast(brief,prompt,generatedIds){
 const starter=window.CharSkins&&window.CharSkins.alice;
 if(!starter||typeof starter!=="object")throw new Error("The bundled CharAI human starter library did not load; no cast was generated.");
 const schema=charaiSchemaFrom(starter);
 if(JSON.stringify(schema).length>28000)throw new Error("The CharAI starter definition is too large to generate safely.");
 const profiles={};
 for(let index=0;index<generatedIds.length;index++){
  const id=generatedIds[index];
  $("status").textContent="Generating original CharAI cast "+(index+1)+" of "+generatedIds.length+" · "+id+"…";
  const role="story character "+(index+1);
  const generated=await post("/api/v1/ai/generate",{
   response_format:"json",output_schema:schema,
   system_prompt:"You are CharAI's character designer. Return one complete JSON definition in the selected starter's exact CharAI format. Preserve required keys and value types; add only documented CharAI fields. Do not output JavaScript, functions, imports, comments, or markdown. Design a fully original, production-ready human character, not a recolor. Change silhouette, proportions, face, hair, clothing, palette and signature accessories. Keep the selected starter's CharAI engine/version fields intact. Use plausible proportions and valid CSS colors.",
   prompt:"Create an original human character for a StoryRig animated story. Stable character ID: "+id+". Story title: "+brief.title+". Story premise: "+brief.premise+". Genre: "+brief.genre+". Tone: "+brief.tone+". Character role: "+role+". User's full creative direction: "+prompt+". Give this character a distinct face, hairstyle, costume, silhouette and color palette that can remain visually consistent across scenes.\n\nBase CharAI definition:\n"+JSON.stringify(starter)
  });
  const definition=generated.output;
  if(!definition||typeof definition!=="object"||Array.isArray(definition))throw new Error("CharAI generation returned an invalid definition for "+id+".");
  for(const key of ["look","type","species","engine","version"])if(starter[key]!==undefined)definition[key]=starter[key];
  definition.name=id;
  const displayName=id.replace(/[-_]/g," ").replace(/\b\w/g,ch=>ch.toUpperCase());
  const saved=await post("/api/v1/library/charai-characters",{
   id,name:displayName,kind:"human",form:"skin",prompt:"Generated for "+brief.title+": "+prompt.slice(0,3000),
   base_character:null,is_modified:true,definition,source:"custom",source_reference:null,
   license_name:"User-created",attribution:""
  });
  if(!saved||!saved.definition||saved.definition.id!==id)throw new Error("StoryRig did not confirm saving generated character "+id+".");
  profiles[id]=[displayName+" is an original human CharAI character created for "+brief.title+".","Story role: "+role,"Design brief: "+prompt.slice(0,700),"Visual definition: "+JSON.stringify(definition)].join(" ").slice(0,2500);
 }
 return profiles;
}
async function createVideo(prompt){
 $("status").textContent="Step 1 of 2 · Turning your prompt into a structured story brief…";
 const schema={type:"object",additionalProperties:false,properties:{
 story_id:{type:"string",pattern:"^[a-zA-Z0-9_-]+$"},
 title:{type:"string",minLength:1,maxLength:160},
 premise:{type:"string",minLength:20,maxLength:4000},
 genre:{type:"string",minLength:1,maxLength:60},
 tone:{type:"string",minLength:1,maxLength:60},
 target_duration_seconds:{type:"integer",minimum:5,maximum:3600},
 desired_scene_count:{type:"integer",minimum:1,maximum:12},
 cast_ids:{type:"array",minItems:1,maxItems:20,uniqueItems:true,items:{type:"string",minLength:1,pattern:"^[a-zA-Z0-9_-]+$"}},
 location_ids:{type:"array",minItems:1,maxItems:30,uniqueItems:true,items:{type:"string",minLength:1,pattern:"^[a-zA-Z0-9_-]+$"}}
 },required:["story_id","title","premise","genre","tone","target_duration_seconds","desired_scene_count","cast_ids","location_ids"]};
 const briefResponse=await post("/api/v1/ai/generate",{
  prompt:"Convert this creative video request into a StoryRig StoryBrief. Preserve the user's core idea and constraints. Invent a small cast of 1-4 stable snake_case IDs and 1-4 location IDs that suit the story. Choose an appropriate genre and tone. Use the requested target duration and scene count exactly. The premise must be at least 20 characters. story_id must be a unique lowercase identifier. User's request:\n\n"+prompt+"\n\nRequested duration: "+$("duration").value+" seconds. Requested scene count: "+$("scenes").value+".",
  system_prompt:"You are StoryRig's story brief editor. Extract a coherent, production-ready brief from the user's idea. Return only schema-conforming JSON. Do not invent duplicate cast or location IDs.",
  response_format:"json",output_schema:schema
 });
 const brief=briefResponse.output;
 const validIds=items=>Array.isArray(items)&&items.length>0&&items.every(item=>typeof item==="string"&&/^[a-zA-Z0-9_-]+$/.test(item))&&new Set(items).size===items.length;
 if(!brief||typeof brief!=="object"||typeof brief.title!=="string"||!brief.title.trim()||brief.title.length>160||typeof brief.premise!=="string"||brief.premise.trim().length<20||typeof brief.genre!=="string"||!brief.genre.trim()||brief.genre.length>60||typeof brief.tone!=="string"||!brief.tone.trim()||brief.tone.length>60||!validIds(brief.cast_ids)||!validIds(brief.location_ids)){
  throw new Error("The story brief was incomplete or inconsistent. Please try generating it again.");
 }
 const selectedCast=selectedSavedCast();
 if(selectedCast.length>20)throw new Error("Select no more than 20 saved characters for one movie.");
 const castPolicy=$("castPolicy").value;
 const savedIds=selectedCast.map(entry=>entry.item.definition.id);
 if(castPolicy==="selected_only"&&!savedIds.length)throw new Error("Select at least one saved CharAI character, or choose the generated-cast policy to create an original cast.");
 if(castPolicy==="include_generated"){
  const combinedCastIds=[...new Set([...savedIds,...brief.cast_ids])];
  if(combinedCastIds.length>20)throw new Error("This story needs more than 20 cast members; reduce the cast and try again.");
  brief.cast_ids=combinedCastIds;
 }else{
  brief.cast_ids=savedIds;
 }
 brief.cast_roles=Object.fromEntries(selectedCast.map(entry=>[entry.item.definition.id,entry.role]));
 brief.cast_profiles=Object.fromEntries(selectedCast.map(entry=>{
  const d=entry.item.definition;
  const visual=JSON.stringify(d.definition||{}).slice(0,1000);
  const profile=[d.name+" is a saved "+d.kind+" character ("+d.form+").",d.prompt?"Design brief: "+d.prompt:"",d.base_character?"Based on CharAI design: "+d.base_character:"",visual!=="{}"?"Visual definition: "+visual:"",d.attribution?"Attribution required: "+d.attribution:""].filter(Boolean).join(" ");
  return [d.id,profile.slice(0,2500)];
 }));
 if(castPolicy==="include_generated"){
  const missingCastIds=brief.cast_ids.filter(id=>!savedIds.includes(id));
  const generatedProfiles=await generateAndSaveOriginalCast(brief,prompt,missingCastIds);
  brief.cast_profiles={...brief.cast_profiles,...generatedProfiles};
  for(const id of missingCastIds)brief.cast_roles[id]="original story character";
 }
 brief.story_id="story_"+Date.now().toString(36)+"_"+Math.random().toString(36).slice(2,8);
 brief.target_duration_seconds=Number($("duration").value);
 brief.desired_scene_count=Number($("scenes").value);
 $("status").textContent="Step 2 of 2 · Story director is writing the scene-by-scene draft…";
 const generated=await post("/api/v1/director/drafts/generate",brief);
 const project=generated.project||{};
 showResult("Your story draft is ready","Pending review",{
  title:generated.draft.title,
  story_id:generated.draft.story_id,
  approval_status:generated.draft.approval_status,
  scenes:generated.draft.scenes,
  required_character_attribution:selectedCast.filter(entry=>entry.item.definition.source==="charai_library").map(entry=>entry.item.definition.attribution),
  project_version:project.version,
  saved_project_id:project.story_id,
  saved_in:"Local StoryRig director database (.storyrig/director.sqlite3 by default)",
  next_step:"Open Studio, refresh the project list, select this story, review its scenes and approve when ready."
 },[{label:"Open StoryRig Studio →",href:"/studio"}]);
 $("status").textContent="Story draft generated and saved. It is pending your review; no approval or video render has happened yet.";
}
async function createOther(prompt){
 const response=await post("/api/v1/ai/generate",{prompt:prompt,system_prompt:instructions[mode],response_format:"text"});
 showResult(modeNames[mode]+" ready","Generated text",response.text,[]);
 $("status").textContent=modeNames[mode]+" generated successfully.";
}
$("refreshCast").addEventListener("click",()=>void loadSavedCast());
void loadSavedCast();
$("generate").addEventListener("click",async()=>{
 const prompt=$("prompt").value.trim();
 if(!prompt){$("status").textContent="Enter a prompt first.";return;}
 const label=mode==="video"?"✦ Generate video story":"✦ Generate "+modeNames[mode].toLowerCase();
 setBusy(true,label);$("result").hidden=true;
 try{if(mode==="video")await createVideo(prompt);else await createOther(prompt);}
 catch(error){$("status").textContent="Generation failed: "+(error&&error.message?error.message:"An unexpected error occurred.");}
 finally{setBusy(false,label);}
});
})();
</script>
</body>
</html>"""


def creator_page() -> HTMLResponse:
    """Serve the prompt-first creation workspace."""
    return HTMLResponse(HTML)
