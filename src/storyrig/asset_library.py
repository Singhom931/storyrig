# ruff: noqa: E501

"""Browser-based asset library for StoryRig Creator."""

from fastapi.responses import HTMLResponse

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>StoryRig Asset Library</title>
<style>
:root{color-scheme:dark;font:15px system-ui;color:#edf2fa;background:#0b1018}*{box-sizing:border-box}
body{margin:0}header{height:66px;padding:0 5vw;display:flex;align-items:center;justify-content:space-between;background:#101824;border-bottom:1px solid #293548}
a{color:#9bc5ff;text-decoration:none}main{max-width:1120px;margin:auto;padding:38px 22px 70px}h1{margin:8px 0;font-size:36px}
p,.muted{color:#aebbd0}.layout{display:grid;grid-template-columns:340px 1fr;gap:20px;align-items:start}
.panel{background:#131d2a;border:1px solid #2b3a50;border-radius:14px;padding:18px;margin:16px 0}
label{display:block;color:#b8c6d9;font-size:12px;margin:12px 0 6px}input,button{font:inherit;border-radius:8px;padding:10px;border:1px solid #35465f;background:#0d1520;color:#edf2fa;width:100%}
button{background:#3978c8;border:0;font-weight:700;cursor:pointer;margin-top:14px}button.secondary{background:#25364d}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px}.asset{background:#0e1723;border:1px solid #2b3a50;border-radius:12px;overflow:hidden}
.asset img{width:100%;aspect-ratio:16/10;object-fit:cover;background:#202c3c}.asset div{padding:10px}.asset button{width:auto;padding:6px 9px;margin:8px 0 0;font-size:12px}.asset strong{display:block}.asset small{color:#9aabc2;overflow-wrap:anywhere}
#status{min-height:24px;color:#a9caff}.toolbar{display:flex;gap:10px}.toolbar input{flex:1}.toolbar button{width:auto;margin:0}
@media(max-width:760px){.layout{grid-template-columns:1fr}header{padding:0 18px}main{padding-top:24px}}
</style></head>
<body>
<header><strong>StoryRig <span style="color:#85baff">Assets</span></strong><nav><a href="/create">Creator</a>　<a href="/studio">Studio</a></nav></header>
<main><div class="muted">CREATIVE WORKSPACE / LIBRARY</div><h1>Asset library</h1>
<p>Import character artwork, backgrounds, props, and reference images. Assets are validated, fingerprinted, and available to scene composition through their asset IDs.</p>
<div class="layout">
<section class="panel"><h2>Import an image</h2>
<form id="uploadForm">
<label for="file">Image file (PNG, JPEG, WebP, GIF; max 50 MiB)</label><input id="file" type="file" accept="image/png,image/jpeg,image/webp,image/gif" required>
<label for="name">Asset name</label><input id="name" maxlength="160" required placeholder="Forest at dusk">
<label for="assetId">Asset ID (optional)</label><input id="assetId" maxlength="80" placeholder="forest_dusk">
<label for="tags">Tags (comma separated)</label><input id="tags" placeholder="background, forest, night">
<label for="creator">Creator / source</label><input id="creator" placeholder="Your name or source">
<label for="license">License name</label><input id="license" required value="User-provided">
<label for="attribution">Attribution / notes</label><input id="attribution" placeholder="Optional attribution">
<button id="uploadButton" type="submit">Import asset</button>
</form>
<hr style="border:0;border-top:1px solid #304158;margin:22px 0">
<h2>Generate with AI</h2>
<p class="muted">Create a new image and add it directly to this library. Requires image-provider configuration.</p>
<form id="generateForm">
<label for="imagePrompt">Describe the image</label><textarea id="imagePrompt" rows="5" maxlength="4000" required placeholder="A hand-painted fantasy forest village at blue hour, wide establishing shot…"></textarea>
<label for="generatedName">Asset name (optional)</label><input id="generatedName" maxlength="160" placeholder="Forest village">
<label for="generatedTags">Tags (comma separated)</label><input id="generatedTags" placeholder="background, fantasy, village">
<button id="generateButton" type="submit">Generate image</button>
</form>
<p id="status" role="status" aria-live="polite"></p></section>
<section><div class="toolbar"><input id="search" placeholder="Search assets by name or ID"><button id="refresh" class="secondary" type="button">Refresh</button></div>
<div id="count" class="muted" style="margin:12px 0"></div><div id="assets" class="grid"></div></section>
</div></main>
<script>
const $=id=>document.getElementById(id);
const status=$('status');
function showStatus(message,error=false){status.textContent=message;status.style.color=error?'#ff9b9b':'#a9caff'}
async function loadAssets(){
 const q=$('search').value.trim();const url='/api/v1/assets'+(q?'?q='+encodeURIComponent(q):'');
 $('assets').replaceChildren();$('count').textContent='Loading…';
 try{
  const response=await fetch(url);if(!response.ok)throw new Error('Library request failed ('+response.status+')');
  const data=await response.json();$('count').textContent=data.count+' asset(s)';
  for(const asset of data.assets){
   const card=document.createElement('article');card.className='asset';
   const img=document.createElement('img');img.loading='lazy';img.alt=asset.name;img.src='/api/v1/assets/'+encodeURIComponent(asset.id)+'/thumbnail';
   const body=document.createElement('div');const title=document.createElement('strong');title.textContent=asset.name;
   const id=document.createElement('small');id.textContent=asset.id+' · '+asset.width+'×'+asset.height;
   const tags=document.createElement('small');tags.textContent=(asset.tags||[]).join(', ');
   const link=document.createElement('a');link.href='/api/v1/assets/'+encodeURIComponent(asset.id)+'/file';link.textContent='Open original';link.target='_blank';link.rel='noopener';
   const copy=document.createElement('button');copy.type='button';copy.className='secondary';copy.textContent='Copy asset ID';copy.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(asset.id);showStatus('Copied asset ID: '+asset.id)}catch(error){showStatus('Clipboard unavailable; asset ID: '+asset.id,true)}});
   const attach=document.createElement('div');attach.style.cssText='display:grid;gap:7px;margin-top:12px;padding-top:10px;border-top:1px solid #304158';
   const attachLabel=document.createElement('small');attachLabel.textContent='Use as scene background';
   const storyInput=document.createElement('input');storyInput.placeholder='Story / project ID';storyInput.maxLength=64;storyInput.setAttribute('aria-label','Story ID for '+asset.name);
   const sceneInput=document.createElement('input');sceneInput.placeholder='Scene ID';sceneInput.maxLength=64;sceneInput.setAttribute('aria-label','Scene ID for '+asset.name);
   const attachButton=document.createElement('button');attachButton.type='button';attachButton.textContent='Attach to scene';
   attachButton.addEventListener('click',async()=>{
    const storyId=storyInput.value.trim(),sceneId=sceneInput.value.trim();
    if(!storyId||!sceneId){showStatus('Enter both a story ID and scene ID.',true);return}
    attachButton.disabled=true;attachButton.textContent='Attaching…';
    try{
     const currentResponse=await fetch('/api/v1/director/projects/'+encodeURIComponent(storyId)+'/scenes');
     const current=await currentResponse.json();
     if(!currentResponse.ok)throw new Error(typeof current.detail==='string'?current.detail:'Could not load scene composition.');
     const response=await fetch('/api/v1/director/projects/'+encodeURIComponent(storyId)+'/scenes/'+encodeURIComponent(sceneId)+'/assets/background',{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
       asset_id:asset.id,expected_version:current.version,updated_by:'asset-library'
      })
     });
     const data=await response.json();
     if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail||data));
     showStatus('Attached '+asset.name+' to '+sceneId+'. Scene composition version '+data.version+'.');
    }catch(error){showStatus(error.message,true)}
    finally{attachButton.disabled=false;attachButton.textContent='Attach to scene'}
   });
   attach.append(attachLabel,storyInput,sceneInput,attachButton);
   body.append(title,id,document.createElement('br'),tags,document.createElement('br'),link,document.createElement('br'),copy,attach);card.append(img,body);$('assets').append(card);
  }
 }catch(error){$('count').textContent='Could not load assets';showStatus(error.message,true)}
}
$('uploadForm').addEventListener('submit',async event=>{
 event.preventDefault();const file=$('file').files[0];if(!file)return;
 const button=$('uploadButton');button.disabled=true;button.textContent='Importing…';showStatus('Validating and importing image…');
 const form=new FormData();form.append('file',file);form.append('name',$('name').value);
 form.append('tags',$('tags').value);if($('assetId').value.trim())form.append('asset_id',$('assetId').value.trim());
 form.append('provenance',JSON.stringify({source_kind:'user_upload',creator:$('creator').value||null,notes:'Imported through StoryRig Asset Library'}));
 form.append('license',JSON.stringify({license_name:$('license').value,attribution:$('attribution').value}));
 try{const response=await fetch('/api/v1/assets',{method:'POST',body:form});const data=await response.json();
  if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail||data));
  showStatus('Imported '+data.name+' ('+data.id+').');$('uploadForm').reset();$('license').value='User-provided';await loadAssets();
 }catch(error){showStatus(error.message,true)}finally{button.disabled=false;button.textContent='Import asset'}
});
$('generateForm').addEventListener('submit',async event=>{
 event.preventDefault();const button=$('generateButton');button.disabled=true;button.textContent='Generating…';
 showStatus('Sending image prompt to the configured provider. This can take a few minutes; do not resubmit while it runs.');
 try{
  const response=await fetch('/api/v1/ai/images/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
   prompt:$('imagePrompt').value,name:$('generatedName').value||null,
   tags:$('generatedTags').value.split(',').map(tag=>tag.trim()).filter(Boolean)
  })});
  const data=await response.json();
  if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:JSON.stringify(data.detail||data));
  showStatus('Generated and saved '+data.name+' ('+data.id+').');$('generateForm').reset();await loadAssets();
 }catch(error){showStatus(error.message,true)}finally{button.disabled=false;button.textContent='Generate image'}
});
$('refresh').addEventListener('click',loadAssets);
let searchTimer; $('search').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(loadAssets,220)});
loadAssets();
</script></body></html>"""


def asset_library_page() -> HTMLResponse:
    """Serve the browser asset-library workspace."""
    return HTMLResponse(HTML)
