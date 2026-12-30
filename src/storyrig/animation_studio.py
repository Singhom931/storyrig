# ruff: noqa: E501
from __future__ import annotations

from fastapi.responses import HTMLResponse


def animation_studio_page() -> HTMLResponse:
    """Serve the prompt-first CharAI animation authoring workspace."""
    return HTMLResponse(
        r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryRig · Animation Studio</title>
<style>
:root{color-scheme:dark;font-family:Inter,ui-sans-serif,system-ui,sans-serif;background:#10131b;color:#edf0f7}
*{box-sizing:border-box}body{margin:0;padding:32px 20px 64px}main{max-width:1080px;margin:auto}
h1{font-size:clamp(2rem,5vw,3rem);letter-spacing:-.045em;margin:0 0 8px}
p{color:#aab3c5;line-height:1.6}.panel{background:#191f2b;border:1px solid #30394b;border-radius:16px;padding:20px;margin:20px 0}
label{display:block;font-size:.88rem;color:#c6cede;margin:14px 0 7px}
select,textarea,input,button{font:inherit;color:inherit;background:#111722;border:1px solid #3a465b;border-radius:9px;padding:11px;width:100%}
textarea{min-height:120px;resize:vertical}button{background:#526fe5;border:0;font-weight:650;cursor:pointer;margin-top:14px}
button:disabled{opacity:.5;cursor:wait}.row{display:grid;grid-template-columns:2fr 1fr;gap:14px}
#status{min-height:24px;color:#aab3c5;margin-top:12px}.beats{display:flex;gap:8px;flex-wrap:wrap}
.beat{padding:7px 11px;border:1px solid #46536a;border-radius:999px;color:#dce5ff;font-size:.86rem}
.frames{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin-top:16px}
.frame{background:#111722;border:1px solid #30394b;border-radius:12px;padding:8px}
.frame img{display:block;width:100%;height:auto;min-height:120px;object-fit:contain}
.frame small{display:block;color:#9ba8be;padding:5px}
a{color:#9db4ff}@media(max-width:640px){.row{grid-template-columns:1fr}body{padding:22px 14px}}
</style>
</head>
<body><main>
<p><a href="/">← StoryRig</a></p>
<h1>Animation Studio</h1>
<p>Describe an action in plain language. StoryRig compiles it into a timed CharAI performance for a saved human, animal, or creature, then renders preview frames with the CharAI engine.</p>
<section class="panel">
<label for="actor">Saved CharAI character</label><select id="actor"><option value="">Loading saved characters…</option></select>
<label for="prompt">Animation prompt</label>
<textarea id="prompt" maxlength="2000">The character runs forward, jumps, lands, then waves hello.</textarea>
<div class="row"><div><label for="duration">Duration (seconds)</label><input id="duration" type="number" min="0.5" max="120" step="0.5" value="6"></div><div><label>&nbsp;</label><button id="preview">Generate preview</button></div></div>
<div class="row"><div><label for="performanceId">Reusable performance ID</label><input id="performanceId" placeholder="friendly_wave"></div><div><label for="performanceName">Performance name</label><input id="performanceName" placeholder="Friendly wave"></div></div><button id="savePerformance" disabled>Save reusable performance</button><label for="savedPerformance">Saved performances</label><select id="savedPerformance"><option value="">Loading saved performances…</option></select><section id="timelineEditor" hidden><h3>Edit saved performance timeline</h3><p>Adjust keyframe times and CharAI actions. Changes are versioned and validated before saving.</p><label for="editName">Performance name</label><input id="editName" maxlength="120"><label for="editDuration">Duration (seconds)</label><input id="editDuration" type="number" min="0.1" max="120" step="0.1"><table style="width:100%;border-collapse:collapse"><thead><tr><th align="left">Time (seconds)</th><th align="left">CharAI action</th><th></th></tr></thead><tbody id="keyframes"></tbody></table><button id="addKeyframe" type="button">Add keyframe</button><button id="saveTimeline" type="button">Save timeline edits</button></section><div class="row"><div><label for="story">Project/story ID (optional, to attach)</label><input id="story" placeholder="story_id"></div><div><label for="scene">Scene ID</label><input id="scene" placeholder="scene_id"></div><div><label for="start">Start time in scene (seconds)</label><input id="start" type="number" min="0" step="0.1" value="0"></div></div><button id="attach" disabled>Attach new performance to scene</button><button id="applySaved" disabled>Apply selected saved performance to scene</button><div id="status" role="status">Choose a saved CharAI character to begin.</div>
</section>

<section class="panel">
<h2>CharAI action library · manual timeline</h2>
<p>Browse validated actions, inspect their supported parameters, add example calls to a timed sequence, edit the calls, and preview the exact sequence with the CharAI renderer.</p>
<div class="row">
<div><label for="action-search">Search actions</label><input id="action-search" type="search" placeholder="Search walk, combat, emotion…"></div>
<div><label for="action-category">Category</label><select id="action-category"><option value="">All categories</option></select></div>
</div>
<div id="action-catalog" class="beats" aria-live="polite"></div>
<div class="row">
<div><label for="choreography-template">Curated choreography</label><select id="choreography-template"><option value="">Choose a sequence…</option></select></div>
<div><label>&nbsp;</label><button id="insert-choreography-template" type="button">Insert sequence</button></div>
</div>
<p class="muted" id="choreography-description" aria-live="polite">Choose a character to load compatible choreography templates.</p>
<label for="manual-action-time">Add action at time (seconds)</label>
<input id="manual-action-time" type="number" min="0" step="0.1" value="0">
<h3>Manual performance timeline</h3>
<table style="width:100%;border-collapse:collapse"><thead><tr><th align="left">Time</th><th align="left">Validated CharAI call</th><th></th></tr></thead><tbody id="manual-keyframes"></tbody></table>
<div class="row"><button id="preview-manual" type="button">Preview manual timeline</button><button id="clear-manual" type="button">Clear timeline</button></div>
<div class="row"><div><label for="manual-performance-id">Reusable performance ID</label><input id="manual-performance-id" maxlength="64" placeholder="guarded_entrance"></div><div><label for="manual-performance-name">Performance name</label><input id="manual-performance-name" maxlength="120" placeholder="Guarded entrance"></div></div>
<button id="save-manual" type="button">Save manual performance</button>
<p class="muted" id="manual-status" aria-live="polite">Load the action catalogue to begin.</p>
</section>
<section class="panel"><h2>Compiled performance</h2><p id="hint">Your interpreted action beats will appear here.</p><div class="beats" id="beats"></div><div class="frames" id="frames"></div></section>
</main>
<script>
const actor=document.querySelector("#actor"),prompt=document.querySelector("#prompt"),duration=document.querySelector("#duration");
const status=document.querySelector("#status"),beats=document.querySelector("#beats"),frames=document.querySelector("#frames");
const button=document.querySelector("#preview"),attach=document.querySelector("#attach");
const story=document.querySelector("#story"),scene=document.querySelector("#scene"),start=document.querySelector("#start");const performanceId=document.querySelector("#performanceId"),performanceName=document.querySelector("#performanceName"),savePerformance=document.querySelector("#savePerformance"),savedPerformance=document.querySelector("#savedPerformance"),applySaved=document.querySelector("#applySaved");let objectUrls=[],lastPrompt="",selectedPerformance=null;
function clearFrames(){for(const url of objectUrls)URL.revokeObjectURL(url);objectUrls=[];frames.replaceChildren()}
async function loadActors(){try{const response=await fetch("/api/v1/library/charai-characters");if(!response.ok)throw new Error("Could not load the CharAI library.");
const data=await response.json();actor.replaceChildren(new Option("Choose a saved character…",""),...data.characters.map(item=>new Option(item.definition.name+" · "+item.definition.kind,item.definition.id)));
void loadChoreographyTemplates();
status.textContent=data.count?"Select a character and describe its performance.":"No saved CharAI characters yet. Create one in Character Studio.";
}catch(error){status.textContent=error.message;actor.replaceChildren(new Option("Character library unavailable",""))}}
button.addEventListener("click",async()=>{if(!actor.value){status.textContent="Select a saved CharAI character first.";return}
if(!prompt.value.trim()){status.textContent="Describe the movement you want.";return}
button.disabled=true;status.textContent="Compiling and rendering with CharAI…";beats.replaceChildren();clearFrames();
try{const response=await fetch("/api/v1/animation/preview",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({character_id:actor.value,prompt:prompt.value,duration_seconds:Number(duration.value)})});
const data=await response.json();if(!response.ok)throw new Error(data.detail||"Animation preview failed.");
for(const item of data.interpretation){const chip=document.createElement("span");chip.className="beat";chip.textContent=item;beats.append(chip)}
data.frames.forEach((svg,index)=>{const url=URL.createObjectURL(new Blob([svg],{type:"image/svg+xml"}));objectUrls.push(url);const card=document.createElement("div");card.className="frame";const image=document.createElement("img");image.src=url;image.alt=data.character_name+" animation preview at "+data.times[index]+" seconds";const caption=document.createElement("small");caption.textContent=data.times[index].toFixed(2)+"s";card.append(image,caption);frames.append(card)});
document.querySelector("#hint").textContent="CharAI preview for "+data.character_name+". The prompt is compiled into existing CharAI actions; each beat is shown in the order interpreted.";savePerformance.disabled=false;
status.textContent="Preview ready. No saved character or production scene was changed.";lastPrompt=prompt.value;attach.disabled=false;
}catch(error){status.textContent=error.message}finally{button.disabled=false}});
attach.addEventListener("click",async()=>{if(!lastPrompt||!actor.value||!story.value.trim()||!scene.value.trim()){status.textContent="Generate a preview and enter both project and scene IDs.";return}
attach.disabled=true;status.textContent="Attaching performance to project scene…";
try{const current=await fetch("/api/v1/director/projects/"+encodeURIComponent(story.value.trim())+"/scenes");const snapshot=await current.json();if(!current.ok)throw new Error(snapshot.detail||"Could not load scene compositions.");
const response=await fetch("/api/v1/animation/projects/"+encodeURIComponent(story.value.trim())+"/scenes/"+encodeURIComponent(scene.value.trim())+"/characters/"+encodeURIComponent(actor.value)+"/attach",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({character_id:actor.value,prompt:lastPrompt,duration_seconds:Number(duration.value),start_seconds:Number(start.value),expected_version:snapshot.version,updated_by:"animation-studio"})});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not attach performance.");status.textContent="Attached "+data.attached_actions.length+" actions to "+data.character_name+". Scene composition version "+data.scene_composition_version+".";lastPrompt="";
}catch(error){status.textContent=error.message}finally{attach.disabled=false}});
for(const control of [actor,prompt,duration])control.addEventListener("input",()=>{lastPrompt="";attach.disabled=true;savePerformance.disabled=true});\n
async function loadPerformances(){try{const response=await fetch("/api/v1/animation/library");const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not load saved performances.");savedPerformance.replaceChildren(new Option("Choose a saved performance…",""),...data.performances.map(item=>new Option(item.definition.name+" · "+item.definition.form+" · v"+item.version,item.definition.id)));}catch(error){savedPerformance.replaceChildren(new Option("Performance library unavailable",""));}}
savePerformance.addEventListener("click",async()=>{if(!lastPrompt||!actor.value){status.textContent="Generate a preview before saving the performance.";return}if(!performanceId.value.trim()||!performanceName.value.trim()){status.textContent="Enter a performance ID and name.";return}
savePerformance.disabled=true;status.textContent="Saving reusable performance…";try{const response=await fetch("/api/v1/animation/library",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({character_id:actor.value,prompt:lastPrompt,duration_seconds:Number(duration.value),performance_id:performanceId.value.trim(),name:performanceName.value.trim()})});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not save performance.");status.textContent="Saved "+data.definition.name+" as a reusable performance (version "+data.version+").";await loadPerformances();savedPerformance.value=data.definition.id;}catch(error){status.textContent=error.message}finally{savePerformance.disabled=false}});
applySaved.addEventListener("click",async()=>{if(!savedPerformance.value||!actor.value||!story.value.trim()||!scene.value.trim()){status.textContent="Select a saved performance, character, project, and scene.";return}
applySaved.disabled=true;status.textContent="Applying saved performance to scene…";try{const current=await fetch("/api/v1/director/projects/"+encodeURIComponent(story.value.trim())+"/scenes");const snapshot=await current.json();if(!current.ok)throw new Error(snapshot.detail||"Could not load scene compositions.");
const path="/api/v1/animation/projects/"+encodeURIComponent(story.value.trim())+"/scenes/"+encodeURIComponent(scene.value.trim())+"/characters/"+encodeURIComponent(actor.value)+"/attach-saved/"+encodeURIComponent(savedPerformance.value);const response=await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({expected_version:snapshot.version,start_seconds:Number(start.value),updated_by:"animation-studio"})});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not apply saved performance.");status.textContent="Applied "+data.performance_name+" to "+actor.selectedOptions[0].text+". Scene composition version "+data.scene_composition_version+".";}catch(error){status.textContent=error.message}finally{applySaved.disabled=false}});
function addKeyframeRow(time,action){const row=document.createElement("tr");const timeCell=document.createElement("td");const actionCell=document.createElement("td");const removeCell=document.createElement("td");const timeInput=document.createElement("input");timeInput.type="number";timeInput.min="0";timeInput.max="120";timeInput.step="0.01";timeInput.value=String(time);timeInput.setAttribute("aria-label","Keyframe time in seconds");const actionInput=document.createElement("input");actionInput.maxLength=80;actionInput.value=action;actionInput.setAttribute("aria-label","CharAI action call");const remove=document.createElement("button");remove.type="button";remove.textContent="Remove";remove.addEventListener("click",()=>row.remove());timeCell.append(timeInput);actionCell.append(actionInput);removeCell.append(remove);row.append(timeCell,actionCell,removeCell);document.querySelector("#keyframes").append(row)}
async function loadSelectedPerformance(){const id=savedPerformance.value;selectedPerformance=null;document.querySelector("#timelineEditor").hidden=!id;applySaved.disabled=!id;if(!id)return;try{const response=await fetch("/api/v1/animation/library/"+encodeURIComponent(id));const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not load performance.");selectedPerformance=data;document.querySelector("#editName").value=data.definition.name;document.querySelector("#editDuration").value=data.definition.duration_seconds;const rows=document.querySelector("#keyframes");rows.replaceChildren();for(const item of data.definition.actions)addKeyframeRow(item.time_seconds,item.action);status.textContent="Loaded "+data.definition.name+" (version "+data.version+"). Edit the keyframes and save when ready."}catch(error){status.textContent=error.message;document.querySelector("#timelineEditor").hidden=true}}
savedPerformance.addEventListener("change",loadSelectedPerformance);
document.querySelector("#addKeyframe").addEventListener("click",()=>{if(!selectedPerformance)return;const rows=[...document.querySelectorAll("#keyframes tr")];const last=rows.length?Number(rows[rows.length-1].querySelector("td input").value):0;addKeyframeRow(Math.min(Number(document.querySelector("#editDuration").value),last+0.5),"stand()")});
document.querySelector("#saveTimeline").addEventListener("click",async()=>{if(!selectedPerformance)return;const durationValue=Number(document.querySelector("#editDuration").value);const actions=[...document.querySelectorAll("#keyframes tr")].map(row=>({time_seconds:Number(row.children[0].querySelector("input").value),action:row.children[1].querySelector("input").value.trim()})).sort((a,b)=>a.time_seconds-b.time_seconds);if(!actions.length){status.textContent="A performance needs at least one keyframe.";return}const save=document.querySelector("#saveTimeline");save.disabled=true;status.textContent="Validating and saving timeline…";try{const response=await fetch("/api/v1/animation/library/"+encodeURIComponent(selectedPerformance.definition.id),{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({expected_version:selectedPerformance.version,name:document.querySelector("#editName").value,prompt:selectedPerformance.definition.prompt,duration_seconds:durationValue,interpretation:selectedPerformance.definition.interpretation,actions})});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not save timeline.");selectedPerformance=data;status.textContent="Saved "+data.definition.name+" as version "+data.version+".";await loadPerformances();savedPerformance.value=data.definition.id;await loadSelectedPerformance()}catch(error){status.textContent=error.message}finally{save.disabled=false}});

\n
const actionCatalogElement=document.querySelector("#action-catalog");
const actionSearch=document.querySelector("#action-search");
const actionCategory=document.querySelector("#action-category");
const manualRows=document.querySelector("#manual-keyframes");
const manualStatus=document.querySelector("#manual-status");
let availableActions=[],manualTimeline=[];
function renderManualTimeline(){
 manualRows.replaceChildren();
 manualTimeline.forEach((item,index)=>{
  const row=document.createElement("tr");
  const timeCell=document.createElement("td"),callCell=document.createElement("td"),removeCell=document.createElement("td");
  const timeInput=document.createElement("input");timeInput.type="number";timeInput.min="0";timeInput.max=duration.value;timeInput.step="0.01";timeInput.value=String(item.time_seconds);timeInput.setAttribute("aria-label","Manual action time");
  timeInput.addEventListener("change",()=>{manualTimeline[index].time_seconds=Number(timeInput.value)});
  const callInput=document.createElement("input");callInput.maxLength=256;callInput.value=item.action;callInput.setAttribute("aria-label","Manual CharAI action call");
  callInput.addEventListener("change",()=>{manualTimeline[index].action=callInput.value.trim()});
  const remove=document.createElement("button");remove.type="button";remove.textContent="Remove";remove.addEventListener("click",()=>{manualTimeline.splice(index,1);renderManualTimeline()});
  timeCell.append(timeInput);callCell.append(callInput);removeCell.append(remove);row.append(timeCell,callCell,removeCell);manualRows.append(row);
 });
 manualStatus.textContent=manualTimeline.length+" action(s) in the manual timeline. Calls are validated by the server before rendering.";
}


function exampleParameters(example) {
 const match = example.match(/\((.*)\)/), values = {};
 if (!match || !match[1]) return values;
 match[1].split(",").forEach(part => {
  const split = part.indexOf("=");
  if (split > 0) {
   values[part.slice(0, split).trim()] = part.slice(split + 1).trim();
  }
 });
 return values;
}
function outsideParameterRange(value, parameter) {
 return (parameter.min !== undefined && value < parameter.min)
  || (parameter.max !== undefined && value > parameter.max);
}
function showActionCustomizer(item, card) {
 const previous = card.querySelector(".action-customizer");
 if (previous) {
  previous.remove();
  return;
 }
 const editor = document.createElement("div");
 editor.className = "action-customizer";
 const defaults = exampleParameters(item.example), controls = [];
 item.parameters.forEach(parameter => {
  const wrapper = document.createElement("label");
  wrapper.textContent = parameter.name + " · " + parameter.type;
  let control;
  if (parameter.choices && parameter.choices.length) {
   control = document.createElement("select");
   parameter.choices.forEach(choice => control.add(new Option(choice, choice)));
   control.value = defaults[parameter.name] || parameter.choices[0];
  } else {
   control = document.createElement("input");
   control.type = parameter.type === "number" || parameter.type === "integer"
    ? "number" : "text";
   if (parameter.min !== undefined) control.min = String(parameter.min);
   if (parameter.max !== undefined) control.max = String(parameter.max);
   if (parameter.type === "integer") control.step = "1";
   const fallback = parameter.type === "place" ? "800"
    : parameter.type === "identifier" ? "item" : parameter.min ?? "";
   control.value = defaults[parameter.name] ?? fallback;
  }
  control.setAttribute("aria-label", parameter.name);
  wrapper.append(control);
  editor.append(wrapper);
  controls.push({parameter, control});
 });
 const add = document.createElement("button");
 add.type = "button";
 add.textContent = "Add customized action";
 add.addEventListener("click", () => {
  try {
   const args = controls.map(({parameter, control}) => {
    const raw = String(control.value).trim();
    if (!raw) throw new Error("Enter a value for " + parameter.name + ".");
    let value = raw;
    if (parameter.choices) {
     if (!parameter.choices.includes(raw)) {
      throw new Error("Invalid " + parameter.name + " choice.");
     }
    } else if (parameter.type === "number" || parameter.type === "integer") {
     const numeric = Number(raw);
     if (!Number.isFinite(numeric)) {
      throw new Error("Enter a valid number for " + parameter.name + ".");
     }
     if (outsideParameterRange(numeric, parameter)) {
      throw new Error(parameter.name + " is outside its allowed range.");
     }
     if (parameter.type === "integer" && !Number.isInteger(numeric)) {
      throw new Error(parameter.name + " must be a whole number.");
     }
     value = String(numeric);
    } else if (parameter.type === "identifier") {
     if (!/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(raw)) {
      throw new Error(parameter.name + " must be a simple identifier.");
     }
    } else if (parameter.type === "place") {
     const numeric = Number(raw);
     if (Number.isFinite(numeric) && raw !== "") {
      if (outsideParameterRange(numeric, parameter)) {
       throw new Error(parameter.name + " is outside its allowed range.");
      }
      value = String(numeric);
     } else if (!/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(raw)) {
      throw new Error(parameter.name + " must be a coordinate or simple identifier.");
     }
    }
    return parameter.name + "=" + value;
   });
   const time = Number(document.querySelector("#manual-action-time").value);
   if (!Number.isFinite(time) || time < 0 || time > Number(duration.value)) {
    throw new Error("Action time must be within the preview duration.");
   }
   if (manualTimeline.length >= 40) {
    throw new Error("The manual timeline is limited to 40 actions.");
   }
   const call = item.name + "(" + args.join(", ") + ")";
   manualTimeline.push({time_seconds: time, action: call});
   manualTimeline.sort((a, b) => a.time_seconds - b.time_seconds);
   renderManualTimeline();
   manualStatus.textContent = "Added " + call + " at " + time.toFixed(2) + " seconds.";
   editor.remove();
  } catch (error) {
   manualStatus.textContent = error.message;
  }
 });
 editor.append(add);
 card.append(editor);
}
function renderActionCatalog(){
 const query=actionSearch.value.trim().toLowerCase(),category=actionCategory.value;
 const filtered=availableActions.filter(item=>(!category||item.category===category)&&(!query||[item.name,item.category,item.channel,item.example].some(value=>String(value).toLowerCase().includes(query))));
 actionCatalogElement.replaceChildren();
 filtered.forEach(item=>{
  const card=document.createElement("div");card.className="frame";
  const heading=document.createElement("strong");heading.textContent=item.name+" · "+item.category;
  const detail=document.createElement("small");detail.textContent=item.channel+" channel · "+item.kind+" · "+item.forms.join("/");
  const example=document.createElement("code");example.style.display="block";example.style.padding="8px";example.textContent=item.example;
  const params=document.createElement("small");params.textContent=item.parameters.length?"Parameters: "+item.parameters.map(p=>p.name+" ("+p.type+(p.min!==undefined?", "+p.min+"–"+p.max:"")+(p.choices?", "+p.choices.join("/"):"")+")").join(", "):"No parameters";
  const add=document.createElement("button");add.type="button";add.textContent="Add example";
  add.addEventListener("click",()=>{if(manualTimeline.length>=40){manualStatus.textContent="The manual timeline is limited to 40 actions.";return}manualTimeline.push({time_seconds:Number(document.querySelector("#manual-action-time").value),action:item.example});manualTimeline.sort((a,b)=>a.time_seconds-b.time_seconds);renderManualTimeline()});
  card.append(heading,detail,example,params,add);
  if(item.parameters.length){const customize=document.createElement("button");customize.type="button";customize.textContent="Customize";customize.addEventListener("click",()=>showActionCustomizer(item,card));card.append(customize)}
  actionCatalogElement.append(card);
 });
 if(!filtered.length){const empty=document.createElement("p");empty.textContent="No actions match this search.";actionCatalogElement.append(empty)}
}

document.querySelector("#save-manual").addEventListener("click",async()=>{
 if(!actor.value||!manualTimeline.length){manualStatus.textContent="Choose a character and add at least one action.";return}
 const performanceId=document.querySelector("#manual-performance-id").value.trim();
 const performanceName=document.querySelector("#manual-performance-name").value.trim();
 if(!/^[a-zA-Z0-9_-]{1,64}$/.test(performanceId)||!performanceName){manualStatus.textContent="Enter a valid performance ID and name.";return}
 const saveButton=document.querySelector("#save-manual");saveButton.disabled=true;manualStatus.textContent="Validating and saving manual performance…";
 try{
  const actions=manualTimeline.map(item=>({time_seconds:Number(item.time_seconds),action:item.action.trim()})).sort((a,b)=>a.time_seconds-b.time_seconds);
  const response=await fetch("/api/v1/animation/library/actions",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({character_id:actor.value,duration_seconds:Number(duration.value),performance_id:performanceId,name:performanceName,actions})});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not save manual performance.");
  await loadPerformances();savedPerformance.value=data.definition.id;await loadSelectedPerformance();
  manualStatus.textContent="Saved "+data.definition.name+". It is now available under Saved performances and can be attached to a scene.";
 }catch(error){manualStatus.textContent=error.message}
 finally{saveButton.disabled=false}
});

const choreographyTemplateSelect=document.querySelector("#choreography-template");
const choreographyDescription=document.querySelector("#choreography-description");
let availableChoreographyTemplates=[];
async function loadChoreographyTemplates(){
 availableChoreographyTemplates=[];choreographyTemplateSelect.replaceChildren(new Option("Choose a sequence…",""));
 if(!actor.value){choreographyDescription.textContent="Choose a saved character to load compatible templates.";return}
 try{
  const characterResponse=await fetch("/api/v1/library/charai-characters/"+encodeURIComponent(actor.value));
  const characterData=await characterResponse.json();if(!characterResponse.ok)throw new Error(characterData.detail||"Could not load character form.");
  const form=characterData.definition.form;
  const response=await fetch("/api/v1/library/charai-characters/actions/templates?form="+encodeURIComponent(form));
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Could not load choreography templates.");
  availableChoreographyTemplates=data.templates;
  choreographyTemplateSelect.replaceChildren(new Option("Choose a sequence…",""),...data.templates.map(item=>new Option(item.name,item.id)));
  choreographyDescription.textContent=data.count+" compatible choreography template(s) for this "+form+".";
 }catch(error){choreographyDescription.textContent=error.message}
}
actor.addEventListener("change",loadChoreographyTemplates);
document.querySelector("#insert-choreography-template").addEventListener("click",()=>{
 const template=availableChoreographyTemplates.find(item=>item.id===choreographyTemplateSelect.value);
 if(!template){choreographyDescription.textContent="Choose a choreography template first.";return}
 const offset=Number(document.querySelector("#manual-action-time").value);
 if(!Number.isFinite(offset)||offset<0){choreographyDescription.textContent="Template offset must be a non-negative time.";return}
 const shifted=template.actions.map(item=>({time_seconds:Number((offset+item.time_seconds).toFixed(3)),action:item.action}));
 const lastTime=shifted.reduce((latest,item)=>Math.max(latest,item.time_seconds),0);
 if(manualTimeline.length+shifted.length>40){choreographyDescription.textContent="The manual timeline is limited to 40 actions.";return}
 if(lastTime>Number(duration.value)){choreographyDescription.textContent="This sequence would extend beyond the current preview duration.";return}
 manualTimeline.push(...shifted);manualTimeline.sort((a,b)=>a.time_seconds-b.time_seconds);renderManualTimeline();
 choreographyDescription.textContent="Inserted "+template.name+": "+template.description;
});
async function loadActionCatalog(){
 try{
  const response=await fetch("/api/v1/library/charai-characters/actions");const data=await response.json();
  if(!response.ok)throw new Error(data.detail||"Could not load action catalogue.");
  availableActions=data.actions;
  actionCategory.replaceChildren(new Option("All categories",""),...data.categories.map(value=>new Option(value,value)));
  renderActionCatalog();manualStatus.textContent="Loaded "+data.count+" validated CharAI actions.";
 }catch(error){manualStatus.textContent=error.message}
}
actionSearch.addEventListener("input",renderActionCatalog);
actionCategory.addEventListener("change",renderActionCatalog);
document.querySelector("#clear-manual").addEventListener("click",()=>{manualTimeline=[];renderManualTimeline();clearFrames();beats.replaceChildren()});
document.querySelector("#preview-manual").addEventListener("click",async()=>{
 if(!actor.value){manualStatus.textContent="Choose a saved CharAI character first.";return}
 if(!manualTimeline.length){manualStatus.textContent="Add at least one action to the manual timeline.";return}
 const previewButton=document.querySelector("#preview-manual");previewButton.disabled=true;manualStatus.textContent="Rendering the exact manual action sequence…";clearFrames();beats.replaceChildren();
 try{
  const actions=manualTimeline.map(item=>({time_seconds:Number(item.time_seconds),action:item.action.trim()})).sort((a,b)=>a.time_seconds-b.time_seconds);
  const response=await fetch("/api/v1/animation/actions/preview",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({character_id:actor.value,duration_seconds:Number(duration.value),actions})});
  const data=await response.json();if(!response.ok)throw new Error(data.detail||"Manual action preview failed.");
  data.actions.forEach(item=>{const chip=document.createElement("span");chip.className="beat";chip.textContent=item.time_seconds.toFixed(2)+"s · "+item.action;beats.append(chip)});
  data.frames.forEach((svg,index)=>{const url=URL.createObjectURL(new Blob([svg],{type:"image/svg+xml"}));objectUrls.push(url);const card=document.createElement("div");card.className="frame";const image=document.createElement("img");image.src=url;image.alt=data.character_name+" manual action preview at "+data.times[index]+" seconds";const caption=document.createElement("small");caption.textContent=data.times[index].toFixed(2)+"s";card.append(image,caption);frames.append(card)});
  document.querySelector("#hint").textContent="Manual CharAI timeline preview for "+data.character_name+". These frames were rendered from the exact validated calls shown above.";
  manualStatus.textContent="Manual preview ready. "+data.actions.length+" actions validated and rendered.";
 }catch(error){manualStatus.textContent=error.message}
 finally{previewButton.disabled=false}
});
void loadActors();
void loadActionCatalog();
</script>
</body></html>"""
    )
