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
<div class="row"><div><label for="performanceId">Reusable performance ID</label><input id="performanceId" placeholder="friendly_wave"></div><div><label for="performanceName">Performance name</label><input id="performanceName" placeholder="Friendly wave"></div></div><button id="savePerformance" disabled>Save reusable performance</button><label for="savedPerformance">Saved performances</label><select id="savedPerformance"><option value="">Loading saved performances…</option></select><div class="row"><div><label for="story">Project/story ID (optional, to attach)</label><input id="story" placeholder="story_id"></div><div><label for="scene">Scene ID</label><input id="scene" placeholder="scene_id"></div><div><label for="start">Start time in scene (seconds)</label><input id="start" type="number" min="0" step="0.1" value="0"></div></div><button id="attach" disabled>Attach new performance to scene</button><button id="applySaved" disabled>Apply selected saved performance to scene</button><div id="status" role="status">Choose a saved CharAI character to begin.</div>
</section>
<section class="panel"><h2>Compiled performance</h2><p id="hint">Your interpreted action beats will appear here.</p><div class="beats" id="beats"></div><div class="frames" id="frames"></div></section>
</main>
<script>
const actor=document.querySelector("#actor"),prompt=document.querySelector("#prompt"),duration=document.querySelector("#duration");
const status=document.querySelector("#status"),beats=document.querySelector("#beats"),frames=document.querySelector("#frames");
const button=document.querySelector("#preview"),attach=document.querySelector("#attach");
const story=document.querySelector("#story"),scene=document.querySelector("#scene"),start=document.querySelector("#start");const performanceId=document.querySelector("#performanceId"),performanceName=document.querySelector("#performanceName"),savePerformance=document.querySelector("#savePerformance"),savedPerformance=document.querySelector("#savedPerformance"),applySaved=document.querySelector("#applySaved");let objectUrls=[],lastPrompt="";
function clearFrames(){for(const url of objectUrls)URL.revokeObjectURL(url);objectUrls=[];frames.replaceChildren()}
async function loadActors(){try{const response=await fetch("/api/v1/library/charai-characters");if(!response.ok)throw new Error("Could not load the CharAI library.");
const data=await response.json();actor.replaceChildren(new Option("Choose a saved character…",""),...data.characters.map(item=>new Option(item.definition.name+" · "+item.definition.kind,item.definition.id)));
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
savedPerformance.addEventListener("change",()=>{applySaved.disabled=!savedPerformance.value});
\nvoid loadActors();
</script>
</body></html>"""
    )
