# ruff: noqa: E501, I001

from fastapi.responses import HTMLResponse


HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<title>StoryRig · CharAI Character Studio</title>
<style>
:root{font:15px Inter,ui-sans-serif,system-ui;color:#edf2fa;background:#0b1018;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 60% -20%,#243c58 0,transparent 45%),#0b1018}
header{padding:18px 4vw;border-bottom:1px solid #293548;background:#101824;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
a{color:#9bc5ff;text-decoration:none}main{max-width:1280px;margin:0 auto;padding:34px 22px 70px}
h1{font-size:clamp(28px,4vw,44px);letter-spacing:-1.4px;margin:0 0 8px}h2{font-size:16px;margin:0 0 14px}
.lead,.muted{color:#9eafc5;line-height:1.6}.lead{max-width:760px;margin:0 0 24px}
.layout{display:grid;grid-template-columns:minmax(300px,.8fr) minmax(0,1.2fr);gap:16px;align-items:start}
.panel{background:#131d2a;border:1px solid #2b3a50;border-radius:14px;padding:18px;margin-bottom:14px}
.field{display:grid;gap:7px;margin:12px 0}.field label{font-size:12px;color:#b9c7da;font-weight:650}
input,select,textarea{width:100%;background:#0c1420;color:#f2f6fc;border:1px solid #35465e;border-radius:8px;padding:10px;font:inherit}
textarea{min-height:150px;resize:vertical;font:12px/1.5 ui-monospace,monospace}
button{background:#1a2a3d;color:#f4f8ff;border:1px solid #405675;border-radius:8px;padding:10px 14px;font:inherit;font-weight:650;cursor:pointer}
button.primary{background:#80b8ff;color:#0b1420;border-color:#80b8ff}button:disabled{opacity:.45;cursor:wait}
.tabs{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}.tabs button[aria-pressed=true]{background:#244365;border-color:#8bbaff}
#stage{display:grid;place-items:center;min-height:380px;border:1px solid #35465e;border-radius:10px;background:radial-gradient(ellipse at 50% 35%,#293c52,#0c1420 72%);overflow:hidden}
#stage svg{display:block;width:100%;height:auto;max-height:470px}
.toolbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0}
#status,#library-status{min-height:22px;font-size:12px;color:#9eafc5}#status[data-kind=error]{color:#ffaaaa}#status[data-kind=success]{color:#8ce0ac}
#saved{display:grid;gap:7px;max-height:300px;overflow:auto}.saved-item{text-align:left;display:flex;justify-content:space-between;gap:12px}
.saved-item small{color:#9eafc5}
.notice{font-size:12px;line-height:1.6;color:#b8c5d6;border-top:1px solid #2b3a50;padding-top:12px;margin-top:14px}
@media(max-width:850px){.layout{grid-template-columns:1fr}}
</style>
<script src="/static/charai-engine.js"></script>
<script src="/static/charai-library-humans.js"></script>
<script src="/static/charai-library-puppets.js"></script>
<script src="/static/charai-actions.js"></script>
</head>
<body>
<header><strong>StoryRig <span style="color:#85baff">/ Character Studio</span></strong><nav><a href="/character-designer">Legacy Character Designer</a> · <a href="/studio">Movie Studio</a> · <a href="/">Home</a></nav></header>
<main>
<h1>Character Studio</h1>
<p class="lead">Build reusable people, animals, and creatures with CharAI's dedicated skin and puppet systems. Preview the actual character engine, save designs to your StoryRig library, and keep identities separate from individual movie projects.</p>
<div class="layout">
<section>
<div class="panel">
<h2>Choose a starting point</h2>
<div class="tabs" role="group" aria-label="Character anatomy">
<button type="button" data-form="skin" aria-pressed="true">People & humanoid creatures</button>
<button type="button" data-form="puppet" aria-pressed="false">Animals & creature puppets</button>
</div>
<div class="field"><label for="catalog">Starter design</label><select id="catalog"></select></div>
<div class="field"><label for="display-name">StoryRig character name</label><input id="display-name" maxlength="100" placeholder="Give this character a name"></div>
<div class="field"><label for="design-id">Permanent character ID</label><input id="design-id" maxlength="64" pattern="[a-zA-Z0-9_-]+" placeholder="mara_explorer"></div>
<div class="field"><label for="prompt">Design brief / notes</label><textarea id="prompt" placeholder="Describe identity, personality, face, body, hair, clothing, palette, and distinctive details."></textarea></div>
<div class="field"><label for="definition">Character definition JSON (advanced editing)</label><textarea id="definition" spellcheck="false"></textarea></div>
<div class="toolbar">
<button id="generate-character" type="button">Generate from prompt</button>
<button id="reset-definition" type="button">Reset to selected design</button>
<button id="apply-definition" type="button">Apply JSON to preview</button>
<button id="save" class="primary" type="button">Save to StoryRig library</button>
</div>
<p id="status" role="status" aria-live="polite">Loading CharAI engine and starter designs…</p>
</div>
<div class="panel">
<h2>Your saved CharAI characters</h2>
<div id="saved"></div><p id="library-status" aria-live="polite"></p>
</div>
</section>
<section>
<div class="panel">
<div class="toolbar" style="justify-content:space-between"><h2>Live character preview</h2><div><button id="play" type="button">Play</button><button id="pause" type="button">Pause</button></div></div>
<div id="stage" aria-label="CharAI character preview"></div>
<p class="muted" id="preview-meta">The preview uses the CharAI engine and the selected character definition.</p>
<div class="notice">Made with CharAI by riponcm: https://github.com/riponcm/CharAI (engine Apache 2.0, characters CC BY 4.0). Videos using ready-made or changed CharAI characters must include the character credit in their description.</div>
</div>
</section>
</div>
</main>
<script>
(() => {
const $ = id => document.getElementById(id);
const skins = window.CharSkins || {};
const puppets = window.CharPuppets || {};
let form = "skin", selected = "", mount = null, timer = null, custom = false, customBase = null, selectedKindOverride = null;
const creatureSkins = new Set(["ghost","goblin","ogre","skeleton","mummy","werewolf","medusa","alien","bigfoot","demonhunter","fairy","genie","greenalien","greyalien","headlesshorseman","littledevil","mermaid","mothman","narasimha","orcwarrior","pumpkinhead","reaper","vampire","zombie"]);
const creaturePuppets = new Set(["babydragon","dragon","phoenix","trex","unicorn"]);
const skinNames = Object.keys(skins).sort((a,b)=>(skins[a]?.look==="v2"?0:1)-(skins[b]?.look==="v2"?0:1)||a.localeCompare(b));
const puppetNames = Object.keys(puppets).sort();
function assertSafeId(value){if(!/^[a-zA-Z0-9_-]{1,64}$/.test(value))throw Error("Character IDs may contain only letters, numbers, underscores, and hyphens.");return value}
function status(message, kind=""){$("status").textContent=message;$("status").dataset.kind=kind}
function stop(){if(timer)clearInterval(timer);timer=null;if(mount){mount.destroy();mount=null}}
function currentKind(){
 if(selectedKindOverride)return selectedKindOverride;
 if(form==="puppet")return creaturePuppets.has(selected)?"creature":"animal";
 const definition=skins[selected]||{},faceKind=definition.face&&definition.face.kind;
 const nonHuman=creatureSkins.has(selected)||["skull","pumpkin","robot","sack","alien","mummy","ghost"].includes(faceKind)||["fish","smoke","ghost"].includes(definition.lower)||Boolean(definition.machine||definition.scales||definition.horns||definition.wings);
 return nonHuman?"creature":"human";
}
function cleanDefinition(value){
 if(Array.isArray(value))return value.filter(item=>item!==null).map(cleanDefinition);
 if(value&&typeof value==="object")return Object.fromEntries(Object.entries(value).filter(([,item])=>item!==null).map(([key,item])=>[key,cleanDefinition(item)]));
 return value;
}
function baseDefinition(){
 const source=form==="skin"?skins[selected]:puppets[selected];
 if(!source)return {};
 try{return cleanDefinition(JSON.parse(JSON.stringify(source)))}catch(error){return {name:selected}}
}
function updateFields(){
 $("display-name").value=selected?selected.replace(/[-_]/g," ").replace(/\b\w/g,c=>c.toUpperCase()):"";
 $("design-id").value=selected?selected.replace(/[^a-zA-Z0-9_-]/g,"_"):"";
 $("definition").value=JSON.stringify(baseDefinition(),null,2);custom=false;customBase=null;selectedKindOverride=null;
}
function scriptFor(){
 assertSafeId(selected);
 const actor="Preview";
 if(form==="skin")return 'film "StoryRig character preview" 5s\nstage width=640 ground=550\nactor '+actor+' = skin '+selected+' at 320\n0 '+actor+': stand()\n1 '+actor+': hi()\n';
 return 'film "StoryRig creature preview" 5s\nstage width=640 ground=550\npuppet '+actor+' = '+selected+' at 320\n0 '+actor+': stand()\n';
}
function render(){
 stop();if(!selected){status("No CharAI starter designs were loaded.","error");return}
 try{mount=window.Char.mount($("stage"),{script:scriptFor(),skins:window.CharSkins,width:"100%",height:"380px"});mount.seek(0);
  $("preview-meta").textContent=(form==="skin"?"Skin · ":"Puppet · ")+selected+" · "+currentKind()+" · "+(mount.duration||0).toFixed(1)+"s";
  status("Rendered "+selected+" with the CharAI engine.","success");
 }catch(error){status("Preview failed: "+error.message,"error")}
}
function fillCatalog(){
 const values=form==="skin"?skinNames:puppetNames;
 $("catalog").replaceChildren(...values.map(name=>{const option=document.createElement("option");option.value=name;option.textContent=form==="skin"&&skins[name]?.look!=="v2"?name+" (classic)":name;return option}));
 selected=values[0]||"";updateFields();render();
}
document.querySelectorAll("[data-form]").forEach(button=>button.addEventListener("click",()=>{
 form=button.dataset.form;document.querySelectorAll("[data-form]").forEach(item=>item.setAttribute("aria-pressed",String(item===button)));fillCatalog();
}));
$("catalog").addEventListener("change",()=>{selected=$("catalog").value;updateFields();render()});
$("reset-definition").addEventListener("click",()=>{updateFields();render()});
function schemaFrom(value){
 if(Array.isArray(value))return {type:"array",items:value.length?schemaFrom(value[0]):{}};
 if(value&&typeof value==="object"){
  const properties={};for(const [key,item] of Object.entries(value))properties[key]=schemaFrom(item);
  return {type:"object",properties,required:Object.keys(properties),additionalProperties:true};
 }
 if(typeof value==="number")return {type:Number.isInteger(value)?"integer":"number"};
 if(typeof value==="boolean")return {type:"boolean"};
 return {type:"string"};
}
$("generate-character").addEventListener("click",async()=>{
 const prompt=$("prompt").value.trim();
 if(!prompt){status("Describe the character before asking AI to generate it.","error");return}
 let base;try{base=JSON.parse($("definition").value)}catch(error){status("Base character JSON is invalid: "+error.message,"error");return}
 if(!base||typeof base!=="object"||Array.isArray(base)||!Object.keys(base).length){status("The selected starter has no editable CharAI definition.","error");return}
 const baseId=customBase||selected,kind=currentKind(),name=assertSafeId($("design-id").value.trim()||selected+"_original");
 const button=$("generate-character");button.disabled=true;status("Generating a distinct "+kind+" design from your brief…");
 try{
  const schema=schemaFrom(base);
  if(JSON.stringify(schema).length>28000)throw Error("This starter definition is too complex for one prompt remix. Choose a simpler base design.");
  const response=await fetch("/api/v1/ai/generate",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({
    response_format:"json",output_schema:schema,
    system_prompt:"You are CharAI's character designer. Return one complete JSON definition in the selected starter's exact CharAI format. Preserve required keys and value types; add only documented CharAI fields, never invented keys. Do not output JavaScript, functions, imports, comments, or markdown. Make the result unmistakably different from the starter, not a recolor: change the silhouette, proportions, face, hair or head treatment, costume, palette, and signature accessories.\n\nFor modern human and humanoid skins with look v2, use the actual procedural rig fields. Vary body.height, body.weight, body.head, body.legs, body.arms, body.neck, body.shoulders, body.hips, body.hands, and body.feet multipliers; use body.muscle, body.belly, body.bust, or body.hunch where appropriate. The engine draws shaped arms, hands, shoulders, and feet as part of the body and joins garments to the arms; do not add fake line arms, SVG strings, or arbitrary geometry.\n\nBuild a distinctive face using face.eyes {color,w,h} and supported eye extras white, slit, glow; face.nose (number or {bridge:true}); face.jaw, chin, cheek, smile; face.brow {t,c,tilt}; and appropriate details such as beard, moustache, freckles, lashes, cheekLines, wrinkles, scar, stitches, bags, fangs, tusks, glasses, earrings, mask, horns, or ears. Use face.kind only for the supported skull, pumpkin, robot, sack, alien, mummy, or ghost heads; those heads do not draw hair. Use face.beast for a species-appropriate animal head on a humanoid body.\n\nChoose a hairstyle that fits the head shape, age, silhouette, and costume. Supported hair styles include bald, balding, short, spiky, curly, bob, long, ponytail, bun, afro, pigtails, highpony, braid, wavy, locs, buzz, wisp, quiff, chignon, snakes, bowl, topknot, sidecut, flame, drill, heroic, twintails, odango, mohawk, sage, and jata. Use supported fringe, cowlick, length, tie, and color fields; do not request hair for face.kind heads where the engine suppresses it.\n\nDesign clothing with supported wear.top and wear.legs fields, plus fitting vest, shawl, apron, cape, scarf, tie, bowtie, necklace, gloves, backpack, armor, suit, robe, kimono, toga, sari, dhoti, dupatta, drape, jewellery, handheld props, hat, and shoes. Use sleeves, garment length, collar, trim, cuff, buttons, pockets, patterns, and coordinated colors where useful. Add wings, tail, scales, machine body, fish/smoke/ghost lower body, or extra wear.arms (4, 6, 8, or 10) only when the anatomy calls for them.\n\nFor classic skins, preserve the classic format and its existing build/path fields; do not mix in v2-only properties. For animal and creature puppets, preserve the selected species-specific rig and required fields. Vary its body proportions and use only the v2 appearance fields supported by that puppet family: palette, head, eyes, muzzle, ears, markings, coat/fur/feathers/scales, tail, wings, mane, claws, hooves, gills, or signature accessories as appropriate. Quadrupeds, birds, snakes, amphibians, and dragons must keep their own anatomy; never force them into humanoid bodies. Use plausible dimensions and valid CSS colors.",
    prompt:"Redesign this existing CharAI "+kind+" as a new original character. New StoryRig ID: "+name+". User's design brief: "+prompt+"\n\nBase definition to remix:\n"+JSON.stringify(base)
   })
  });
  const data=await response.json();if(!response.ok)throw Error(data.detail||"Character generation failed.");
  const definition=data.output;if(!definition||typeof definition!=="object"||Array.isArray(definition))throw Error("AI returned no valid character definition.");
  for(const key of ["look","type","species","engine","version"])if(base[key]!==undefined)definition[key]=base[key];
  definition.name=name;
  customBase=baseId;selectedKindOverride=kind;custom=true;selected=name;
  if(form==="skin")skins[name]=definition;else puppets[name]=window.CharQuad.make(definition);
  if(!Array.from($("catalog").options).some(option=>option.value===name)){const option=document.createElement("option");option.value=name;option.textContent=name;$("catalog").append(option)}
  $("catalog").value=name;$("display-name").value=name.replace(/[-_]/g," ").replace(/\\b\\w/g,ch=>ch.toUpperCase());
  $("design-id").value=name;$("definition").value=JSON.stringify(definition,null,2);
  render();status("Generated a new "+kind+" design. Review the preview and save it to your library.","success");
 }catch(error){status("Character generation failed: "+error.message,"error")}
 finally{button.disabled=false}
});
$("apply-definition").addEventListener("click",()=>{
 try{
  const definition=JSON.parse($("definition").value);
  if(!definition||typeof definition!=="object"||Array.isArray(definition))throw Error("Definition must be a JSON object.");
  const name=assertSafeId($("design-id").value.trim()||selected);
  const kind=currentKind();if(!customBase)customBase=selected;selectedKindOverride=kind;
  if(form==="skin"){definition.name=name;skins[name]=definition}
  else{definition.name=name;puppets[name]=window.CharQuad.make(definition)}
  selected=name;custom=true;render();status("Custom JSON applied to the preview.","success");
 }catch(error){status("Could not apply definition: "+error.message,"error")}
});
$("save").addEventListener("click",async()=>{
 const id=$("design-id").value.trim(),name=$("display-name").value.trim();
 if(!id||!name){status("Enter a character ID and display name before saving.","error");return}
 if(!/^[a-zA-Z0-9_-]{1,64}$/.test(id)){status("Character IDs may contain only letters, numbers, underscores, and hyphens.","error");return}
 let definition;try{definition=JSON.parse($("definition").value)}catch(error){status("Definition JSON is invalid: "+error.message,"error");return}
 const baseline=baseDefinition(),modified=custom||id!==selected||JSON.stringify(definition)!==JSON.stringify(baseline);
 if(modified&&!customBase)customBase=selected;
 const kind=currentKind(),source=modified?(customBase?"charai_library":"custom"):"charai_library";
 const baseId=modified?customBase:selected;
 definition.name=id;
 if(form==="skin")skins[id]=definition;else puppets[id]=window.CharQuad.make(definition);
 selected=id;custom=modified;
 const body={id,name,kind,form,prompt:$("prompt").value,base_character:source==="charai_library"?baseId:null,is_modified:modified,
  definition:source==="charai_library"&&form==="puppet"&&!modified?{}:definition,source,
  source_reference:source==="charai_library"?"https://github.com/riponcm/CharAI/tree/c9d07f2164db328e68bba929c2d8cb22748a74f3/"+(form==="skin"?"skins/":"extras/puppets/")+baseId+".js":null,
  license_name:source==="charai_library"?(form==="skin"&&["mannequin","classic-mannequin"].includes(baseId)?"Apache-2.0":"CC BY 4.0"):"User-created",
  attribution:source==="charai_library"&&!(form==="skin"&&["mannequin","classic-mannequin"].includes(baseId))?"Characters: CharAI by riponcm, https://github.com/riponcm/CharAI (CC BY 4.0)":""};
 $("definition").value=JSON.stringify(definition,null,2);
 if(!Array.from($("catalog").options).some(option=>option.value===id)){const option=document.createElement("option");option.value=id;option.textContent=id;$("catalog").append(option)}
 $("catalog").value=id;
 try{
  const response=await fetch("/api/v1/library/charai-characters",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
  const data=await response.json();if(!response.ok)throw Error(data.detail||"Save failed");
  status("Saved "+name+" to the reusable StoryRig character library (v"+data.version+").","success");await loadSaved();
 }catch(error){status("Could not save character: "+error.message,"error")}
});
$("play").addEventListener("click",()=>{
 if(!mount)return;stop();
 try{mount=window.Char.mount($("stage"),{script:scriptFor(),skins:window.CharSkins,width:"100%",height:"380px"});const started=performance.now();
  timer=setInterval(()=>{if(mount)mount.seek(((performance.now()-started)/1000)%(mount.duration||5))},40);
 }catch(error){status(error.message,"error")}
});
$("pause").addEventListener("click",()=>{if(timer)clearInterval(timer);timer=null;if(mount)mount.seek(0)});
async function loadSaved(){
 try{
  const response=await fetch("/api/v1/library/charai-characters");const data=await response.json();
  $("saved").replaceChildren(...data.characters.map(item=>{
   const button=document.createElement("button");button.className="saved-item";button.type="button";
   const name=document.createElement("strong");name.textContent=item.definition.name;
   const meta=document.createElement("small");meta.textContent=item.definition.kind+" · v"+item.version;
   button.append(name,meta);button.addEventListener("click",()=>loadStored(item));return button;
  }));
  $("library-status").textContent=data.count+" saved design(s)";
 }catch(error){$("library-status").textContent="Could not load saved characters: "+error.message}
}
function loadStored(item){
 const d=item.definition;form=d.form;selected=d.id;
 document.querySelectorAll("[data-form]").forEach(button=>button.setAttribute("aria-pressed",String(button.dataset.form===form)));
 fillCatalog();selected=d.id;custom=d.is_modified;customBase=d.base_character;selectedKindOverride=d.kind;
 if(!Array.from($("catalog").options).some(option=>option.value===selected)){const option=document.createElement("option");option.value=selected;option.textContent=selected;$("catalog").append(option)}
 $("catalog").value=selected;$("display-name").value=d.name;$("design-id").value=d.id;$("prompt").value=d.prompt;$("definition").value=JSON.stringify(d.definition,null,2);
 if(d.form==="skin"&&d.definition)skins[selected]=d.definition;
 if(d.form==="puppet"&&d.definition&&Object.keys(d.definition).length)puppets[selected]=window.CharQuad.make(d.definition);
 render();status("Loaded saved character "+d.name+".","success");
}
if(!window.Char||!skinNames.length||!puppetNames.length){status("CharAI engine or starter library did not load. Check the vendored static files.","error")}
else{fillCatalog();loadSaved()}
})();
</script>
</body></html>"""


def charai_studio_page() -> HTMLResponse:
    return HTMLResponse(HTML)
