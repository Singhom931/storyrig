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
textarea{min-height:420px;font:12px/1.5 ui-monospace,monospace;resize:vertical}#sceneJson{min-height:340px}#scenePreview{min-height:260px;background:#111a27;border:1px dashed #43546c;border-radius:8px;padding:10px;display:grid;place-items:center;overflow:auto}#scenePreview img{max-width:100%;height:auto;max-height:620px;object-fit:contain}#sceneStage{position:relative;width:100%;aspect-ratio:16/9;max-height:620px;background:#111a27;border:1px solid #43546c;border-radius:8px;overflow:hidden;touch-action:none}.camera-overview{margin-top:10px;padding:10px 12px;border:1px solid #43546c;border-radius:8px;background:#111a27}.camera-overview-header{display:flex;justify-content:space-between;gap:12px;align-items:center;margin-bottom:6px}.camera-overview svg{display:block;width:100%;height:150px}.camera-overview .camera-world{fill:#26394b;stroke:#64758a;stroke-width:2}.camera-overview .camera-actor{fill:#91baff;stroke:#eaf0f8;stroke-width:2}.camera-overview .camera-prop{fill:#e28b37;stroke:#ffd19a;stroke-width:1.5}.camera-overview .camera-viewport{fill:#ffd40018;stroke:#ffd400;stroke-width:4;vector-effect:non-scaling-stroke}.camera-overview .camera-label{fill:#eaf0f8;font-size:14px;paint-order:stroke;stroke:#10151d;stroke-width:3px;stroke-linejoin:round}#sceneStage img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;pointer-events:none}#sceneStage .handle{position:absolute;transform:translate(-50%,-50%);min-width:30px;padding:5px 8px;border:2px solid #91baff;border-radius:999px;background:#172b42;color:#fff;font-size:11px;white-space:nowrap;touch-action:none;cursor:grab;box-shadow:0 2px 8px #0008}#sceneStage .handle.selected{background:#315b85;border-color:#d6e8ff;box-shadow:0 0 0 3px #91baff55}#sceneStage .handle:active{cursor:grabbing}#sceneStage .ik-handle{position:absolute;z-index:5;width:18px;height:18px;padding:0;border:2px solid #fff;border-radius:50%;background:#e28b37;transform:translate(-50%,-50%);cursor:crosshair;touch-action:none;box-shadow:0 1px 7px #0009}#sceneStage .ik-handle.selected{background:#e34f65;box-shadow:0 0 0 4px #e34f6555}.prop-handle{position:absolute;transform:translate(-50%,-50%);min-width:30px;padding:5px 8px;border:2px solid #e28b37;border-radius:5px;background:#593719;color:#fff;font-size:11px;white-space:nowrap;touch-action:none;cursor:grab;z-index:5;box-shadow:0 2px 8px #0008}.prop-handle.selected{background:#925421;border-color:#ffe0b8;box-shadow:0 0 0 3px #e28b3766}.prop-handle:active{cursor:grabbing}.environment-handle{position:absolute;transform:translate(-50%,-50%);min-width:28px;padding:5px 8px;border:2px solid #f5c16c;border-radius:6px;background:#5b3e18;color:#fff;font-size:11px;white-space:nowrap;touch-action:none;cursor:move;z-index:4;box-shadow:0 2px 8px #0008}.environment-handle.selected{background:#8a5a20;border-color:#fff0c7;box-shadow:0 0 0 3px #f5c16c66}.environment-resize-handle{position:absolute;z-index:6;width:16px;height:16px;min-width:16px;padding:0;border:2px solid #fff;border-radius:3px;background:#2d9b85;transform:translate(-50%,-50%);cursor:nwse-resize;touch-action:none;box-shadow:0 1px 7px #0009}.environment-editor{display:grid;grid-template-columns:2fr 2fr 1fr 1fr;gap:8px;align-items:end}.environment-editor label{display:grid;gap:5px;color:#a9b6c8;font-size:12px}.environment-editor .wide{grid-column:span 2}.rig-controls{grid-template-columns:2fr 1fr 2fr}.scene-controls{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:8px;align-items:end}.scene-controls label{display:grid;gap:5px;color:#a9b6c8;font-size:12px}h1{font-size:24px;margin:0}h2{font-size:15px;margin:0 0 10px}.muted{color:#a9b6c8}
.revision{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #344154}
.timeline-visual{display:grid;gap:8px;margin:12px 0}.timeline-ruler,.timeline-track{position:relative;min-height:34px;border:1px solid #344154;border-radius:6px;background:repeating-linear-gradient(90deg,#111a27 0,#111a27 calc(10% - 1px),#344154 10%)}.timeline-ruler{height:25px;min-height:25px}.timeline-track{height:38px}.timeline-track-label{font-size:11px;color:#a9b6c8;margin-bottom:3px}.timeline-marker{position:absolute;top:7px;transform:translateX(-50%);width:13px;height:22px;padding:0;border:1px solid #d6e8ff;border-radius:4px;background:#91baff;touch-action:none;cursor:ew-resize}.timeline-marker.event{background:#e28b37;border-color:#ffd19a;width:9px}.timeline-marker.selected{outline:3px solid #fff;z-index:2}.timeline-transition{position:absolute;top:10px;height:14px;min-width:3px;border:1px solid #ffd19a;border-radius:4px;background:#9b6330aa;pointer-events:none}.timeline-empty{padding:12px;border:1px dashed #43546c;border-radius:6px;color:#a9b6c8}.dialogue-lane{display:grid;grid-template-columns:110px 1fr;gap:8px;align-items:center}.dialogue-lane-label{font-size:11px;color:#a9b6c8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.dialogue-lane-track{position:relative;height:34px;min-width:0;border:1px solid #344154;border-radius:5px;background:repeating-linear-gradient(90deg,#111a27 0,#111a27 calc(10% - 1px),#344154 10%)}.dialogue-clip{position:absolute;top:4px;height:24px;min-width:2px;padding:2px 5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:11px;border:1px solid #91baff;background:#315b85;border-radius:4px}.dialogue-clip.selected{outline:2px solid #fff;z-index:2}.dialogue-ruler{display:flex;justify-content:space-between;color:#a9b6c8;font-size:10px;padding-left:118px}.story-frame-preview{display:grid;grid-template-columns:minmax(0,1fr);gap:8px;margin:12px 0}.story-frame-viewport{display:grid;place-items:center;width:100%;aspect-ratio:16/9;max-height:650px;overflow:hidden;border:1px solid #43546c;border-radius:8px;background:#080d14}.story-frame-viewport img{display:block;width:100%;height:100%;object-fit:contain}.story-frame-placeholder{color:#a9b6c8;padding:28px;text-align:center}.story-timeline-tracks{display:grid;gap:8px;overflow-x:auto}.story-timeline-ruler,.story-timeline-lane{position:relative;min-width:480px;height:34px;border:1px solid #344154;border-radius:5px;background:repeating-linear-gradient(90deg,#111a27 0,#111a27 calc(10% - 1px),#344154 10%)}.story-timeline-ruler{height:22px;min-height:22px}.story-timeline-row{display:grid;grid-template-columns:112px minmax(0,1fr);gap:8px;align-items:center}.story-timeline-label{font-size:11px;color:#a9b6c8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.story-timeline-clip{position:absolute;top:5px;height:22px;min-width:3px;padding:1px 4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:10px;border:1px solid #91baff;background:#315b85;border-radius:4px;cursor:pointer}.story-timeline-clip.scene{background:#3a5366;border-color:#9db6ca}.story-timeline-clip.audio{background:#73512c;border-color:#ffd19a}.story-timeline-clip.event{background:#7c3f52;border-color:#ff9eb3}.story-timeline-playhead{position:absolute;top:0;bottom:0;width:2px;background:#ff6b6b;z-index:3;pointer-events:none}
#notice{padding:10px;background:#22344b;border-radius:7px;white-space:pre-wrap}.audio-track-row{display:flex;gap:8px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:8px;border:1px solid #344154;border-radius:7px}.audio-track-row.selected{border-color:#91baff;background:#22344b}.audio-track-actions{display:flex;gap:6px}.error{color:#ffaaaa}.good{color:#8ce0ac}
.empty{text-align:center;padding:70px;color:#a9b6c8}[hidden]{display:none!important}
@media(max-width:850px){.layout{grid-template-columns:1fr}aside{border:0;border-bottom:1px solid #344154}.projects{max-height:220px}.editors{grid-template-columns:1fr}textarea{min-height:280px}}
.skip-link{position:absolute;left:12px;top:-60px;z-index:1000;padding:10px 14px;border-radius:7px;background:#eaf0f8;color:#10151d;font-weight:700}
.skip-link:focus{top:12px}
:focus-visible{outline:3px solid #91baff;outline-offset:3px}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
</style>
<a class="skip-link" href="#main-content">Skip to main content</a>
<header><b>StoryRig / Studio</b><span class="muted">Story director workspace · <a href="/create" style="color:#91baff;text-decoration:none">Open Creator ↗</a> · <a href="/character-designer" style="color:#91baff;text-decoration:none">Character Studio ↗</a></span></header>
<div class="layout"><aside class="stack"><h2>Projects</h2><input id="q" aria-label="Search story ID or title" placeholder="Search story ID or title"><select id="status" aria-label="Filter projects by approval status"><option value="">All statuses</option><option>pending_approval</option><option>approved</option></select>
<div class="row"><button id="refresh">Refresh</button><button id="prev" aria-label="Previous projects">←</button><button id="next" aria-label="Next projects">→</button></div><div id="count" class="muted"></div><div id="list" class="projects"></div>
<div class="panel"><h2>Import package</h2><input id="file" type="file" aria-label="Import StoryRig JSON package" accept="application/json"><button id="import">Import JSON</button></div></aside>
<main id="main-content" tabindex="-1"><div id="empty" class="empty">Choose a project or import a StoryRig JSON package.</div><section id="work" hidden>
<div class="row" style="justify-content:space-between"><div><h1 id="title"></h1><div id="meta" class="muted"></div></div><button id="export">Export JSON</button></div>
<div class="toolbar"><button id="save">Save new version</button><button id="branch">Branch</button><button id="history">Refresh history</button><button id="approve">Approve</button></div>
<div id="notice" role="status" aria-live="polite">Ready.</div>
<div class="panel stack revision-prompt" id="directorRevisionPanel">
<div class="row" style="justify-content:space-between"><div><h2>Director revision prompt</h2><div class="muted">Describe one or several changes to this existing production. StoryRig will inspect the saved project context and propose a targeted change plan.</div></div><span id="revisionContextVersion" class="muted">No project loaded</span></div>
<label for="directorRevisionPrompt">What would you like to change?</label>
<textarea id="directorRevisionPrompt" rows="4" maxlength="10000" style="min-height:110px;font:14px/1.5 system-ui" placeholder="Example: Make scene 2 darker and foggier, rewrite the conversation in scene 3, and add a lantern beside the entrance. Keep all other scenes and character designs unchanged."></textarea>
<div class="toolbar"><button id="directorRevisionPlan" type="button">Analyse request &amp; prepare change plan</button><button id="directorRevisionClear" type="button">Clear</button><span id="directorRevisionStatus" class="muted" aria-live="polite">Planning only — no project data will be changed.</span></div>
<div id="directorRevisionResult" class="panel stack" hidden aria-live="polite"></div>
</div>
<div class="editors"><div class="panel"><h2>Story brief JSON</h2><textarea id="brief" aria-label="Story brief JSON" spellcheck="false"></textarea></div><div class="panel"><h2>Story draft JSON</h2><textarea id="draft" aria-label="Story draft JSON" spellcheck="false"></textarea></div></div>
<div class="panel"><h2>Revision history</h2><div id="revisions" class="muted">Loading…</div></div>

</section><section id="dialogueLab" class="panel stack"><div class="row" style="justify-content:space-between"><div><h2>Dialogue & voice studio</h2><div class="muted">Author timed lines, assign installed voices, synthesize speech, and audition saved audio.</div></div><div class="toolbar"><button id="dialogueLoad">Reload dialogue</button><button id="dialogueHistoryRefresh">Refresh dialogue history</button></div></div><div class="scene-controls"><label>Track duration (seconds)<input id="dialogueDuration" type="number" min="0.1" max="3600" step="0.1" value="60"></label><label>Dialogue version<span id="dialogueVersion" class="muted">Not loaded</span></label><label>Voice catalog<span id="dialogueVoiceStatus" class="muted">Loading installed voices…</span></label></div><div class="toolbar"><button id="dialogueNewCue">New cue</button><button id="dialogueSave">Save dialogue track</button><span id="dialogueStatus" class="muted" aria-live="polite">Select a project to edit dialogue.</span></div><div class="scene-controls"><label>Cue ID<input id="dialogueCueId" maxlength="64" placeholder="line-1"></label><label>Speaker ID<input id="dialogueSpeakerId" maxlength="64" placeholder="maya"></label><label>Start (seconds)<input id="dialogueCueStart" type="number" min="0" step="0.05" value="0"></label><label>End (seconds)<input id="dialogueCueEnd" type="number" min="0.05" step="0.05" value="3"></label></div><div class="scene-controls"><label>Cue voice override<input id="dialogueVoiceId" list="dialogueVoiceOptions" maxlength="128" placeholder="None — use speaker preset"><datalist id="dialogueVoiceOptions"></datalist></label><label>Speaking rate<input id="dialogueSpeakingRate" type="number" min="0.5" max="2" step="0.05" value="1"></label><label>Line text<textarea id="dialogueCueText" rows="3" style="min-height:80px" maxlength="5000" placeholder="Enter the spoken line…"></textarea></label></div><div class="panel stack"><h3>Speaker voice presets</h3><div class="scene-controls"><label>Default voice<input id="dialoguePresetVoiceId" list="dialogueVoiceOptions" maxlength="128" placeholder="Choose a default voice"></label><label>Default speaking rate<input id="dialoguePresetRate" type="number" min="0.5" max="2" step="0.05" value="1"></label><button id="dialoguePresetSave" type="button">Save speaker preset</button></div><div id="dialogueSpeakerPresets" class="muted" aria-live="polite">No speaker presets saved.</div><span id="dialoguePresetStatus" class="muted">Leave cue overrides blank to inherit the speaker preset; set a voice or rate only for a one-off override.</span></div><div class="toolbar"><button id="dialogueCueApply">Add / update cue</button><button id="dialogueCueDelete" disabled>Delete selected cue</button><button id="dialogueSynthesize" disabled>Synthesize selected cue</button><button id="dialogueBatchSynthesize" disabled>Synthesize missing cues</button><button id="dialogueVoiceAudition" type="button">Audition selected voice</button><button id="dialoguePreview" disabled>Preview saved audio</button></div><div id="dialogueCues" class="stack muted" aria-live="polite">No dialogue cues loaded.</div><div id="dialogueTimeline" class="timeline-visual" aria-label="Dialogue cue timeline"><div class="timeline-empty">Load a project to view dialogue timing.</div></div><audio id="dialogueAudio" controls preload="none" style="width:100%;margin-top:10px" hidden></audio><div class="panel"><h3>Dialogue revision history</h3><div id="dialogueHistory" class="muted" aria-live="polite">Save a dialogue track to start its revision history.</div></div><div class="panel"><h3>Background synthesis jobs</h3><div id="dialogueJobs" class="muted" aria-live="polite">No synthesis jobs loaded.</div></div></section><section id="unifiedStoryTimeline" class="panel stack"><div class="row" style="justify-content:space-between"><div><h2>Full-story timeline</h2><div class="muted">One story-time ruler for scene boundaries, authored dialogue, animation clips, and production audio.</div></div><div class="toolbar"><button id="storyTimelineReload" type="button">Refresh story timeline</button><span id="storyTimelineStatus" class="muted">Select a project to load its tracks.</span></div></div><div class="scene-controls"><label>Story playhead (seconds)<input id="storyTimelineTime" type="range" min="0" max="1" step="0.01" value="0" disabled></label><strong id="storyTimelineTimeLabel">0.00s / 0.00s</strong><span id="storyTimelineSceneLabel" class="muted">No scene selected</span><button id="storyTimelinePlay" type="button" disabled>Play story</button><button id="storyTimelinePause" type="button" disabled>Pause</button></div><section class="story-frame-preview" aria-label="Real-time story frame preview">
<div class="row" style="justify-content:space-between"><h3>Video preview</h3><span class="muted">Rendered from the current story playhead · procedural preview</span></div>
<div id="storyFramePreview" class="story-frame-viewport" role="img" aria-label="Current animated story frame"><div class="story-frame-placeholder">Select a project and scrub or play the timeline to render its first frame.</div></div>
</section><div id="storyTimelineTracks" class="story-timeline-tracks" aria-label="Unified full-story timeline tracks"><div class="timeline-empty">Load a project to inspect its full-story timeline.</div></div><div class="muted">Play renders the animated scene preview and synchronizes generated dialogue and production-audio clips against the global story clock. This is an in-browser preview; it does not save edits, create an MP4, or change approval state.</div></section><section id="sceneLab" class="panel"><div class="row" style="justify-content:space-between"><div><h2>Scene composition preview</h2><div class="muted">Choose a story scene, edit its independent composition, and preview it before saving.</div></div><button id="sceneReset">Reset selected scene</button></div><div class="scene-controls"><label>Project scene<select id="projectSceneSelect" aria-label="Project scene"><option value="">Choose a project first</option></select></label><span id="projectSceneStatus" class="muted">No project scene selected</span></div><div class="panel stack" id="environmentEditor"><div class="row" style="justify-content:space-between"><h3>Environment image layers</h3><span class="muted">Drag an image marker on the stage or edit exact values.</span></div><div class="environment-editor"><label>Selected image layer<select id="environmentLayerSelect"><option value="">No image layers</option></select></label><label>Add from Asset Library<select id="environmentAssetSelect"><option value="">Loading assets…</option></select></label><button id="environmentAssetReload" type="button">Reload assets</button><button id="environmentLayerAdd" type="button">Add image layer</button></div><div class="environment-editor"><label>Position X<input id="environmentX" type="number" step="1" value="0"></label><label>Position Y<input id="environmentY" type="number" step="1" value="0"></label><label>Width<input id="environmentWidth" type="number" min="1" step="1" value="1280"></label><label>Height<input id="environmentHeight" type="number" min="1" step="1" value="720"></label><label>Layer Z<input id="environmentZ" type="number" step="1" value="-100"></label><label>Opacity<input id="environmentOpacity" type="number" min="0" max="1" step="0.05" value="1"></label><label>Parallax<input id="environmentParallax" type="number" min="0" max="2" step="0.05" value="1"></label><div class="row"><button id="environmentLayerApply" type="button">Apply layer changes</button><button id="environmentLayerDelete" type="button">Remove layer</button></div></div><div id="environmentLayerStatus" class="muted" aria-live="polite">No image layer selected.</div></div><div class="panel stack" id="environmentShapeEditor"><div class="row" style="justify-content:space-between"><h3>Environment shapes</h3><span class="muted">Add and edit vector shapes in the scene.</span></div><div class="environment-editor"><label>Shape<select id="environmentShapeSelect"><option value="">No shapes</option></select></label><label>New shape type<select id="environmentShapeType"><option value="rect">Rectangle</option><option value="ellipse">Ellipse</option></select></label><button id="environmentShapeAdd" type="button">Add shape</button><button id="environmentShapeDelete" type="button">Remove shape</button></div><div class="environment-editor"><label>X<input id="environmentShapeX" type="number" step="1" value="100"></label><label>Y<input id="environmentShapeY" type="number" step="1" value="100"></label><label>Width / radius X<input id="environmentShapeWidth" type="number" min="1" step="1" value="240"></label><label>Height / radius Y<input id="environmentShapeHeight" type="number" min="1" step="1" value="120"></label><label>Fill<input id="environmentShapeFill" type="color" value="#4F83CC"></label><label>Stroke<input id="environmentShapeStroke" type="color" value="#FFFFFF"></label><label>Stroke width<input id="environmentShapeStrokeWidth" type="number" min="0" max="100" step="1" value="2"></label><button id="environmentShapeApply" type="button">Apply shape changes</button></div><div id="environmentShapeStatus" class="muted" aria-live="polite">No environment shape selected.</div></div><div class="panel stack" id="environmentStackEditor"><div class="row" style="justify-content:space-between"><h3>Environment layer order</h3><span class="muted">Choose a layer and move it forward or backward in the scene.</span></div><div class="environment-editor"><label>Selected environment layer<select id="environmentStackSelect"><option value="">No environment layers</option></select></label><button id="environmentStackForward" type="button" disabled>Move forward ↑</button><button id="environmentStackBackward" type="button" disabled>Move backward ↓</button><span id="environmentStackStatus" class="muted" aria-live="polite">No environment layers.</span></div></div><div class="panel stack" id="loosePropEditor"><div class="row" style="justify-content:space-between"><h3>Loose prop inspector</h3><span class="muted">Select a prop marker or choose it here to edit exact placement and depth.</span></div><div class="environment-editor"><label>Selected prop<select id="loosePropSelect"><option value="">No loose props</option></select></label><label>Position X<input id="loosePropX" type="number" step="1" value="0"></label><label>Position Y<input id="loosePropY" type="number" step="1" value="0"></label><label>Layer Z<input id="loosePropZ" type="number" step="1" value="0"></label><button id="loosePropApply" type="button" disabled>Apply prop changes</button></div><div class="environment-editor"><button id="loosePropForward" type="button" disabled>Move forward ↑</button><button id="loosePropBackward" type="button" disabled>Move backward ↓</button><span id="loosePropStatus" class="muted" aria-live="polite">Select a loose prop to edit it.</span></div><div class="environment-editor">
<label>Search reusable props<input id="loosePropLibrarySearch" type="search" placeholder="Search saved props"></label>
<button id="loosePropLibrarySearchButton" type="button">Search</button>
<span id="loosePropLibraryCount" class="muted">Loading saved props…</span>
</div><div class="environment-editor">
<label>Saved prop design<select id="loosePropLibraryChoice"><option value="">Choose a saved prop…</option></select></label>
<button id="loosePropLibraryApply" type="button" disabled>Apply saved design</button>
<button id="loosePropLibrarySave" type="button" disabled>Save selected prop as reusable</button>
</div><div id="loosePropLibraryStatus" class="muted" aria-live="polite">Loading reusable props…</div></div><div class="scene-controls"><label>Selected character<select id="sceneCharacterSelect" aria-label="Selected character"></select></label><label>Position X<input id="sceneX" type="number" step="1" aria-label="Character X position"></label><label>Position Y<input id="sceneY" type="number" step="1" aria-label="Character Y position"></label><label>Layer Z<input id="sceneZ" type="number" step="1" aria-label="Character layer order"></label></div><div class="scene-controls rig-controls"><label>Rig segment<select id="sceneSegmentSelect" aria-label="Rig segment"></select></label><label>Angle offset °<input id="sceneAngle" type="number" step="1" min="-360" max="360" aria-label="Selected rig segment angle"></label><span class="muted">Offset from the segment’s default local angle.</span></div><div class="scene-controls rig-controls"><label>IK target<select id="sceneIKSelect" aria-label="Selected IK target"></select></label><label>Target X<input id="sceneIKX" type="number" step="1" aria-label="IK target X coordinate"></label><label>Target Y<input id="sceneIKY" type="number" step="1" aria-label="IK target Y coordinate"></label></div><div class="panel stack" id="environmentAnimationEditor"><h3>Environment animation</h3><div class="muted">Create timeline keyframes for the selected image or vector layer without typing channel names.</div><div class="scene-controls"><label>Environment layer<select id="environmentAnimationLayer"><option value="">No environment layers</option></select></label><label>Property<select id="environmentAnimationProperty"><option value="x">Horizontal offset (X)</option><option value="y">Vertical offset (Y)</option><option value="opacity">Opacity</option><option value="scale">Uniform scale</option></select></label><label>Value<input id="environmentAnimationValue" type="number" step="0.1" value="0"></label><button id="environmentAnimationRecord" type="button">Record environment keyframe</button></div><div id="environmentAnimationStatus" class="muted" aria-live="polite">Select an environment layer to animate.</div></div><div class="panel stack" id="timelineEditor"><h2>Animation timeline</h2><div class="scene-controls"><label>Duration (seconds)<input id="timelineDuration" type="number" min="0.1" max="60" step="0.1" value="3"></label><label>Playhead (seconds)<input id="timelineTime" type="range" min="0" max="3" step="0.05" value="0"></label><span id="timelineTimeLabel" class="muted">0.00s</span></div><div class="scene-controls"><label>Clip start (seconds)<input id="timelineClipStart" type="number" min="0" max="60" step="0.05" value="0"></label><label>Clip speed<input id="timelineClipSpeed" type="number" min="0.125" max="8" step="0.125" value="1"></label><span id="timelineClipStatus" class="muted">Single clip · 1×</span></div><div class="scene-controls"><label>Trim source start (seconds)<input id="timelineTrimStart" type="number" min="0" step="0.05" value="0"></label><label>Trim source end (seconds)<input id="timelineTrimEnd" type="number" min="0" step="0.05" value="0"></label><button id="timelineTrimApply" type="button">Apply trim</button></div><div class="scene-controls"><label>Track<select id="timelineTrack"><option value="angle">Selected segment angle</option><option value="root.x">Character root X offset</option><option value="root.y">Character root Y offset</option><option value="ik.x">Selected IK target X</option><option value="ik.y">Selected IK target Y</option></select></label><label>Key value<input id="timelineValue" type="number" step="1" value="0"></label></div><div class="toolbar"><button id="timelineKeyframe">Record keyframe</button><button id="timelineUpdateKeyframe" disabled>Update selected keyframe</button><button id="timelineUndo" disabled>Undo</button><button id="timelineRedo" disabled>Redo</button><button id="timelinePlay">Play</button><button id="timelineReset">Reset playhead</button><span id="timelineCount" class="muted">0 keyframes</span></div><div class="toolbar"><button id="timelineSave">Save timeline to project</button><button id="timelineLoad">Load project timeline</button><span id="timelineVersion" class="muted">No project timeline loaded</span></div><div class="toolbar"><button id="timelineHistoryRefresh">Refresh timeline history</button><span id="timelineHistoryCount" class="muted">No timeline revisions loaded</span></div><div id="timelineHistory" class="muted" aria-live="polite">Save a timeline to start its revision history.</div><div id="timelineVisual" class="timeline-visual" aria-label="Visual animation timeline"><div class="timeline-empty">Record a keyframe to see it here.</div></div><div id="timelineMultiClipOverview" class="panel stack" aria-live="polite" hidden></div><div id="timelineMultiClipControls" class="panel stack" hidden><h3>Multi-clip editor</h3><div class="scene-controls"><label>Selected clip<select id="timelineMultiClipSelect"></select></label><label>Start (seconds)<input id="timelineMultiClipStart" type="number" min="0" step="0.05"></label><label>Playback speed<input id="timelineMultiClipSpeed" type="number" min="0.125" max="8" step="0.125"></label><label>Blend weight<input id="timelineMultiClipWeight" type="number" min="0" max="1" step="0.05"></label><label>Blend mode<select id="timelineMultiClipMode"><option value="override">Override</option><option value="additive">Additive</option></select></label></div><div class="scene-controls"><label>Trim source start (seconds)<input id="timelineMultiClipTrimStart" type="number" min="0" step="0.05" value="0"></label><label>Trim source end (seconds)<input id="timelineMultiClipTrimEnd" type="number" min="0" step="0.05" value="0"></label><button id="timelineMultiClipTrimApply" type="button">Apply selected clip trim</button></div><div class="scene-controls"><label>Split at source time (seconds)<input id="timelineMultiClipSplitTime" type="number" min="0" step="0.05"></label><button id="timelineMultiClipSplitApply" type="button">Split selected clip</button><span class="muted">Creates two independently editable clips at the selected source time.</span></div><h4>Crossfade authoring</h4><div class="scene-controls"><label>From clip<select id="timelineTransitionFrom"></select></label><label>To clip<select id="timelineTransitionTo"></select></label><label>Transition ID<input id="timelineTransitionId" maxlength="64" value="crossfade-1"></label><label>Start (global seconds)<input id="timelineTransitionStart" type="number" min="0" step="0.05"></label><label>End (global seconds)<input id="timelineTransitionEnd" type="number" min="0" step="0.05"></label></div><div class="toolbar"><button id="timelineTransitionSave" type="button">Create / update crossfade</button><button id="timelineTransitionRemove" type="button" disabled>Remove selected crossfade</button><span id="timelineTransitionStatus" class="muted">Crossfades must fit inside both clips’ overlap.</span></div><label>Existing crossfade<select id="timelineTransitionSelect"><option value="">No crossfade selected</option></select></label><div class="toolbar"><button id="timelineMultiClipApply" type="button">Apply clip changes</button><span id="timelineMultiClipStatus" class="muted">Select a clip to edit its placement.</span></div><h4>Selected clip keyframes</h4><div class="scene-controls"><label>Channel<select id="timelineMultiClipChannel"></select></label><label>New channel name<input id="timelineMultiClipNewChannel" maxlength="160" placeholder="actor.hero.root.x"></label><label>Source time (seconds)<input id="timelineMultiClipKeyTime" type="number" min="0" step="0.05"></label><label>Value<input id="timelineMultiClipKeyValue" type="number" step="0.1"></label></div><div class="toolbar"><button id="timelineMultiClipKeySave" type="button">Add / update keyframe</button><button id="timelineMultiClipKeyDelete" type="button" disabled>Delete selected keyframe</button><span id="timelineMultiClipKeyStatus" class="muted">Choose a channel or add a new one.</span></div><div id="timelineMultiClipKeyframes" class="muted" aria-live="polite">No keyframes in this clip.</div></div><div id="timelineFrames" class="muted" aria-live="polite">No keyframes recorded.</div><div class="scene-controls"><label>Event time (seconds)<input id="timelineEventTime" type="number" min="0" step="0.05" value="0"></label><label>Event name<input id="timelineEventName" maxlength="100" placeholder="dialogue.start"></label><label>Event ID<input id="timelineEventId" maxlength="64" placeholder="event-1"></label></div><div class="toolbar"><button id="timelineAddEvent">Add event marker</button><span id="timelineEventCount" class="muted">0 event markers</span></div><div id="timelineEvents" class="muted" aria-live="polite">No event markers.</div><div class="toolbar"><button id="timelineContactSheet" type="button">Render contact sheet</button><span id="timelineContactSheetStatus" class="muted" aria-live="polite">Review the current scene and timeline at a glance.</span></div><div id="timelineContactSheetResult" class="panel" hidden><img id="timelineContactSheetImage" alt="No contact sheet rendered" style="display:block;max-width:100%;height:auto;margin:auto"></div></div><div class="panel stack" id="productionAudioEditor"><div><h3>Production audio mixer</h3><div class="muted">Add project-relative audio files to the approved full-story export. Dialogue generated in the Dialogue studio is added automatically.</div></div><div class="scene-controls"><label>Audio file (relative to STORYRIG_AUDIO_ROOT)<input id="productionAudioFile" maxlength="240" placeholder="music/theme.mp3"></label><label>Start (story seconds)<input id="productionAudioStart" type="number" min="0" max="86400" step="0.05" value="0"></label><label>Volume (0–2)<input id="productionAudioVolume" type="number" min="0" max="2" step="0.05" value="1"></label><label>Role<select id="productionAudioRole"><option value="effects">Effects</option><option value="music">Music</option><option value="dialogue">Dialogue</option></select></label></div><div class="scene-controls"><label style="display:flex;align-items:center;gap:8px"><input id="productionAudioDucking" type="checkbox" style="width:auto"> Duck this music under dialogue</label><label>Threshold<input id="productionAudioThreshold" type="number" min="0.001" max="1" step="0.01" value="0.05"></label><label>Ratio<input id="productionAudioRatio" type="number" min="1" max="20" step="0.5" value="8"></label><label>Attack (ms)<input id="productionAudioAttack" type="number" min="1" max="2000" step="1" value="20"></label><label>Release (ms)<input id="productionAudioRelease" type="number" min="10" max="10000" step="5" value="250"></label></div><div class="scene-controls"><label>Source in (seconds)<input id="productionAudioTrimStart" type="number" min="0" max="86400" step="0.01" value="0"></label><label>Source out (seconds, optional)<input id="productionAudioTrimEnd" type="number" min="0" max="86400" step="0.01" placeholder="End of file"></label><span class="muted">Drag across the waveform to set source in/out. Original audio remains unchanged.</span></div><div class="scene-controls"><label>Automation time (track seconds)<input id="productionAudioKeyTime" type="number" min="0" max="86400" step="0.05" value="0"></label><label>Automation volume (0–2)<input id="productionAudioKeyValue" type="number" min="0" max="2" step="0.05" value="1"></label><button id="productionAudioKeyAdd" type="button">Add volume keyframe</button></div><div id="productionAudioKeyframes" class="muted" aria-live="polite">No volume automation keyframes.</div><div class="toolbar"><button id="productionAudioSave" type="button">Add audio track</button><button id="productionAudioClear" type="button">Clear editor</button><button id="productionAudioPersist" type="button">Save project mix</button><button id="productionAudioReload" type="button">Reload saved mix</button><span id="productionAudioVersion" class="muted">No saved mix</span><span id="productionAudioCount" class="muted">0 / 16 tracks</span></div><div id="productionAudioList" class="stack muted" aria-live="polite">No custom production audio tracks.</div><div class="toolbar"><button id="productionAudioWaveformLoad" type="button" onclick="loadProductionAudioWaveform()">Load selected track waveform</button><span id="productionAudioWaveformStatus" class="muted" aria-live="polite">Select a saved track to inspect its waveform.</span></div><div id="productionAudioWaveform" role="img" aria-label="Audio waveform preview" class="panel" style="min-height:96px;overflow:hidden"><span class="muted">No waveform loaded.</span></div><div class="toolbar"><button id="productionAudioPreview" type="button" onclick="previewProductionAudioTrack()">Preview selected track</button><audio id="productionAudioPlayer" controls preload="none" style="width:100%"></audio></div><div class="muted">Tracks are included when you submit the production render. Paths must point to existing files beneath STORYRIG_AUDIO_ROOT. The 16-track limit includes generated dialogue audio.</div></div><div class="scene-controls" id="productionOptions"><label style="display:flex;align-items:center;gap:8px"><input id="productionGenerateBackgrounds" type="checkbox" style="width:auto"> Generate missing scene backgrounds with AI</label><label>Maximum generated backgrounds<select id="productionMaxGeneratedImages"><option value="1">1</option><option value="2">2</option><option value="3" selected>3</option><option value="4">4</option><option value="5">5</option><option value="6">6</option><option value="7">7</option><option value="8">8</option><option value="9">9</option><option value="10">10</option></select></label><label style="display:flex;align-items:center;gap:8px"><input id="productionGenerateDialogue" type="checkbox" style="width:auto"> Generate dialogue for silent scenes with AI</label><span class="muted">AI generation is opt-in and may use configured provider credits. Existing scene art, authored dialogue, and manual audio remain protected.</span></div><div class="toolbar"><button id="scenePreviewButton">Render scene preview</button><button id="sceneCompositionSave">Save project scenes</button><button id="sceneCompositionLoad">Reload saved scenes</button><label>Scene templates<select id="sceneAssetPolicy"><option value="mixed" selected>Reuse saved, otherwise compose</option><option value="saved_only">Saved templates only</option><option value="generate_new" disabled>Generate new (provider not configured)</option></select></label><label>Character designs<select id="characterAssetPolicy"><option value="mixed" selected>Reuse saved, otherwise default</option><option value="saved_only">Saved designs only</option><option value="generate_new" disabled>Generate new (provider not configured)</option></select></label><button id="sceneAutoCompose">Auto-compose missing scenes</button><button id="productionPrepare">Prepare production automatically</button><button id="productionRetry" type="button" hidden>Retry failed production</button><label>Export quality<select id="productionQuality"><option value="standard" selected>Standard · 720p / 24 fps</option><option value="high">High · 1080p / 30 fps</option></select></label><button id="productionRender">Render production MP4</button><button id="productionCancel" disabled>Cancel render</button><span id="sceneCompositionVersion" class="muted">No project scenes loaded</span><span class="muted">Drag a character marker on the stage, or enter exact coordinates.</span></div><div id="productionStatus" class="muted" aria-live="polite"></div><section id="productionDiagnostics" class="panel stack" aria-live="polite" hidden></section><div id="sceneStage" role="group" aria-label="Interactive scene stage"><span class="muted">Load a starter scene to begin.</span></div><div id="cameraOverview" class="camera-overview" aria-label="Scene world overview and camera viewport"><div class="camera-overview-header"><b>Camera viewport</b><span id="cameraOverviewStatus" class="muted">Load a scene to inspect framing.</span></div><svg id="cameraOverviewSvg" viewBox="0 0 1280 720" role="img" aria-label="Scene overview showing character positions and the yellow camera viewport"><rect class="camera-world" x="0" y="0" width="1280" height="720"/></svg></div><details class="panel"><summary>Advanced scene JSON</summary><textarea id="sceneJson" spellcheck="false" aria-label="Scene composition JSON"></textarea></details></section></main></div>
<script>
(()=>{const $=id=>document.getElementById(id),api='/api/v1/director/projects',s={p:null,offset:0,limit:30,count:0,busy:false};
const say=(m,k='')=>{$('notice').textContent=m;$('notice').className=k};
let failedProductionWorkflowId=null;
function setProductionRetry(workflowId){failedProductionWorkflowId=workflowId||null;$('productionRetry').hidden=!failedProductionWorkflowId;$('productionRetry').disabled=false;}
async function call(url,opt={}){const r=await fetch(url,{...opt,headers:{'Content-Type':'application/json',...(opt.headers||{})}}),t=await r.text();let d={};try{d=t?JSON.parse(t):{}}catch{d={detail:t}}if(!r.ok){const error=new Error(typeof d.detail==='string'?d.detail:JSON.stringify(d.detail||d));error.status=r.status;error.response=d;throw error}return d}
async function list(){if(s.busy)return;s.busy=true;try{const p=new URLSearchParams({limit:s.limit,offset:s.offset});if($('q').value.trim())p.set('q',$('q').value.trim());if($('status').value)p.set('status',$('status').value);const d=await call(api+'?'+p);s.count=d.count;$('count').textContent=d.count+' matching · '+(d.count? s.offset+1:0)+'–'+Math.min(s.offset+d.projects.length,d.count);$('list').replaceChildren(...d.projects.map(x=>{const b=document.createElement('button');b.className='project'+(s.p?.story_id===x.story_id?' active':'');const n=document.createElement('b'),m=document.createElement('small');n.textContent=x.brief.title;m.textContent=x.story_id+' · v'+x.version+' · '+x.status;b.append(n,m);b.addEventListener('click',()=>open(x.story_id));return b}))}catch(e){say(e.message,'error')}finally{s.busy=false}}
function render(){const p=s.p;$('revisionContextVersion').textContent='Context: project v'+p.version;$('empty').hidden=true;$('work').hidden=false;$('title').textContent=p.brief.title;$('meta').textContent=p.story_id+' · v'+p.version+' · '+p.status+' · '+p.updated_at;$('brief').value=JSON.stringify(p.brief,null,2);$('draft').value=JSON.stringify(p.draft,null,2);$('save').disabled=false;$('approve').disabled=p.status==='approved';$('timelineSave').disabled=false;$('productionRender').disabled=!Object.keys(savedSceneRequests).length;$('productionPrepare').disabled=p.status==='approved';$('sceneCompositionSave').disabled=false;$('sceneAutoCompose').disabled=false;$('approve').textContent=p.status==='approved'?'Approved':'Approve'}
async function open(id){clearTimelineContactSheet();try{s.p=(await call(api+'/'+encodeURIComponent(id))).project;render();await history();await loadProjectTimeline(false);await loadTimelineHistory(false);await loadProjectSceneCompositions(false);await loadEnvironmentAssets();await loadProductionAudioMix(false);await loadDialogueTrack(false);await loadStoryTimeline(false);await refreshProductionWorkflowStatus();await list();if(s.p.status==='approved')watchAutonomousProduction()}catch(e){say(e.message,'error')}}
async function history(){if(!s.p)return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/revisions');$('revisions').replaceChildren(...d.revisions.map(r=>{const line=document.createElement('div');line.className='revision';const label=document.createElement('span');label.textContent='v'+r.version+' · '+r.status+' · '+r.created_at;line.append(label);if(r.version!==s.p.version){const b=document.createElement('button');b.textContent='Restore';b.setAttribute('aria-label','Restore story revision '+r.version);b.onclick=()=>restore(r.version);line.append(b)}return line}))}catch(e){say(e.message,'error')}}
async function planDirectorRevision(){
 if(!s.p){say('Select a project before requesting a revision.','error');return}
 const promptText=$('directorRevisionPrompt').value.trim(),button=$('directorRevisionPlan'),status=$('directorRevisionStatus'),result=$('directorRevisionResult');
 if(promptText.length<3){status.textContent='Describe the change you want to make.';return}
 button.disabled=true;result.hidden=true;result.replaceChildren();status.textContent='Reading the saved project context and asking the Director to plan targeted changes…';
 try{
  const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/revisions/plan',{method:'POST',body:JSON.stringify({prompt:promptText,expected_project_version:s.p.version})});
  const plan=data.plan;result.replaceChildren();
  const heading=document.createElement('h3');heading.textContent='Proposed change plan';result.append(heading);
  const summary=document.createElement('p');summary.textContent=plan.summary;result.append(summary);
  const meta=document.createElement('div');meta.className='muted';meta.textContent='Based on project v'+data.project_version+' · '+plan.operations.length+' targeted operation(s) · Not applied';result.append(meta);
  const operationList=document.createElement('div');operationList.className='stack';
  for(const operation of plan.operations){
   const item=document.createElement('div');item.className='panel';const title=document.createElement('b');title.textContent=operation.kind+' · '+operation.id;const targets=document.createElement('div');targets.className='muted';targets.textContent='Targets: '+operation.target_ids.join(', ');const instruction=document.createElement('p');instruction.textContent=operation.instruction;const rationale=document.createElement('div');rationale.className='muted';rationale.textContent=operation.rationale;item.append(title,targets,instruction,rationale);if(operation.dependencies.length){const deps=document.createElement('div');deps.className='muted';deps.textContent='Depends on: '+operation.dependencies.join(', ');item.append(deps)}operationList.append(item)
  }
  result.append(operationList);
  const preserveTitle=document.createElement('h3');preserveTitle.textContent='Preserve unchanged';result.append(preserveTitle);
  const preserve=document.createElement('ul');for(const value of plan.preserve){const li=document.createElement('li');li.textContent=value;preserve.append(li)}result.append(preserve);
  if(plan.questions.length){const questionTitle=document.createElement('h3');questionTitle.textContent='Clarification needed';result.append(questionTitle);for(const question of plan.questions){const p=document.createElement('p');p.textContent=question;result.append(p)}}
  const footer=document.createElement('div');footer.className='muted';footer.textContent=plan.requires_clarification?'The Director needs your answer before this change can be planned safely.':'Review the operations above, then approve to dispatch the registered specialists and apply the validated revision.';result.append(footer);
  if(!plan.requires_clarification){
   const apply=document.createElement('button');apply.type='button';apply.textContent='Approve & execute revision';apply.className='primary';
   apply.addEventListener('click',()=>executeDirectorRevision(data,apply,result,status));
   result.append(apply);
  }
  result.hidden=false;status.textContent=plan.requires_clarification?'Clarification required. Nothing was changed.':'Plan ready for approval. Nothing has been changed yet.';
 }catch(error){status.textContent=error.message;result.hidden=true}
 finally{button.disabled=false}
}
async function executeDirectorRevision(planData,button,result,status){
 if(!s.p)return;
 const storyId=s.p.story_id,revisionId=planData.revision_id;
 if(!revisionId||!planData.context_versions){status.textContent='The saved revision is missing its approval context. Generate a new plan.';return}
 if(!confirm('Approve and execute this revision against the current project?'))return;
 button.disabled=true;status.textContent='Recording approval against the saved project versions…';
 const request={expected_project_version:planData.project_version,expected_context_versions:planData.context_versions};
 try{
  await call(api+'/'+encodeURIComponent(storyId)+'/revisions/'+encodeURIComponent(revisionId)+'/approve',{method:'POST',body:JSON.stringify(request)});
  status.textContent='Approved. Dispatching specialist tasks and applying validated changes…';
  const execution=await call(api+'/'+encodeURIComponent(storyId)+'/revisions/'+encodeURIComponent(revisionId)+'/execute',{method:'POST',body:JSON.stringify(request)});
  const report=document.createElement('section');report.className='panel stack';
  const heading=document.createElement('h3');heading.textContent='Revision execution · '+execution.execution_status;report.append(heading);
  const summary=document.createElement('div');summary.className=execution.applied?'good':'muted';summary.textContent=execution.applied?'All revision tasks completed and their changes were applied.':execution.execution_status==='failed'?'Execution did not complete. Review the task errors below.':'Execution is still in progress. Refresh the project or retry the execution to continue.';report.append(summary);
  const tasks=document.createElement('div');tasks.className='stack';
  for(const task of execution.tasks||[]){
   const line=document.createElement('div');line.className='revision';
   const label=document.createElement('span');label.textContent=task.kind+' · '+task.status+' · '+task.attempts+' attempt(s)';
   const detail=document.createElement('span');detail.className=task.status==='succeeded'?'good':'muted';detail.textContent=task.error|| (task.output?JSON.stringify(task.output):'');
   line.append(label,detail);tasks.append(line);
  }
  report.append(tasks);result.append(report);
  if(execution.applied){
   status.textContent='Revision applied successfully.';
   await loadProjectSceneCompositions(false);await loadProjectTimeline(false);await loadDialogueTrack(false);await loadProductionAudioMix(false);await loadStoryTimeline(false);
   say('Director revision '+revisionId+' applied successfully.','good');
  }else{
   status.textContent='Execution '+execution.execution_status+'. See specialist task results above.';
   say('Director revision '+revisionId+' execution '+execution.execution_status+'.','error');
  }
 }catch(error){
  status.textContent='Revision execution failed: '+error.message;
  const failure=document.createElement('div');failure.className='error';failure.textContent=error.message;result.append(failure);
  say('Director revision was not confirmed as applied: '+error.message,'error');
 }finally{button.disabled=false}
}
async function save(){try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id),{method:'PUT',body:JSON.stringify({brief:JSON.parse($('brief').value),draft:JSON.parse($('draft').value),expected_version:s.p.version,updated_by:'studio-editor'})});s.p=d.project;render();await history();await list();say('Saved version '+s.p.version,'good')}catch(e){say(e.message,'error')}}
async function restore(v){if(!confirm('Restore revision '+v+' as a new version?'))return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/restore',{method:'POST',body:JSON.stringify({source_version:v,expected_version:s.p.version,restored_by:'studio-editor'})});s.p=d.project;render();await history();await list();say('Restored as version '+s.p.version,'good')}catch(e){say(e.message,'error')}}
async function branch(){const id=prompt('New story ID:',s.p.story_id+'-branch');if(!id)return;try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/branches',{method:'POST',body:JSON.stringify({new_story_id:id,branched_by:'studio-editor'})});await list();await open(d.project.story_id);say('Created branch '+id,'good')}catch(e){say(e.message,'error')}}
async function approve(){if(!s.p||s.p.status==='approved')return;const storyId=s.p.story_id,button=$('approve');button.disabled=true;try{const d=await call(api+'/'+encodeURIComponent(storyId)+'/approve',{method:'POST',body:JSON.stringify({expected_version:s.p.version,approved_by:'local-studio-user',confirmation:true})});if(s.p?.story_id!==storyId)return;s.p=d.project;render();await history();await loadProjectSceneCompositions(false);await list();say('Approved; '+d.scenes.length+' scenes compiled.','good');watchAutonomousProduction()}catch(e){if(e.status===409&&s.p?.story_id===storyId){try{const latest=await call(api+'/'+encodeURIComponent(storyId));if(s.p?.story_id===storyId){s.p=latest.project;render();await history();await list();say('This project changed in another tab or session. Loaded current version '+s.p.version+'; review the updated draft before approving again.','error')}}catch(refreshError){say(e.message+' Could not refresh the latest project: '+refreshError.message,'error')}}else say(e.message,'error')}finally{button.disabled=false}}
async function exportPkg(){try{const d=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/export'),u=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=u;a.download=s.p.story_id+'.storyrig.json';a.click();URL.revokeObjectURL(u);say('Export ready.','good')}catch(e){say(e.message,'error')}}
async function importPkg(){const f=$('file').files[0];if(!f){say('Choose a JSON file first.','error');return}try{if(f.size>10*1024*1024)throw Error('Package exceeds 10 MiB.');const d=await call(api+'/import',{method:'POST',body:JSON.stringify({package:JSON.parse(await f.text()),imported_by:'studio-import'})});$('file').value='';s.offset=0;await list();await open(d.project.story_id);say('Imported as pending approval.','good')}catch(e){say(e.message,'error')}}
let scenePreviewUrl=null,storyFramePreviewUrl=null,sceneState=null,selectedCharacter=null,dragPointer=null,contactSheetUrl=null,contactSheetRequest=0;
function clearTimelineContactSheet(){contactSheetRequest++;if(contactSheetUrl)URL.revokeObjectURL(contactSheetUrl);contactSheetUrl=null;const image=$('timelineContactSheetImage');image.removeAttribute('src');image.alt='No contact sheet rendered';$('timelineContactSheetResult').hidden=true;$('timelineContactSheetStatus').textContent='Review the current scene and timeline at a glance.';$('timelineContactSheet').disabled=false}
function readScene(){sceneState=JSON.parse($('sceneJson').value);return sceneState}
function writeScene(){$('sceneJson').value=JSON.stringify(sceneState,null,2)}
function selected(){return sceneState?.characters.find(c=>c.definition.id===selectedCharacter)||null}
function selectedLooseProp(){return (sceneState?.loose_props||[]).find(prop=>prop.definition.id===selectedLoosePropId)||null}
function populateLoosePropControls(){
 const props=sceneState?.loose_props||[],select=$('loosePropSelect'),previous=selectedLoosePropId;
 select.replaceChildren(...props.map(prop=>{const option=document.createElement('option');option.value=prop.definition.id;option.textContent=(prop.definition.name||prop.definition.id)+' · '+prop.definition.id;return option}));
 selectedLoosePropId=props.some(prop=>prop.definition.id===previous)?previous:(props[0]?.definition.id||null);select.value=selectedLoosePropId||'';
 const prop=selectedLooseProp(),enabled=Boolean(prop);
 $('loosePropX').value=prop?prop.position.x:0;$('loosePropY').value=prop?prop.position.y:0;$('loosePropZ').value=prop?prop.z_index:0;
 const ordered=props.map((item,index)=>({item,index})).sort((a,b)=>(a.item.z_index-b.item.z_index)||a.index-b.index),index=ordered.findIndex(item=>item.item.definition.id===selectedLoosePropId);
 $('loosePropApply').disabled=!enabled;$('loosePropForward').disabled=!enabled||index<0||index===ordered.length-1;$('loosePropBackward').disabled=!enabled||index<=0;
 $('loosePropStatus').textContent=enabled?'Higher Z renders in front · '+prop.definition.id:'No loose props in this scene.';
 updateLoosePropLibraryButtons();
}
function applyLoosePropPosition(){
 const prop=selectedLooseProp();if(!prop)return;
 const x=Number($('loosePropX').value),y=Number($('loosePropY').value),z=Number($('loosePropZ').value);
 if(![x,y,z].every(Number.isFinite)){ $('loosePropStatus').textContent='Enter valid numeric X, Y, and Z values.';return }
 const halfWidth=prop.definition.width/2,halfHeight=prop.definition.height/2;
 prop.position.x=Math.max(halfWidth,Math.min(sceneState.width-halfWidth,x));
 prop.position.y=Math.max(halfHeight,Math.min(sceneState.height-halfHeight,y));
 prop.z_index=Math.round(z);writeScene();populateLoosePropControls();drawSceneHandles();renderScenePreview();
 $('loosePropStatus').textContent='Prop updated. Save project scenes to persist the change.';
}
function moveLoosePropLayer(direction){
 const props=sceneState?.loose_props||[],ordered=props.map((prop,index)=>({prop,index})).sort((a,b)=>(a.prop.z_index-b.prop.z_index)||a.index-b.index);
 const index=ordered.findIndex(item=>item.prop.definition.id===selectedLoosePropId),target=index+direction;
 if(index<0||target<0||target>=ordered.length)return;
 const current=ordered[index],neighbor=ordered[target],currentZ=current.prop.z_index,neighborZ=neighbor.prop.z_index;
 current.prop.z_index=neighborZ;neighbor.prop.z_index=currentZ;
 if(currentZ===neighborZ)[props[current.index],props[neighbor.index]]=[props[neighbor.index],props[current.index]];
 writeScene();populateLoosePropControls();drawSceneHandles();renderScenePreview();
 $('loosePropStatus').textContent='Moved '+(current.prop.definition.name||current.prop.definition.id)+(direction>0?' forward.':' backward.')+' Save project scenes to persist the new order.';
}

function updateLoosePropLibraryButtons(){
 const selected=selectedLooseProp();
 const saved=savedLoosePropDesigns.some(item=>item.definition.id===$('loosePropLibraryChoice').value);
 $('loosePropLibraryApply').disabled=!selected||!saved;
 $('loosePropLibrarySave').disabled=!selected;
}
async function loadLoosePropLibrary(){
 const request=++loosePropLibraryRequest;
 const select=$('loosePropLibraryChoice'),previous=select.value;
 $('loosePropLibraryStatus').textContent='Loading reusable props…';
 try{
  const query=$('loosePropLibrarySearch').value.trim();
  const url='/api/v1/library/props'+(query?'?q='+encodeURIComponent(query):'');
  const data=await call(url);
  if(request!==loosePropLibraryRequest)return;
  savedLoosePropDesigns=Array.isArray(data.props)?data.props:[];
  select.replaceChildren(new Option('Choose a saved prop…',''),...savedLoosePropDesigns.map(item=>new Option(item.definition.name+' · v'+item.version,item.definition.id)));
  if(savedLoosePropDesigns.some(item=>item.definition.id===previous))select.value=previous;
  $('loosePropLibraryCount').textContent=(data.count??savedLoosePropDesigns.length)+' saved prop design(s)';
  $('loosePropLibraryStatus').textContent=savedLoosePropDesigns.length?'Choose a saved design to apply to the selected scene prop.':'No saved props match this search. Save a scene prop to start the library.';
  updateLoosePropLibraryButtons();
 }catch(error){
  if(request!==loosePropLibraryRequest)return;
  $('loosePropLibraryCount').textContent='Library unavailable';
  $('loosePropLibraryStatus').textContent='Could not load reusable props: '+error.message;
  updateLoosePropLibraryButtons();
 }
}
async function saveSelectedLoosePropDesign(){
 const prop=selectedLooseProp();
 if(!prop){$('loosePropLibraryStatus').textContent='Select a scene prop first.';return}
 const button=$('loosePropLibrarySave');button.disabled=true;
 $('loosePropLibraryStatus').textContent='Saving a reusable prop design…';
 try{
  const randomId=Array.from(crypto.getRandomValues(new Uint8Array(12)),byte=>byte.toString(16).padStart(2,'0')).join('');
  const definition={...structuredClone(prop.definition),id:'prop_'+randomId};
  const stored=await call('/api/v1/library/props',{method:'POST',body:JSON.stringify(definition)});
  await loadLoosePropLibrary();
  $('loosePropLibraryChoice').value=stored.definition.id;
  updateLoosePropLibraryButtons();
  $('loosePropLibraryStatus').textContent='Saved “'+stored.definition.name+'” as a reusable prop design. The current scene was not changed.';
 }catch(error){
  $('loosePropLibraryStatus').textContent='Could not save reusable prop: '+error.message;
 }finally{updateLoosePropLibraryButtons()}
}
function applySavedLoosePropDesign(){
 const prop=selectedLooseProp();
 const saved=savedLoosePropDesigns.find(item=>item.definition.id===$('loosePropLibraryChoice').value);
 if(!prop||!saved)return;
 const instanceId=prop.definition.id,instanceName=prop.definition.name;
 prop.definition={...structuredClone(saved.definition),id:instanceId,name:instanceName};
 const halfWidth=prop.definition.width/2,halfHeight=prop.definition.height/2;
 prop.position.x=Math.max(halfWidth,Math.min(sceneState.width-halfWidth,prop.position.x));
 prop.position.y=Math.max(halfHeight,Math.min(sceneState.height-halfHeight,prop.position.y));
 writeScene();populateLoosePropControls();drawSceneHandles();void renderScenePreview();
 $('loosePropLibraryStatus').textContent='Applied “'+saved.definition.name+'” to the selected prop. Its scene identity and placement are preserved; save project scenes to persist the design.';
}

let selectedSegment='torso',selectedIKId='left_hand';
function selectedIK(){const c=selected();return c?.ik_constraints.find(item=>item.id===selectedIKId)||null}
function populateIKControls(){const c=selected(),select=$('sceneIKSelect');if(!c){select.replaceChildren();return}const old=selectedIKId;select.replaceChildren(...(c.ik_constraints||[]).map(item=>{const o=document.createElement('option');o.value=item.id;o.textContent=item.id.replaceAll('_',' ');return o}));selectedIKId=c.ik_constraints.some(item=>item.id===old)?old:(c.ik_constraints[0]?.id||null);select.value=selectedIKId||'';const ik=selectedIK();$('sceneIKX').value=ik?ik.target.x:0;$('sceneIKY').value=ik?ik.target.y:0}
function setIKTarget(axis,value){const ik=selectedIK();if(!ik||!Number.isFinite(value))return;ik.target[axis]=value;writeScene();drawSceneHandles();renderScenePreview()}
function syncSceneControls(){const c=selected();$('sceneX').value=c?c.position.x:0;$('sceneY').value=c?c.position.y:0;$('sceneZ').value=c?c.z_index:0;populateIKControls();populateLoosePropControls();const seg=c?.rig.segments.find(x=>x.id===selectedSegment)||c?.rig.segments[0];if(seg){selectedSegment=seg.id;$('sceneSegmentSelect').value=seg.id;$('sceneAngle').value=(c.pose.angle_overrides||{})[seg.id]??0}else $('sceneAngle').value=0}
function populateRigSegments(){const c=selected(),select=$('sceneSegmentSelect');if(!c){select.replaceChildren();return}const old=selectedSegment;select.replaceChildren(...c.rig.segments.map(seg=>{const o=document.createElement('option');o.value=seg.id;o.textContent=seg.id;return o}));selectedSegment=c.rig.segments.some(seg=>seg.id===old)?old:c.rig.segments[0].id;select.value=selectedSegment;syncSceneControls()}
function changeJointAngle(value){const c=selected();if(!c||!Number.isFinite(value))return;c.pose.angle_overrides=c.pose.angle_overrides||{};if(value===0)delete c.pose.angle_overrides[selectedSegment];else c.pose.angle_overrides[selectedSegment]=Math.max(-360,Math.min(360,value));writeScene();renderScenePreview()}
let selectedEnvironmentStackLayerId=null;
function populateEnvironmentStackControls(){
 const layers=sceneState?.environment_layers||[],select=$('environmentStackSelect'),previous=selectedEnvironmentStackLayerId;
 const ordered=layers.map((layer,index)=>({layer,index})).sort((a,b)=>(a.layer.z_index-b.layer.z_index)||a.index-b.index);
 select.replaceChildren(...ordered.map(({layer})=>{const option=document.createElement('option');option.value=layer.id;const images=(layer.shapes||[]).filter(shape=>shape.kind==='image').length,shapes=(layer.shapes||[]).filter(shape=>shape.kind!=='image').length;option.textContent=layer.id+' · z '+layer.z_index+' · '+images+' image / '+shapes+' shape';return option}));
 selectedEnvironmentStackLayerId=layers.some(layer=>layer.id===previous)?previous:(ordered.at(-1)?.layer.id||null);select.value=selectedEnvironmentStackLayerId||'';
 const index=ordered.findIndex(item=>item.layer.id===selectedEnvironmentStackLayerId);
 $('environmentStackForward').disabled=index<0||index===ordered.length-1;$('environmentStackBackward').disabled=index<=0;
 $('environmentStackStatus').textContent=ordered.length?('Higher z-index renders in front · '+ordered.length+' layer(s)'):'No environment layers.';
 populateEnvironmentAnimationControls();
}
function moveEnvironmentStackLayer(direction){
 const layers=sceneState?.environment_layers||[],ordered=layers.map((layer,index)=>({layer,index})).sort((a,b)=>(a.layer.z_index-b.layer.z_index)||a.index-b.index);
 const index=ordered.findIndex(item=>item.layer.id===selectedEnvironmentStackLayerId),target=index+direction;
 if(index<0||target<0||target>=ordered.length)return;
 const current=ordered[index],neighbor=ordered[target],currentZ=current.layer.z_index,neighborZ=neighbor.layer.z_index;
 current.layer.z_index=neighborZ;neighbor.layer.z_index=currentZ;
 if(currentZ===neighborZ){const a=layers.indexOf(current.layer),b=layers.indexOf(neighbor.layer);[layers[a],layers[b]]=[layers[b],layers[a]]}
 writeScene();populateEnvironmentStackControls();populateEnvironmentLayerControls();drawSceneHandles();renderScenePreview();
 $('environmentStackStatus').textContent='Moved '+current.layer.id+(direction>0?' forward.':' backward.')+' Save project scenes to persist the new order.';
}
let selectedEnvironmentLayerId=null,environmentDragPointer=null,environmentAssets=[];
function imageEnvironmentLayers(){return (sceneState?.environment_layers||[]).filter(layer=>(layer.shapes||[]).some(shape=>shape.kind==='image'&&shape.asset_id))}
function selectedEnvironmentLayer(){return imageEnvironmentLayers().find(layer=>layer.id===selectedEnvironmentLayerId)||null}
function environmentSay(message,error=false){$('environmentLayerStatus').textContent=message;$('environmentLayerStatus').className=error?'error':'muted'}
function populateEnvironmentLayerControls(){
 const layers=imageEnvironmentLayers(),select=$('environmentLayerSelect'),old=selectedEnvironmentLayerId;
 select.replaceChildren(...layers.map(layer=>{const option=document.createElement('option');option.value=layer.id;option.textContent=layer.id+' · '+layer.shapes.filter(shape=>shape.kind==='image').length+' image(s)';return option}));
 selectedEnvironmentLayerId=layers.some(layer=>layer.id===old)?old:(layers[0]?.id||null);select.value=selectedEnvironmentLayerId||'';
 const layer=selectedEnvironmentLayer(),shape=layer?.shapes.find(item=>item.kind==='image');
 for(const [id,value] of Object.entries({environmentX:shape?.x??0,environmentY:shape?.y??0,environmentWidth:shape?.width??sceneState?.width??1280,environmentHeight:shape?.height??sceneState?.height??720,environmentZ:layer?.z_index??-100,environmentOpacity:layer?.opacity??1,environmentParallax:layer?.parallax_factor??1}))$(id).value=value;
 ['environmentX','environmentY','environmentWidth','environmentHeight','environmentZ','environmentOpacity','environmentParallax','environmentLayerApply','environmentLayerDelete'].forEach(id=>$(id).disabled=!layer);
 environmentSay(layer?'Editing '+layer.id+'. Drag its marker on the preview to reposition it.':'No image layer selected.');
 populateEnvironmentStackControls();
}
async function loadEnvironmentAssets(){
 try{const data=await call('/api/v1/assets');environmentAssets=data.assets||[];const select=$('environmentAssetSelect');select.replaceChildren(...environmentAssets.map(asset=>{const option=document.createElement('option');option.value=asset.id;option.textContent=(asset.name||asset.id)+' · '+asset.id;return option}));if(!environmentAssets.length){const option=document.createElement('option');option.value='';option.textContent='No assets — open Asset Library';select.append(option)}}
 catch(error){environmentSay('Could not load Asset Library: '+error.message,true)}
}
async function addEnvironmentImageLayer(){
 const assetId=$('environmentAssetSelect').value;if(!assetId||!sceneState)return environmentSay('Choose an image asset first.',true);
 const layerId='image_'+assetId;if(sceneState.environment_layers.some(layer=>layer.id===layerId))return environmentSay('That asset is already attached to this scene.',true);
 sceneState.environment_layers.push({id:layerId,z_index:-100,opacity:1,parallax_factor:1,shapes:[{kind:'image',x:0,y:0,width:sceneState.width,height:sceneState.height,asset_id:assetId}]});
 selectedEnvironmentLayerId=layerId;writeScene();populateEnvironmentLayerControls();drawSceneHandles();await renderScenePreview();environmentSay('Added '+assetId+'. Save project scenes to persist this layer.');
}
async function applyEnvironmentLayerEdits(){
 const layer=selectedEnvironmentLayer(),shape=layer?.shapes.find(item=>item.kind==='image');if(!layer||!shape)return;
 const values={x:Number($('environmentX').value),y:Number($('environmentY').value),width:Number($('environmentWidth').value),height:Number($('environmentHeight').value),z_index:Number($('environmentZ').value),opacity:Number($('environmentOpacity').value),parallax_factor:Number($('environmentParallax').value)};
 if(!Object.values(values).every(Number.isFinite)||values.width<=0||values.height<=0||values.opacity<0||values.opacity>1||values.parallax_factor<0||values.parallax_factor>2)return environmentSay('Enter valid dimensions, opacity (0–1), and parallax (0–2).',true);
 Object.assign(shape,clampEnvironmentGeometry(shape,true,values.x,values.y,values.width,values.height));Object.assign(layer,{z_index:Math.round(values.z_index),opacity:values.opacity,parallax_factor:values.parallax_factor});
 writeScene();populateEnvironmentLayerControls();await renderScenePreview();environmentSay('Updated '+layer.id+'. Save project scenes to persist the changes.');
}
async function removeEnvironmentImageLayer(){
 const layer=selectedEnvironmentLayer();if(!layer)return;sceneState.environment_layers=sceneState.environment_layers.filter(item=>item.id!==layer.id);selectedEnvironmentLayerId=null;writeScene();populateEnvironmentLayerControls();await renderScenePreview();environmentSay('Removed '+layer.id+'. Save project scenes to persist the change.');
}
let selectedEnvironmentShapeIndex=null,environmentShapeDrag=null;
function environmentShapeLayer(create=false){if(!sceneState)return null;let layer=sceneState.environment_layers.find(item=>item.id==='environment-art');if(!layer&&create){layer={id:'environment-art',z_index:0,opacity:1,parallax_factor:1,shapes:[]};sceneState.environment_layers.push(layer)}return layer}
function selectedEnvironmentShape(){const layer=environmentShapeLayer();return layer&&Number.isInteger(selectedEnvironmentShapeIndex)?layer.shapes[selectedEnvironmentShapeIndex]||null:null}
function environmentShapeSay(message,error=false){$('environmentShapeStatus').textContent=message;$('environmentShapeStatus').className=error?'error':'muted'}
function populateEnvironmentShapeControls(){
 const layer=environmentShapeLayer(),shapes=(layer?.shapes||[]).map((shape,index)=>({shape,index})).filter(item=>item.shape.kind!=='image'),select=$('environmentShapeSelect'),old=selectedEnvironmentShapeIndex;
 select.replaceChildren(...shapes.map(({shape,index})=>{const option=document.createElement('option');option.value=String(index);option.textContent=shape.kind+' · '+index;return option}));
 selectedEnvironmentShapeIndex=shapes.some(item=>item.index===old)?old:(shapes[0]?.index??null);select.value=selectedEnvironmentShapeIndex===null?'':String(selectedEnvironmentShapeIndex);
 const shape=selectedEnvironmentShape(),isEllipse=shape?.kind==='ellipse';
 for(const [id,value] of Object.entries({environmentShapeX:shape?.x??0,environmentShapeY:shape?.y??0,environmentShapeWidth:isEllipse?shape?.radius_x??120:shape?.width??240,environmentShapeHeight:isEllipse?shape?.radius_y??60:shape?.height??120,environmentShapeFill:shape?.fill&&shape.fill!=='none'?shape.fill:'#4F83CC',environmentShapeStroke:shape?.stroke&&shape.stroke!=='none'?shape.stroke:'#FFFFFF',environmentShapeStrokeWidth:shape?.stroke_width??2}))$(id).value=value;
 ['environmentShapeX','environmentShapeY','environmentShapeWidth','environmentShapeHeight','environmentShapeFill','environmentShapeStroke','environmentShapeStrokeWidth','environmentShapeApply','environmentShapeDelete'].forEach(id=>$(id).disabled=!shape);
 environmentShapeSay(shape?'Editing '+shape.kind+' shape. Drag its marker on the preview to reposition it.':'No environment shape selected.');
 populateEnvironmentStackControls();
}
function addEnvironmentShape(){
 if(!sceneState)return;const layer=environmentShapeLayer(true),kind=$('environmentShapeType').value,index=layer.shapes.length;
 const shape=kind==='ellipse'?{kind:'ellipse',x:sceneState.width/2,y:sceneState.height/2,radius_x:120,radius_y:70,fill:'#4F83CC',stroke:'#FFFFFF',stroke_width:2}:{kind:'rect',x:sceneState.width/2-120,y:sceneState.height/2-60,width:240,height:120,fill:'#4F83CC',stroke:'#FFFFFF',stroke_width:2};
 layer.shapes.push(shape);selectedEnvironmentShapeIndex=index;writeScene();populateEnvironmentShapeControls();drawSceneHandles();renderScenePreview();environmentShapeSay('Added '+kind+'. Save project scenes to persist the shape.');
}
function applyEnvironmentShape(){
 const shape=selectedEnvironmentShape();if(!shape)return;const values={x:Number($('environmentShapeX').value),y:Number($('environmentShapeY').value),width:Number($('environmentShapeWidth').value),height:Number($('environmentShapeHeight').value),stroke_width:Number($('environmentShapeStrokeWidth').value)};
 if(!Object.values(values).every(Number.isFinite)||values.width<=0||values.height<=0||values.stroke_width<0||values.stroke_width>100)return environmentShapeSay('Enter positive dimensions and a stroke width from 0 to 100.',true);
 const geometry=clampEnvironmentGeometry(shape,false,values.x,values.y,values.width,values.height);shape.x=geometry.x;shape.y=geometry.y;if(shape.kind==='ellipse'){shape.radius_x=geometry.width;shape.radius_y=geometry.height}else{shape.width=geometry.width;shape.height=geometry.height}
 shape.fill=$('environmentShapeFill').value.toUpperCase();shape.stroke=$('environmentShapeStroke').value.toUpperCase();shape.stroke_width=values.stroke_width;
 writeScene();populateEnvironmentShapeControls();drawSceneHandles();renderScenePreview();environmentShapeSay('Updated shape. Save project scenes to persist the changes.');
}
function removeEnvironmentShape(){
 const layer=environmentShapeLayer();if(!layer||selectedEnvironmentShapeIndex===null)return;layer.shapes.splice(selectedEnvironmentShapeIndex,1);if(!layer.shapes.length)sceneState.environment_layers=sceneState.environment_layers.filter(item=>item!==layer);selectedEnvironmentShapeIndex=null;writeScene();populateEnvironmentShapeControls();drawSceneHandles();renderScenePreview();environmentShapeSay('Removed shape. Save project scenes to persist the change.');
}
function clampEnvironmentSize(shape,isImage,width,height){
 const isRect=isImage||shape.kind==='rect';
 const maxWidth=Math.max(1,isRect?sceneState.width-shape.x:Math.min(shape.x,sceneState.width-shape.x));
 const maxHeight=Math.max(1,isRect?sceneState.height-shape.y:Math.min(shape.y,sceneState.height-shape.y));
 return {width:Math.max(1,Math.min(maxWidth,width)),height:Math.max(1,Math.min(maxHeight,height))};
}
function addEnvironmentResizeHandle(stage,shape,isImage,identity){
 const handle=document.createElement('button');handle.type='button';handle.className='environment-resize-handle';const targetName=isImage?'image layer '+identity:(shape.kind==='rect'?'rectangle':'ellipse')+' '+(identity+1);handle.title='Resize '+targetName;handle.setAttribute('aria-label',handle.title);handle.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight');handle.dataset.environmentResizeIdentity=String(identity);handle.dataset.environmentResizeType=isImage?'image':'shape';handle.addEventListener('keydown',event=>resizeEnvironmentHandleWithKeyboard(event,shape,isImage,identity));
 const dimensions=()=>isImage||shape.kind==='rect'?{width:shape.width,height:shape.height}:{width:shape.radius_x,height:shape.radius_y};
 const place=()=>{const size=dimensions(),x=shape.x+size.width,y=shape.y+size.height;handle.style.left=(x/sceneState.width*100)+'%';handle.style.top=(y/sceneState.height*100)+'%'};
 let resize=null;
 handle.addEventListener('pointerdown',event=>{event.preventDefault();event.stopPropagation();const size=dimensions();resize={id:event.pointerId,startX:event.clientX,startY:event.clientY,width:size.width,height:size.height};handle.setPointerCapture(event.pointerId)});
 handle.addEventListener('pointermove',event=>{if(!resize||resize.id!==event.pointerId)return;const rect=stage.getBoundingClientRect(),size=clampEnvironmentSize(shape,isImage,resize.width+(event.clientX-resize.startX)*sceneState.width/rect.width,resize.height+(event.clientY-resize.startY)*sceneState.height/rect.height),width=size.width,height=size.height;if(isImage||shape.kind==='rect'){shape.width=width;shape.height=height}else{shape.radius_x=width;shape.radius_y=height}place();if(isImage){$('environmentWidth').value=Math.round(width);$('environmentHeight').value=Math.round(height)}else{$('environmentShapeWidth').value=Math.round(width);$('environmentShapeHeight').value=Math.round(height)}});
 const finish=event=>{if(!resize||resize.id!==event.pointerId)return;resize=null;writeScene();if(isImage){populateEnvironmentLayerControls();environmentSay('Resized image layer. Save project scenes to persist the change.')}else{populateEnvironmentShapeControls();environmentShapeSay('Resized shape. Save project scenes to persist the change.')}renderScenePreview()};
 handle.addEventListener('pointerup',finish);handle.addEventListener('pointercancel',finish);place();stage.append(handle);
}
async function resizeEnvironmentHandleWithKeyboard(event,shape,isImage,identity){
 const directions={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]},direction=directions[event.key];
 if(!direction||!sceneState)return;
 event.preventDefault();
 const step=event.shiftKey?10:1,isRect=isImage||shape.kind==='rect';
 const size=isRect?{width:shape.width,height:shape.height}:{width:shape.radius_x,height:shape.radius_y};
 const resized=clampEnvironmentSize(shape,isImage,size.width+(direction[0]*step),size.height+(direction[1]*step));
 const width=resized.width,height=resized.height;
 if(isRect){shape.width=width;shape.height=height}else{shape.radius_x=width;shape.radius_y=height}
 if(isImage){selectedEnvironmentLayerId=identity;selectedEnvironmentStackLayerId=identity;selectedEnvironmentShapeIndex=null;environmentSay('Resized image layer. Save project scenes to persist the change.')}
 else{selectedEnvironmentShapeIndex=identity;selectedEnvironmentStackLayerId='environment-art';selectedEnvironmentLayerId=null;environmentShapeSay('Resized shape. Save project scenes to persist the change.')}
 writeScene();
 const sequence=++sceneSelectionSequence;
 await renderScenePreview(sequence);
 if(sequence!==sceneSelectionSequence)return;
 const target=Array.from($('sceneStage').querySelectorAll('.environment-resize-handle')).find(item=>item.dataset.environmentResizeType===(isImage?'image':'shape')&&item.dataset.environmentResizeIdentity===String(identity));
 target?.focus();
}
async function moveEnvironmentHandleWithKeyboard(event,shape,isImage,identity){
 const directions={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]},direction=directions[event.key];
 if(!direction||!sceneState)return;
 event.preventDefault();
 const step=event.shiftKey?10:1,isRect=isImage||shape.kind==='rect';
 const width=isRect?shape.width:shape.radius_x,height=isRect?shape.height:shape.radius_y;
 const minX=isRect?0:width,maxX=isRect?sceneState.width-width:sceneState.width-width;
 const minY=isRect?0:height,maxY=isRect?sceneState.height-height:sceneState.height-height;
 shape.x=Math.max(minX,Math.min(maxX,shape.x+direction[0]*step));
 shape.y=Math.max(minY,Math.min(maxY,shape.y+direction[1]*step));
 if(isImage){selectedEnvironmentLayerId=identity;selectedEnvironmentStackLayerId=identity;selectedEnvironmentShapeIndex=null;writeScene();environmentSay('Moved image layer. Save project scenes to persist the change.')}
 else{selectedEnvironmentShapeIndex=identity;selectedEnvironmentStackLayerId='environment-art';selectedEnvironmentLayerId=null;writeScene();environmentShapeSay('Moved shape. Save project scenes to persist the change.')}
 const sequence=++sceneSelectionSequence;
 await renderScenePreview(sequence);
 if(sequence!==sceneSelectionSequence)return;
 const selector=isImage?item=>item.dataset.environmentLayerId===identity:item=>item.dataset.environmentShapeIndex===String(identity);
 const target=Array.from($('sceneStage').querySelectorAll('.environment-handle')).find(selector);
 target?.focus();
}
function clampEnvironmentPosition(shape,isImage,x,y){
 const isRect=isImage||shape.kind==='rect',minX=isRect?0:shape.radius_x,minY=isRect?0:shape.radius_y;
 const maxX=isRect?Math.max(0,sceneState.width-shape.width):Math.max(minX,sceneState.width-shape.radius_x);
 const maxY=isRect?Math.max(0,sceneState.height-shape.height):Math.max(minY,sceneState.height-shape.radius_y);
 return {x:Math.max(minX,Math.min(maxX,x)),y:Math.max(minY,Math.min(maxY,y))};
}
function clampEnvironmentGeometry(shape,isImage,x,y,width,height){
 const isRect=isImage||shape.kind==='rect';
 if(isRect){
  const boundedWidth=Math.max(1,Math.min(sceneState.width,width)),boundedHeight=Math.max(1,Math.min(sceneState.height,height));
  const position=clampEnvironmentPosition({...shape,width:boundedWidth,height:boundedHeight},isImage,x,y);
  return {...position,...clampEnvironmentSize({...shape,x:position.x,y:position.y},isImage,boundedWidth,boundedHeight)};
 }
 const radiusX=Math.max(1,Math.min(sceneState.width/2,width)),radiusY=Math.max(1,Math.min(sceneState.height/2,height));
 return {x:Math.max(radiusX,Math.min(sceneState.width-radiusX,x)),y:Math.max(radiusY,Math.min(sceneState.height-radiusY,y)),width:radiusX,height:radiusY};
}
let sceneDragPreviewTimer=null,sceneDragPreviewRequest=0;
async function renderSceneDragPreview(){
 const request=++sceneDragPreviewRequest,scene=readScene();
 try{
  const data=await call('/api/v1/scenes/preview',{method:'POST',body:JSON.stringify(scene)});
  if(request!==sceneDragPreviewRequest)return;
  if(scenePreviewUrl)URL.revokeObjectURL(scenePreviewUrl);
  scenePreviewUrl=URL.createObjectURL(new Blob([data.svg],{type:'image/svg+xml'}));
  const stage=$('sceneStage');let image=stage.querySelector('img');
  if(!image){image=document.createElement('img');image.alt='Rendered scene composition';stage.prepend(image)}
  image.src=scenePreviewUrl;drawCameraOverview(scene,data.camera_viewport);
 }catch(error){if(request===sceneDragPreviewRequest)$('projectSceneStatus').textContent='Live preview failed: '+error.message}
}
function queueSceneDragPreview(){
 if(sceneDragPreviewTimer!==null)clearTimeout(sceneDragPreviewTimer);
 sceneDragPreviewTimer=setTimeout(()=>{sceneDragPreviewTimer=null;void renderSceneDragPreview()},120);
}
function refreshScenePreviewAfterDrag(){
 if(sceneDragPreviewTimer!==null){clearTimeout(sceneDragPreviewTimer);sceneDragPreviewTimer=null}
 sceneDragPreviewRequest++;
 const sequence=++sceneSelectionSequence;
 return renderScenePreview(sequence);
}
let selectedLoosePropId=null,loosePropDrag=null,savedLoosePropDesigns=[],loosePropLibraryRequest=0;
function drawSceneHandles(){if(!sceneState)return;const stage=$('sceneStage');stage.querySelectorAll('.handle,.ik-handle,.prop-handle,.environment-handle,.environment-resize-handle').forEach(n=>n.remove());stage.style.aspectRatio=sceneState.width+'/'+sceneState.height;for(const c of sceneState.characters){const b=document.createElement('button');b.type='button';b.className='handle'+(c.definition.id===selectedCharacter?' selected':'');b.textContent=c.definition.name;b.dataset.characterId=c.definition.id;b.style.left=(c.position.x/sceneState.width*100)+'%';b.style.top=(c.position.y/sceneState.height*100)+'%';b.setAttribute('aria-label','Move '+c.definition.name);b.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight');b.addEventListener('keydown',async event=>{const direction={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[event.key];if(!direction)return;event.preventDefault();const step=event.shiftKey?10:1;selectedCharacter=c.definition.id;c.position.x=Math.max(0,Math.min(sceneState.width,c.position.x+direction[0]*step));c.position.y=Math.max(0,Math.min(sceneState.height,c.position.y+direction[1]*step));populateRigSegments();writeScene();const sequence=++sceneSelectionSequence;await renderScenePreview(sequence);Array.from($('sceneStage').querySelectorAll('.handle')).find(item=>item.dataset.characterId===c.definition.id)?.focus()});b.addEventListener('pointerdown',e=>{selectedCharacter=c.definition.id;dragPointer={id:e.pointerId,startX:e.clientX,startY:e.clientY,x:c.position.x,y:c.position.y};b.setPointerCapture(e.pointerId);populateRigSegments();stage.querySelectorAll('.handle').forEach(n=>n.classList.toggle('selected',n.dataset.characterId===selectedCharacter));syncSceneControls()});b.addEventListener('pointermove',e=>{if(!dragPointer||dragPointer.id!==e.pointerId)return;const rect=stage.getBoundingClientRect();c.position.x=Math.max(0,Math.min(sceneState.width,dragPointer.x+(e.clientX-dragPointer.startX)*sceneState.width/rect.width));c.position.y=Math.max(0,Math.min(sceneState.height,dragPointer.y+(e.clientY-dragPointer.startY)*sceneState.height/rect.height));b.style.left=(c.position.x/sceneState.width*100)+'%';b.style.top=(c.position.y/sceneState.height*100)+'%';syncSceneControls();queueSceneDragPreview()});const finish=e=>{if(dragPointer&&dragPointer.id===e.pointerId){dragPointer=null;writeScene();refreshScenePreviewAfterDrag()}};b.addEventListener('pointerup',finish);b.addEventListener('pointercancel',finish);b.addEventListener('click',()=>{selectedCharacter=c.definition.id;populateRigSegments();drawSceneHandles();syncSceneControls()});stage.append(b)}for(const prop of sceneState.loose_props||[]){
 const marker=document.createElement('button');marker.type='button';
 marker.className='prop-handle'+(prop.definition.id===selectedLoosePropId?' selected':'');
 marker.textContent=prop.definition.name||prop.definition.id;
 marker.style.left=(prop.position.x/sceneState.width*100)+'%';
 marker.style.top=(prop.position.y/sceneState.height*100)+'%';
 marker.dataset.propId=prop.definition.id;
 marker.setAttribute('aria-label','Move prop '+(prop.definition.name||prop.definition.id));
 marker.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight');
 marker.addEventListener('keydown',async event=>{
  const direction={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[event.key];
  if(!direction)return;event.preventDefault();selectedLoosePropId=prop.definition.id;populateLoosePropControls();
  const step=event.shiftKey?10:1;
  prop.position.x=Math.max(prop.definition.width/2,Math.min(sceneState.width-prop.definition.width/2,prop.position.x+direction[0]*step));
  prop.position.y=Math.max(prop.definition.height/2,Math.min(sceneState.height-prop.definition.height/2,prop.position.y+direction[1]*step));
  writeScene();populateLoosePropControls();const sequence=++sceneSelectionSequence;await renderScenePreview(sequence);
  Array.from($('sceneStage').querySelectorAll('.prop-handle')).find(item=>item.dataset.propId===prop.definition.id)?.focus();
 });
 marker.addEventListener('pointerdown',event=>{
  selectedLoosePropId=prop.definition.id;populateLoosePropControls();
  loosePropDrag={id:event.pointerId,startX:event.clientX,startY:event.clientY,x:prop.position.x,y:prop.position.y,prop,marker};
  marker.setPointerCapture(event.pointerId);
  stage.querySelectorAll('.prop-handle').forEach(item=>item.classList.toggle('selected',item===marker));
 });
 marker.addEventListener('pointermove',event=>{
  if(!loosePropDrag||loosePropDrag.id!==event.pointerId)return;
  const rect=stage.getBoundingClientRect(),width=prop.definition.width/2,height=prop.definition.height/2;
  prop.position.x=Math.max(width,Math.min(sceneState.width-width,loosePropDrag.x+(event.clientX-loosePropDrag.startX)*sceneState.width/rect.width));
  prop.position.y=Math.max(height,Math.min(sceneState.height-height,loosePropDrag.y+(event.clientY-loosePropDrag.startY)*sceneState.height/rect.height));
  marker.style.left=(prop.position.x/sceneState.width*100)+'%';marker.style.top=(prop.position.y/sceneState.height*100)+'%';
  $('loosePropX').value=prop.position.x;$('loosePropY').value=prop.position.y;
  queueSceneDragPreview();
 });
 const finishPropDrag=event=>{
  if(loosePropDrag&&loosePropDrag.id===event.pointerId){
   loosePropDrag=null;writeScene();refreshScenePreviewAfterDrag();
  }
 };
 marker.addEventListener('pointerup',finishPropDrag);marker.addEventListener('pointercancel',finishPropDrag);
 marker.addEventListener('click',()=>{selectedLoosePropId=prop.definition.id;populateLoosePropControls();stage.querySelectorAll('.prop-handle').forEach(item=>item.classList.toggle('selected',item===marker))});
 stage.append(marker);
}for(const {shape,index} of (environmentShapeLayer()?.shapes||[]).map((shape,index)=>({shape,index})).filter(item=>item.shape.kind!=='image')){const marker=document.createElement('button');marker.type='button';marker.className='environment-handle'+(index===selectedEnvironmentShapeIndex?' selected':'');marker.textContent=shape.kind==='rect'?'RECT':'OVAL';marker.title='Drag to move '+shape.kind+' shape';const centerX=shape.kind==='rect'?shape.x+shape.width/2:shape.x,centerY=shape.kind==='rect'?shape.y+shape.height/2:shape.y;marker.style.left=(centerX/sceneState.width*100)+'%';marker.style.top=(centerY/sceneState.height*100)+'%';marker.addEventListener('pointerdown',event=>{selectedEnvironmentShapeIndex=index;selectedEnvironmentStackLayerId='environment-art';selectedEnvironmentLayerId=null;populateEnvironmentLayerControls();populateEnvironmentStackControls();environmentShapeDrag={id:event.pointerId,startX:event.clientX,startY:event.clientY,x:shape.x,y:shape.y,shape,marker};marker.setPointerCapture(event.pointerId);populateEnvironmentShapeControls();stage.querySelectorAll('.environment-handle').forEach(item=>item.classList.toggle('selected',item===marker))});marker.addEventListener('pointermove',event=>{if(!environmentShapeDrag||environmentShapeDrag.id!==event.pointerId)return;const rect=stage.getBoundingClientRect();const position=clampEnvironmentPosition(shape,false,environmentShapeDrag.x+(event.clientX-environmentShapeDrag.startX)*sceneState.width/rect.width,environmentShapeDrag.y+(event.clientY-environmentShapeDrag.startY)*sceneState.height/rect.height);shape.x=position.x;shape.y=position.y;const cx=shape.kind==='rect'?shape.x+shape.width/2:shape.x,cy=shape.kind==='rect'?shape.y+shape.height/2:shape.y;marker.style.left=(cx/sceneState.width*100)+'%';marker.style.top=(cy/sceneState.height*100)+'%';$('environmentShapeX').value=Math.round(shape.x);$('environmentShapeY').value=Math.round(shape.y);queueSceneDragPreview()});const finishShapeDrag=event=>{if(environmentShapeDrag&&environmentShapeDrag.id===event.pointerId){environmentShapeDrag=null;writeScene();populateEnvironmentShapeControls();refreshScenePreviewAfterDrag();environmentShapeSay('Moved shape. Save project scenes to persist the change.')}};marker.dataset.environmentShapeIndex=String(index);marker.setAttribute('aria-label','Move environment '+(shape.kind==='rect'?'rectangle':'ellipse')+' '+(index+1));marker.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight');marker.addEventListener('keydown',event=>moveEnvironmentHandleWithKeyboard(event,shape,false,index));marker.addEventListener('pointerup',finishShapeDrag);marker.addEventListener('pointercancel',finishShapeDrag);stage.append(marker);if(index===selectedEnvironmentShapeIndex)addEnvironmentResizeHandle(stage,shape,false,index)}for(const layer of imageEnvironmentLayers()){const shape=layer.shapes.find(item=>item.kind==='image');if(!shape)continue;const marker=document.createElement('button');marker.type='button';marker.className='environment-handle'+(layer.id===selectedEnvironmentLayerId?' selected':'');marker.textContent='IMG · '+layer.id.slice(0,18);marker.title='Drag to move '+layer.id;marker.style.left=((shape.x+shape.width/2)/sceneState.width*100)+'%';marker.style.top=((shape.y+shape.height/2)/sceneState.height*100)+'%';marker.addEventListener('pointerdown',event=>{selectedEnvironmentLayerId=layer.id;selectedEnvironmentStackLayerId=layer.id;selectedEnvironmentShapeIndex=null;populateEnvironmentShapeControls();populateEnvironmentStackControls();environmentDragPointer={id:event.pointerId,startX:event.clientX,startY:event.clientY,x:shape.x,y:shape.y,shape,marker};marker.setPointerCapture(event.pointerId);populateEnvironmentLayerControls();stage.querySelectorAll('.environment-handle').forEach(item=>item.classList.toggle('selected',item===marker))});marker.addEventListener('pointermove',event=>{if(!environmentDragPointer||environmentDragPointer.id!==event.pointerId)return;const rect=stage.getBoundingClientRect();const position=clampEnvironmentPosition(shape,true,environmentDragPointer.x+(event.clientX-environmentDragPointer.startX)*sceneState.width/rect.width,environmentDragPointer.y+(event.clientY-environmentDragPointer.startY)*sceneState.height/rect.height);shape.x=position.x;shape.y=position.y;marker.style.left=((shape.x+shape.width/2)/sceneState.width*100)+'%';marker.style.top=((shape.y+shape.height/2)/sceneState.height*100)+'%';$('environmentX').value=Math.round(shape.x);$('environmentY').value=Math.round(shape.y);queueSceneDragPreview()});const finishEnvironmentDrag=event=>{if(environmentDragPointer&&environmentDragPointer.id===event.pointerId){environmentDragPointer=null;writeScene();populateEnvironmentLayerControls();refreshScenePreviewAfterDrag();environmentSay('Moved '+layer.id+'. Save project scenes to persist the change.')}};marker.dataset.environmentLayerId=layer.id;marker.setAttribute('aria-label','Move environment image layer '+layer.id);marker.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight Shift+ArrowUp Shift+ArrowDown Shift+ArrowLeft Shift+ArrowRight');marker.addEventListener('keydown',event=>moveEnvironmentHandleWithKeyboard(event,shape,true,layer.id));marker.addEventListener('pointerup',finishEnvironmentDrag);marker.addEventListener('pointercancel',finishEnvironmentDrag);stage.append(marker);if(layer.id===selectedEnvironmentLayerId)addEnvironmentResizeHandle(stage,shape,true,layer.id)}drawIKHandles(stage)}
function drawIKHandles(stage){for(const c of sceneState.characters){for(const constraint of c.ik_constraints||[]){const b=document.createElement('button');b.type='button';b.className='ik-handle';b.title=c.definition.name+' · '+constraint.id;b.setAttribute('aria-label','Move IK target '+constraint.id);b.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight');b.addEventListener('keydown',async event=>{const direction={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[event.key];if(!direction)return;event.preventDefault();const step=event.shiftKey?10:1;selectedCharacter=c.definition.id;selectedSegment=constraint.root_segment_id;constraint.target.x=Math.max(-sceneState.width,Math.min(sceneState.width,constraint.target.x+direction[0]*step));constraint.target.y=Math.max(-sceneState.height,Math.min(sceneState.height,constraint.target.y+direction[1]*step));populateRigSegments();writeScene();const sequence=++sceneSelectionSequence;await renderScenePreview(sequence);Array.from($('sceneStage').querySelectorAll('.ik-handle')).find(item=>item.dataset.characterId===c.definition.id&&item.dataset.constraintId===constraint.id)?.focus()});b.dataset.characterId=c.definition.id;b.dataset.constraintId=constraint.id;const place=()=>{b.style.left=((c.position.x+constraint.target.x)/sceneState.width*100)+'%';b.style.top=((c.position.y+constraint.target.y)/sceneState.height*100)+'%'};place();b.addEventListener('pointerdown',e=>{selectedCharacter=c.definition.id;selectedSegment=constraint.root_segment_id;dragPointer={id:e.pointerId,kind:'ik',startX:e.clientX,startY:e.clientY,x:constraint.target.x,y:constraint.target.y};b.setPointerCapture(e.pointerId);stage.querySelectorAll('.ik-handle').forEach(n=>n.classList.toggle('selected',n===b));populateRigSegments()});b.addEventListener('pointermove',e=>{if(!dragPointer||dragPointer.id!==e.pointerId||dragPointer.kind!=='ik')return;const rect=stage.getBoundingClientRect();constraint.target.x=Math.max(-sceneState.width,Math.min(sceneState.width,dragPointer.x+(e.clientX-dragPointer.startX)*sceneState.width/rect.width));constraint.target.y=Math.max(-sceneState.height,Math.min(sceneState.height,dragPointer.y+(e.clientY-dragPointer.startY)*sceneState.height/rect.height));place();queueSceneDragPreview()});const finish=e=>{if(dragPointer&&dragPointer.id===e.pointerId&&dragPointer.kind==='ik'){dragPointer=null;writeScene();refreshScenePreviewAfterDrag()}};b.addEventListener('pointerup',finish);b.addEventListener('pointercancel',finish);stage.append(b)}}}
function populateSceneControls(){const select=$('sceneCharacterSelect'),old=selectedCharacter;select.replaceChildren(...sceneState.characters.map(c=>{const o=document.createElement('option');o.value=c.definition.id;o.textContent=c.definition.name+' ('+c.definition.id+')';return o}));selectedCharacter=sceneState.characters.some(c=>c.definition.id===old)?old:(sceneState.characters[0]?.definition.id||null);select.value=selectedCharacter||'';populateRigSegments();syncSceneControls();populateEnvironmentLayerControls();populateEnvironmentShapeControls();populateLoosePropControls();drawSceneHandles()}
function changeSelected(field,value){const c=selected();if(!c||!Number.isFinite(value))return;if(field==='z_index')c.z_index=Math.round(value);else c.position[field]=value;writeScene();drawSceneHandles();renderScenePreview()}
let sceneCompositionVersion=0,savedSceneRequests={},selectedProjectSceneId=null,sceneSelectionSequence=0,activeProductionJobId=null;
let productionAudioTracks=[],selectedProductionAudioIndex=null,productionAudioVersion=0,productionAudioDirty=false,productionAudioAutomation=[];
let storyTimelineData=null,storyTimelineLoadSequence=0;
let storyPlaybackTimer=null,storyPlaybackAnchorTime=0,storyPlaybackStartedAt=0,storyPlaybackFrameBusy=false,storyPlaybackTicking=false,storyPlaybackLastFrameAt=0;
const storyPlaybackAudioPlayers=new Map();
function storyTimelinePercent(time,duration){return duration>0?Math.max(0,Math.min(100,time/duration*100)):0}
function storyPlaybackSetPosition(time){if(!storyTimelineData)return;const duration=Number(storyTimelineData.duration_seconds)||0,target=Math.max(0,Math.min(duration,Number(time)||0));$('storyTimelineTime').value=String(target);$('storyTimelineTimeLabel').textContent=target.toFixed(2)+'s / '+duration.toFixed(2)+'s';updateStoryTimelinePlayhead()}
function storyPlaybackPlayer(key,url,volume){let player=storyPlaybackAudioPlayers.get(key);if(!player){player=new Audio();player.preload='auto';player.src=url;player.dataset.playBlocked='';storyPlaybackAudioPlayers.set(key,player)}player.volume=Math.max(0,Math.min(1,Number(volume)||0));return player}
function storyPlaybackMedia(){
 if(!storyTimelineData||!s.p)return [];
 const storyId=encodeURIComponent(s.p.story_id),media=[];
 for(const cue of storyTimelineData.tracks?.dialogue||[]){
  if(!cue.audio_file)continue;
  media.push({key:'dialogue:'+cue.id,url:api+'/'+storyId+'/dialogue/cues/'+encodeURIComponent(cue.id)+'/audio',start:Number(cue.start_seconds)||0,end:Number(cue.end_seconds),sourceStart:0,volume:1});
 }
 for(const track of storyTimelineData.tracks?.production_audio||[]){
  if(!track.file)continue;
  media.push({key:'audio:'+track.id,url:api+'/'+storyId+'/audio-preview?file='+encodeURIComponent(track.file),start:Number(track.start_seconds)||0,end:track.end_seconds===null?null:Number(track.end_seconds),sourceStart:Number(track.source_start_seconds)||0,volume:Number(track.volume??1)});
 }
 return media;
}
function syncStoryPlaybackAudio(time,playing){
 if(!playing){for(const player of storyPlaybackAudioPlayers.values())player.pause();return}
 const activeKeys=new Set();
 for(const item of storyPlaybackMedia()){
  const player=storyPlaybackPlayer(item.key,item.url,item.volume),active=playing&&time>=item.start&&(item.end===null||!Number.isFinite(item.end)||time<item.end);
  if(!active){if(!player.paused)player.pause();continue}
  activeKeys.add(item.key);
  const offset=Math.max(0,item.sourceStart+time-item.start);
  try{if(player.readyState>=1&&Math.abs(player.currentTime-offset)>0.28)player.currentTime=offset;else if(player.readyState===0&&offset>0)player.currentTime=offset}catch{}
  if(player.paused&&!player.dataset.playBlocked&&!player.dataset.playPending){
   player.dataset.playPending='1';
   const attempt=player.play();
   if(attempt&&typeof attempt.catch==='function')attempt.catch(error=>{player.dataset.playBlocked='1';$('storyTimelineStatus').textContent='Audio preview could not play: '+error.message}).finally(()=>{delete player.dataset.playPending});
   else delete player.dataset.playPending;
  }
 }
 for(const [key,player] of storyPlaybackAudioPlayers){if(!activeKeys.has(key)&&!player.paused)player.pause()}
}
function pauseStoryPlayback(){
 storySeekSequence++;
 if(storyPlaybackTimer!==null){clearInterval(storyPlaybackTimer);storyPlaybackTimer=null}
 const current=Number($('storyTimelineTime').value)||0;
 syncStoryPlaybackAudio(current,false);
 for(const player of storyPlaybackAudioPlayers.values()){player.pause();delete player.dataset.playPending;delete player.dataset.playBlocked}
 $('storyTimelinePlay').disabled=!(storyTimelineData?.duration_seconds>0);
 $('storyTimelinePause').disabled=true;
 $('storyTimelinePlay').textContent='Play story';
}
function storyPlaybackTick(){
 if(storyPlaybackTimer===null||!storyTimelineData)return;
 const duration=Number(storyTimelineData.duration_seconds)||0;
 const time=Math.min(duration,storyPlaybackAnchorTime+(performance.now()-storyPlaybackStartedAt)/1000);
 storyPlaybackSetPosition(time);
 syncStoryPlaybackAudio(time,true);
 if(!storyPlaybackFrameBusy&&performance.now()-storyPlaybackLastFrameAt>=100){
  storyPlaybackFrameBusy=true;storyPlaybackLastFrameAt=performance.now();storyPlaybackTicking=true;
  seekStoryTimeline(time).finally(()=>{storyPlaybackFrameBusy=false;storyPlaybackTicking=false});
 }
 if(time>=duration){pauseStoryPlayback();storyPlaybackSetPosition(duration);seekStoryTimeline(duration)}
}
function primeStoryPlaybackAudio(){
 for(const item of storyPlaybackMedia()){
  const player=storyPlaybackPlayer(item.key,item.url,item.volume);
  if(player.dataset.playPrimed==='1')continue;
  player.muted=true;
  try{
   const attempt=player.play();
   player.pause();
   if(attempt&&typeof attempt.catch==='function')attempt.catch(()=>{});
   player.dataset.playPrimed='1';
  }catch{player.pause()}
  player.muted=false;
 }
}
function startStoryPlayback(){
 if(!storyTimelineData||!(storyTimelineData.duration_seconds>0))return;
 if(storyPlaybackTimer!==null)pauseStoryPlayback();
 let current=Number($('storyTimelineTime').value)||0;
 if(current>=storyTimelineData.duration_seconds){current=0;storyPlaybackSetPosition(0)}
 for(const player of storyPlaybackAudioPlayers.values()){delete player.dataset.playBlocked;delete player.dataset.playPending}
 primeStoryPlaybackAudio();
 storyPlaybackAnchorTime=current;storyPlaybackStartedAt=performance.now();storyPlaybackLastFrameAt=0;
 $('storyTimelinePlay').disabled=true;$('storyTimelinePause').disabled=false;
 $('storyTimelineStatus').textContent='Playing story preview · synchronized audio enabled';
 storyPlaybackTimer=setInterval(storyPlaybackTick,50);storyPlaybackTick();
}
function renderStoryTimelineTracks(){
 const host=$('storyTimelineTracks'),data=storyTimelineData;if(!host||!data)return;const duration=Number(data.duration_seconds)||0;if(duration<=0){host.textContent='This story has no timeline duration.';return}
 const rows=[];
 const addLane=(label,items,kind)=>{const row=document.createElement('div'),name=document.createElement('span'),lane=document.createElement('div');row.className='story-timeline-row';name.className='story-timeline-label';name.textContent=label;lane.className='story-timeline-lane';for(const item of items){const start=Number(item.start_seconds)||0,end=item.end_seconds===null||item.end_seconds===undefined?Math.min(duration,start+Math.max(0.35,duration*0.015)):Number(item.end_seconds);if(start>duration||end<0)continue;const clip=document.createElement('button');clip.type='button';clip.className='story-timeline-clip '+kind;clip.style.left=storyTimelinePercent(start,duration)+'%';clip.style.width=Math.max(0.5,storyTimelinePercent(Math.max(start+0.05,end),duration)-storyTimelinePercent(start,duration))+'%';clip.textContent=item.label||item.id||label;clip.title=(item.label||item.id||label)+' · '+start.toFixed(2)+'s'+(item.end_seconds===null||item.end_seconds===undefined?'':'–'+end.toFixed(2)+'s');clip.onclick=()=>seekStoryTimeline(start);lane.append(clip)}row.append(name,lane);rows.push(row)};
 const sceneItems=(data.scenes||[]).map(scene=>({...scene,label:scene.title}));addLane('Scenes',sceneItems,'scene');
 const dialogue=(data.tracks?.dialogue||[]).map(cue=>({...cue,label:(cue.speaker_id||'Speaker')+': '+cue.text}));addLane('Dialogue',dialogue,'');
 const clips=(data.tracks?.animation?.clips||[]).map(clip=>({...clip,label:clip.id}));addLane('Animation',clips,'');
 const events=(data.tracks?.animation?.events||[]).map(event=>({...event,start_seconds:event.time_seconds,end_seconds:event.time_seconds+0.08,label:event.name}));addLane('Events',events,'event');
 const audio=(data.tracks?.production_audio||[]).map(track=>({...track,label:(track.role||'audio')+': '+(track.file||track.id)}));addLane('Production audio',audio,'audio');
 host.replaceChildren(...rows);host.querySelectorAll('.story-timeline-lane').forEach(lane=>{const line=document.createElement('div');line.className='story-timeline-playhead';lane.append(line)});updateStoryTimelinePlayhead()
}
function updateStoryTimelinePlayhead(){const host=$('storyTimelineTracks');if(!host||!storyTimelineData)return;const position=storyTimelinePercent(Number($('storyTimelineTime').value)||0,Number(storyTimelineData.duration_seconds)||0)+'%';host.querySelectorAll('.story-timeline-playhead').forEach(line=>{line.style.left=position})}
let storySeekSequence=0,storyCameraState=null,storyCameraTime=null,storyCameraSceneId=null;
async function seekStoryTimeline(time){
 if(!storyTimelineData)return;
 if(storyPlaybackTimer!==null&&!storyPlaybackTicking)pauseStoryPlayback();
 const duration=Number(storyTimelineData.duration_seconds)||0;
 const target=Math.max(0,Math.min(duration,Number(time)||0));
 const input=$('storyTimelineTime');
 input.value=String(target);
 $('storyTimelineTimeLabel').textContent=target.toFixed(2)+'s / '+duration.toFixed(2)+'s';
 const scenes=storyTimelineData.scenes||[];
 let scene=scenes.find(item=>item.start_seconds<=target&&target<item.end_seconds);
 if(!scene&&scenes.length&&target>=scenes[scenes.length-1].end_seconds)scene=scenes[scenes.length-1];
 const sequence=++storySeekSequence;
 if(scene){
  const local=Math.min(Number(scene.duration_seconds)||0,Math.max(0,target-scene.start_seconds));
  $('storyTimelineSceneLabel').textContent=scene.title+' · '+local.toFixed(2)+'s local';
  try{
   if(!sceneState||selectedProjectSceneId!==scene.scene_id)await selectProjectScene(scene.scene_id);
   if(sequence!==storySeekSequence)return;
   const previewTimeline=storyTimelineData.preview_timeline||{id:'story-preview-'+scene.scene_id,duration_seconds:Math.max(0.1,Number(storyTimelineData.duration_seconds)||1),clips:[],transitions:[],events:[]};
   const sceneRequest=readScene();
   const sceneChanged=storyCameraSceneId!==scene.scene_id;
   const resetCamera=sceneChanged||storyCameraTime===null||target<storyCameraTime;
   const previousTime=resetCamera?-1:storyCameraTime;
   const previousCamera=resetCamera?null:storyCameraState;
   const frame=await call('/api/v1/scenes/frame',{method:'POST',body:JSON.stringify({scene:sceneRequest,timeline:previewTimeline,time_seconds:target,previous_time_seconds:previousTime,previous_camera:previousCamera,camera_smoothing_seconds:0.35,camera_dead_zone:0.06})});
   if(sequence!==storySeekSequence)return;
   storyCameraState=frame.camera_state||null;
   storyCameraTime=target;
   storyCameraSceneId=scene.scene_id;
   if(storyFramePreviewUrl)URL.revokeObjectURL(storyFramePreviewUrl);
   storyFramePreviewUrl=URL.createObjectURL(new Blob([frame.svg],{type:'image/svg+xml'}));
   const img=document.createElement('img');
   img.alt='Story frame at '+target.toFixed(2)+' seconds · '+scene.title;
   img.src=storyFramePreviewUrl;
   $('storyFramePreview').replaceChildren(img);
   drawCameraOverview(sceneRequest,frame.camera_viewport,frame.character_positions,frame.loose_prop_positions);
   $('storyTimelineStatus').textContent='Rendered '+scene.title+' at '+local.toFixed(2)+'s scene time · '+target.toFixed(2)+'s story time'+(storyTimelineData.preview_timeline?'':' · static composition (no animation clips saved)');
  }catch(error){
   if(sequence===storySeekSequence)$('storyTimelineStatus').textContent='Story frame preview failed: '+error.message;
  }
 }else $('storyTimelineSceneLabel').textContent='No scene at this time';
 updateStoryTimelinePlayhead();
}
async function loadStoryTimeline(notify=true){if(!s.p)return;sceneSelectionSequence++;const loadSequence=++storyTimelineLoadSequence;pauseStoryPlayback();storySeekSequence++;storyCameraState=null;storyCameraTime=null;storyCameraSceneId=null;if(storyFramePreviewUrl)URL.revokeObjectURL(storyFramePreviewUrl);storyFramePreviewUrl=null;$('storyFramePreview').replaceChildren(Object.assign(document.createElement('div'),{className:'story-frame-placeholder',textContent:'Rendering first story frame…'}));for(const player of storyPlaybackAudioPlayers.values()){player.pause();player.removeAttribute('src');player.load()}storyPlaybackAudioPlayers.clear();const button=$('storyTimelineReload');if(button)button.disabled=true;try{const timeline=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/story-timeline');if(loadSequence!==storyTimelineLoadSequence)return;storyTimelineData=timeline;const input=$('storyTimelineTime');input.max=String(storyTimelineData.duration_seconds||0);input.value='0';input.disabled=!(storyTimelineData.duration_seconds>0);$('storyTimelinePlay').disabled=input.disabled;$('storyTimelinePause').disabled=true;renderStoryTimelineTracks();seekStoryTimeline(0);const versions=storyTimelineData.versions||{};$('storyTimelineStatus').textContent='Draft v'+(versions.draft||0)+' · animation v'+(versions.animation||0)+' · dialogue v'+(versions.dialogue||0)+' · audio mix v'+(versions.production_audio||0);if(notify)say('Loaded unified story timeline.','good')}catch(error){if(loadSequence!==storyTimelineLoadSequence)return;storyTimelineData=null;$('storyTimelinePlay').disabled=true;$('storyTimelinePause').disabled=true;$('storyTimelineTracks').textContent='Unified timeline unavailable: '+error.message;$('storyTimelineStatus').textContent=error.message}finally{if(loadSequence===storyTimelineLoadSequence&&button)button.disabled=false}}
$('storyTimelineTime').addEventListener('input',()=>{pauseStoryPlayback();seekStoryTimeline(Number($('storyTimelineTime').value))});
$('storyTimelinePlay').onclick=startStoryPlayback;
$('storyTimelinePause').onclick=pauseStoryPlayback;
$('storyTimelineReload').onclick=()=>loadStoryTimeline(true);
function projectScenes(){return s.p?.draft?.scenes||[]}
function updateProjectSceneLabel(){const item=projectScenes().find(scene=>scene.scene_id===selectedProjectSceneId);$('projectSceneStatus').textContent=item?(item.title+' · '+(savedSceneRequests[item.scene_id]?'composition loaded':'starter layout')):'No project scene selected'}
async function starterForProjectScene(item){const data=await call('/api/v1/studio/scenes/starter');const scene=data.scene;scene.id=item.scene_id;scene.title=item.title||scene.title;return scene}
async function selectProjectScene(sceneId){
 if(!s.p)return;
 const sequence=++sceneSelectionSequence;
 if(sceneState&&selectedProjectSceneId){savedSceneRequests[selectedProjectSceneId]={...readScene(),id:selectedProjectSceneId};}
 const item=projectScenes().find(scene=>scene.scene_id===sceneId);if(!item)return;
 const nextScene=savedSceneRequests[sceneId]?JSON.parse(JSON.stringify(savedSceneRequests[sceneId])):await starterForProjectScene(item);
 if(sequence!==sceneSelectionSequence)return;
 selectedProjectSceneId=sceneId;
 sceneState=nextScene;
 sceneState.id=sceneId;sceneState.title=item.title||sceneState.title;
 writeScene();populateSceneControls();await renderScenePreview(sequence);
 if(sequence!==sceneSelectionSequence)return;
 $('projectSceneSelect').value=sceneId;updateProjectSceneLabel();
}
async function loadProjectSceneCompositions(notify=true){
 if(!s.p){if(notify)say('Select a project first.','error');return}
 sceneSelectionSequence++;
 try{
  const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/scenes');
  sceneCompositionVersion=data.version||0;savedSceneRequests=data.scene_requests||{};
  $('sceneCompositionVersion').textContent='Saved scene layouts v'+sceneCompositionVersion+' · '+Object.keys(savedSceneRequests).length+' scenes';
  const scenes=projectScenes();
  $('projectSceneSelect').replaceChildren(...scenes.map(item=>{const option=document.createElement('option');option.value=item.scene_id;option.textContent=item.title+' · '+item.scene_id;return option}));
  selectedProjectSceneId=null;
  if(scenes.length)await selectProjectScene(scenes[0].scene_id);
  else {sceneState=null;$('projectSceneSelect').replaceChildren();await loadSceneStarter()}
  $('sceneCompositionSave').disabled=false;
  $('sceneAutoCompose').disabled=false;
  $('productionPrepare').disabled=s.p.status==='approved';
  $('productionRender').disabled=!Object.keys(savedSceneRequests).length;
  if(notify)say(Object.keys(savedSceneRequests).length?'Loaded saved scene compositions.':'No saved scene compositions yet; each story scene starts with its own editable layout.','good');
 }catch(e){say(e.message,'error')}
}
async function autoComposeProjectScenes(){
 if(!s.p){say('Select a project before automatic scene composition.','error');return}
 
 const button=$('sceneAutoCompose');button.disabled=true;
 try{
  const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/scenes/auto-compose',{method:'POST',body:JSON.stringify({expected_version:sceneCompositionVersion,updated_by:'studio-autonomous-composer',overwrite_existing:false,asset_policies:{scenes:$('sceneAssetPolicy').value,characters:$('characterAssetPolicy').value}})});
  sceneCompositionVersion=data.version;savedSceneRequests=data.scene_requests||{};
  $('sceneCompositionVersion').textContent='Saved scene layouts v'+sceneCompositionVersion+' · '+Object.keys(savedSceneRequests).length+' scenes';
  const scenes=projectScenes();
  $('projectSceneSelect').replaceChildren(...scenes.map(item=>{const option=document.createElement('option');option.value=item.scene_id;option.textContent=item.title+' · '+item.scene_id;return option}));
  selectedProjectSceneId=null;
  if(scenes.length)await selectProjectScene(scenes[0].scene_id);
  const generated=data.generated_scene_ids||[],preserved=data.preserved_scene_ids||[];
  const reused=(data.asset_resolution||[]).filter(item=>item.reused);
  const reuseNote=reused.length?' Reused '+reused.length+' saved visual asset(s): '+reused.map(item=>item.name).join(', ')+'.':'';
  $('productionRender').disabled=true;
  if(!generated.length)say('All scene layouts already exist; preserved '+preserved.length+' existing layouts.'+reuseNote,'good');
  else say('Automatically composed '+generated.length+' missing scenes and preserved '+preserved.length+' existing layouts.'+reuseNote+' Review the scenes, then approve the story.','good');
 }catch(e){say(e.message,'error')}
 finally{button.disabled=false}
}
function renderProductionAudioDiagnostics(workflow){
 const host=$('productionDiagnostics');
 const stages=workflow?.stages||[];
 const stage=stages.find(item=>item.name==='check_audio'||item.id==='check_audio');
 const dialogueStage=stages.find(item=>item.name==='author_dialogue'||item.id==='author_dialogue');
 const renderStage=stages.find(item=>item.name==='render_mp4'||item.id==='render_mp4');
 const coverage=dialogueStage?.scene_coverage;
 const renderQuality=renderStage?.quality_report;
 const hasRenderQuality=renderQuality&&typeof renderQuality==='object';
 const hasAudioDiagnostics=stage&&(Array.isArray(stage.quality_metrics)||Array.isArray(stage.quality_warnings));
 if(!hasAudioDiagnostics&&!hasRenderQuality&&!coverage){
  host.replaceChildren();host.hidden=true;return;
 }
 host.replaceChildren();host.hidden=false;
 if(coverage){
  const coverageHeading=document.createElement('strong');coverageHeading.textContent='Dialogue scene coverage';host.append(coverageHeading);
  const covered=Number(coverage.covered_scene_count||0),total=Number(coverage.scene_count||0);
  const coverageStatus=document.createElement('div');
  coverageStatus.textContent='Spoken dialogue in '+covered+' of '+total+' scenes ('+(Number(coverage.coverage_ratio||0)*100).toFixed(1)+'%).';
  host.append(coverageStatus);
  const sceneDetails=Array.isArray(coverage.scenes)?coverage.scenes:[];
  if(sceneDetails.length){
   const sceneList=document.createElement('ul');
   for(const scene of sceneDetails){
    const item=document.createElement('li');
    const cueCount=Number(scene.cue_count||0);
    item.textContent=String(scene.scene_id||'Scene')+' · '+cueCount+' dialogue cue'+(cueCount===1?'':'s')+(cueCount===0?' · no dialogue':'');
    sceneList.append(item);
   }
   host.append(sceneList);
  }
  const silent=Array.isArray(coverage.silent_scene_ids)?coverage.silent_scene_ids:[];
  if(silent.length){
   const silentLabel=document.createElement('div');silentLabel.className='muted';silentLabel.textContent='Scenes without dialogue cues: '+silent.map(String).join(', ');host.append(silentLabel);
  }
  const unassigned=Array.isArray(coverage.unassigned_cue_ids)?coverage.unassigned_cue_ids:[];
  const unassignedCount=Number(coverage.unassigned_cue_count||unassigned.length||0);
  if(unassignedCount>0){
   const unassignedLabel=document.createElement('div');unassignedLabel.className='muted';
   unassignedLabel.textContent='Dialogue cues outside all scene intervals: '+(unassigned.length?unassigned.map(String).join(', '):unassignedCount+' cue(s)');
   host.append(unassignedLabel);
  }
 }
 if(hasRenderQuality){
  const renderHeading=document.createElement('strong');renderHeading.textContent='Final MP4 quality check';host.append(renderHeading);
  if(renderQuality.status==='skipped'){
   const skipped=document.createElement('div');
   skipped.textContent='Full decode quality scan skipped for faster export. Final MP4 structural validation still ran.';
   host.append(skipped);
  }else{
  const blackSegments=Array.isArray(renderQuality.black_segments)?renderQuality.black_segments:[];
  const silenceSegments=Array.isArray(renderQuality.silence_segments)?renderQuality.silence_segments:[];
  const peak=Number.isFinite(renderQuality.peak_level_dbfs)?renderQuality.peak_level_dbfs.toFixed(2)+' dBFS':'not measured';
  const renderStatus=document.createElement('div');
  renderStatus.textContent='Status: '+(renderStage.quality_status||'not reported')+' · '+blackSegments.length+' sustained black segment(s) · '+silenceSegments.length+' sustained silent segment(s) · peak '+peak+(renderQuality.clipping_detected===true?' · clipping likely':'');
  host.append(renderStatus);
  const renderWarnings=Array.isArray(renderQuality.warnings)?renderQuality.warnings:[];
  if(renderWarnings.length){
   const warningList=document.createElement('ul');
   for(const warning of renderWarnings){const item=document.createElement('li');item.textContent=String(warning);warningList.append(item)}
   host.append(warningList);
  }else{
   const cleanRender=document.createElement('div');cleanRender.textContent='No final MP4 quality warnings reported.';host.append(cleanRender);
  }
  const segments=[...blackSegments.map(item=>({...item,kind:'black video'})),...silenceSegments.map(item=>({...item,kind:'silent audio'}))].slice(0,20);
  if(segments.length){
   const segmentList=document.createElement('ul');
   for(const segment of segments){
    const item=document.createElement('li');
    item.textContent=segment.kind+' · '+Number(segment.start_seconds).toFixed(2)+'–'+Number(segment.end_seconds).toFixed(2)+'s ('+Number(segment.duration_seconds).toFixed(2)+'s)';
    segmentList.append(item);
   }
   host.append(segmentList);
  }
  }
 }
 if(!hasAudioDiagnostics)return;
 const heading=document.createElement('strong');heading.textContent='Dialogue & soundtrack signal check';host.append(heading);
 const status=document.createElement('div');
 status.textContent='Status: '+(stage.quality_status||'not reported')+(stage.detail?' · '+stage.detail:'');
 host.append(status);
 const metrics=Array.isArray(stage.quality_metrics)?stage.quality_metrics:[];
 if(metrics.length){
  const list=document.createElement('ul');
  for(const metric of metrics){
   const item=document.createElement('li');
   const duration=Number.isFinite(metric.duration_seconds)?metric.duration_seconds.toFixed(2)+'s':'duration unavailable';
   const inspected=Number.isFinite(metric.inspected_duration_seconds)?metric.inspected_duration_seconds.toFixed(2)+'s inspected':'inspection duration unavailable';
   const signal=metric.status==='inspected'
    ?' · '+metric.channels+' ch · '+metric.sample_rate_hz+' Hz · peak '+metric.peak+' · RMS '+metric.rms+' · DC offset '+Number(metric.dc_offset||0).toFixed(3)+' · clipped '+(Number(metric.clipped_sample_ratio||0)*100).toFixed(3)+'%'
    :' · '+(metric.status||'not inspected');
   item.textContent=String(metric.file||'WAV file')+' · '+duration+' · '+inspected+signal+(metric.truncated_data===true?' · TRUNCATED WAV DATA':'')+(metric.inspection_complete===false?' · partial inspection':'');
   list.append(item);
   const notes=Array.isArray(metric.warnings)?metric.warnings:[];
   for(const warning of notes){const note=document.createElement('div');note.className='muted';note.textContent='  '+String(warning);item.append(note)}
  }
  host.append(list);
 }else{
  const empty=document.createElement('div');empty.textContent='No WAV files were available for signal-level inspection.';host.append(empty);
 }
 const warnings=Array.isArray(stage.quality_warnings)?stage.quality_warnings:[];
 if(warnings.length){
  const label=document.createElement('strong');label.textContent='Review warnings';host.append(label);
  const list=document.createElement('ul');
  for(const warning of warnings){const item=document.createElement('li');item.textContent=String(warning);list.append(item)}
  host.append(list);
 }else{
  const clean=document.createElement('div');clean.textContent='No WAV signal-quality warnings reported.';host.append(clean);
 }
}
async function watchProductionPreparation(storyId,workflowId){
 const url=api+'/'+encodeURIComponent(storyId)+'/production-workflows/'+encodeURIComponent(workflowId);
 if(typeof EventSource!=='undefined'){
  const live=await new Promise(resolve=>{
   const source=new EventSource(url+'/events');let settled=false;
   const finish=value=>{if(settled)return;settled=true;source.close();resolve(value)};
   source.addEventListener('workflow',event=>{
    try{
     const current=JSON.parse(event.data);
     renderProductionAudioDiagnostics(current);
     $('productionStatus').textContent='Production preparation · '+current.completed_stages+'/'+current.total_stages+' stages · '+current.status;
     if(current.status==='failed')setProductionRetry(workflowId);else if(current.status==='awaiting_approval')setProductionRetry(null);
     if(['awaiting_approval','failed'].includes(current.status))finish(current);
    }catch(error){finish(null)}
   });
   source.onerror=()=>finish(null);
  });
  if(live)return live;
 }
 for(let attempt=0;attempt<600;attempt++){
  await new Promise(resolve=>setTimeout(resolve,500));
  const current=await call(url);
  renderProductionAudioDiagnostics(current);
  $('productionStatus').textContent='Production preparation · '+current.completed_stages+'/'+current.total_stages+' stages · '+current.status;
  if(current.status==='failed')setProductionRetry(workflowId);else if(current.status==='awaiting_approval')setProductionRetry(null);
  if(['awaiting_approval','failed'].includes(current.status))return current;
 }
 return null;
}
async function prepareAutonomousProduction(){
 if(!s.p){say('Select a project before preparing production.','error');return}
 if(s.p.status==='approved'){say('Production preparation is only available before approval.','error');return}
 
 const button=$('productionPrepare');button.disabled=true;setProductionRetry(null);$('productionStatus').textContent='Starting autonomous production preparation…';
 try{
  const storyId=s.p.story_id;
  const job=await call(api+'/'+encodeURIComponent(storyId)+'/production-workflows',{method:'POST',body:JSON.stringify({generate_missing_backgrounds:$('productionGenerateBackgrounds').checked,max_generated_images:Number($('productionMaxGeneratedImages').value),generate_missing_dialogue:$('productionGenerateDialogue').checked})});
  $('productionStatus').textContent='Production workflow '+job.id+' · '+job.status;
  const current=await watchProductionPreparation(storyId,job.id);
  if(!current){say('Production preparation is still running. Refresh the workflow status shortly.','good');return}
  if(current.status==='failed')throw Error(current.error||'Production preparation failed.');
  say('Production is prepared. Review the scenes and approve the project to start MP4 rendering automatically.','good');
 }catch(e){say(e.message,'error');$('productionStatus').textContent=e.message}
 finally{button.disabled=s.p?.status==='approved'}
}
async function refreshProductionWorkflowStatus(){
 if(!s.p)return;
 try{
  const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/production-workflows');
  const latest=data.workflows?.[0];
  if(latest?.id){const detail=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/production-workflows/'+encodeURIComponent(latest.id));renderProductionAudioDiagnostics(detail)}else renderProductionAudioDiagnostics(null);
  if(latest?.status==='failed')setProductionRetry(latest.id);
  else setProductionRetry(null);
 }catch(e){setProductionRetry(null)}
}
async function retryProductionPreparation(){
 if(!s.p||!failedProductionWorkflowId)return;
 const storyId=s.p.story_id,workflowId=failedProductionWorkflowId,button=$('productionRetry');
 button.disabled=true;$('productionStatus').textContent='Retrying production workflow…';
 try{
  const current=await call(api+'/'+encodeURIComponent(storyId)+'/production-workflows/'+encodeURIComponent(workflowId)+'/retry',{method:'POST'});
  renderProductionAudioDiagnostics(current);
  if(current.status==='rendering'){
   for(let attempt=0;attempt<600;attempt++){
    const latest=await call(api+'/'+encodeURIComponent(storyId)+'/production-workflows/'+encodeURIComponent(workflowId));
    if(latest.status==='rendering')await renderProductionWorkflowProgress(latest,'Production retry');
    else $('productionStatus').textContent='Production retry · '+latest.status;
    if(latest.status==='completed'){
     setProductionRetry(null);
     const link=document.createElement('a');link.href=latest.download_url;link.textContent='Download production MP4';link.style.display='inline-block';link.style.marginLeft='8px';$('productionStatus').append(link);say('Production MP4 is ready.','good');return;
    }
    if(latest.status==='failed'){setProductionRetry(workflowId);throw Error(latest.error||'Production retry failed.')}
    await new Promise(resolve=>setTimeout(resolve,1000));
   }
   throw Error('Production render is still running. Refresh the workflow status shortly.');
  }
  const prepared=await watchProductionPreparation(storyId,workflowId);
  if(!prepared){say('Production preparation is still running. Refresh the workflow status shortly.','good');return}
  if(prepared.status==='failed')throw Error(prepared.error||'Production preparation failed.');
  setProductionRetry(null);
  say('Production is prepared. Review the scenes and approve the project to start MP4 rendering automatically.','good');
 }catch(e){$('productionStatus').textContent=e.message;say(e.message,'error')}
 finally{button.disabled=false}
}
async function renderProductionWorkflowProgress(workflow,prefix){
 const host=$('productionStatus'),label=prefix||'Autonomous production';
 host.replaceChildren();
 const heading=document.createElement('div');heading.className='muted';
 const bar=document.createElement('progress');bar.max=100;bar.value=0;
 bar.setAttribute('aria-label','Autonomous production MP4 render progress');
 bar.style.display='block';bar.style.width='min(100%, 560px)';bar.style.height='18px';bar.style.margin='8px 0';
 const detail=document.createElement('div');detail.className='muted';detail.setAttribute('aria-live','polite');
 host.append(heading,bar,detail);
 if(!workflow.render_job_id){heading.textContent=label+' · rendering · starting render job…';detail.textContent='Waiting for render job assignment.';return}
 try{
  const job=await call('/api/v1/render-jobs/'+encodeURIComponent(workflow.render_job_id));
  const total=Number(job.total_units)||0,completed=Number(job.completed_units)||0;
  const percent=total?Math.max(0,Math.min(100,Math.round((Number(job.progress)||0)*100))):0;
  heading.textContent=label+' · rendering · '+percent+'%';
  bar.value=percent;bar.setAttribute('aria-valuetext',percent+' percent');
  detail.textContent=total?completed.toLocaleString()+' / '+total.toLocaleString()+' render units completed':'Waiting for render worker…';
 }catch(error){
  heading.textContent=label+' · rendering · connecting to render worker…';
  detail.textContent='Progress will appear when the render job becomes available.';
 }
}
async function watchAutonomousProduction(){
 if(!s.p)return;
 try{
  const list=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/production-workflows');
  const workflow=list.workflows?.[0];if(!workflow||!['rendering','completed','failed'].includes(workflow.status))return;
  for(let attempt=0;attempt<600;attempt++){
   const current=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/production-workflows/'+encodeURIComponent(workflow.id));
   if(current.status==='rendering')await renderProductionWorkflowProgress(current,'Autonomous production');
   else $('productionStatus').textContent='Autonomous production · '+current.status;
   if(current.status==='completed'){
    setProductionRetry(null);
    const link=document.createElement('a');link.href=current.download_url;link.textContent='Download production MP4';link.style.display='inline-block';link.style.marginLeft='8px';$('productionStatus').append(link);say('Autonomous production MP4 is ready.','good');return;
   }
   if(current.status==='failed'){setProductionRetry(workflow.id);throw Error(current.error||'Autonomous production failed.');}
   await new Promise(resolve=>setTimeout(resolve,1000));
  }
 }catch(e){say(e.message,'error')}
}
async function resetSelectedProjectScene(){
 const item=projectScenes().find(scene=>scene.scene_id===selectedProjectSceneId);
 if(!item){await loadSceneStarter();return}
 sceneState=await starterForProjectScene(item);savedSceneRequests[item.scene_id]=JSON.parse(JSON.stringify(sceneState));
 writeScene();populateSceneControls();await renderScenePreview();updateProjectSceneLabel();
 say('Reset '+item.title+' to its starter composition. Save project scenes to persist the reset.','good');
}
async function persistProjectSceneCompositions(){
 if(!s.p)throw Error('Select a project before saving scene compositions.');
 if(!selectedProjectSceneId)throw Error('Choose a project scene first.');
 // The editor textarea is the live source of truth. Persist it immediately
 // before export so the MP4 cannot silently use an older database snapshot.
 savedSceneRequests[selectedProjectSceneId]={...readScene(),id:selectedProjectSceneId};
 const requests={};
 for(const item of projectScenes()){
  const composition=savedSceneRequests[item.scene_id]||await starterForProjectScene(item);
  requests[item.scene_id]={...composition,id:item.scene_id,title:item.title||composition.title};
 }
 const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/scenes',{method:'PUT',body:JSON.stringify({scene_requests:requests,expected_version:sceneCompositionVersion,updated_by:'studio-editor'})});
 sceneCompositionVersion=data.version;savedSceneRequests=data.scene_requests;
 $('sceneCompositionVersion').textContent='Saved scene layouts v'+sceneCompositionVersion+' · '+Object.keys(savedSceneRequests).length+' scenes';
 $('productionRender').disabled=!Object.keys(savedSceneRequests).length;
 updateProjectSceneLabel();
 return data;
}
async function saveProjectSceneCompositions(){
 try{
  const data=await persistProjectSceneCompositions();
  say('Saved '+Object.keys(data.scene_requests).length+' independent scene compositions as version '+sceneCompositionVersion+'.','good');
 }catch(e){say(e.message,'error')}
}
async function cancelProductionRender(){
 if(!activeProductionJobId)return;
 const button=$('productionCancel');button.disabled=true;
 try{
  const jobId=activeProductionJobId;
  const current=await call('/api/v1/render-jobs/'+encodeURIComponent(jobId)+'/cancel',{method:'POST'});
  $('productionStatus').textContent='Render job '+jobId+' · '+current.status+' · cancellation requested';
  say('Cancellation requested for production render '+jobId+'.');
 }catch(e){$('productionStatus').textContent=e.message;say(e.message,'error');button.disabled=false}
}
async function loadProductionAudioMix(notify=false){if(!s.p)return;try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/audio-mix');productionAudioTracks=data.tracks||[];productionAudioVersion=data.version||0;productionAudioDirty=false;$('productionAudioVersion').textContent='Saved mix v'+productionAudioVersion;$('productionAudioPersist').disabled=false;$('productionAudioReload').disabled=false;clearProductionAudioEditor();if(notify)say('Loaded saved production audio mix.','good')}catch(e){say(e.message,'error')}}
async function saveProductionAudioMix(){if(!s.p){say('Select a project before saving its audio mix.','error');return}try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/audio-mix',{method:'PUT',body:JSON.stringify({tracks:productionAudioTracks,expected_version:productionAudioVersion,updated_by:'studio-editor'})});productionAudioTracks=data.tracks;productionAudioVersion=data.version;productionAudioDirty=false;$('productionAudioVersion').textContent='Saved mix v'+productionAudioVersion;renderProductionAudioTracks();say('Saved '+productionAudioTracks.length+' production audio tracks as mix version '+productionAudioVersion+'.','good')}catch(e){say(e.message,'error')}}
function clearProductionAudioEditor(){selectedProductionAudioIndex=null;productionAudioAutomation=[];renderProductionAudioKeyframes();$('productionAudioFile').value='';$('productionAudioStart').value='0';$('productionAudioVolume').value='1';$('productionAudioTrimStart').value='0';$('productionAudioTrimEnd').value='';$('productionAudioRole').value='effects';$('productionAudioDucking').checked=false;$('productionAudioThreshold').value='0.05';$('productionAudioRatio').value='8';$('productionAudioAttack').value='20';$('productionAudioRelease').value='250';$('productionAudioSave').textContent='Add audio track';renderProductionAudioTracks()}
function addProductionAudioKeyframe(){const time_seconds=Number($('productionAudioKeyTime').value),value=Number($('productionAudioKeyValue').value);if(!Number.isFinite(time_seconds)||time_seconds<0||time_seconds>86400||!Number.isFinite(value)||value<0||value>2){say('Keyframe time must be 0–86400 seconds and volume must be 0–2.','error');return}if(productionAudioAutomation.length>=64){say('A maximum of 64 volume keyframes is allowed per track.','error');return}if(productionAudioAutomation.some(frame=>frame.time_seconds===time_seconds)){say('A volume keyframe already exists at that time.','error');return}productionAudioAutomation.push({time_seconds,value});productionAudioAutomation.sort((a,b)=>a.time_seconds-b.time_seconds);renderProductionAudioKeyframes()}
function renderProductionAudioKeyframes(){const host=$('productionAudioKeyframes');if(!host)return;if(!productionAudioAutomation.length){host.textContent='No volume automation keyframes.'}else{host.replaceChildren(...productionAudioAutomation.map((frame,index)=>{const row=document.createElement('div');row.className='audio-track-row';const label=document.createElement('span');label.textContent=frame.time_seconds.toFixed(2)+'s · '+frame.value.toFixed(2)+'×';const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.setAttribute('aria-label','Remove volume keyframe at '+frame.time_seconds.toFixed(2)+' seconds');remove.onclick=()=>{productionAudioAutomation.splice(index,1);renderProductionAudioKeyframes()};row.append(label,remove);return row}))}const svg=$('productionAudioWaveform').querySelector('svg');if(svg)renderProductionAudioAutomationCurve(svg)}
function renderProductionAudioAutomationCurve(svg){let group=svg.querySelector('#productionAudioAutomationCurve');if(!group){group=document.createElementNS('http://www.w3.org/2000/svg','g');group.id='productionAudioAutomationCurve';svg.append(group)}group.replaceChildren();if(!productionAudioWaveformDuration)return;const visible=productionAudioAutomation.map((frame,index)=>({...frame,index})).filter(frame=>frame.time_seconds<=productionAudioWaveformDuration);const path=document.createElementNS('http://www.w3.org/2000/svg','polyline');path.setAttribute('points',visible.map(frame=>(4+frame.time_seconds/productionAudioWaveformDuration*632).toFixed(2)+','+(88-frame.value/2*76).toFixed(2)).join(' '));path.setAttribute('fill','none');path.setAttribute('stroke','#ffd166');path.setAttribute('stroke-width','2.5');path.setAttribute('stroke-linejoin','round');group.append(path);let dragging=null;for(const frame of visible){const point=document.createElementNS('http://www.w3.org/2000/svg','circle');point.setAttribute('cx',(4+frame.time_seconds/productionAudioWaveformDuration*632).toFixed(2));point.setAttribute('cy',(88-frame.value/2*76).toFixed(2));point.setAttribute('r','5');point.setAttribute('fill','#ffd166');point.setAttribute('stroke','#172230');point.setAttribute('stroke-width','2');point.setAttribute('tabindex','0');point.setAttribute('role','slider');point.setAttribute('aria-label','Volume '+frame.value.toFixed(2)+' at '+frame.time_seconds.toFixed(2)+' seconds');point.setAttribute('aria-valuemin','0');point.setAttribute('aria-valuemax','2');point.setAttribute('aria-valuenow',String(frame.value));point.setAttribute('aria-valuetext',frame.value.toFixed(2)+'× at '+frame.time_seconds.toFixed(2)+' seconds');point.addEventListener('keydown',event=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key))return;event.preventDefault();event.stopPropagation();const target=productionAudioAutomation[frame.index],previous=productionAudioAutomation[frame.index-1],next=productionAudioAutomation[frame.index+1],minimum=previous?previous.time_seconds+0.01:0,maximum=next?next.time_seconds-0.01:productionAudioWaveformDuration,timeStep=event.shiftKey?0.5:0.1,valueStep=event.shiftKey?0.1:0.05;if(event.key==='ArrowLeft')target.time_seconds=Math.max(minimum,Number((target.time_seconds-timeStep).toFixed(2)));if(event.key==='ArrowRight')target.time_seconds=Math.min(maximum,Number((target.time_seconds+timeStep).toFixed(2)));if(event.key==='ArrowUp')target.value=Math.min(2,Number((target.value+valueStep).toFixed(3)));if(event.key==='ArrowDown')target.value=Math.max(0,Number((target.value-valueStep).toFixed(3)));if(event.key==='Home')target.value=0;if(event.key==='End')target.value=2;const cx=4+target.time_seconds/productionAudioWaveformDuration*632,cy=88-target.value/2*76;point.setAttribute('cx',cx.toFixed(2));point.setAttribute('cy',cy.toFixed(2));point.setAttribute('aria-valuenow',String(target.value));point.setAttribute('aria-valuetext',target.value.toFixed(2)+'× at '+target.time_seconds.toFixed(2)+' seconds');point.setAttribute('aria-label','Volume '+target.value.toFixed(2)+' at '+target.time_seconds.toFixed(2)+' seconds');path.setAttribute('points',visible.map(item=>{const current=productionAudioAutomation[item.index];return (4+current.time_seconds/productionAudioWaveformDuration*632).toFixed(2)+','+(88-current.value/2*76).toFixed(2)}).join(' '));const pointIndex=visible.findIndex(item=>item.index===frame.index);renderProductionAudioKeyframes();group.querySelectorAll('circle')[pointIndex]?.focus()});point.style.cursor='grab';point.addEventListener('pointerdown',event=>{event.preventDefault();event.stopPropagation();dragging=frame.index;point.setPointerCapture(event.pointerId)});point.addEventListener('pointermove',event=>{if(dragging===null||!point.hasPointerCapture(event.pointerId))return;const rect=svg.getBoundingClientRect(),x=(event.clientX-rect.left)/rect.width*640,y=(event.clientY-rect.top)/rect.height*96,previous=productionAudioAutomation[dragging-1],next=productionAudioAutomation[dragging+1],minimum=previous?previous.time_seconds+0.01:0,maximum=next?next.time_seconds-0.01:productionAudioWaveformDuration;const time=Math.max(minimum,Math.min(maximum,Math.max(0,Math.min(productionAudioWaveformDuration,(x-4)/632*productionAudioWaveformDuration))));const value=Math.max(0,Math.min(2,2*(88-y)/76));productionAudioAutomation[dragging]={time_seconds:Number(time.toFixed(2)),value:Number(value.toFixed(3))};const points=Array.from(group.querySelectorAll('circle'));for(const [position,item] of visible.entries()){const current=productionAudioAutomation[item.index],cx=4+current.time_seconds/productionAudioWaveformDuration*632,cy=88-current.value/2*76;points[position]?.setAttribute('cx',cx.toFixed(2));points[position]?.setAttribute('cy',cy.toFixed(2));points[position]?.setAttribute('aria-label','Volume '+current.value.toFixed(2)+' at '+current.time_seconds.toFixed(2)+' seconds');points[position]?.setAttribute('aria-valuenow',String(current.value));points[position]?.setAttribute('aria-valuetext',current.value.toFixed(2)+'× at '+current.time_seconds.toFixed(2)+' seconds')}path.setAttribute('points',visible.map(item=>{const current=productionAudioAutomation[item.index];return (4+current.time_seconds/productionAudioWaveformDuration*632).toFixed(2)+','+(88-current.value/2*76).toFixed(2)}).join(' '))});point.addEventListener('pointerup',()=>{if(dragging!==null){const editedIndex=dragging;dragging=null;renderProductionAudioKeyframes();group.querySelectorAll('circle')[visible.findIndex(item=>item.index===editedIndex)]?.focus()}});point.addEventListener('pointercancel',()=>{if(dragging!==null){const editedIndex=dragging;dragging=null;renderProductionAudioKeyframes();group.querySelectorAll('circle')[visible.findIndex(item=>item.index===editedIndex)]?.focus()}});group.append(point)}}
function renderProductionAudioTracks(){const host=$('productionAudioList');$('productionAudioCount').textContent=productionAudioTracks.length+' / 16 tracks';if(!productionAudioTracks.length){host.textContent='No custom production audio tracks.';return}host.replaceChildren(...productionAudioTracks.map((track,index)=>{const row=document.createElement('div');row.className='audio-track-row'+(index===selectedProductionAudioIndex?' selected':'');const label=document.createElement('span');const duck=track.ducking?' · duck '+track.ducking.ratio+'×':'',start=Number(track.start_seconds).toFixed(2)+'s',volume=Number(track.volume).toFixed(2)+'×';label.textContent=(index+1)+'. '+track.file+' · '+track.role+' · '+start+' · '+volume+duck;const actions=document.createElement('div');actions.className='audio-track-actions';const edit=document.createElement('button');edit.type='button';edit.textContent='Edit';edit.setAttribute('aria-label','Edit production audio track '+(index+1)+': '+track.file);edit.onclick=()=>editProductionAudioTrack(index);const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.setAttribute('aria-label','Remove production audio track '+(index+1)+': '+track.file);remove.onclick=()=>{productionAudioTracks.splice(index,1);productionAudioDirty=true;if(selectedProductionAudioIndex===index)clearProductionAudioEditor();else if(selectedProductionAudioIndex!==null&&selectedProductionAudioIndex>index)selectedProductionAudioIndex--;renderProductionAudioTracks()};actions.append(edit,remove);row.append(label,actions);return row}))}

let productionAudioWaveformDuration=0;
function renderProductionAudioTrimSelection(){const svg=$('productionAudioWaveform').querySelector('svg');if(!svg||!productionAudioWaveformDuration)return;const start=Math.max(0,Number($('productionAudioTrimStart').value)||0),rawEnd=$('productionAudioTrimEnd').value,end=rawEnd===''?productionAudioWaveformDuration:Math.min(productionAudioWaveformDuration,Number(rawEnd));const left=4+Math.min(1,start/productionAudioWaveformDuration)*632,right=4+Math.max(0,Math.min(1,end/productionAudioWaveformDuration))*632;const selection=svg.querySelector('#productionAudioTrimSelection');selection.setAttribute('x',left.toFixed(2));selection.setAttribute('width',Math.max(0,right-left).toFixed(2));}
function seekProductionAudioWaveform(time){const player=$('productionAudioPlayer');if(!player.src){$('productionAudioWaveformStatus').textContent='Preview a saved audio track before seeking.';return}const seek=()=>{const limit=Number.isFinite(player.duration)?player.duration:productionAudioWaveformDuration;player.currentTime=Math.max(0,Math.min(limit,time));updateProductionAudioPlayhead(player.currentTime)};if(player.readyState>0)seek();else player.addEventListener('loadedmetadata',seek,{once:true})}
function updateProductionAudioPlayhead(time){const svg=$('productionAudioWaveform').querySelector('svg');if(!svg||!productionAudioWaveformDuration)return;let line=svg.querySelector('#productionAudioPlayhead');if(!line){line=document.createElementNS('http://www.w3.org/2000/svg','line');line.id='productionAudioPlayhead';line.setAttribute('y1','2');line.setAttribute('y2','94');line.setAttribute('stroke','#ff6b6b');line.setAttribute('stroke-width','2');line.setAttribute('pointer-events','none');svg.append(line)}const position=4+Math.max(0,Math.min(productionAudioWaveformDuration,Number(time)||0))/productionAudioWaveformDuration*632;line.setAttribute('x1',position.toFixed(2));line.setAttribute('x2',position.toFixed(2));line.setAttribute('visibility',Number.isFinite(Number(time))&&Number(time)>=0&&Number(time)<=productionAudioWaveformDuration?'visible':'hidden')}
$('productionAudioPlayer').addEventListener('timeupdate',()=>updateProductionAudioPlayhead($('productionAudioPlayer').currentTime));$('productionAudioPlayer').addEventListener('seeked',()=>updateProductionAudioPlayhead($('productionAudioPlayer').currentTime));$('productionAudioPlayer').addEventListener('loadedmetadata',()=>updateProductionAudioPlayhead($('productionAudioPlayer').currentTime));\nfunction previewProductionAudioTrack(){const track=selectedProductionAudioIndex===null?null:productionAudioTracks[selectedProductionAudioIndex];if(!s.p||!track){$('productionAudioWaveformStatus').textContent='Select a saved audio track first.';return}const player=$('productionAudioPlayer');const source=api+'/'+encodeURIComponent(s.p.story_id)+'/audio-preview?file='+encodeURIComponent(track.file);if(player.src!==new URL(source,window.location.href).href)player.src=source;player.load();player.play().catch(error=>{$('productionAudioWaveformStatus').textContent='Playback could not start: '+error.message})}
async function loadProductionAudioWaveform(){const track=selectedProductionAudioIndex===null?null:productionAudioTracks[selectedProductionAudioIndex];if(!s.p||!track){$('productionAudioWaveformStatus').textContent='Select a saved audio track first.';return}const button=$('productionAudioWaveformLoad');button.disabled=true;$('productionAudioWaveformStatus').textContent='Decoding up to 120 seconds…';try{const url=api+'/'+encodeURIComponent(s.p.story_id)+'/audio-waveform?file='+encodeURIComponent(track.file);const data=await call(url);const peaks=data.peaks||[];if(!peaks.length)throw new Error('No waveform samples returned.');productionAudioWaveformDuration=data.duration_seconds;const bars=peaks.map((peak,index)=>{const height=Math.max(1,Math.min(76,Number(peak)*76));const x=4+index*(632/peaks.length),y=(88-height)/2;return '<rect x="'+x.toFixed(2)+'" y="'+y.toFixed(2)+'" width="'+Math.max(1,632/peaks.length-1).toFixed(2)+'" height="'+height.toFixed(2)+'" rx="1" fill="currentColor" opacity=".85"/>'}).join('');$('productionAudioWaveform').innerHTML='<svg viewBox="0 0 640 96" role="group" tabindex="0" aria-keyshortcuts="ArrowLeft ArrowRight Shift+ArrowLeft Shift+ArrowRight Home End" aria-label="Audio waveform. Drag to select trim; shift-click or use arrow keys to seek playback." style="display:block;width:100%;height:96px;touch-action:none;cursor:crosshair;color:var(--accent,#6b9cff)"><line x1="0" y1="48" x2="640" y2="48" stroke="currentColor" opacity=".25"/>'+bars+'<rect id="productionAudioTrimSelection" x="4" y="2" width="632" height="92" fill="#4b8df8" opacity=".18" stroke="#4b8df8" stroke-width="1"/></svg>';$('productionAudioTrimStart').max=data.duration_seconds;$('productionAudioTrimEnd').max=data.duration_seconds;renderProductionAudioTrimSelection();const svg=$('productionAudioWaveform').querySelector('svg');let dragStart=null;const secondsAt=e=>{const rect=svg.getBoundingClientRect(),fraction=Math.max(0,Math.min(1,(e.clientX-rect.left)/rect.width));return fraction*productionAudioWaveformDuration};svg.addEventListener('pointerdown',e=>{if(e.shiftKey){e.preventDefault();const player=$('productionAudioPlayer'),time=secondsAt(e);if(!player.src){$('productionAudioWaveformStatus').textContent='Preview a saved audio track before seeking.';return}seekProductionAudioWaveform(time);$('productionAudioWaveformStatus').textContent='Seek to '+time.toFixed(2)+'s';return}dragStart=secondsAt(e);svg.setPointerCapture(e.pointerId);$('productionAudioTrimStart').value=dragStart.toFixed(2);$('productionAudioTrimEnd').value=dragStart.toFixed(2);renderProductionAudioTrimSelection()});svg.addEventListener('pointermove',e=>{if(dragStart===null)return;const current=secondsAt(e),start=Math.min(dragStart,current),end=Math.max(dragStart,current);$('productionAudioTrimStart').value=start.toFixed(2);$('productionAudioTrimEnd').value=end.toFixed(2);renderProductionAudioTrimSelection()});svg.addEventListener('pointerup',()=>{dragStart=null});svg.addEventListener('pointercancel',()=>{dragStart=null});svg.addEventListener('keydown',e=>{const player=$('productionAudioPlayer');if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();if(!player.src){$('productionAudioWaveformStatus').textContent='Preview a saved audio track before seeking.';return}const current=Number.isFinite(player.currentTime)?player.currentTime:0,step=e.shiftKey?5:1,limit=Math.min(Number.isFinite(player.duration)?player.duration:productionAudioWaveformDuration,productionAudioWaveformDuration);const target=e.key==='Home'?0:e.key==='End'?limit:e.key==='ArrowLeft'?current-step:current+step;seekProductionAudioWaveform(target);$('productionAudioWaveformStatus').textContent='Seek to '+Math.max(0,Math.min(limit,target)).toFixed(2)+'s'});renderProductionAudioKeyframes();updateProductionAudioPlayhead($('productionAudioPlayer').currentTime);$('productionAudioWaveformStatus').textContent=track.file+' · '+data.duration_seconds.toFixed(2)+'s'+(data.truncated?' · first 120s shown':'')+' · drag to select trim'}catch(e){$('productionAudioWaveformStatus').textContent=e.message;$('productionAudioWaveform').textContent='Waveform unavailable.'}finally{button.disabled=false}}
function editProductionAudioTrack(index){const track=productionAudioTracks[index];if(!track)return;selectedProductionAudioIndex=index;productionAudioAutomation=(track.volume_automation||[]).map(frame=>({...frame}));$('productionAudioFile').value=track.file;$('productionAudioStart').value=track.start_seconds;$('productionAudioVolume').value=track.volume;$('productionAudioTrimStart').value=track.source_start_seconds||0;$('productionAudioTrimEnd').value=track.source_end_seconds??'';$('productionAudioRole').value=track.role;$('productionAudioDucking').checked=!!track.ducking;$('productionAudioThreshold').value=track.ducking?.threshold??0.05;$('productionAudioRatio').value=track.ducking?.ratio??8;$('productionAudioAttack').value=track.ducking?.attack_ms??20;$('productionAudioRelease').value=track.ducking?.release_ms??250;$('productionAudioSave').textContent='Update audio track';renderProductionAudioKeyframes();renderProductionAudioTracks()}
function saveProductionAudioTrack(){const file=$('productionAudioFile').value.trim(),start=Number($('productionAudioStart').value),volume=Number($('productionAudioVolume').value),role=$('productionAudioRole').value;if(!file||file.length>240||file.startsWith('/')||file.includes('\\\\')||file.split('/').some(part=>!part||part==='.'||part==='..')||file.includes(':')){say('Enter a safe relative audio path beneath STORYRIG_AUDIO_ROOT.','error');return}if(!Number.isFinite(start)||start<0||start>86400||!Number.isFinite(volume)||volume<0||volume>2){say('Start must be 0–86400 seconds and volume must be 0–2.','error');return}const source_start_seconds=Number($('productionAudioTrimStart').value),sourceEndRaw=$('productionAudioTrimEnd').value,source_end_seconds=sourceEndRaw===''?null:Number(sourceEndRaw);if(!Number.isFinite(source_start_seconds)||source_start_seconds<0||source_start_seconds>86400||(source_end_seconds!==null&&(!Number.isFinite(source_end_seconds)||source_end_seconds<=source_start_seconds||source_end_seconds>86400))){say('Source out must be greater than source in and both must be within 0–86400 seconds.','error');return}const track={file,start_seconds:start,volume,source_start_seconds,source_end_seconds,role,volume_automation:productionAudioAutomation.map(frame=>({...frame}))};if(role==='music'&&$('productionAudioDucking').checked){const threshold=Number($('productionAudioThreshold').value),ratio=Number($('productionAudioRatio').value),attack=Number($('productionAudioAttack').value),release=Number($('productionAudioRelease').value);if(!(threshold>0&&threshold<=1&&ratio>=1&&ratio<=20&&attack>=1&&attack<=2000&&release>=10&&release<=10000)){say('Ducking bounds: threshold >0–1, ratio 1–20, attack 1–2000 ms, release 10–10000 ms.','error');return}track.ducking={threshold,ratio,attack_ms:attack,release_ms:release}}if(selectedProductionAudioIndex===null){productionAudioTracks.push(track)}else productionAudioTracks[selectedProductionAudioIndex]=track;productionAudioDirty=true;clearProductionAudioEditor();say('Production audio track saved in this Studio session.','good')}
function appendProductionQualityReport(host,report){
 if(!report||typeof report!=='object')return;
 const panel=document.createElement('section');panel.className='quality-report';
 const heading=document.createElement('strong');heading.textContent='Media quality';panel.append(heading);
 const black=Array.isArray(report.black_segments)?report.black_segments.length:0;
 const silence=Array.isArray(report.silence_segments)?report.silence_segments.length:0;
 const peak=Number.isFinite(report.peak_level_dbfs)?report.peak_level_dbfs.toFixed(2)+' dBFS':'not measured';
 const summary=document.createElement('div');
 summary.textContent=black+' sustained black segment(s) · '+silence+' sustained silence segment(s) · peak '+peak;
 panel.append(summary);
 const warnings=Array.isArray(report.warnings)?report.warnings:[];
 if(warnings.length){
  const list=document.createElement('ul');
  for(const warning of warnings){const item=document.createElement('li');item.textContent=String(warning);list.append(item)}
  panel.append(list);
 }else{
  const clean=document.createElement('div');clean.textContent='No quality warnings detected.';panel.append(clean);
 }
 host.append(panel);
}
function renderProductionProgress(jobId){
 const host=$('productionStatus');host.replaceChildren();
 const heading=document.createElement('div');heading.className='muted';
 const bar=document.createElement('progress');bar.max=100;bar.value=0;bar.setAttribute('aria-label','Production MP4 render progress');bar.style.display='block';bar.style.width='min(100%, 560px)';bar.style.height='18px';bar.style.margin='8px 0';
 const detail=document.createElement('div');detail.className='muted';detail.setAttribute('aria-live','polite');
 host.append(heading,bar,detail);
 return current=>{
  const percent=Math.max(0,Math.min(100,Math.round((Number(current.progress)||0)*100)));
  heading.textContent='Render job '+jobId+' · '+current.status+' · '+percent+'%';
  bar.value=percent;bar.setAttribute('aria-valuetext',percent+' percent');
  const completed=Number(current.completed_units)||0,total=Number(current.total_units)||0;
  detail.textContent=total?completed.toLocaleString()+' / '+total.toLocaleString()+' render units completed':'Waiting for render worker…';
 };
}
function watchProductionRender(jobId,onUpdate){
 return new Promise((resolve,reject)=>{
  let finished=false,stream=null,polling=false;
  const finish=(error,value)=>{if(finished)return;finished=true;if(stream)stream.close();error?reject(error):resolve(value)};
  const accept=current=>{
   onUpdate(current);
   if(current.status==='completed')finish(null,current);
   else if(current.status==='failed'||current.status==='cancelled')finish(Error(current.error||('Production render '+current.status+'.')));
  };
  const poll=async()=>{
   if(finished||polling)return;polling=true;
   if(stream){stream.close();stream=null}
   while(!finished){
    try{accept(await call('/api/v1/render-jobs/'+encodeURIComponent(jobId)))}
    catch(error){finish(error);break}
    if(!finished)await new Promise(resolve=>setTimeout(resolve,1000));
   }
  };
  if(typeof EventSource==='undefined'){poll();return}
  stream=new EventSource('/api/v1/render-jobs/'+encodeURIComponent(jobId)+'/events');
  stream.addEventListener('render-job',event=>{
   try{accept(JSON.parse(event.data))}
   catch(error){finish(error)}
  });
  stream.onerror=()=>{if(!finished)poll()};
 });
}
async function renderProductionVideo(){
 if(!s.p){say('Select a project before production rendering.','error');return}
 if(productionAudioDirty){say('Save the production audio mix before rendering; unsaved Studio edits are not included.','error');return}
 const button=$('productionRender');button.disabled=true;$('productionCancel').disabled=true;$('productionStatus').textContent='Submitting production render…';
 try{
  const compositions=await persistProjectSceneCompositions();
  const job=await call('/api/v1/render-jobs/production',{method:'POST',body:JSON.stringify({story_id:s.p.story_id,scene_requests:compositions.scene_requests,render_profile:$('productionQuality').value})});
  activeProductionJobId=job.id;$('productionCancel').disabled=false;
  const updateProgress=renderProductionProgress(job.id);updateProgress(job);
  const current=await watchProductionRender(job.id,updateProgress);
  activeProductionJobId=null;$('productionCancel').disabled=true;
  const link=document.createElement('a');link.href=current.download_url;link.textContent='Download production MP4';link.style.display='inline-block';link.style.marginLeft='8px';$('productionStatus').append(link);appendProductionQualityReport($('productionStatus'),current.result?.quality);say('Production MP4 is ready.','good');
 }catch(e){activeProductionJobId=null;$('productionCancel').disabled=true;say(e.message,'error');$('productionStatus').textContent=e.message}
 finally{button.disabled=!Object.keys(savedSceneRequests).length}
}
async function loadSceneStarter(){try{const d=await call('/api/v1/studio/scenes/starter');sceneState=d.scene;writeScene();populateSceneControls();await renderScenePreview()}catch(e){$('sceneStage').textContent=e.message}}
async function renderScenePreview(selectionSequence=null){
 try{
  const scene=readScene();
  const storyTime=Number($('storyTimelineTime')?.value)||0;
  const activeStoryScene=typeof storyTimelineData!=='undefined'?storyTimelineData?.scenes?.find(item=>item.start_seconds<=storyTime&&storyTime<item.end_seconds):null;
  if(activeStoryScene&&activeStoryScene.scene_id===selectedProjectSceneId){
   storyCameraState=null;storyCameraTime=null;storyCameraSceneId=null;
   await seekStoryTimeline(storyTime);
   if(selectionSequence!==null&&selectionSequence!==sceneSelectionSequence)return;
   populateSceneControls();
   return;
  }
  const d=await call('/api/v1/scenes/preview',{method:'POST',body:JSON.stringify(scene)});
  if(selectionSequence!==null&&selectionSequence!==sceneSelectionSequence)return;
  if(scenePreviewUrl)URL.revokeObjectURL(scenePreviewUrl);
  scenePreviewUrl=URL.createObjectURL(new Blob([d.svg],{type:'image/svg+xml'}));
  let img=document.createElement('img');img.alt='Rendered scene composition';img.src=scenePreviewUrl;
  $('sceneStage').replaceChildren(img);drawCameraOverview(scene,d.camera_viewport);populateSceneControls();
 }catch(e){if(selectionSequence===null||selectionSequence===sceneSelectionSequence)$('sceneStage').textContent=e.message}
}
let studioCameraState=null,studioCameraSceneId=null;let studioKeyframes=[],studioEvents=[],studioTimelineVersion=0,timelinePlaying=false,timelineBusy=false,timelineFrameRequest=0,lastTimelineSampleTime=-1,selectedTimelineKeyframe=null,selectedTimelineTransitionId=null;let studioClipStart=0,studioClipSpeed=1,studioClipSourceDuration=3,studioMultiClipUnsupported=false,studioMultiClipTimeline=null,selectedMultiClipId=null,selectedMultiClipKeyTime=null;let hiddenTimelineTracks=new Set();let timelineUndoStack=[],timelineRedoStack=[];
function timelineEditSnapshot(){return {keyframes:studioKeyframes.map(frame=>({...frame})),events:studioEvents.map(event=>({...event})),multiClipTimeline:studioMultiClipTimeline?JSON.parse(JSON.stringify(studioMultiClipTimeline)):null,selectedMultiClipId,selectedTimelineTransitionId,duration:Number($('timelineDuration').value)||3,clipStart:studioClipStart,clipSpeed:studioClipSpeed,clipDuration:studioClipSourceDuration,trimStart:$('timelineTrimStart').value,trimEnd:$('timelineTrimEnd').value}}\nfunction refreshTimelineUndoControls(){$('timelineUndo').disabled=!timelineUndoStack.length;$('timelineRedo').disabled=!timelineRedoStack.length}\nfunction captureTimelineEdit(){timelineUndoStack.push(timelineEditSnapshot());if(timelineUndoStack.length>100)timelineUndoStack.shift();timelineRedoStack=[];refreshTimelineUndoControls()}\nfunction restoreTimelineEdit(snapshot){studioKeyframes=snapshot.keyframes.map(frame=>({...frame}));studioEvents=snapshot.events.map(event=>({...event}));studioMultiClipTimeline=snapshot.multiClipTimeline?JSON.parse(JSON.stringify(snapshot.multiClipTimeline)):null;studioMultiClipUnsupported=Boolean(studioMultiClipTimeline);selectedMultiClipId=snapshot.selectedMultiClipId||studioMultiClipTimeline?.clips[0]?.id||null;selectedTimelineTransitionId=snapshot.selectedTimelineTransitionId||null;if(studioMultiClipTimeline)renderMultiClipOverview(studioMultiClipTimeline);selectedMultiClipKeyTime=null;if(studioMultiClipTimeline){refreshMultiClipControls();refreshMultiClipKeyframes()}studioClipStart=snapshot.clipStart??0;studioClipSpeed=snapshot.clipSpeed??1;studioClipSourceDuration=snapshot.clipDuration??snapshot.duration;$('timelineDuration').value=String(snapshot.duration);$('timelineTime').max=String(snapshot.duration);$('timelineClipStart').value=String(studioClipStart);$('timelineClipSpeed').value=String(studioClipSpeed);$('timelineTrimStart').value=snapshot.trimStart??'0';$('timelineTrimEnd').value=snapshot.trimEnd??'0';refreshTimelineClipStatus();selectedTimelineKeyframe=null;lastTimelineSampleTime=-1;refreshTimelineList();refreshTimelineEvents();refreshTimelineUndoControls();renderTimelineFrame(Math.min(Number($('timelineTime').value)||0,snapshot.duration))}\nfunction undoTimelineEdit(){if(!timelineUndoStack.length)return;timelineRedoStack.push(timelineEditSnapshot());restoreTimelineEdit(timelineUndoStack.pop());say('Undid timeline edit.','good')}\nfunction redoTimelineEdit(){if(!timelineRedoStack.length)return;timelineUndoStack.push(timelineEditSnapshot());restoreTimelineEdit(timelineRedoStack.pop());say('Redid timeline edit.','good')}
function renderMultiClipOverview(timeline){
 const panel=$('timelineMultiClipOverview');panel.replaceChildren();const clips=timeline?.clips||[];
 panel.hidden=clips.length<2;$('timelineMultiClipControls').hidden=clips.length<2;if(clips.length<2)return;
 const duration=Math.max(0.1,timeline.duration_seconds||1);
 const heading=document.createElement('h3');heading.textContent='Multi-clip overview · '+clips.length+' clips';panel.append(heading);
 const note=document.createElement('div');note.className='muted';note.textContent='Clip placement, speed, blend weight and mode are editable below. Source keyframes and crossfades remain intact.';panel.append(note);
 const select=$('timelineMultiClipSelect');select.replaceChildren(...clips.map(clip=>{const option=document.createElement('option');option.value=clip.id;option.textContent=clip.id;return option}));if(!clips.some(clip=>clip.id===selectedMultiClipId))selectedMultiClipId=clips[0].id;select.value=selectedMultiClipId;refreshMultiClipControls();refreshMultiClipKeyframes();\n refreshTimelineTransitionControls(timeline);
 const ruler=document.createElement('div');ruler.className='timeline-ruler';ruler.title='Global timeline · 0 to '+duration.toFixed(2)+' seconds';panel.append(ruler);
 for(const clip of clips){
  const lane=document.createElement('section');lane.className='stack';
  const start=clip.start_seconds,end=start+clip.clip.duration_seconds/clip.speed;
  const title=document.createElement('div');title.className='timeline-track-label';title.textContent=clip.id+' · '+start.toFixed(2)+'–'+end.toFixed(2)+'s · '+clip.speed+'× · weight '+clip.weight+' · '+clip.mode;lane.append(title);
  for(const track of clip.clip.tracks||[]){
   const label=document.createElement('div');label.className='timeline-track-label';label.textContent=track.channel;lane.append(label);
   const strip=document.createElement('div');strip.className='timeline-track';strip.setAttribute('aria-label',clip.id+' '+track.channel+' keyframes');
   for(const frame of track.keyframes||[]){
    const marker=document.createElement('span');marker.className='timeline-marker';marker.style.left=(Math.max(0,Math.min(100,(start+frame.time_seconds/clip.speed)/duration*100)))+'%';marker.title=frame.time_seconds.toFixed(2)+'s source · '+frame.value;marker.setAttribute('aria-hidden','true');strip.append(marker);
   }
   lane.append(strip);
  }
  panel.append(lane);
 }
 if((timeline.transitions||[]).length){
  const transitionLabel=document.createElement('div');transitionLabel.className='timeline-track-label';transitionLabel.textContent='Crossfades';panel.append(transitionLabel);
  const transitions=document.createElement('div');transitions.className='timeline-track';transitions.setAttribute('aria-label','Timeline crossfades');
  for(const transition of timeline.transitions){
   const bar=document.createElement('span');bar.className='timeline-transition';bar.style.left=(Math.max(0,Math.min(100,transition.start_seconds/duration*100)))+'%';bar.style.width=(Math.max(0,Math.min(100,transition.end_seconds/duration*100)-Math.max(0,Math.min(100,transition.start_seconds/duration*100))))+'%';bar.title=transition.from_clip_id+' → '+transition.to_clip_id+' · '+transition.start_seconds.toFixed(2)+'–'+transition.end_seconds.toFixed(2)+'s';bar.setAttribute('aria-hidden','true');transitions.append(bar);
  }
  panel.append(transitions);
 }
 if((timeline.events||[]).length){
  const eventLabel=document.createElement('div');eventLabel.className='timeline-track-label';eventLabel.textContent='Global events';panel.append(eventLabel);
  const events=document.createElement('div');events.className='timeline-track';events.setAttribute('aria-label','Global timeline events');
  for(const event of timeline.events){const marker=document.createElement('span');marker.className='timeline-marker event';marker.style.left=(Math.max(0,Math.min(100,event.time_seconds/duration*100)))+'%';marker.title=event.time_seconds.toFixed(2)+'s · '+event.name;marker.setAttribute('aria-hidden','true');events.append(marker)}
  panel.append(events);
 }
}
function refreshTimelineTransitionControls(timeline){const clips=timeline?.clips||[],from=$('timelineTransitionFrom'),to=$('timelineTransitionTo'),select=$('timelineTransitionSelect');const previousFrom=from.value,previousTo=to.value;from.replaceChildren(...clips.map(clip=>{const option=document.createElement('option');option.value=clip.id;option.textContent=clip.id;return option}));to.replaceChildren(...clips.map(clip=>{const option=document.createElement('option');option.value=clip.id;option.textContent=clip.id;return option}));if(clips.length){from.value=clips.some(item=>item.id===previousFrom)?previousFrom:clips[0].id;to.value=clips.some(item=>item.id===previousTo)?previousTo:clips[Math.min(1,clips.length-1)].id}const transitions=timeline?.transitions||[];select.replaceChildren(new Option('Create new crossfade',''),...transitions.map(item=>{const option=document.createElement('option');option.value=item.id;option.textContent=item.id+' · '+item.from_clip_id+' → '+item.to_clip_id;return option}));if(!transitions.some(item=>item.id===selectedTimelineTransitionId))selectedTimelineTransitionId=null;select.value=selectedTimelineTransitionId||'';$('timelineTransitionRemove').disabled=!selectedTimelineTransitionId;$('timelineTransitionStatus').textContent=transitions.length+' crossfade(s) · edits are undoable and saved with the timeline'}
function selectTimelineTransition(){const id=$('timelineTransitionSelect').value;selectedTimelineTransitionId=id||null;const transition=(studioMultiClipTimeline?.transitions||[]).find(item=>item.id===id);$('timelineTransitionRemove').disabled=!transition;if(transition){$('timelineTransitionFrom').value=transition.from_clip_id;$('timelineTransitionTo').value=transition.to_clip_id;$('timelineTransitionId').value=transition.id;$('timelineTransitionStart').value=String(transition.start_seconds);$('timelineTransitionEnd').value=String(transition.end_seconds)}}
function saveTimelineTransition(){const timeline=studioMultiClipTimeline;if(!timeline||timeline.clips.length<2){say('Load a multi-clip timeline before authoring crossfades.','error');return}const id=$('timelineTransitionId').value.trim(),fromId=$('timelineTransitionFrom').value,toId=$('timelineTransitionTo').value,start=Number($('timelineTransitionStart').value),end=Number($('timelineTransitionEnd').value);if(!/^[a-zA-Z0-9_-]+$/.test(id)||id.length>64||fromId===toId||!Number.isFinite(start)||!Number.isFinite(end)||start<0||end<=start){say('Enter a valid ID, two different clips, and an increasing global time range.','error');return}const from=timeline.clips.find(item=>item.id===fromId),to=timeline.clips.find(item=>item.id===toId);if(!from||!to){say('Choose two existing clips.','error');return}const overlapStart=Math.max(from.start_seconds,to.start_seconds),overlapEnd=Math.min(from.start_seconds+from.clip.duration_seconds/from.speed,to.start_seconds+to.clip.duration_seconds/to.speed);if(start<overlapStart||end>overlapEnd||end>timeline.duration_seconds){say('Crossfade must fit completely inside both clips’ active overlap.','error');return}const candidate={id,from_clip_id:fromId,to_clip_id:toId,start_seconds:start,end_seconds:end};for(const other of timeline.transitions||[]){if(other.id===id)continue;if((other.from_clip_id===fromId||other.to_clip_id===fromId||other.from_clip_id===toId||other.to_clip_id===toId)&&Math.max(start,other.start_seconds)<Math.min(end,other.end_seconds)){say('Crossfades sharing a clip cannot overlap in time.','error');return}}captureTimelineEdit();timeline.transitions=(timeline.transitions||[]).filter(item=>item.id!==id);timeline.transitions.push(candidate);selectedTimelineTransitionId=id;renderMultiClipOverview(timeline);selectTimelineTransition();say('Saved crossfade '+id+'. Save the timeline to persist it.','good')}
function removeTimelineTransition(){const timeline=studioMultiClipTimeline,id=selectedTimelineTransitionId;if(!timeline||!id)return;captureTimelineEdit();timeline.transitions=(timeline.transitions||[]).filter(item=>item.id!==id);selectedTimelineTransitionId=null;renderMultiClipOverview(timeline);$('timelineTransitionId').value='crossfade-'+(timeline.transitions.length+1);say('Removed crossfade '+id+'. Save the timeline to persist it.','good')}
$('timelineTransitionSelect').onchange=selectTimelineTransition;$('timelineTransitionSave').onclick=saveTimelineTransition;$('timelineTransitionRemove').onclick=removeTimelineTransition;
function refreshMultiClipControls(){const timeline=studioMultiClipTimeline,clip=timeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip)return;$('timelineMultiClipSelect').value=clip.id;$('timelineMultiClipStart').value=String(clip.start_seconds);$('timelineMultiClipSpeed').value=String(clip.speed);$('timelineMultiClipWeight').value=String(clip.weight);$('timelineMultiClipMode').value=clip.mode;$('timelineMultiClipStatus').textContent=clip.id+' · '+clip.clip.duration_seconds.toFixed(2)+'s source · '+(clip.clip.duration_seconds/clip.speed).toFixed(2)+'s placed'}
function refreshMultiClipKeyframes(){const clip=studioMultiClipTimeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip)return;const select=$('timelineMultiClipChannel'),tracks=clip.clip.tracks||[],previous=select.value;select.replaceChildren(...tracks.map(track=>{const option=document.createElement('option');option.value=track.channel;option.textContent=track.channel;return option}));const add=document.createElement('option');add.value='__new__';add.textContent='＋ New channel';select.append(add);select.value=tracks.some(track=>track.channel===previous)?previous:(tracks[0]?.channel||'__new__');const target=tracks.find(track=>track.channel===select.value);const list=$('timelineMultiClipKeyframes');list.replaceChildren();let count=0;for(const track of tracks){for(const frame of track.keyframes||[]){count++;const row=document.createElement('div');row.className='revision';const button=document.createElement('button');button.type='button';button.textContent=track.channel+' · '+frame.time_seconds.toFixed(2)+'s = '+frame.value;button.onclick=()=>{select.value=track.channel;$('timelineMultiClipKeyTime').value=String(frame.time_seconds);$('timelineMultiClipKeyValue').value=String(frame.value);selectedMultiClipKeyTime=frame.time_seconds;$('timelineMultiClipKeyDelete').disabled=false;$('timelineMultiClipKeyStatus').textContent='Selected '+track.channel+' at '+frame.time_seconds.toFixed(2)+'s'};row.append(button);list.append(row)}}if(!count)list.textContent='No keyframes in this clip.';if(!target){$('timelineMultiClipKeyTime').value='0';$('timelineMultiClipKeyValue').value='0'}$('timelineMultiClipKeyDelete').disabled=selectedMultiClipKeyTime===null}
function saveMultiClipKeyframe(){const clip=studioMultiClipTimeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip)return;const selectedChannel=$('timelineMultiClipChannel').value,channel=selectedChannel==='__new__'?$('timelineMultiClipNewChannel').value.trim():selectedChannel,time=Number($('timelineMultiClipKeyTime').value),value=Number($('timelineMultiClipKeyValue').value);if(!channel||channel==='__new__'||channel.length>160||!Number.isFinite(time)||time<0||time>clip.clip.duration_seconds||!Number.isFinite(value)){say('Enter a valid channel, source time within the clip, and numeric value.','error');return}captureTimelineEdit();let track=clip.clip.tracks.find(item=>item.channel===channel);if(!track){track={channel,keyframes:[]};clip.clip.tracks.push(track)}const existing=track.keyframes.find(item=>Math.abs(item.time_seconds-time)<0.000001);if(existing)existing.value=value;else track.keyframes.push({time_seconds:time,value});track.keyframes.sort((a,b)=>a.time_seconds-b.time_seconds);selectedMultiClipKeyTime=time;refreshMultiClipKeyframes();$('timelineMultiClipChannel').value=channel;$('timelineMultiClipKeyTime').value=String(time);$('timelineMultiClipKeyValue').value=String(value);$('timelineMultiClipKeyDelete').disabled=false;$('timelineMultiClipKeyStatus').textContent='Saved '+channel+' at '+time.toFixed(2)+'s. Save the timeline to persist.';renderMultiClipOverview(studioMultiClipTimeline);say('Updated keyframe in '+clip.id+'.','good')}
function deleteMultiClipKeyframe(){const clip=studioMultiClipTimeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip||selectedMultiClipKeyTime===null)return;const channel=$('timelineMultiClipChannel').value,track=clip.clip.tracks.find(item=>item.channel===channel);if(!track)return;captureTimelineEdit();track.keyframes=track.keyframes.filter(item=>Math.abs(item.time_seconds-selectedMultiClipKeyTime)>0.000001);if(!track.keyframes.length)clip.clip.tracks=clip.clip.tracks.filter(item=>item!==track);selectedMultiClipKeyTime=null;$('timelineMultiClipKeyDelete').disabled=true;refreshMultiClipKeyframes();renderMultiClipOverview(studioMultiClipTimeline);say('Deleted selected keyframe.','good')}
$('timelineMultiClipChannel').onchange=()=>{selectedMultiClipKeyTime=null;$('timelineMultiClipKeyDelete').disabled=true;refreshMultiClipKeyframes()};$('timelineMultiClipKeySave').onclick=saveMultiClipKeyframe;$('timelineMultiClipKeyDelete').onclick=deleteMultiClipKeyframe;
function applyMultiClipTrim(){const timeline=studioMultiClipTimeline,clip=timeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip)return;const trimStart=Number($('timelineMultiClipTrimStart').value),trimEnd=Number($('timelineMultiClipTrimEnd').value),sourceDuration=clip.clip.duration_seconds;if(!Number.isFinite(trimStart)||!Number.isFinite(trimEnd)||trimStart<0||trimEnd<0||trimStart+trimEnd>=sourceDuration){say('Trim values must be non-negative and leave a positive source duration.','error');return}if(trimStart===0&&trimEnd===0){say('Enter a source trim amount at either edge.','error');return}const speed=clip.speed,newStart=clip.start_seconds+trimStart/speed,newDuration=sourceDuration-trimStart-trimEnd,newEnd=newStart+newDuration/speed;if(newEnd>timeline.duration_seconds+0.000001){say('The trimmed clip would exceed the global timeline duration.','error');return}for(const transition of timeline.transitions||[]){if(transition.from_clip_id!==clip.id&&transition.to_clip_id!==clip.id)continue;const other=timeline.clips.find(item=>item.id===(transition.from_clip_id===clip.id?transition.to_clip_id:transition.from_clip_id));const overlapStart=Math.max(newStart,other.start_seconds),overlapEnd=Math.min(newEnd,other.start_seconds+other.clip.duration_seconds/other.speed);if(transition.start_seconds<overlapStart-0.000001||transition.end_seconds>overlapEnd+0.000001){say('This trim would invalidate an existing crossfade. Adjust the transition or trim less.','error');return}}captureTimelineEdit();for(const track of clip.clip.tracks||[]){const frames=[...(track.keyframes||[])].sort((a,b)=>a.time_seconds-b.time_seconds);if(!frames.length)continue;const trimmed=[{time_seconds:0,value:interpolateTimelineValue(frames,trimStart)}];for(const frame of frames){if(frame.time_seconds>trimStart+0.000001&&frame.time_seconds<sourceDuration-trimEnd-0.000001)trimmed.push({...frame,time_seconds:frame.time_seconds-trimStart})}trimmed.push({time_seconds:newDuration,value:interpolateTimelineValue(frames,sourceDuration-trimEnd)});track.keyframes=trimmed}clip.start_seconds=newStart;clip.clip.duration_seconds=newDuration;$('timelineMultiClipTrimStart').value='0';$('timelineMultiClipTrimEnd').value='0';renderMultiClipOverview(timeline);refreshMultiClipControls();refreshMultiClipKeyframes();say('Trimmed '+clip.id+'; boundary keyframes were interpolated. Save the timeline to persist.','good')}
$('timelineMultiClipTrimApply').onclick=applyMultiClipTrim;
function splitMultiClip(){const timeline=studioMultiClipTimeline,placement=timeline?.clips.find(item=>item.id===selectedMultiClipId);if(!placement)return;const source=placement.clip,splitAt=Number($('timelineMultiClipSplitTime').value);if(source.loop){say('Looping clips must be made non-looping before splitting.','error');return}if(!Number.isFinite(splitAt)||splitAt<=0||splitAt>=source.duration_seconds){say('Split time must be inside the selected clip source duration.','error');return}if((timeline.transitions||[]).some(item=>item.from_clip_id===placement.id||item.to_clip_id===placement.id)){say('Remove transitions referencing this clip before splitting.','error');return}let secondId=placement.id+'_part2',suffix=2;while(timeline.clips.some(item=>item.id===secondId)){secondId=placement.id+'_part'+suffix++}const firstDuration=splitAt,secondDuration=source.duration_seconds-splitAt;const firstTracks=[],secondTracks=[];for(const track of source.tracks||[]){const frames=[...(track.keyframes||[])].sort((a,b)=>a.time_seconds-b.time_seconds);if(!frames.length)continue;const firstFrames=[{time_seconds:0,value:interpolateTimelineValue(frames,0)},...frames.filter(frame=>frame.time_seconds>0&&frame.time_seconds<splitAt).map(frame=>({...frame})),{time_seconds:firstDuration,value:interpolateTimelineValue(frames,splitAt)}];const secondFrames=[{time_seconds:0,value:interpolateTimelineValue(frames,splitAt)},...frames.filter(frame=>frame.time_seconds>splitAt&&frame.time_seconds<source.duration_seconds).map(frame=>({...frame,time_seconds:frame.time_seconds-splitAt})),{time_seconds:secondDuration,value:interpolateTimelineValue(frames,source.duration_seconds)}];firstTracks.push({...track,keyframes:firstFrames});secondTracks.push({...track,keyframes:secondFrames})}captureTimelineEdit();const firstClip={...source,id:source.id+'_part1',duration_seconds:firstDuration,tracks:firstTracks,loop:false};const secondClip={...source,id:secondId,duration_seconds:secondDuration,tracks:secondTracks,loop:false};placement.clip=firstClip;const secondPlacement={...placement,id:secondId,clip:secondClip,start_seconds:placement.start_seconds+splitAt/placement.speed};timeline.clips.push(secondPlacement);selectedMultiClipId=secondId;$('timelineMultiClipSplitTime').value='';renderMultiClipOverview(timeline);refreshMultiClipControls();refreshMultiClipKeyframes();say('Split '+placement.id+' into two clips; interpolated boundary poses and playback timing were preserved. Save the timeline to persist.','good')}
$('timelineMultiClipSplitApply').onclick=splitMultiClip;
function applyMultiClipChanges(){const timeline=studioMultiClipTimeline,clip=timeline?.clips.find(item=>item.id===selectedMultiClipId);if(!clip)return;const start=Number($('timelineMultiClipStart').value),speed=Number($('timelineMultiClipSpeed').value),weight=Number($('timelineMultiClipWeight').value),mode=$('timelineMultiClipMode').value;if(!Number.isFinite(start)||start<0||!Number.isFinite(speed)||speed<0.125||speed>8||!Number.isFinite(weight)||weight<0||weight>1||!(['override','additive'].includes(mode))){say('Clip start, speed, weight or blend mode is invalid.','error');refreshMultiClipControls();return}const end=start+clip.clip.duration_seconds/speed;if(end>timeline.duration_seconds+0.000001){say('The edited clip would exceed the global timeline duration.','error');refreshMultiClipControls();return}for(const transition of timeline.transitions||[]){if(transition.from_clip_id!==clip.id&&transition.to_clip_id!==clip.id)continue;const other=timeline.clips.find(item=>item.id===(transition.from_clip_id===clip.id?transition.to_clip_id:transition.from_clip_id));const overlapStart=Math.max(start,other.start_seconds),overlapEnd=Math.min(end,other.start_seconds+other.clip.duration_seconds/other.speed);if(transition.start_seconds<overlapStart||transition.end_seconds>overlapEnd){say('This edit would invalidate an existing crossfade. Adjust the clip or transition first.','error');refreshMultiClipControls();return}}captureTimelineEdit();clip.start_seconds=start;clip.speed=speed;clip.weight=weight;clip.mode=mode;renderMultiClipOverview(timeline);refreshMultiClipControls();say('Updated clip '+clip.id+'. Save the timeline to persist the changes.','good')}
$('timelineMultiClipSelect').onchange=()=>{selectedMultiClipId=$('timelineMultiClipSelect').value;selectedMultiClipKeyTime=null;refreshMultiClipControls();refreshMultiClipKeyframes();syncEnvironmentAnimationValue()};$('timelineMultiClipKeyTime').onchange=syncEnvironmentAnimationValue;$('timelineMultiClipApply').onclick=applyMultiClipChanges;
async function loadProjectTimeline(notify=true){if(!s.p){if(notify)say('Select a project first.','error');return}try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/timeline');studioTimelineVersion=data.version;timelineUndoStack=[];timelineRedoStack=[];refreshTimelineUndoControls();studioKeyframes=[];studioEvents=[];studioClipStart=0;studioClipSpeed=1;studioClipSourceDuration=data.timeline?.duration_seconds||Number($('timelineDuration').value)||3;studioMultiClipUnsupported=(data.timeline?.clips||[]).length>1;studioMultiClipTimeline=studioMultiClipUnsupported?JSON.parse(JSON.stringify(data.timeline)):null;selectedMultiClipId=studioMultiClipTimeline?.clips[0]?.id||null;selectedTimelineTransitionId=null;renderMultiClipOverview(data.timeline);if(data.timeline){$('timelineDuration').value=data.timeline.duration_seconds;$('timelineTime').max=String(data.timeline.duration_seconds);if(!studioMultiClipUnsupported){const placed=data.timeline.clips?.[0];if(placed){studioClipStart=placed.start_seconds;studioClipSpeed=placed.speed;studioClipSourceDuration=placed.clip.duration_seconds;for(const track of placed.clip.tracks||[]){for(const key of track.keyframes){studioKeyframes.push({channel:track.channel,time_seconds:placed.start_seconds+key.time_seconds/placed.speed,value:key.value})}}}}studioEvents=(data.timeline.events||[]).map(event=>({...event}))} $('timelineClipStart').value=String(studioClipStart);$('timelineClipSpeed').value=String(studioClipSpeed);$('timelineTrimStart').value='0';$('timelineTrimEnd').value='0';refreshTimelineClipStatus();$('timelineSave').disabled=false;refreshTimelineList();refreshTimelineEvents();$('timelineVersion').textContent='Project timeline v'+studioTimelineVersion;if(notify)say(studioMultiClipUnsupported?'Loaded a multi-clip timeline. Select a clip to edit its placement, speed and blend settings.':data.timeline?'Loaded project timeline.':'Project has no saved timeline yet.','good')}catch(e){say(e.message,'error')}}
async function saveProjectTimeline(){if(!s.p){say('Select a project before saving the timeline.','error');return}try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/timeline',{method:'PUT',body:JSON.stringify({timeline:timelinePayload(),expected_version:studioTimelineVersion,updated_by:'studio-editor'})});studioTimelineVersion=data.version;$('timelineVersion').textContent='Project timeline v'+studioTimelineVersion;await loadTimelineHistory(false);await loadStoryTimeline(false);say('Saved project timeline v'+studioTimelineVersion+' and refreshed the story preview.','good')}catch(e){say(e.message,'error')}}
async function loadTimelineHistory(notify=true){if(!s.p){if(notify)say('Select a project first.','error');return}try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/timeline/revisions');const target=$('timelineHistory');target.replaceChildren();$('timelineHistoryCount').textContent=data.revisions.length+' saved revisions';if(!data.revisions.length){target.textContent='No timeline revisions yet.';return}for(const revision of data.revisions){const line=document.createElement('div');line.className='revision';const label=document.createElement('span');label.textContent='v'+revision.version+' · '+revision.actor+' · '+revision.created_at;line.append(label);if(revision.version!==studioTimelineVersion){const button=document.createElement('button');button.type='button';button.textContent='Restore';button.setAttribute('aria-label','Restore timeline revision '+revision.version);button.onclick=()=>restoreTimelineRevision(revision.version);line.append(button)}target.append(line)}if(notify)say('Loaded timeline revision history.','good')}catch(e){say(e.message,'error')}}
async function restoreTimelineRevision(version){if(!s.p){say('Select a project before restoring a timeline.','error');return}if(!confirm('Restore timeline revision '+version+' as a new version?'))return;try{const data=await call(api+'/'+encodeURIComponent(s.p.story_id)+'/timeline/restore',{method:'POST',body:JSON.stringify({source_version:version,expected_version:studioTimelineVersion,restored_by:'studio-editor'})});studioTimelineVersion=data.version;timelineUndoStack=[];timelineRedoStack=[];refreshTimelineUndoControls();studioKeyframes=[];studioEvents=[];selectedTimelineKeyframe=null;hiddenTimelineTracks.clear();studioMultiClipUnsupported=(data.timeline?.clips||[]).length>1;studioMultiClipTimeline=studioMultiClipUnsupported?JSON.parse(JSON.stringify(data.timeline)):null;selectedMultiClipId=studioMultiClipTimeline?.clips[0]?.id||null;renderMultiClipOverview(data.timeline);studioClipStart=0;studioClipSpeed=1;studioClipSourceDuration=data.timeline?.duration_seconds||3;if(data.timeline){$('timelineDuration').value=data.timeline.duration_seconds;$('timelineTime').max=String(data.timeline.duration_seconds);if(!studioMultiClipUnsupported){const placed=data.timeline.clips?.[0];if(placed){studioClipStart=placed.start_seconds;studioClipSpeed=placed.speed;studioClipSourceDuration=placed.clip.duration_seconds;for(const track of placed.clip.tracks||[]){for(const key of track.keyframes)studioKeyframes.push({channel:track.channel,time_seconds:placed.start_seconds+key.time_seconds/placed.speed,value:key.value})}}}studioEvents=(data.timeline.events||[]).map(event=>({...event}))}$('timelineClipStart').value=String(studioClipStart);$('timelineClipSpeed').value=String(studioClipSpeed);$('timelineTrimStart').value='0';$('timelineTrimEnd').value='0';refreshTimelineClipStatus();$('timelineSave').disabled=false;refreshTimelineList();refreshTimelineEvents();$('timelineVersion').textContent='Project timeline v'+studioTimelineVersion;await loadTimelineHistory(false);say('Restored timeline revision '+version+' as v'+studioTimelineVersion+'.','good');renderTimelineFrame(0)}catch(e){say(e.message,'error')}}
function timelinePayload(){if(studioMultiClipTimeline){return {...JSON.parse(JSON.stringify(studioMultiClipTimeline)),events:studioEvents.map(event=>({...event})).sort((a,b)=>a.time_seconds-b.time_seconds)}}const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3));const grouped=new Map();for(const frame of studioKeyframes){if(frame.time_seconds+0.000001<studioClipStart)continue;if(!grouped.has(frame.channel))grouped.set(frame.channel,[]);grouped.get(frame.channel).push({time_seconds:Math.max(0,(frame.time_seconds-studioClipStart)*studioClipSpeed),value:frame.value})}const tracks=[...grouped.entries()].map(([channel,keyframes])=>({channel,keyframes:keyframes.sort((a,b)=>a.time_seconds-b.time_seconds)}));const sourceDuration=Math.max(studioClipSourceDuration,...studioKeyframes.map(frame=>Math.max(0,(frame.time_seconds-studioClipStart)*studioClipSpeed)),0.1);return {id:'studio_timeline',duration_seconds:duration,clips:tracks.length?[{id:'studio_clip',start_seconds:studioClipStart,speed:studioClipSpeed,clip:{id:'studio_motion',duration_seconds:sourceDuration,loop:false,tracks}}]:[],events:studioEvents.map(event=>({...event})).sort((a,b)=>a.time_seconds-b.time_seconds)}}
function moveTimelineMarkerWithKeyboard(event,item,kind,duration,marker){const direction={ArrowLeft:-1,ArrowRight:1}[event.key];if(direction===undefined)return;event.preventDefault();const step=event.shiftKey?1:0.05,next=Math.round(Math.max(0,Math.min(duration,item.time_seconds+direction*step))*100)/100;if(next===item.time_seconds)return;captureTimelineEdit();item.time_seconds=next;marker.style.left=(next/duration*100)+'%';if(kind==='event'){marker.title=next.toFixed(2)+'s · '+item.name;marker.setAttribute('aria-label','Event '+item.name+' at '+next.toFixed(2)+' seconds');refreshTimelineEvents();say('Moved event '+item.name+' to '+next.toFixed(2)+'s.','good')}else{marker.title=next.toFixed(2)+'s · '+item.value.toFixed(1);marker.setAttribute('aria-label','Keyframe '+next.toFixed(2)+' seconds, value '+item.value);selectTimelineKeyframe(item,false);say('Moved keyframe to '+next.toFixed(2)+'s.','good')}}
function refreshTimelineList(){const list=$('timelineFrames'),visual=$('timelineVisual');list.replaceChildren();visual.replaceChildren();const sorted=[...studioKeyframes].sort((a,b)=>a.time_seconds-b.time_seconds||a.channel.localeCompare(b.channel));$('timelineCount').textContent=sorted.length+' keyframes';const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3));const ruler=document.createElement('div');ruler.className='timeline-ruler';ruler.title='Timeline ruler · 0 to '+duration.toFixed(1)+' seconds';visual.append(ruler);const channels=[...new Set(sorted.map(frame=>frame.channel))];for(const channel of channels){const group=document.createElement('div'),label=document.createElement('label'),toggle=document.createElement('input'),track=document.createElement('div');label.className='timeline-track-label';toggle.type='checkbox';toggle.checked=!hiddenTimelineTracks.has(channel);toggle.setAttribute('aria-label','Show '+channel);toggle.style.width='auto';toggle.onchange=()=>{if(toggle.checked)hiddenTimelineTracks.delete(channel);else hiddenTimelineTracks.add(channel);track.hidden=!toggle.checked};label.append(toggle,document.createTextNode(' '+channel));const clear=document.createElement('button');clear.type='button';clear.textContent='Clear';clear.title='Remove all keyframes from '+channel;clear.setAttribute('aria-label','Clear keyframes for '+channel);clear.onclick=()=>{captureTimelineEdit();studioKeyframes=studioKeyframes.filter(frame=>frame.channel!==channel);if(selectedTimelineKeyframe?.channel===channel)selectedTimelineKeyframe=null;refreshTimelineList();say('Cleared keyframes for '+channel+'.','good')};track.className='timeline-track';track.hidden=hiddenTimelineTracks.has(channel);group.append(label,clear,track);visual.append(group);for(const frame of sorted.filter(item=>item.channel===channel)){const marker=document.createElement('button');marker.type='button';marker.className='timeline-marker'+(selectedTimelineKeyframe===frame?' selected':'');marker.style.left=(Math.max(0,Math.min(100,frame.time_seconds/duration*100)))+'%';marker.title=frame.time_seconds.toFixed(2)+'s · '+frame.value.toFixed(1);marker.setAttribute('aria-label','Keyframe '+frame.time_seconds.toFixed(2)+' seconds, value '+frame.value);marker.setAttribute('aria-keyshortcuts','ArrowLeft ArrowRight Shift+ArrowLeft Shift+ArrowRight');marker.addEventListener('keydown',event=>moveTimelineMarkerWithKeyboard(event,frame,'keyframe',duration,marker));marker.onclick=()=>selectTimelineKeyframe(frame);marker.onpointerdown=event=>{if(event.button!==0)return;event.preventDefault();captureTimelineEdit();selectTimelineKeyframe(frame,false);marker.setPointerCapture(event.pointerId)};marker.onpointermove=event=>{if(!marker.hasPointerCapture(event.pointerId))return;const rect=track.getBoundingClientRect(),ratio=Math.max(0,Math.min(1,(event.clientX-rect.left)/rect.width));frame.time_seconds=Math.round(ratio*duration*100)/100;$('timelineTime').value=String(frame.time_seconds);$('timelineTimeLabel').textContent=frame.time_seconds.toFixed(2)+'s';marker.style.left=(ratio*100)+'%';marker.title=frame.time_seconds.toFixed(2)+'s · '+frame.value.toFixed(1)};marker.onpointerup=event=>{if(marker.hasPointerCapture(event.pointerId))marker.releasePointerCapture(event.pointerId);studioKeyframes.sort((a,b)=>a.time_seconds-b.time_seconds);refreshTimelineList();renderTimelineFrame(frame.time_seconds)};track.append(marker)}}const eventGroup=document.createElement('div'),eventLabel=document.createElement('div'),eventTrack=document.createElement('div');eventLabel.className='timeline-track-label';eventLabel.textContent='Events';eventTrack.className='timeline-track';eventGroup.append(eventLabel,eventTrack);visual.append(eventGroup);for(const item of studioEvents){const marker=document.createElement('button');marker.type='button';marker.className='timeline-marker event';marker.style.left=(Math.max(0,Math.min(100,item.time_seconds/duration*100)))+'%';marker.title=item.time_seconds.toFixed(2)+'s · '+item.name;marker.setAttribute('aria-label','Event '+item.name+' at '+item.time_seconds.toFixed(2)+' seconds');marker.setAttribute('aria-keyshortcuts','ArrowLeft ArrowRight Shift+ArrowLeft Shift+ArrowRight');marker.addEventListener('keydown',event=>moveTimelineMarkerWithKeyboard(event,item,'event',duration,marker));marker.onpointerdown=event=>{if(event.button!==0)return;event.preventDefault();captureTimelineEdit();marker.setPointerCapture(event.pointerId)};marker.onpointermove=event=>{if(!marker.hasPointerCapture(event.pointerId))return;const rect=eventTrack.getBoundingClientRect(),ratio=Math.max(0,Math.min(1,(event.clientX-rect.left)/rect.width));item.time_seconds=Math.round(ratio*duration*100)/100;marker.style.left=(ratio*100)+'%';marker.title=item.time_seconds.toFixed(2)+'s · '+item.name};marker.onpointerup=event=>{if(marker.hasPointerCapture(event.pointerId))marker.releasePointerCapture(event.pointerId);refreshTimelineEvents();say('Moved event '+item.name+' to '+item.time_seconds.toFixed(2)+'s.','good')};eventTrack.append(marker)}if(!sorted.length){list.textContent='No keyframes recorded.'}else for(const frame of sorted){const line=document.createElement('div');line.className='revision';const label=document.createElement('span');label.textContent=frame.time_seconds.toFixed(2)+'s · '+frame.channel+' = '+frame.value.toFixed(1);const remove=document.createElement('button');remove.textContent='Remove';remove.type='button';remove.onclick=()=>{captureTimelineEdit();studioKeyframes=studioKeyframes.filter(item=>item!==frame);if(selectedTimelineKeyframe===frame)selectedTimelineKeyframe=null;refreshTimelineList()};line.append(label,remove);list.append(line)}}
function selectTimelineKeyframe(frame,redraw=true){selectedTimelineKeyframe=frame;$('timelineUpdateKeyframe').disabled=false;$('timelineTrack').value=frame.channel.includes('.joint.')?'angle':frame.channel.endsWith('.ik.x')?'ik.x':frame.channel.endsWith('.ik.y')?'ik.y':frame.channel.endsWith('.root.x')?'root.x':frame.channel.endsWith('.root.y')?'root.y':$('timelineTrack').value;$('timelineTime').value=String(frame.time_seconds);$('timelineValue').value=String(frame.value);$('timelineTimeLabel').textContent=frame.time_seconds.toFixed(2)+'s';if(redraw)refreshTimelineList();renderTimelineFrame(frame.time_seconds)}
function refreshTimelineEvents(){const list=$('timelineEvents');list.replaceChildren();const sorted=[...studioEvents].sort((a,b)=>a.time_seconds-b.time_seconds);$('timelineEventCount').textContent=sorted.length+' event markers';if(!sorted.length){list.textContent='No event markers.';return}for(const event of sorted){const line=document.createElement('div');line.className='revision';const time=document.createElement('input');time.type='number';time.min='0';time.max=String(Number($('timelineDuration').value)||3);time.step='0.05';time.value=String(event.time_seconds);time.setAttribute('aria-label','Event time for '+event.name);time.style.maxWidth='110px';time.onchange=()=>{const value=Number(time.value),duration=Number($('timelineDuration').value)||3;if(!Number.isFinite(value)||value<0||value>duration){time.value=String(event.time_seconds);say('Event time must be within the timeline duration.','error');return}captureTimelineEdit();event.time_seconds=value;refreshTimelineList();refreshTimelineEvents()};const name=document.createElement('input');name.type='text';name.maxLength=100;name.value=event.name;name.setAttribute('aria-label','Event name for '+event.id);name.onchange=()=>{const value=name.value.trim();if(!value){name.value=event.name;say('Event name cannot be empty.','error');return}captureTimelineEdit();event.name=value;refreshTimelineList();refreshTimelineEvents()};const remove=document.createElement('button');remove.type='button';remove.textContent='Remove';remove.onclick=()=>{captureTimelineEdit();studioEvents=studioEvents.filter(item=>item!==event);refreshTimelineList();refreshTimelineEvents()};line.append(time,name,remove);list.append(line)}}
function addTimelineEvent(){const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3)),time=Number($('timelineEventTime').value),name=$('timelineEventName').value.trim();let id=$('timelineEventId').value.trim();if(!Number.isFinite(time)||time<0||time>duration){say('Event time must be within the timeline duration.','error');return}if(!name||name.length>100){say('Enter an event name (up to 100 characters).','error');return}if(!id)id='event-'+(studioEvents.length+1);if(!/^[a-zA-Z0-9_-]+$/.test(id)||studioEvents.some(item=>item.id===id)){say('Event ID must be unique and use letters, numbers, _ or -.','error');return}captureTimelineEdit();studioEvents.push({id,time_seconds:time,name,payload:{}});$('timelineEventId').value='';refreshTimelineEvents();say('Added event '+name+' at '+time.toFixed(2)+'s.','good')}
async function renderTimelineContactSheet(){const button=$('timelineContactSheet'),status=$('timelineContactSheetStatus'),request=++contactSheetRequest;button.disabled=true;status.textContent='Rendering up to 8 timeline samples…';try{const response=await fetch('/api/v1/scenes/contact-sheet.png',{method:'POST',headers:{'Content-Type':'application/json',Accept:'image/png'},body:JSON.stringify({scene:readScene(),timeline:timelinePayload(),sample_count:8,columns:4,thumbnail_width:480})});if(!response.ok){let message='Contact sheet render failed ('+response.status+').';try{const detail=await response.json();if(typeof detail.detail==='string')message=detail.detail}catch{}throw Error(message)}const imageBlob=await response.blob();if(request!==contactSheetRequest)return;if(contactSheetUrl)URL.revokeObjectURL(contactSheetUrl);contactSheetUrl=URL.createObjectURL(imageBlob);const sampleCount=response.headers.get('X-StoryRig-Sample-Count')||'8';const image=$('timelineContactSheetImage');image.src=contactSheetUrl;image.alt='Contact sheet with '+sampleCount+' sampled frames from the current scene timeline';$('timelineContactSheetResult').hidden=false;status.textContent='Rendered '+sampleCount+' timeline samples. Regenerate after scene or timeline edits.'}catch(error){if(request===contactSheetRequest)status.textContent=error instanceof Error?error.message:String(error)}finally{if(request===contactSheetRequest)button.disabled=false}}
async function renderTimelineFrame(time){
 const request=++timelineFrameRequest;
 const timeline=timelinePayload(),scene=readScene();
 timelineBusy=true;
 try{
  const previous=lastTimelineSampleTime<=time?lastTimelineSampleTime:-1;
  const previousCamera=previous>=0&&studioCameraSceneId===scene.id?studioCameraState:null;
  const d=await call('/api/v1/scenes/frame',{method:'POST',body:JSON.stringify({scene,timeline,time_seconds:time,previous_time_seconds:previousCamera?previous:-1,previous_camera:previousCamera,camera_smoothing_seconds:0.35,camera_dead_zone:0.06})});
  if(request!==timelineFrameRequest)return;
  lastTimelineSampleTime=time;studioCameraState=d.camera_state;studioCameraSceneId=scene.id;
  if(scenePreviewUrl)URL.revokeObjectURL(scenePreviewUrl);
  scenePreviewUrl=URL.createObjectURL(new Blob([d.svg],{type:'image/svg+xml'}));
  const img=document.createElement('img');img.alt='Animated scene frame at '+time.toFixed(2)+' seconds';img.src=scenePreviewUrl;
  $('sceneStage').replaceChildren(img);
  drawCameraOverview(scene,d.camera_viewport,d.character_positions,d.loose_prop_positions);
  $('timelineTimeLabel').textContent=time.toFixed(2)+'s';
 }catch(e){if(request===timelineFrameRequest)$('sceneStage').textContent=e.message}
 finally{if(request===timelineFrameRequest)timelineBusy=false}
}
function drawCameraOverview(scene,camera,characterPositions=null,propPositions=null){const svg=$('cameraOverviewSvg');if(!svg||!scene||!camera)return;const ns='http://www.w3.org/2000/svg';const add=(tag,attrs,parent=svg)=>{const node=document.createElementNS(ns,tag);for(const [key,value] of Object.entries(attrs))node.setAttribute(key,String(value));parent.append(node);return node};const left=Math.min(0,camera.x),top=Math.min(0,camera.y),right=Math.max(scene.width,camera.x+camera.width),bottom=Math.max(scene.height,camera.y+camera.height),pad=Math.max(24,Math.max(right-left,bottom-top)*0.035),x=left-pad,y=top-pad,width=Math.max(1,right-left+pad*2),height=Math.max(1,bottom-top+pad*2);svg.setAttribute('viewBox',[x,y,width,height].join(' '));svg.replaceChildren();add('rect',{class:'camera-world',x:0,y:0,width:scene.width,height:scene.height});for(const actor of scene.characters||[]){const pos=characterPositions?.[actor.definition.id]||actor.position;add('circle',{class:'camera-actor',cx:pos.x,cy:pos.y,r:Math.max(8,Math.min(scene.width,scene.height)*0.012)});const label=add('text',{class:'camera-label',x:pos.x+12,y:pos.y-12});label.textContent=actor.definition.name||actor.definition.id}for(const actor of scene.charai_characters||[]){const pos={x:actor.x,y:scene.ground_y??scene.height*.78};add('circle',{class:'camera-actor camera-charai-actor',cx:pos.x,cy:pos.y,r:Math.max(9,Math.min(scene.width,scene.height)*0.014)});const label=add('text',{class:'camera-label',x:pos.x+12,y:pos.y-12});label.textContent=actor.name||actor.id}for(const prop of scene.loose_props||[]){const pos=propPositions?.[prop.definition.id]||prop.position;add('rect',{class:'camera-prop',x:pos.x-prop.definition.width/2,y:pos.y-prop.definition.height/2,width:prop.definition.width,height:prop.definition.height,rx:4})}add('rect',{class:'camera-viewport',x:camera.x,y:camera.y,width:camera.width,height:camera.height});$('cameraOverviewStatus').textContent='Zoom '+Number(camera.zoom).toFixed(2)+'× · '+Math.round(camera.width)+' × '+Math.round(camera.height)+' world units';svg.setAttribute('aria-label','Scene overview with '+((scene.characters||[]).length+(scene.charai_characters||[]).length)+' characters and yellow camera viewport')}
function refreshTimelineClipStatus(){$('timelineClipStatus').textContent=studioMultiClipUnsupported?('Multi-clip · '+(studioMultiClipTimeline?.clips.length||0)+' clips · editable'):('Single clip · '+studioClipSpeed+'× · starts '+studioClipStart.toFixed(2)+'s')}
function updateTimelineClipStart(){if(studioMultiClipUnsupported)return;const value=Number($('timelineClipStart').value),duration=Number($('timelineDuration').value)||3,old=studioClipStart;if(!Number.isFinite(value)||value<0||value>=duration){$('timelineClipStart').value=String(old);say('Clip start must be within the timeline duration.','error');return}captureTimelineEdit();const delta=value-old;studioKeyframes=studioKeyframes.map(frame=>({...frame,time_seconds:frame.time_seconds+delta}));studioClipStart=value;refreshTimelineClipStatus();refreshTimelineList();renderTimelineFrame(Math.max(value,Number($('timelineTime').value)||0));say('Moved clip to '+value.toFixed(2)+'s.','good')}
function interpolateTimelineValue(frames,time){const sorted=[...frames].sort((a,b)=>a.time_seconds-b.time_seconds);if(!sorted.length)return 0;if(time<=sorted[0].time_seconds)return sorted[0].value;if(time>=sorted[sorted.length-1].time_seconds)return sorted[sorted.length-1].value;for(let i=1;i<sorted.length;i++){const right=sorted[i],left=sorted[i-1];if(time<=right.time_seconds){const span=right.time_seconds-left.time_seconds,ratio=span?(time-left.time_seconds)/span:0;return left.value+(right.value-left.value)*ratio}}return sorted[sorted.length-1].value}
function applyTimelineClipTrim(){if(studioMultiClipUnsupported){say('Multi-clip timelines are protected until multi-lane editing is available.','error');return}const trimStart=Number($('timelineTrimStart').value),trimEnd=Number($('timelineTrimEnd').value);if(!Number.isFinite(trimStart)||!Number.isFinite(trimEnd)||trimStart<0||trimEnd<0||trimStart+trimEnd>=studioClipSourceDuration){say('Trim values must be non-negative and leave a positive clip duration.','error');return}if(trimStart===0&&trimEnd===0){say('Enter a trim amount at either edge.','error');return}const oldStart=studioClipStart,oldSpeed=studioClipSpeed,sourceEnd=studioClipSourceDuration-trimEnd,newStart=oldStart+trimStart/oldSpeed,globalStart=newStart,globalEnd=oldStart+sourceEnd/oldSpeed,channels=[...new Set(studioKeyframes.map(frame=>frame.channel))],trimmed=[];for(const channel of channels){const frames=studioKeyframes.filter(frame=>frame.channel===channel);if(!frames.length)continue;trimmed.push({channel,time_seconds:globalStart,value:interpolateTimelineValue(frames,globalStart)});for(const frame of frames){if(frame.time_seconds>globalStart+0.000001&&frame.time_seconds<globalEnd-0.000001)trimmed.push({...frame})}if(globalEnd>globalStart+0.000001)trimmed.push({channel,time_seconds:globalEnd,value:interpolateTimelineValue(frames,globalEnd)})}captureTimelineEdit();studioKeyframes=trimmed.map(frame=>({...frame}));studioClipStart=newStart;studioClipSourceDuration-=trimStart+trimEnd;$('timelineClipStart').value=String(newStart);$('timelineTrimStart').value='0';$('timelineTrimEnd').value='0';refreshTimelineClipStatus();refreshTimelineList();renderTimelineFrame(newStart);say('Trimmed clip; boundary keyframes were interpolated.','good')}
function updateTimelineClipSpeed(){if(studioMultiClipUnsupported)return;const value=Number($('timelineClipSpeed').value),duration=Number($('timelineDuration').value)||3;if(!Number.isFinite(value)||value<0.125||value>8){$('timelineClipSpeed').value=String(studioClipSpeed);say('Clip speed must be between 0.125× and 8×.','error');return}const old=studioClipSpeed,oldEnd=studioClipStart+studioClipSourceDuration/old,newEnd=studioClipStart+studioClipSourceDuration/value;if(newEnd>duration+0.000001){$('timelineClipSpeed').value=String(old);say('That speed would extend the clip beyond the timeline duration.','error');return}captureTimelineEdit();studioKeyframes=studioKeyframes.map(frame=>({...frame,time_seconds:studioClipStart+(frame.time_seconds-studioClipStart)*old/value}));studioClipSpeed=value;refreshTimelineClipStatus();refreshTimelineList();renderTimelineFrame(Math.min(oldEnd,newEnd));say('Changed clip speed to '+value+'×.','good')}
function populateEnvironmentAnimationControls(){
 const select=$('environmentAnimationLayer'),layers=sceneState?.environment_layers||[],previous=select.value;
 select.replaceChildren(...layers.map(layer=>{const option=document.createElement('option');option.value=layer.id;option.textContent=layer.id;return option}));
 select.value=layers.some(layer=>layer.id===previous)?previous:(selectedEnvironmentStackLayerId||layers[0]?.id||'');
 const disabled=!layers.length||!s.p;
 $('environmentAnimationRecord').disabled=disabled;
 $('environmentAnimationStatus').textContent=!layers.length?'Add an image or vector layer first.':'Keys are recorded on the active timeline at the current playhead.';
 syncEnvironmentAnimationValue();
}
function environmentAnimationChannel(){
 const layerId=$('environmentAnimationLayer').value,property=$('environmentAnimationProperty').value;
 return layerId?'environment.'+layerId+'.'+property:null;
}
function syncEnvironmentAnimationValue(){
 const layer=(sceneState?.environment_layers||[]).find(item=>item.id===$('environmentAnimationLayer').value),property=$('environmentAnimationProperty').value,channel=environmentAnimationChannel();
 if(!layer)return;
 const defaults={x:0,y:0,opacity:layer.opacity??1,scale:1};
 let frames=[],time=Number($('timelineTime').value)||0;
 if(studioMultiClipUnsupported&&studioMultiClipTimeline){
  const clip=studioMultiClipTimeline.clips.find(item=>item.id===selectedMultiClipId);
  const track=clip?.clip.tracks?.find(item=>item.channel===channel);
  frames=track?.keyframes||[];time=Math.max(0,Number($('timelineMultiClipKeyTime').value)||0);
 }else frames=studioKeyframes.filter(frame=>frame.channel===channel);
 const value=frames.length?interpolateTimelineValue(frames,time):(defaults[property]??0);
 $('environmentAnimationValue').value=String(value);
}
function recordEnvironmentAnimationKeyframe(){
 const channel=environmentAnimationChannel(),value=Number($('environmentAnimationValue').value),property=$('environmentAnimationProperty').value;
 if(!channel){$('environmentAnimationStatus').textContent='Select an environment layer first.';return}
 if(!Number.isFinite(value)){ $('environmentAnimationStatus').textContent='Enter a valid numeric value.';return }
 if(property==='opacity'&&(value<0||value>1)){ $('environmentAnimationStatus').textContent='Opacity must be between 0 and 1.';return }
 if(property==='scale'&&(value<0.01||value>100)){ $('environmentAnimationStatus').textContent='Scale must be between 0.01 and 100.';return }
 if(!s.p){ $('environmentAnimationStatus').textContent='Select a project first.';return }
 captureTimelineEdit();
 if(studioMultiClipUnsupported&&studioMultiClipTimeline){
  const clip=studioMultiClipTimeline.clips.find(item=>item.id===selectedMultiClipId);
  if(!clip){$('environmentAnimationStatus').textContent='Select a timeline clip first.';return}
  const sourceTime=Math.max(0,Number($('timelineMultiClipKeyTime').value)||0),tracks=clip.clip.tracks||(clip.clip.tracks=[]);
  if(sourceTime>clip.clip.duration_seconds){$('environmentAnimationStatus').textContent='Source time must be within the selected clip.';return}
  let track=tracks.find(item=>item.channel===channel);
  if(!track){track={channel,keyframes:[]};tracks.push(track)}
  if(!track.keyframes.some(frame=>frame.time_seconds===0))track.keyframes.push({time_seconds:0,value:property==='opacity'?((sceneState.environment_layers.find(item=>item.id===$('environmentAnimationLayer').value)?.opacity)??1):(property==='scale'?1:0)});
  track.keyframes=track.keyframes.filter(frame=>Math.abs(frame.time_seconds-sourceTime)>0.000001);
  track.keyframes.push({time_seconds:sourceTime,value});track.keyframes.sort((a,b)=>a.time_seconds-b.time_seconds);
  $('timelineMultiClipKeyTime').value=String(sourceTime);$('timelineMultiClipKeyValue').value=String(value);
  $('timelineMultiClipNewChannel').value=channel;
  refreshMultiClipKeyframes();renderMultiClipOverview(studioMultiClipTimeline);
  const globalTime=clip.start_seconds+sourceTime/clip.speed;
  $('timelineTime').value=String(Math.min(Number($('timelineDuration').value)||60,globalTime));
  renderTimelineFrame(globalTime);
  $('environmentAnimationStatus').textContent='Recorded '+channel+' at '+sourceTime.toFixed(2)+'s source time in '+clip.id+'.';
  return;
 }
 const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3)),time=Math.min(duration,Math.max(0,Number($('timelineTime').value)||0));
 if(time+0.000001<studioClipStart){$('environmentAnimationStatus').textContent='Move the playhead to the clip start or later.';return}
 const layer=sceneState.environment_layers.find(item=>item.id===$('environmentAnimationLayer').value);
 const initial=property==='opacity'?(layer?.opacity??1):(property==='scale'?1:0),baseTime=studioClipStart;
 if(!studioKeyframes.some(frame=>frame.channel===channel&&Math.abs(frame.time_seconds-baseTime)<0.000001))studioKeyframes.push({channel,time_seconds:baseTime,value:Math.abs(time-baseTime)<0.000001?value:initial});
 studioKeyframes=studioKeyframes.filter(frame=>!(frame.channel===channel&&Math.abs(frame.time_seconds-time)<0.000001));
 studioKeyframes.push({channel,time_seconds:time,value});selectedTimelineKeyframe=studioKeyframes.find(frame=>frame.channel===channel&&frame.time_seconds===time);
 refreshTimelineList();renderTimelineFrame(time);
 $('environmentAnimationStatus').textContent='Recorded '+channel+' at '+time.toFixed(2)+'s.';
}
function timelineChannel(){const c=selected();if(!c)return null;const kind=$('timelineTrack').value;if(kind==='angle')return 'actor.'+c.definition.id+'.joint.'+selectedSegment;if(kind==='ik.x'||kind==='ik.y'){const ik=selectedIK();return ik?'actor.'+c.definition.id+'.ik.'+ik.id+'.'+kind.slice(-1):null}return 'actor.'+c.definition.id+'.'+kind}
function syncTimelineValue(){const kind=$('timelineTrack').value;let value=0;if(kind==='angle')value=Number($('sceneAngle').value)||0;else if(kind==='ik.x'||kind==='ik.y'){const ik=selectedIK();value=ik?ik.target[kind.slice(-1)]:0}$('timelineValue').value=value}
function updateSelectedTimelineKeyframe(){const frame=selectedTimelineKeyframe;if(!frame){say('Select a keyframe before updating it.','error');return}if(timelineChannel()!==frame.channel){say('Select the character, segment, or IK target that owns this keyframe.','error');return}const value=Number($('timelineValue').value);if(!Number.isFinite(value)){say('Enter a valid numeric key value.','error');return}captureTimelineEdit();frame.value=value;refreshTimelineList();say('Updated '+frame.channel+' at '+frame.time_seconds.toFixed(2)+'s.','good');renderTimelineFrame(frame.time_seconds)}
function recordTimelineKeyframe(){const c=selected();if(!c){say('Select a character first.','error');return}const channel=timelineChannel();if(!channel)return;const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3));const time=Math.min(duration,Math.max(0,Number($('timelineTime').value)||0));if(time+0.000001<studioClipStart){say('Move the playhead to the clip start or later before recording.','error');return}const value=Number($('timelineValue').value);if(!Number.isFinite(value)){say('Enter a valid numeric key value.','error');return}const kind=$('timelineTrack').value;let initial=0;if(kind==='ik.x'||kind==='ik.y'){const ik=selectedIK();initial=ik?ik.target[kind.slice(-1)]:0}const firstValue=time===0?value:initial;captureTimelineEdit();let track=studioKeyframes.filter(item=>item.channel===channel);if(!track.some(item=>item.time_seconds===0))studioKeyframes.push({channel,time_seconds:0,value:firstValue});studioKeyframes=studioKeyframes.filter(item=>!(item.channel===channel&&item.time_seconds===time));studioKeyframes.push({channel,time_seconds:time,value});selectedTimelineKeyframe=studioKeyframes.find(item=>item.channel===channel&&item.time_seconds===time);refreshTimelineList();say('Recorded '+channel+' at '+time.toFixed(2)+'s.','good');renderTimelineFrame(time)}
async function playTimeline(){if(timelinePlaying){timelinePlaying=false;$('timelinePlay').textContent='Play';return}if(!studioKeyframes.length&&!studioEvents.length){say('Add an event marker or record a keyframe first.','error');return}timelinePlaying=true;$('timelinePlay').textContent='Pause';let t=Number($('timelineTime').value)||0;const duration=Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3));let last=performance.now();while(timelinePlaying&&t<duration){await new Promise(resolve=>setTimeout(resolve,50));const now=performance.now();t=Math.min(duration,t+(now-last)/1000);last=now;$('timelineTime').value=String(t);if(!timelineBusy)await renderTimelineFrame(t)}timelinePlaying=false;$('timelinePlay').textContent='Play';if(t>=duration)$('timelineTime').value='0'}
$('environmentAnimationLayer').onchange=syncEnvironmentAnimationValue;$('environmentAnimationProperty').onchange=syncEnvironmentAnimationValue;$('environmentAnimationRecord').onclick=recordEnvironmentAnimationKeyframe;$('timelineTrack').onchange=syncTimelineValue;$('sceneAngle').addEventListener('change',()=>{if($('timelineTrack').value==='angle')syncTimelineValue()});$('sceneIKSelect').addEventListener('change',()=>{if($('timelineTrack').value==='ik.x'||$('timelineTrack').value==='ik.y')syncTimelineValue()});$('timelineKeyframe').onclick=recordTimelineKeyframe;$('timelineUpdateKeyframe').onclick=updateSelectedTimelineKeyframe;$('timelineAddEvent').onclick=addTimelineEvent;$('timelineSave').onclick=saveProjectTimeline;$('timelineLoad').onclick=()=>loadProjectTimeline(true);$('timelineHistoryRefresh').onclick=()=>loadTimelineHistory(true);$('timelineTime').oninput=()=>{const time=Number($('timelineTime').value);$('timelineTimeLabel').textContent=time.toFixed(2)+'s';syncEnvironmentAnimationValue();renderTimelineFrame(time)};$('timelineDuration').onchange=()=>{captureTimelineEdit();$('timelineTime').max=String(Math.max(0.1,Math.min(60,Number($('timelineDuration').value)||3)));$('timelineTime').value=String(Math.min(Number($('timelineTime').value),Number($('timelineTime').max)));refreshTimelineList();if(studioEvents.some(event=>event.time_seconds>Number($('timelineDuration').value))){studioEvents=studioEvents.filter(event=>event.time_seconds<=Number($('timelineDuration').value));refreshTimelineEvents()}};$('timelinePlay').onclick=playTimeline;$('timelineClipStart').onchange=updateTimelineClipStart;$('timelineClipSpeed').onchange=updateTimelineClipSpeed;$('timelineTrimApply').onclick=applyTimelineClipTrim;$('timelineUndo').onclick=undoTimelineEdit;$('timelineRedo').onclick=redoTimelineEdit;$('timelineReset').onclick=()=>{$('timelineTime').value='0';$('timelineTime').dispatchEvent(new Event('input'))};$('timelineContactSheet').onclick=()=>void renderTimelineContactSheet();
$('sceneCharacterSelect').onchange=e=>{selectedCharacter=e.target.value;populateRigSegments();syncSceneControls();drawSceneHandles()};$('loosePropSelect').onchange=e=>{selectedLoosePropId=e.target.value||null;populateLoosePropControls();drawSceneHandles()};$('loosePropApply').onclick=applyLoosePropPosition;$('loosePropX').onchange=applyLoosePropPosition;$('loosePropY').onchange=applyLoosePropPosition;$('loosePropZ').onchange=applyLoosePropPosition;$('loosePropForward').onclick=()=>moveLoosePropLayer(1);$('loosePropBackward').onclick=()=>moveLoosePropLayer(-1);$('loosePropLibrarySearchButton').onclick=()=>void loadLoosePropLibrary();$('loosePropLibrarySearch').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();void loadLoosePropLibrary()}};$('loosePropLibraryChoice').onchange=updateLoosePropLibraryButtons;$('loosePropLibraryApply').onclick=applySavedLoosePropDesign;$('loosePropLibrarySave').onclick=()=>void saveSelectedLoosePropDesign();$('sceneX').onchange=e=>changeSelected('x',Number(e.target.value));$('sceneY').onchange=e=>changeSelected('y',Number(e.target.value));$('sceneZ').onchange=e=>changeSelected('z_index',Number(e.target.value));$('sceneSegmentSelect').onchange=e=>{selectedSegment=e.target.value;syncSceneControls()};$('sceneAngle').onchange=e=>changeJointAngle(Number(e.target.value));$('sceneIKSelect').onchange=e=>{selectedIKId=e.target.value;populateIKControls()};$('sceneIKX').onchange=e=>setIKTarget('x',Number(e.target.value));$('sceneIKY').onchange=e=>setIKTarget('y',Number(e.target.value));$('environmentLayerSelect').onchange=e=>{selectedEnvironmentLayerId=e.target.value;selectedEnvironmentStackLayerId=e.target.value;selectedEnvironmentShapeIndex=null;populateEnvironmentShapeControls();populateEnvironmentLayerControls();drawSceneHandles()};$('environmentStackSelect').onchange=e=>{selectedEnvironmentStackLayerId=e.target.value;const layer=(sceneState?.environment_layers||[]).find(item=>item.id===selectedEnvironmentStackLayerId);if(layer){if(layer.shapes?.some(shape=>shape.kind==='image')){selectedEnvironmentLayerId=layer.id;selectedEnvironmentShapeIndex=null}else{selectedEnvironmentLayerId=null}if(layer.id==='environment-art'){const index=layer.shapes.findIndex(shape=>shape.kind!=='image');selectedEnvironmentShapeIndex=index<0?null:index}}populateEnvironmentStackControls();populateEnvironmentLayerControls();populateEnvironmentShapeControls();drawSceneHandles()};$('environmentStackForward').onclick=()=>moveEnvironmentStackLayer(1);$('environmentStackBackward').onclick=()=>moveEnvironmentStackLayer(-1);$('environmentShapeSelect').onchange=e=>{selectedEnvironmentShapeIndex=e.target.value===''?null:Number(e.target.value);selectedEnvironmentStackLayerId='environment-art';selectedEnvironmentLayerId=null;populateEnvironmentLayerControls();populateEnvironmentShapeControls();drawSceneHandles()};$('environmentShapeAdd').onclick=addEnvironmentShape;$('environmentShapeApply').onclick=applyEnvironmentShape;$('environmentShapeDelete').onclick=removeEnvironmentShape;$('environmentAssetReload').onclick=loadEnvironmentAssets;$('environmentLayerAdd').onclick=()=>addEnvironmentImageLayer().catch(e=>environmentSay(e.message,true));$('environmentLayerApply').onclick=()=>applyEnvironmentLayerEdits().catch(e=>environmentSay(e.message,true));$('environmentLayerDelete').onclick=()=>removeEnvironmentImageLayer().catch(e=>environmentSay(e.message,true));$('sceneReset').onclick=resetSelectedProjectScene;$('projectSceneSelect').onchange=e=>selectProjectScene(e.target.value);$('scenePreviewButton').onclick=renderScenePreview;$('sceneCompositionSave').onclick=saveProjectSceneCompositions;$('sceneCompositionLoad').onclick=()=>loadProjectSceneCompositions(true);$('sceneAutoCompose').onclick=autoComposeProjectScenes;$('productionPrepare').onclick=prepareAutonomousProduction;$('productionRetry').onclick=retryProductionPreparation;$('productionRender').onclick=renderProductionVideo;$('productionAudioKeyAdd').onclick=addProductionAudioKeyframe;$('productionAudioSave').onclick=saveProductionAudioTrack;$('productionAudioClear').onclick=clearProductionAudioEditor;$('productionAudioPersist').onclick=saveProductionAudioMix;$('productionAudioReload').onclick=()=>loadProductionAudioMix(true);$('productionAudioRole').onchange=()=>{if($('productionAudioRole').value!=='music')$('productionAudioDucking').checked=false};$('productionCancel').onclick=cancelProductionRender;$('dialogueLoad').onclick=()=>loadDialogueTrack(true);$('dialogueHistoryRefresh').onclick=()=>loadDialogueHistory(true);$('dialoguePresetSave').onclick=saveDialogueSpeakerPreset;$('dialogueSpeakerId').onchange=applySpeakerPresetToEditor;$('dialogueNewCue').onclick=newDialogueCue;$('dialogueCueApply').onclick=applyDialogueCue;$('dialogueCueDelete').onclick=deleteDialogueCue;$('dialogueSave').onclick=()=>saveDialogueTrack(true).catch(e=>dialogueSay(e.message,true));$('dialogueSynthesize').onclick=synthesizeDialogueCue;$('dialogueBatchSynthesize').onclick=synthesizeDialogueBatch;$('dialoguePreview').onclick=previewDialogueCue;$('dialogueVoiceAudition').onclick=auditionDialogueVoice;

let dialogueVersion=0,dialogueTrack=null,dialogueVoices=[],selectedDialogueCueId=null,dialoguePreviewRequest=0,dialoguePreviewObjectUrl=null;
function dialogueProjectUrl(suffix=''){return api+'/'+encodeURIComponent(s.p.story_id)+'/dialogue'+suffix}
function dialogueSay(message,error=false){$('dialogueStatus').textContent=message;$('dialogueStatus').className=error?'error':'muted'}
function selectedDialogueCue(){return dialogueTrack?.cues.find(cue=>cue.id===selectedDialogueCueId)||null}
function renderDialogueSpeakerPresets(){const host=$('dialogueSpeakerPresets');if(!host)return;const speakers=dialogueTrack?.speakers||[];if(!speakers.length){host.textContent='No speaker presets saved.';return}host.replaceChildren(...speakers.map(item=>{const row=document.createElement('div');row.className='revision';const label=document.createElement('span');label.textContent=item.id+' · '+(item.name||item.id)+' · '+(item.voice_id||'no default voice')+' · '+item.speaking_rate+'×';const button=document.createElement('button');button.type='button';button.textContent='Edit preset';button.setAttribute('aria-label','Edit voice preset for speaker '+item.id);button.disabled=false;button.onclick=()=>{ $('dialogueSpeakerId').value=item.id;$('dialoguePresetVoiceId').value=item.voice_id||'';$('dialoguePresetRate').value=item.speaking_rate; $('dialoguePresetStatus').textContent='Editing preset for '+item.id};row.append(label,button);return row}))}
function applySpeakerPresetToEditor(){const id=$('dialogueSpeakerId').value.trim(),preset=(dialogueTrack?.speakers||[]).find(item=>item.id===id);if(!preset)return;const cue=selectedDialogueCue();if(!cue?.speaking_rate)$('dialogueSpeakingRate').value=preset.speaking_rate??1}
async function saveDialogueSpeakerPreset(){if(!dialogueTrack||!s.p)return;const id=$('dialogueSpeakerId').value.trim(),voice=$('dialoguePresetVoiceId').value.trim()||null,rate=Number($('dialoguePresetRate').value);if(!/^[a-zA-Z0-9_-]{1,64}$/.test(id)||!Number.isFinite(rate)||rate<0.5||rate>2){dialogueSay('Enter a valid speaker ID and a speaking rate between 0.5 and 2.',true);return}const speakers=dialogueTrack.speakers||[],existing=speakers.find(item=>item.id===id),preset={id,name:existing?.name||id,voice_id:voice,speaking_rate:rate};dialogueTrack.speakers=existing?speakers.map(item=>item.id===id?preset:item):[...speakers,preset];try{await saveDialogueTrack(false);renderDialogueSpeakerPresets();applySpeakerPresetToEditor();dialogueSay('Saved voice preset for '+id+'.')}catch(e){dialogueSay(e.message,true)}}
function clearDialoguePreview(){dialoguePreviewRequest++;const audio=$('dialogueAudio');audio.pause();audio.removeAttribute('src');audio.load();audio.hidden=true;if(dialoguePreviewObjectUrl){URL.revokeObjectURL(dialoguePreviewObjectUrl);dialoguePreviewObjectUrl=null}}
function clearDialogueEditor(){clearDialoguePreview();selectedDialogueCueId=null;$('dialogueCueId').value='';$('dialogueSpeakerId').value='';$('dialogueCueStart').value='0';$('dialogueCueEnd').value='3';$('dialogueVoiceId').value='';$('dialogueCueText').value='';$('dialogueCueDelete').disabled=true;$('dialogueSynthesize').disabled=true;$('dialoguePreview').disabled=true}
function fillDialogueEditor(cue){clearDialoguePreview();selectedDialogueCueId=cue.id;$('dialogueCueId').value=cue.id;$('dialogueSpeakerId').value=cue.speaker_id;$('dialogueCueStart').value=cue.start_seconds;$('dialogueCueEnd').value=cue.end_seconds;const preset=(dialogueTrack?.speakers||[]).find(item=>item.id===cue.speaker_id);$('dialogueVoiceId').value=cue.voice_id&&cue.voice_id!==preset?.voice_id?cue.voice_id:'';$('dialogueSpeakingRate').value=cue.speaking_rate??preset?.speaking_rate??1;$('dialogueCueText').value=cue.text;$('dialogueCueDelete').disabled=false;$('dialogueSynthesize').disabled=!($('dialogueVoiceId').value||(preset&&preset.voice_id));$('dialoguePreview').disabled=!cue.audio_file;$('dialogueStatus').textContent=cue.audio_file?'Saved audio available for preview.':'Cue selected · no generated audio yet.';renderDialogueCues()}
function renderDialogueCues(){renderDialogueSpeakerPresets();$('dialogueBatchSynthesize').disabled=!dialogueTrack?.cues.some(cue=>!cue.audio_file);const host=$('dialogueCues');if(!dialogueTrack?.cues.length){host.textContent='No dialogue cues yet. Add a cue to begin.';renderDialogueTimeline();return}host.replaceChildren(...dialogueTrack.cues.slice().sort((a,b)=>a.start_seconds-b.start_seconds).map(cue=>{const row=document.createElement('div');row.className='revision';const label=document.createElement('span');label.textContent=cue.start_seconds.toFixed(2)+'–'+cue.end_seconds.toFixed(2)+'s · '+cue.speaker_id+' · '+cue.text;const button=document.createElement('button');button.textContent=(cue.id===selectedDialogueCueId?'Selected · ':'Edit · ')+cue.id;button.setAttribute('aria-label','Select dialogue cue '+cue.id+' by '+cue.speaker_id);button.onclick=()=>fillDialogueEditor(cue);row.append(label,button);return row}));renderDialogueTimeline()}
function renderDialogueTimeline(){const host=$('dialogueTimeline');if(!host)return;const duration=Number(dialogueTrack?.duration_seconds)||0,cues=(dialogueTrack?.cues||[]).slice().sort((a,b)=>a.start_seconds-b.start_seconds||a.end_seconds-b.end_seconds||a.id.localeCompare(b.id));if(!duration||!cues.length){host.replaceChildren(Object.assign(document.createElement('div'),{className:'timeline-empty',textContent:duration?'No dialogue cues to plot.':'Load a dialogue track to view timing.'}));return}const ruler=document.createElement('div');ruler.className='dialogue-ruler';const left=document.createElement('span'),right=document.createElement('span');left.textContent='0s';right.textContent=duration+'s';ruler.append(left,right);const rows=[];const lanes=new Map();for(const cue of cues){const speaker=cue.speaker_id||'Unknown speaker';if(!lanes.has(speaker))lanes.set(speaker,[]);const speakerLanes=lanes.get(speaker);let lane=speakerLanes.find(item=>item.end<=cue.start_seconds);if(!lane){lane={end:-1,cues:[]};speakerLanes.push(lane)}lane.end=cue.end_seconds;lane.cues.push(cue)}for(const [speaker,speakerLanes] of lanes){speakerLanes.forEach((lane,index)=>{const row=document.createElement('div');row.className='dialogue-lane';const label=document.createElement('span');label.className='dialogue-lane-label';label.textContent=speaker+(speakerLanes.length>1?' · '+(index+1):'');const track=document.createElement('div');track.className='dialogue-lane-track';for(const cue of lane.cues){const clip=document.createElement('button');clip.type='button';clip.className='dialogue-clip'+(cue.id===selectedDialogueCueId?' selected':'');clip.style.left=(cue.start_seconds/duration*100)+'%';clip.style.width=(Math.max(0.5,(cue.end_seconds-cue.start_seconds)/duration*100))+'%';clip.textContent=cue.id+' · '+cue.text;clip.title=cue.start_seconds.toFixed(2)+'–'+cue.end_seconds.toFixed(2)+'s · '+cue.text;clip.setAttribute('aria-label','Select dialogue cue '+cue.id+' by '+speaker);clip.onclick=()=>fillDialogueEditor(cue);track.append(clip)}row.append(label,track);rows.push(row)})}host.replaceChildren(ruler,...rows)}
async function loadDialogueVoices(){try{const data=await call('/api/v1/dialogue/voices');dialogueVoices=data.voices||[];$('dialogueVoiceOptions').replaceChildren(...dialogueVoices.map(voice=>{const option=document.createElement('option');option.value=voice.id;option.label=voice.name+' · '+voice.language;return option}));const runtime=data.runtime||{},gpu=runtime.gpu_execution_enabled?'GPU · '+(runtime.gpu_providers||[]).join(', '):'CPU';$('dialogueVoiceStatus').textContent=dialogueVoices.length+' installed · '+data.provider+' · '+gpu}catch(e){dialogueVoices=[];$('dialogueVoiceStatus').textContent='Unavailable: '+e.message}}
async function loadDialogueTrack(notify=true){if(!s.p)return;try{const data=await call(dialogueProjectUrl());dialogueVersion=data.version||0;dialogueTrack=data.track||{id:'dialogue-track',duration_seconds:60,cues:[]};selectedDialogueCueId=null;$('dialogueDuration').value=dialogueTrack.duration_seconds;$('dialogueVersion').textContent='v'+dialogueVersion;$('dialogueSave').disabled=false;$('dialogueNewCue').disabled=false;$('dialogueBatchSynthesize').disabled=!dialogueTrack.cues.some(cue=>!cue.audio_file);$('dialogueCueApply').disabled=false;$('dialogueCueDelete').disabled=true;$('dialogueSynthesize').disabled=true;$('dialoguePreview').disabled=true;$('dialogueAudio').hidden=true;clearDialogueEditor();renderDialogueCues();await loadDialogueVoices();await loadDialogueHistory(false);await loadDialogueJobs();if(notify)dialogueSay('Dialogue loaded · version '+dialogueVersion)}catch(e){dialogueSay(e.message,true)}}
async function saveDialogueTrack(notify=true){if(!s.p||!dialogueTrack)throw Error('Load a project dialogue track first.');const duration=Number($('dialogueDuration').value);if(!Number.isFinite(duration)||duration<=0||duration>3600)throw Error('Track duration must be between 0 and 3600 seconds.');dialogueTrack.duration_seconds=duration;if(dialogueTrack.cues.some(cue=>cue.end_seconds>duration))throw Error('Track duration cannot end before one of its dialogue cues.');renderDialogueTimeline();const data=await call(dialogueProjectUrl(),{method:'PUT',body:JSON.stringify({track:dialogueTrack,expected_version:dialogueVersion,updated_by:'studio-dialogue-editor'})});dialogueTrack=data.track;dialogueVersion=data.version;$('dialogueVersion').textContent='v'+dialogueVersion;renderDialogueCues();await loadDialogueHistory(false);if(notify)dialogueSay('Saved dialogue version '+dialogueVersion+'.');return data}
function applyDialogueCue(){if(!dialogueTrack)return;const id=$('dialogueCueId').value.trim(),speaker=$('dialogueSpeakerId').value.trim(),text=$('dialogueCueText').value.trim(),start=Number($('dialogueCueStart').value),end=Number($('dialogueCueEnd').value),voice=$('dialogueVoiceId').value.trim()||null;if(!/^[a-zA-Z0-9_-]{1,64}$/.test(id)||!/^[a-zA-Z0-9_-]{1,64}$/.test(speaker)){dialogueSay('Cue and speaker IDs may contain only letters, numbers, underscores, and hyphens.',true);return false}if(!text||text.length>5000||!Number.isFinite(start)||!Number.isFinite(end)||start<0||end<=start||end>dialogueTrack.duration_seconds){dialogueSay('Enter non-empty line text and a valid time window within the track duration.',true);return false}const existing=dialogueTrack.cues.find(cue=>cue.id===selectedDialogueCueId);if(dialogueTrack.cues.some(cue=>cue.id===id&&cue.id!==selectedDialogueCueId)){dialogueSay('Cue IDs must be unique.',true);return false}const preset=(dialogueTrack.speakers||[]).find(item=>item.id===speaker),rate=Number($('dialogueSpeakingRate').value),rateOverride=rate!==(preset?.speaking_rate??1)?rate:null;if(!Number.isFinite(rate)||rate<0.5||rate>2){dialogueSay('Speaking rate must be between 0.5 and 2.',true);return false}const existingPreset=(dialogueTrack.speakers||[]).find(item=>item.id===existing?.speaker_id),existingVoice=existing?.voice_id||existingPreset?.voice_id||null,nextVoice=voice||preset?.voice_id||null,existingRate=existing?.speaking_rate??existingPreset?.speaking_rate??1,nextRate=rateOverride??preset?.speaking_rate??1;const cue={id,speaker_id:speaker,text,start_seconds:start,end_seconds:end,voice_id:voice,speaking_rate:rateOverride,audio_file:existing&&existing.text===text&&existingVoice===nextVoice&&existingRate===nextRate?existing.audio_file:null};if(existing){dialogueTrack.cues=dialogueTrack.cues.map(item=>item.id===existing.id?cue:item)}else dialogueTrack.cues.push(cue);selectedDialogueCueId=id;renderDialogueCues();fillDialogueEditor(cue);dialogueSay('Cue updated locally. Save the dialogue track to persist it.');return true}
function newDialogueCue(){if(!dialogueTrack)return;const ids=dialogueTrack.cues.map(cue=>Number((cue.id.match(/^line-(\\d+)$/)||[])[1]||0));const id='line-'+(Math.max(0,...ids)+1);const start=dialogueTrack.cues.length?Math.max(...dialogueTrack.cues.map(cue=>cue.end_seconds)):0;if(start>=dialogueTrack.duration_seconds){dialogueSay('The dialogue timeline is full. Increase its duration before adding another cue.',true);return}clearDialogueEditor();$('dialogueCueId').value=id;$('dialogueCueStart').value=start;$('dialogueCueEnd').value=Math.min(dialogueTrack.duration_seconds,start+3);$('dialogueStatus').textContent='New cue · fill in the speaker, line, and timing.';renderDialogueCues()}
function deleteDialogueCue(){if(!selectedDialogueCueId)return;dialogueTrack.cues=dialogueTrack.cues.filter(cue=>cue.id!==selectedDialogueCueId);clearDialogueEditor();renderDialogueCues();dialogueSay('Cue removed locally. Save the dialogue track to persist the deletion.')}
async function synthesizeDialogueCue(){const rate=Number($('dialogueSpeakingRate').value);if(!Number.isFinite(rate)||rate<0.5||rate>2){dialogueSay('Speaking rate must be between 0.5 and 2.',true);return}if(!applyDialogueCue())return;const cue=selectedDialogueCue();if(!cue)return;const voice=$('dialogueVoiceId').value.trim()||((dialogueTrack.speakers||[]).find(item=>item.id===cue.speaker_id)?.voice_id||'');if(!voice){dialogueSay('Choose a voice or save a voice preset for this speaker.',true);return}try{await saveDialogueTrack(false);const data=await call(dialogueProjectUrl('/cues/'+encodeURIComponent(cue.id)+'/synthesize'),{method:'POST',body:JSON.stringify({expected_version:dialogueVersion,voice_id:voice,speaking_rate:rate,synthesized_by:'studio-dialogue-editor'})});dialogueTrack=data.track;dialogueVersion=data.version;$('dialogueVersion').textContent='v'+dialogueVersion;renderDialogueCues();const saved=dialogueTrack.cues.find(item=>item.id===cue.id);if(saved)fillDialogueEditor(saved);await loadDialogueHistory(false);dialogueSay('Speech synthesized and saved · '+Number(data.audio_duration_seconds).toFixed(2)+' seconds.')}catch(e){dialogueSay(e.message,true)}}
async function loadDialogueJobs(){if(!s.p)return;try{const data=await call(dialogueProjectUrl('/synthesis-jobs'));const host=$('dialogueJobs');if(!data.jobs.length){host.textContent='No background synthesis jobs yet.';return}host.replaceChildren(...data.jobs.map(job=>{const row=document.createElement('div');row.className='revision';const label=document.createElement('span');const pct=job.progress===null?'': ' · '+Math.round(job.progress*100)+'%';label.textContent=job.id+' · '+(job.cancel_requested?'cancellation requested':job.status)+pct;row.append(label);if(job.status==='queued'||job.status==='running'){const button=document.createElement('button');button.type='button';button.textContent='Monitor';button.setAttribute('aria-label','Monitor dialogue synthesis job '+job.id);button.onclick=()=>watchDialogueJob(job.id);row.append(button);const cancel=document.createElement('button');cancel.type='button';cancel.textContent='Cancel';cancel.setAttribute('aria-label','Cancel dialogue synthesis job '+job.id);cancel.disabled=!!job.cancel_requested;cancel.onclick=async()=>{cancel.disabled=true;try{await call(dialogueProjectUrl('/synthesis-jobs/'+encodeURIComponent(job.id)+'/cancel'),{method:'POST'});dialogueSay('Cancellation requested. The current speech-provider call may finish before the worker stops.');await loadDialogueJobs()}catch(e){dialogueSay(e.message,true);cancel.disabled=false}};row.append(cancel)}return row}))}catch(e){$('dialogueJobs').textContent='Job history unavailable: '+e.message}}
async function watchDialogueJob(jobId){let latest=null;const url=dialogueProjectUrl('/synthesis-jobs/'+encodeURIComponent(jobId));try{if(typeof EventSource!=='undefined'){latest=await new Promise(resolve=>{const source=new EventSource(url+'/events');let settled=false;const finish=value=>{if(settled)return;settled=true;source.close();resolve(value)};source.addEventListener('dialogue-job',event=>{try{const current=JSON.parse(event.data);const progress=current.progress===null?'':' · '+Math.round(current.progress*100)+'%';dialogueSay('Background synthesis '+current.status+progress+' · '+current.completed_units+'/'+current.total_units);if(['completed','failed','cancelled'].includes(current.status))finish(current)}catch(error){finish(null)}});source.onerror=()=>finish(null)})}if(!latest){for(let attempt=0;attempt<1200;attempt++){latest=await call(url);const progress=latest.progress===null?'':' · '+Math.round(latest.progress*100)+'%';dialogueSay('Background synthesis '+latest.status+progress+' · '+latest.completed_units+'/'+latest.total_units);if(['completed','failed','cancelled'].includes(latest.status))break;await new Promise(resolve=>setTimeout(resolve,750))}}if(!latest||!['completed','failed','cancelled'].includes(latest.status)){dialogueSay('Job '+jobId+' is still running. Reopen the job list and choose Monitor to resume updates.');return}if(latest.status==='completed'){const result=latest.result||{};if(result.track){dialogueTrack=result.track;dialogueVersion=result.version;$('dialogueVersion').textContent='v'+dialogueVersion;renderDialogueCues();if(selectedDialogueCueId){const selected=selectedDialogueCue();if(selected)fillDialogueEditor(selected)}await loadDialogueHistory(false)}const failed=result.failed_count||0,skipped=result.skipped_count||0;dialogueSay('Background batch complete · '+(result.synthesized_count||0)+' synthesized · '+failed+' failed · '+skipped+' skipped · '+(result.remaining_unsynthesized||0)+' still missing.');await loadDialogueJobs();return}if(latest.status==='cancelled'){dialogueSay('Background synthesis cancelled. Successfully saved cue revisions were preserved.');await loadDialogueJobs();return}throw Error(latest.error||'Background synthesis failed.')}catch(e){dialogueSay(e.message,true);await loadDialogueJobs()}}async function synthesizeDialogueBatch(){if(!s.p||!dialogueTrack)return;try{if(selectedDialogueCueId&&!applyDialogueCue())return;await saveDialogueTrack(false);$('dialogueBatchSynthesize').disabled=true;dialogueSay('Submitting durable background synthesis job…');const job=await call(dialogueProjectUrl('/synthesis-jobs'),{method:'POST',body:JSON.stringify({expected_version:dialogueVersion,synthesized_by:'studio-dialogue-batch'})});await loadDialogueJobs();await watchDialogueJob(job.id)}catch(e){dialogueSay(e.message,true)}finally{$('dialogueBatchSynthesize').disabled=!dialogueTrack?.cues.some(cue=>!cue.audio_file)}}
function waitForDialogueAudioMetadata(audio){if(audio.readyState>=1&&Number.isFinite(audio.duration)&&audio.duration>0)return Promise.resolve(audio.duration);return new Promise((resolve,reject)=>{let settled=false;const finish=(callback,value)=>{if(settled)return;settled=true;clearTimeout(timer);audio.removeEventListener('loadedmetadata',check);audio.removeEventListener('durationchange',check);audio.removeEventListener('canplay',check);audio.removeEventListener('error',failed);callback(value)};const check=()=>{if(Number.isFinite(audio.duration)&&audio.duration>0)finish(resolve,audio.duration)};const failed=()=>finish(reject,Error(audio.error?.message||'The browser could not decode this audio file.'));const timer=setTimeout(()=>finish(reject,Error('Audio metadata did not load. The file may be empty, malformed, or in an unsupported format.')),12000);audio.addEventListener('loadedmetadata',check);audio.addEventListener('durationchange',check);audio.addEventListener('canplay',check);audio.addEventListener('error',failed)})}
async function playDialogueAudio(audio,label){const duration=await waitForDialogueAudioMetadata(audio);try{await audio.play();dialogueSay(label+' · '+duration.toFixed(2)+' seconds')}catch(error){dialogueSay(label+' is ready · '+duration.toFixed(2)+' seconds. Press Play in the audio controls to listen. '+(error?.name==='NotAllowedError'?'The browser blocked automatic playback.':''),error?.name!=='NotAllowedError')}}
async function auditionDialogueVoice(){
 const text=$('dialogueCueText').value.trim(),speakerId=$('dialogueSpeakerId').value.trim(),preset=(dialogueTrack?.speakers||[]).find(item=>item.id===speakerId),voice=$('dialogueVoiceId').value.trim()||preset?.voice_id||'',rate=Number($('dialogueSpeakingRate').value);
 if(!text){dialogueSay('Enter a line of dialogue to audition.',true);return}
 if(!voice){dialogueSay('Choose an installed voice or save a voice preset for this speaker.',true);return}
 if(!Number.isFinite(rate)||rate<0.5||rate>2){dialogueSay('Speaking rate must be between 0.5 and 2.',true);return}
 const button=$('dialogueVoiceAudition');button.disabled=true;clearDialoguePreview();const request=dialoguePreviewRequest;
 try{
  const response=await fetch('/api/v1/dialogue/voices/preview',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,voice_id:voice,speaking_rate:rate})});
  if(!response.ok){let detail='Voice audition failed ('+response.status+').';try{const payload=await response.json();detail=typeof payload.detail==='string'?payload.detail:detail}catch{}throw Error(detail)}
  const blob=await response.blob();if(!blob.size)throw Error('The speech provider returned empty audio.');
  if(request!==dialoguePreviewRequest)return;
  dialoguePreviewObjectUrl=URL.createObjectURL(blob);const audio=$('dialogueAudio');audio.src=dialoguePreviewObjectUrl;audio.hidden=false;await playDialogueAudio(audio,'Voice audition '+voice+' loaded · Nothing was saved to the project.');
  dialogueSay('Auditioning '+voice+' at '+rate.toFixed(2)+'×. Nothing was saved to the project.');
 }catch(error){if(request===dialoguePreviewRequest)dialogueSay(error.message+' Use the audio controls to play if autoplay is blocked.',true)}
 finally{button.disabled=false}
}
function previewDialogueCue(){
 const cue=selectedDialogueCue();
 if(!cue?.audio_file){dialogueSay('Synthesize and save this cue before previewing.',true);return}
 const request=++dialoguePreviewRequest,audio=$('dialogueAudio');
 audio.pause();
 if(dialoguePreviewObjectUrl){URL.revokeObjectURL(dialoguePreviewObjectUrl);dialoguePreviewObjectUrl=null}
 audio.onerror=null;
 audio.onloadedmetadata=null;
 if(typeof audio.removeAttribute==='function')audio.removeAttribute('src');else audio.src='';
 audio.hidden=false;
 const url=dialogueProjectUrl('/cues/'+encodeURIComponent(cue.id)+'/audio')+'?v='+dialogueVersion;
 audio.onerror=()=>{
  if(request!==dialoguePreviewRequest)return;
  dialogueSay('Saved audio preview could not load or decode. Check the audio file and try again.',true);
 };
 audio.onloadedmetadata=()=>{
  if(request!==dialoguePreviewRequest)return;
  const duration=Number.isFinite(audio.duration)?' · '+audio.duration.toFixed(2)+'s':'';
  dialogueSay('Saved audio ready'+duration+'.');
 };
 audio.src=url;
 dialogueSay('Starting saved audio preview…');
 let playback;
 try{playback=audio.play()}catch(error){
  dialogueSay('Saved audio is ready. Press Play in the audio control to listen'+(error?.message?': '+error.message:''));return;
 }
 if(playback&&typeof playback.then==='function'){
  playback.then(()=>{
   if(request===dialoguePreviewRequest)dialogueSay('Playing saved audio'+(Number.isFinite(audio.duration)?' · '+audio.duration.toFixed(2)+'s':'')+'.');
  }).catch(error=>{
   if(request===dialoguePreviewRequest)dialogueSay('Saved audio is ready. Press Play in the audio control to listen'+(error?.message?': '+error.message:''));
  });
 }
}
async function loadDialogueHistory(notify=true){if(!s.p)return;try{const data=await call(dialogueProjectUrl('/revisions'));const host=$('dialogueHistory');if(!data.revisions.length){host.textContent='No saved dialogue revisions yet.';return}host.replaceChildren(...data.revisions.map(revision=>{const row=document.createElement('div');row.className='revision';const label=document.createElement('span');label.textContent='v'+revision.version+' · '+revision.actor+' · '+revision.created_at;row.append(label);if(revision.version!==dialogueVersion){const button=document.createElement('button');button.textContent='Restore';button.setAttribute('aria-label','Restore dialogue revision '+revision.version);button.onclick=()=>restoreDialogueRevision(revision.version);row.append(button)}return row}));if(notify)dialogueSay('Dialogue revision history refreshed.')}catch(e){dialogueSay(e.message,true)}}
async function restoreDialogueRevision(version){if(!s.p)return;if(!confirm('Restore dialogue revision '+version+' as a new version?'))return;try{const data=await call(dialogueProjectUrl('/restore'),{method:'POST',body:JSON.stringify({source_version:version,expected_version:dialogueVersion,restored_by:'studio-dialogue-editor'})});dialogueVersion=data.version;dialogueTrack=data.track;$('dialogueVersion').textContent='v'+dialogueVersion;clearDialogueEditor();renderDialogueCues();await loadDialogueHistory(false);dialogueSay('Restored dialogue as version '+dialogueVersion+'.')}catch(e){dialogueSay(e.message,true)}}

 let timer;$('directorRevisionPlan').onclick=planDirectorRevision;$('directorRevisionClear').onclick=()=>{$('directorRevisionPrompt').value='';$('directorRevisionResult').replaceChildren();$('directorRevisionResult').hidden=true;$('directorRevisionStatus').textContent='Planning only — no project data will be changed.'};$('q').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>{s.offset=0;list()},250)};$('status').onchange=()=>{s.offset=0;list()};$('refresh').onclick=list;$('prev').onclick=()=>{s.offset=Math.max(0,s.offset-s.limit);list()};$('next').onclick=()=>{if(s.offset+s.limit<s.count){s.offset+=s.limit;list()}};$('save').onclick=save;$('history').onclick=history;$('branch').onclick=branch;$('approve').onclick=approve;$('export').onclick=exportPkg;$('import').onclick=importPkg;list();loadLoosePropLibrary();loadSceneStarter()})();
</script></html>"""

def studio_page() -> HTMLResponse:
    return HTMLResponse(HTML, headers={
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src blob: data:; media-src 'self' blob:; base-uri 'none'; frame-ancestors 'none'",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
    })
