from storyrig.studio import studio_page


def test_studio_timeline_exposes_event_marker_controls():
    html = studio_page().body.decode()
    assert 'id="timelineEventTime"' in html
    assert 'id="timelineEventName"' in html
    assert 'id="timelineEventId"' in html
    assert 'id="timelineAddEvent"' in html
    assert 'function addTimelineEvent()' in html
    assert 'events:studioEvents.map' in html
    assert 'previous_time_seconds:previous' in html


def test_studio_timeline_supports_event_only_playback():
    html = studio_page().body.decode()
    assert "!studioKeyframes.length&&!studioEvents.length" in html


def test_studio_timeline_is_connected_to_project_save_and_load():
    html = studio_page().body.decode()
    assert 'id="timelineSave"' in html
    assert 'id="timelineLoad"' in html
    assert 'id="timelineVersion"' in html
    assert "function saveProjectTimeline()" in html
    assert "function loadProjectTimeline(notify=true)" in html
    assert "/timeline" in html
    assert "expected_version:studioTimelineVersion" in html


def test_studio_timeline_has_selectable_draggable_visual_keyframes():
    html = studio_page().body.decode()
    assert 'id="timelineVisual"' in html
    assert "marker.className='timeline-marker'" in html
    assert 'marker.onpointerdown' in html
    assert 'marker.onpointermove' in html
    assert 'function selectTimelineKeyframe(frame,redraw=true)' in html
    assert 'selectedTimelineKeyframe=frame' in html


def test_studio_timeline_supports_track_visibility_and_draggable_events():
    html = studio_page().body.decode()
    assert "let hiddenTimelineTracks=new Set()" in html
    assert "toggle.setAttribute('aria-label','Show '+channel)" in html
    assert "marker.className='timeline-marker event'" in html
    assert "marker.onpointermove" in html
    assert "Moved event " in html


def test_studio_timeline_event_markers_are_editable():
    html = studio_page().body.decode()
    assert "time.setAttribute('aria-label','Event time for '+event.name)" in html
    assert "name.setAttribute('aria-label','Event name for '+event.id)" in html
    assert "event.time_seconds=value" in html
    assert "event.name=value" in html


def test_studio_timeline_exposes_per_track_keyframe_clear_control():
    html = studio_page().body.decode()
    assert "clear.title='Remove all keyframes from '+channel" in html
    assert "clear.setAttribute('aria-label','Clear keyframes for '+channel)" in html
    assert "studioKeyframes=studioKeyframes.filter(frame=>frame.channel!==channel)" in html
    assert "selectedTimelineKeyframe?.channel===channel" in html


def test_studio_timeline_can_update_a_selected_keyframe_value():
    html = studio_page().body.decode()
    assert 'id="timelineUpdateKeyframe" disabled' in html
    assert "function updateSelectedTimelineKeyframe()" in html
    assert "frame.value=value" in html
    assert "timelineChannel()!==frame.channel" in html
    assert "$('timelineUpdateKeyframe').onclick=updateSelectedTimelineKeyframe" in html
    assert "$('timelineUpdateKeyframe').disabled=false" in html


def test_studio_timeline_exposes_revision_history_and_restore_controls():
    html = studio_page().body.decode()
    assert 'id="timelineHistoryRefresh"' in html
    assert 'id="timelineHistoryCount"' in html
    assert 'id="timelineHistory"' in html
    assert "async function loadTimelineHistory(notify=true)" in html
    assert "async function restoreTimelineRevision(version)" in html
    assert "/timeline/revisions" in html
    assert "/timeline/restore" in html
    assert "expected_version:studioTimelineVersion" in html
    assert "Select a project before restoring a timeline." in html


def test_studio_timeline_supports_bounded_undo_and_redo():
    html = studio_page().body.decode()
    assert 'id="timelineUndo" disabled' in html
    assert 'id="timelineRedo" disabled' in html
    assert "let timelineUndoStack=[],timelineRedoStack=[]" in html
    assert "function captureTimelineEdit()" in html
    assert "timelineUndoStack.length>100" in html
    assert "function undoTimelineEdit()" in html
    assert "function redoTimelineEdit()" in html
    assert "$('timelineUndo').onclick=undoTimelineEdit" in html
    assert "$('timelineRedo').onclick=redoTimelineEdit" in html
    assert "captureTimelineEdit();frame.value=value" in html
    assert "captureTimelineEdit();studioEvents.push" in html


def test_studio_timeline_exposes_clip_start_and_speed_controls():
    html = studio_page().body.decode()
    assert 'id="timelineClipStart"' in html
    assert 'id="timelineClipSpeed"' in html
    assert "function updateTimelineClipStart()" in html
    assert "function updateTimelineClipSpeed()" in html
    assert "time_seconds:frame.time_seconds+delta" in html
    assert "studioClipStart+(frame.time_seconds-studioClipStart)*old/value" in html
    assert "speed:studioClipSpeed" in html


def test_studio_timeline_protects_multi_clip_projects_from_flattening():
    html = studio_page().body.decode()
    assert "studioMultiClipUnsupported=(data.timeline?.clips||[]).length>1" in html
    assert "Multi-clip · " in html
    assert "timelinePayload(){if(studioMultiClipTimeline)" in html
    assert "Saving is disabled because this project contains multiple clips" not in html
    assert (
        "studioMultiClipUnsupported?('Multi-clip · '+(studioMultiClipTimeline?.clips.length||0)"
        "+' clips · editable')" in html
    )


def test_studio_timeline_supports_interpolated_clip_trimming():
    html = studio_page().body.decode()
    assert 'id="timelineTrimStart"' in html
    assert 'id="timelineTrimEnd"' in html
    assert 'id="timelineTrimApply"' in html
    assert "function interpolateTimelineValue(frames,time)" in html
    assert "function applyTimelineClipTrim()" in html
    assert (
        "trimmed.push({channel,time_seconds:globalStart,"
        "value:interpolateTimelineValue(frames,globalStart)})"
    ) in html
    assert "studioClipSourceDuration-=trimStart+trimEnd" in html
    assert (
        "trimmed.push({channel,time_seconds:globalEnd,"
        "value:interpolateTimelineValue(frames,globalEnd)})"
    ) in html
    assert "$('timelineTrimApply').onclick=applyTimelineClipTrim" in html


def test_studio_persists_scene_compositions_and_renders_approved_production():
    html = studio_page().body.decode()
    assert 'id="sceneCompositionSave"' in html
    assert 'id="sceneCompositionLoad"' in html
    assert 'id="sceneCompositionVersion"' in html
    assert 'id="productionRender"' in html
    assert 'id="productionQuality"' in html
    assert 'value="standard" selected>Standard · 720p / 24 fps' in html
    assert 'value="high">High · 1080p / 30 fps' in html
    assert "render_profile:$('productionQuality').value" in html
    assert "async function loadProjectSceneCompositions(notify=true)" in html
    assert "async function saveProjectSceneCompositions()" in html
    assert "async function renderProductionVideo()" in html
    assert "expected_version:sceneCompositionVersion" in html
    assert "scene_requests:requests" in html
    assert "story_id:s.p.story_id" in html
    assert "/api/v1/render-jobs/production" in html
    assert "Download production MP4" in html
    assert "function appendProductionQualityReport(host,report)" in html
    assert "No quality warnings detected." in html


def test_studio_supports_independent_project_scene_compositions():
    html = studio_page().body.decode()
    assert 'id="projectSceneSelect"' in html
    assert 'id="projectSceneStatus"' in html
    assert "let sceneCompositionVersion=0,savedSceneRequests={},selectedProjectSceneId=null" in html
    assert "async function selectProjectScene(sceneId)" in html
    assert "async function resetSelectedProjectScene()" in html
    assert (
        "savedSceneRequests[selectedProjectSceneId]={...readScene(),"
        "id:selectedProjectSceneId}" in html
    )
    assert (
        "const composition=savedSceneRequests[item.scene_id]||"
        "await starterForProjectScene(item)" in html
    )
    assert "$('projectSceneSelect').onchange=e=>selectProjectScene(e.target.value)" in html
    assert "$('sceneReset').onclick=resetSelectedProjectScene" in html


def test_studio_can_cancel_an_active_production_render():
    html = studio_page().body.decode()
    assert 'id="productionCancel"' in html
    assert "let sceneCompositionVersion=0,savedSceneRequests={},selectedProjectSceneId=null" in html
    assert "activeProductionJobId=null" in html
    assert "async function cancelProductionRender()" in html
    assert "'/cancel',{method:'POST'}" in html
    assert "$('productionCancel').onclick=cancelProductionRender" in html
    assert "$('productionCancel').disabled=false" in html

def test_studio_exposes_read_only_multi_clip_timeline_overview():
    html = studio_page().body.decode()
    assert 'id="timelineMultiClipOverview"' in html
    assert "function renderMultiClipOverview(timeline)" in html
    assert "clips.length<2" in html
    assert "Clip placement, speed, blend weight and mode are editable below." in html
    assert "Global events" in html
    assert "renderMultiClipOverview(data.timeline)" in html

def test_studio_multi_clip_overview_visualizes_crossfade_spans():
    html = studio_page().body.decode()
    assert "Crossfades" in html
    assert "timeline.transitions||[]" in html
    assert "timeline-transition" in html
    assert "transition.from_clip_id+' → '+transition.to_clip_id" in html
    assert "transition.start_seconds/duration*100" in html
    assert "setAttribute('aria-label','Timeline crossfades')" in html



def test_studio_multi_clip_editor_can_edit_placement_and_blend_without_flattening():
    html = studio_page().body.decode()
    assert 'id="timelineMultiClipControls"' in html
    assert 'id="timelineMultiClipSelect"' in html
    assert 'id="timelineMultiClipStart"' in html
    assert 'id="timelineMultiClipSpeed"' in html
    assert 'id="timelineMultiClipWeight"' in html
    assert 'id="timelineMultiClipMode"' in html
    assert "function applyMultiClipChanges()" in html
    assert (
        "studioMultiClipTimeline=studioMultiClipUnsupported?"
        "JSON.parse(JSON.stringify(data.timeline)):null"
    ) in html
    assert "timeline.transitions||[]" in html
    assert "This edit would invalidate an existing crossfade." in html
    assert (
        "if(studioMultiClipTimeline){return {...JSON.parse("
        "JSON.stringify(studioMultiClipTimeline))"
    ) in html
    assert "$('timelineSave').disabled=false" in html


def test_studio_multi_clip_edits_are_undoable_and_redoable():
    html = studio_page().body.decode()
    assert (
        "multiClipTimeline:studioMultiClipTimeline?"
        "JSON.parse(JSON.stringify(studioMultiClipTimeline)):null"
    ) in html
    assert (
        "studioMultiClipTimeline=snapshot.multiClipTimeline?"
        "JSON.parse(JSON.stringify(snapshot.multiClipTimeline)):null"
    ) in html
    assert (
        "captureTimelineEdit();clip.start_seconds=start;clip.speed=speed;"
        "clip.weight=weight;clip.mode=mode"
    ) in html


def test_studio_multi_clip_lanes_support_keyframe_editing():
    html = studio_page().body.decode()
    assert 'id="timelineMultiClipChannel"' in html
    assert 'id="timelineMultiClipNewChannel"' in html
    assert 'id="timelineMultiClipKeyTime"' in html
    assert 'id="timelineMultiClipKeyValue"' in html
    assert 'id="timelineMultiClipKeySave"' in html
    assert 'id="timelineMultiClipKeyDelete"' in html
    assert "function refreshMultiClipKeyframes()" in html
    assert "function saveMultiClipKeyframe()" in html
    assert "function deleteMultiClipKeyframe()" in html
    assert "captureTimelineEdit();let track=clip.clip.tracks.find" in html
    assert "track.keyframes.sort((a,b)=>a.time_seconds-b.time_seconds)" in html

def test_studio_multi_clip_editor_supports_source_aware_trimming():
    html = studio_page().body.decode()
    assert 'id="timelineMultiClipTrimStart"' in html
    assert 'id="timelineMultiClipTrimEnd"' in html
    assert 'id="timelineMultiClipTrimApply"' in html
    assert "function applyMultiClipTrim()" in html
    assert "interpolateTimelineValue(frames,trimStart)" in html
    assert "interpolateTimelineValue(frames,sourceDuration-trimEnd)" in html
    assert "frame.time_seconds-trimStart" in html
    assert "clip.clip.duration_seconds=newDuration" in html
    assert "This trim would invalidate an existing crossfade." in html
    assert "$('timelineMultiClipTrimApply').onclick=applyMultiClipTrim" in html


def test_studio_multi_clip_editor_supports_source_time_splitting():
    html = studio_page().body.decode()
    assert 'id="timelineMultiClipSplitTime"' in html
    assert 'id="timelineMultiClipSplitApply"' in html
    assert "function splitMultiClip()" in html
    assert "source.loop" in html
    assert "interpolateTimelineValue(frames,splitAt)" in html
    assert "placement.start_seconds+splitAt/placement.speed" in html
    assert "Remove transitions referencing this clip before splitting." in html
    assert "$('timelineMultiClipSplitApply').onclick=splitMultiClip" in html


def test_studio_multi_clip_editor_supports_visual_crossfade_authoring():
    html = studio_page().body.decode()
    assert 'id="timelineTransitionFrom"' in html
    assert 'id="timelineTransitionTo"' in html
    assert 'id="timelineTransitionId"' in html
    assert 'id="timelineTransitionStart"' in html
    assert 'id="timelineTransitionEnd"' in html
    assert 'id="timelineTransitionSave"' in html
    assert 'id="timelineTransitionRemove"' in html
    assert 'id="timelineTransitionSelect"' in html
    assert "function refreshTimelineTransitionControls(timeline)" in html
    assert "function saveTimelineTransition()" in html
    assert "function removeTimelineTransition()" in html
    assert "Crossfade must fit completely inside both clips" in html
    assert "Crossfades sharing a clip cannot overlap in time." in html
    assert "captureTimelineEdit();timeline.transitions=" in html
    assert "$('timelineTransitionSave').onclick=saveTimelineTransition" in html
    assert "$('timelineTransitionRemove').onclick=removeTimelineTransition" in html


def test_studio_clip_split_assigns_unique_source_clip_ids():
    html = studio_page().body.decode()
    assert "id:source.id+'_part1'" in html
    assert "id:secondId,duration_seconds:secondDuration" in html



def test_studio_exposes_project_dialogue_authoring_controls():
    html = studio_page().body.decode()
    assert 'id="dialogueLab"' in html
    assert 'id="dialogueDuration"' in html
    assert 'id="dialogueCueId"' in html
    assert 'id="dialogueSpeakerId"' in html
    assert 'id="dialogueCueText"' in html
    assert 'id="dialogueVoiceId"' in html
    assert 'id="dialogueSpeakingRate"' in html
    assert 'id="dialogueCues"' in html
    assert "async function loadDialogueTrack(notify=true)" in html
    assert "function applyDialogueCue()" in html
    assert "function deleteDialogueCue()" in html


def test_studio_dialogue_connects_voice_catalog_synthesis_and_audio_preview():
    html = studio_page().body.decode()
    assert "/api/v1/dialogue/voices" in html
    assert "async function loadDialogueVoices()" in html
    assert "async function synthesizeDialogueCue()" in html
    assert "/cues/'+encodeURIComponent(cue.id)+'/synthesize" in html
    assert "function previewDialogueCue()" in html
    assert "/cues/'+encodeURIComponent(cue.id)+'/audio" in html
    assert "audio.onerror=" in html
    assert "could not load or decode" in html
    assert "playback=audio.play()" in html


def test_studio_dialogue_supports_versioned_save_and_revision_restore():
    html = studio_page().body.decode()
    assert "async function saveDialogueTrack(notify=true)" in html
    assert "expected_version:dialogueVersion" in html
    assert "async function loadDialogueHistory(notify=true)" in html
    assert "async function restoreDialogueRevision(version)" in html
    assert "source_version:version,expected_version:dialogueVersion" in html
    assert "await loadDialogueTrack(false)" in html


def test_studio_dialogue_renders_a_selectable_speaker_timeline():
    html = studio_page().body.decode()
    assert 'id="dialogueTimeline"' in html
    assert "function renderDialogueTimeline()" in html
    assert "dialogue-lane-track" in html
    assert "clip.style.left=(cue.start_seconds/duration*100)+'%'" in html
    assert "clip.style.width=" in html
    assert "clip.onclick=()=>fillDialogueEditor(cue)" in html
    assert "clip.setAttribute('aria-label','Select dialogue cue '+cue.id+' by '+speaker)" in html


def test_studio_dialogue_selection_refreshes_timeline_and_rejects_full_track_new_cues():
    html = studio_page().body.decode()
    assert "no generated audio yet.';renderDialogueCues()}" in html
    assert "if(start>=dialogueTrack.duration_seconds)" in html
    assert "The dialogue timeline is full. Increase its duration before adding another cue." in html


def test_studio_exposes_batch_dialogue_synthesis_for_missing_cues():
    html = studio_page().body.decode()
    assert 'id="dialogueBatchSynthesize"' in html
    assert "async function synthesizeDialogueBatch()" in html
    assert "dialogueProjectUrl('/synthesis-jobs')" in html
    assert "Submitting durable background synthesis job" in html
    assert "latest.result||{}" in html
    assert "result.synthesized_count" in html


def test_studio_dialogue_supports_persistent_speaker_voice_presets():
    html = studio_page().body.decode()
    assert 'id="dialoguePresetVoiceId"' in html
    assert 'id="dialoguePresetRate"' in html
    assert 'id="dialoguePresetSave"' in html
    assert 'id="dialogueSpeakerPresets"' in html
    assert "function renderDialogueSpeakerPresets()" in html
    assert "async function saveDialogueSpeakerPreset()" in html
    assert "applySpeakerPresetToEditor()" in html
    assert "cue.speaking_rate" in html
    assert "preset&&preset.voice_id" in html


def test_studio_uses_durable_dialogue_jobs_and_can_resume_monitoring():
    html = studio_page().body.decode()
    assert 'id="dialogueJobs"' in html
    assert "dialogueProjectUrl('/synthesis-jobs')" in html
    assert "async function watchDialogueJob(jobId)" in html
    assert "dialogueProjectUrl('/synthesis-jobs/'+encodeURIComponent(jobId))" in html
    assert "Background batch complete" in html


def test_studio_exposes_production_audio_track_and_ducking_controls():
    html = studio_page().body.decode()
    assert 'id="productionAudioEditor"' in html
    assert 'id="productionAudioFile"' in html
    assert 'id="productionAudioRole"' in html
    assert 'id="productionAudioDucking"' in html
    assert 'id="productionAudioThreshold"' in html
    assert 'id="productionAudioRatio"' in html
    assert 'id="productionAudioAttack"' in html
    assert 'id="productionAudioRelease"' in html
    assert "function saveProductionAudioTrack()" in html
    assert "function renderProductionAudioTracks()" in html
    assert "track.ducking={threshold,ratio,attack_ms:attack,release_ms:release}" in html


def test_studio_submits_authored_audio_tracks_with_production_render():
    html = studio_page().body.decode()
    assert "async function persistProjectSceneCompositions()" in html
    assert "scene_requests:compositions.scene_requests" in html
    assert (
        "JSON.stringify({story_id:s.p.story_id,scene_requests:compositions.scene_requests,render_profile:$('productionQuality').value})"
        in html
    )
    assert "audio_tracks:productionAudioTracks" not in html
    assert "function editProductionAudioTrack(index)" in html
    assert "function clearProductionAudioEditor()" in html
    assert "productionAudioTracks.splice(index,1)" in html
    assert "productionAudioTracks.length>=16" not in html

def test_studio_persists_and_reloads_project_audio_mix():
    html = studio_page().body.decode()
    assert 'id="productionAudioPersist"' in html
    assert 'id="productionAudioReload"' in html
    assert 'id="productionAudioVersion"' in html
    assert "async function loadProductionAudioMix(notify=false)" in html
    assert "async function saveProductionAudioMix()" in html
    assert "/audio-mix" in html
    assert "expected_version:productionAudioVersion" in html
    assert "await loadProductionAudioMix(false)" in html


def test_studio_requires_persisting_audio_edits_before_production_render():
    html = studio_page().body.decode()
    assert "productionAudioDirty=true" in html
    assert "productionAudioDirty=false" in html
    assert "Save the production audio mix before rendering" in html


def test_studio_production_audio_exposes_volume_automation_editor():
    html = studio_page().body.decode()
    assert 'id="productionAudioKeyTime"' in html
    assert 'id="productionAudioKeyValue"' in html
    assert 'id="productionAudioKeyAdd"' in html
    assert 'id="productionAudioKeyframes"' in html
    assert "function addProductionAudioKeyframe()" in html
    assert "function renderProductionAudioKeyframes()" in html
    assert "volume_automation:productionAudioAutomation.map" in html
    assert "A maximum of 64 volume keyframes" in html
    assert "A volume keyframe already exists at that time." in html


def test_studio_exposes_saved_production_audio_waveform_preview():
    html = studio_page().body.decode()
    assert 'id="productionAudioWaveformLoad"' in html
    assert 'id="productionAudioWaveform"' in html
    assert "async function loadProductionAudioWaveform()" in html
    assert "/audio-waveform?file=" in html


def test_studio_exposes_waveform_source_trim_controls_and_drag_selection():
    html = studio_page().body.decode()
    assert 'id="productionAudioTrimStart"' in html
    assert 'id="productionAudioTrimEnd"' in html
    assert "source_start_seconds,source_end_seconds" in html
    assert "svg.addEventListener('pointerdown'" in html
    assert "renderProductionAudioTrimSelection()" in html


def test_studio_waveform_renders_draggable_volume_automation_curve():
    html = studio_page().body.decode()
    assert "function renderProductionAudioAutomationCurve(svg)" in html
    assert "id='productionAudioAutomationCurve'" in html
    assert "point.setAttribute('role','slider')" in html
    assert "point.addEventListener('pointerdown'" in html
    assert "point.addEventListener('pointermove'" in html
    assert (
        "productionAudioAutomation[dragging]={time_seconds:Number(time.toFixed(2)),"
        "value:Number(value.toFixed(3))}"
    ) in html
    assert "renderProductionAudioKeyframes()}" in html


def test_studio_waveform_automation_drag_preserves_order_and_bounds():
    html = studio_page().body.decode()
    assert "previous?previous.time_seconds+0.01:0" in html
    assert "next?next.time_seconds-0.01:productionAudioWaveformDuration" in html
    assert "Math.max(0,Math.min(2,2*(88-y)/76))" in html
    assert "A volume keyframe already exists at that time." in html



def test_studio_exposes_saved_audio_track_playback_preview():
    html = studio_page().body.decode()
    assert 'id="productionAudioPreview"' in html
    assert 'id="productionAudioPlayer"' in html
    assert 'controls preload="none"' in html
    assert "function previewProductionAudioTrack()" in html
    assert "/audio-preview?file=" in html


def test_studio_syncs_saved_audio_waveform_playhead_with_player_time():
    html = studio_page().body.decode()
    assert "function updateProductionAudioPlayhead(time)" in html
    assert "id='productionAudioPlayhead'" in html
    assert "productionAudioPlayer').addEventListener('timeupdate'" in html
    assert "productionAudioPlayer').addEventListener('seeked'" in html
    assert "productionAudioPlayer').addEventListener('loadedmetadata'" in html
    assert "updateProductionAudioPlayhead($('productionAudioPlayer').currentTime)" in html
    assert "line.setAttribute('visibility'" in html


def test_studio_volume_automation_drag_updates_accessible_values_and_keeps_focus():
    html = studio_page().body.decode()
    assert "points[position]?.setAttribute('aria-valuenow',String(current.value))" in html
    assert (
        "points[position]?.setAttribute('aria-valuetext',current.value.toFixed(2)+'× at '+"
        "current.time_seconds.toFixed(2)+' seconds')"
    ) in html
    assert "const editedIndex=dragging;dragging=null;renderProductionAudioKeyframes()" in html
    assert (
        "group.querySelectorAll('circle')[visible.findIndex(item=>item.index==="
        "editedIndex)]?.focus()"
    ) in html


def test_studio_volume_automation_points_support_keyboard_editing():
    html = studio_page().body.decode()
    assert "point.setAttribute('role','slider')" in html
    assert "point.setAttribute('aria-valuemin','0')" in html
    assert "point.setAttribute('aria-valuemax','2')" in html
    assert "point.setAttribute('aria-valuenow',String(frame.value))" in html
    assert "event.key==='ArrowUp'" in html
    assert "event.key==='ArrowLeft'" in html
    assert "event.key==='Home'" in html
    assert "event.key==='End'" in html
    assert "event.shiftKey?0.5:0.1" in html
    assert "event.shiftKey?0.1:0.05" in html


def test_studio_waveform_shift_click_seeks_without_starting_trim_drag():
    html = studio_page().body.decode()
    assert "if(e.shiftKey){e.preventDefault();const player=$('productionAudioPlayer')" in html
    assert "seekProductionAudioWaveform(time)" in html
    assert "function seekProductionAudioWaveform(time)" in html
    assert "player.addEventListener('loadedmetadata',seek,{once:true})" in html
    assert "Preview a saved audio track before seeking." in html
    assert "shift-click or use arrow keys to seek playback" in html


def test_studio_waveform_supports_keyboard_seeking():
    html = studio_page().body.decode()
    assert 'tabindex="0"' in html
    assert 'aria-keyshortcuts="ArrowLeft ArrowRight ' in html
    assert 'Shift+ArrowLeft Shift+ArrowRight Home End"' in html
    assert "svg.addEventListener('keydown'" in html
    assert "step=e.shiftKey?5:1" in html
    assert "e.key==='Home'?0:e.key==='End'?limit" in html
    assert "seekProductionAudioWaveform(target)" in html
    assert "function seekProductionAudioWaveform(time)" in html


def test_studio_has_visual_environment_image_layer_editor():
    html = studio_page().body.decode()
    assert 'id="environmentEditor"' in html
    assert 'id="environmentAssetSelect"' in html
    assert 'id="environmentLayerAdd"' in html
    assert 'id="environmentLayerApply"' in html
    assert 'id="environmentLayerDelete"' in html
    assert "function imageEnvironmentLayers()" in html
    assert "function addEnvironmentImageLayer()" in html
    assert "function applyEnvironmentLayerEdits()" in html
    assert "function removeEnvironmentImageLayer()" in html
    assert "environmentDragPointer" in html
    assert "Drag an image marker on the stage" in html


def test_studio_environment_image_and_vector_layers_have_direct_resize_handles():
    html = studio_page().body.decode()
    assert "function addEnvironmentResizeHandle(stage,shape,isImage,identity)" in html
    assert "environment-resize-handle" in html
    assert "shape.width=width;shape.height=height" in html
    assert "shape.radius_x=width;shape.radius_y=height" in html
    assert "addEnvironmentResizeHandle(stage,shape,false,index)" in html
    assert "addEnvironmentResizeHandle(stage,shape,true,layer.id)" in html
    assert "Resized image layer. Save project scenes to persist the change." in html
    assert "Resized shape. Save project scenes to persist the change." in html


def test_studio_has_visual_environment_layer_ordering_controls():
    html = studio_page().body.decode()
    assert 'id="environmentStackEditor"' in html
    assert 'id="environmentStackSelect"' in html
    assert 'id="environmentStackForward"' in html
    assert 'id="environmentStackBackward"' in html
    assert "function populateEnvironmentStackControls()" in html
    assert "function moveEnvironmentStackLayer(direction)" in html
    assert "current.layer.z_index=neighborZ;neighbor.layer.z_index=currentZ" in html
    assert "if(currentZ===neighborZ)" in html
    assert "Higher z-index renders in front" in html
    assert "populateEnvironmentStackControls();" in html
    assert "$('environmentStackForward').onclick=()=>moveEnvironmentStackLayer(1)" in html
    assert "$('environmentStackBackward').onclick=()=>moveEnvironmentStackLayer(-1)" in html
    assert (
        "selectedEnvironmentLayerId=layer.id;selectedEnvironmentStackLayerId=layer.id;"
        "selectedEnvironmentShapeIndex=null;populateEnvironmentShapeControls();"
        "populateEnvironmentStackControls()"
    ) in html
    assert "selectedEnvironmentStackLayerId='environment-art'" in html
    assert "selectedEnvironmentLayerId=null;populateEnvironmentLayerControls()" in html
    assert "selectedEnvironmentShapeIndex=null;populateEnvironmentShapeControls()" in html


def test_studio_has_environment_animation_keyframe_controls():
    html = studio_page().body.decode()
    assert 'id="environmentAnimationEditor"' in html
    assert 'id="environmentAnimationLayer"' in html
    assert 'id="environmentAnimationProperty"' in html
    assert 'id="environmentAnimationValue"' in html
    assert 'id="environmentAnimationRecord"' in html
    assert "function populateEnvironmentAnimationControls()" in html
    assert "function recordEnvironmentAnimationKeyframe()" in html
    assert "function syncEnvironmentAnimationValue()" in html
    assert "interpolateTimelineValue(frames,time)" in html
    assert "environment.'+layerId+'.'+property" in html
    assert "environmentAnimationRecord').onclick=recordEnvironmentAnimationKeyframe" in html
    assert "refreshMultiClipKeyframes()" in html


def test_studio_has_visual_environment_shape_editor():
    html = studio_page().body.decode()
    assert 'id="environmentShapeEditor"' in html
    assert 'id="environmentShapeType"' in html
    assert 'id="environmentShapeAdd"' in html
    assert 'id="environmentShapeApply"' in html
    assert 'id="environmentShapeDelete"' in html
    assert "function environmentShapeLayer(create=false)" in html
    assert "function addEnvironmentShape()" in html
    assert "function applyEnvironmentShape()" in html
    assert "function removeEnvironmentShape()" in html
    assert "environmentShapeDrag" in html
    assert "Drag its marker on the preview to reposition it." in html


def test_studio_exposes_opt_in_ai_production_preparation_controls():
    html = studio_page().body.decode()
    assert 'id="productionOptions"' in html
    assert 'id="productionGenerateBackgrounds" type="checkbox"' in html
    assert 'id="productionMaxGeneratedImages"' in html
    assert 'id="productionGenerateDialogue" type="checkbox"' in html
    assert "generate_missing_backgrounds:$('productionGenerateBackgrounds').checked" in html
    assert "max_generated_images:Number($('productionMaxGeneratedImages').value)" in html
    assert "generate_missing_dialogue:$('productionGenerateDialogue').checked" in html
    assert "AI generation is opt-in" in html


def test_studio_uses_live_production_workflow_events_with_polling_fallback():
    html = studio_page().body.decode()
    assert "async function watchProductionPreparation(storyId,workflowId)" in html
    assert "new EventSource(url+'/events')" in html
    assert "source.addEventListener('workflow'" in html
    assert "source.onerror=()=>finish(null)" in html
    assert "if(live)return live" in html
    assert "for(let attempt=0;attempt<600;attempt++)" in html
    assert "await watchProductionPreparation(storyId,job.id)" in html


def test_studio_monitors_dialogue_synthesis_jobs_with_live_events_and_fallback():
    html = studio_page().body.decode()
    assert "new EventSource(url+'/events')" in html
    assert "source.addEventListener('dialogue-job'" in html
    assert "source.onerror=()=>finish(null)" in html
    assert "if(!latest){for(let attempt=0;attempt<1200;attempt++)" in html
    assert "Background synthesis '+current.status+progress" in html


def test_studio_exposes_retry_for_failed_production_workflows():
    html = studio_page().body.decode()
    assert 'id="productionRetry" type="button" hidden' in html
    assert "async function refreshProductionWorkflowStatus()" in html
    assert "async function retryProductionPreparation()" in html
    assert "'/retry',{method:'POST'}" in html
    assert "if(latest?.status==='failed')setProductionRetry(latest.id)" in html
    assert "$('productionRetry').onclick=retryProductionPreparation" in html
    assert "setProductionRetry(workflowId)" in html



def test_studio_approval_is_one_click_without_browser_secret_entry():
    html = studio_page().body.decode()
    assert 'id="approve"' in html
    assert 'id="key"' not in html
    assert "Approval API key" not in html
    assert "async function approve()" in html
    assert "approved_by:'local-studio-user'" in html
    assert "X-StoryRig-Approval-Key" not in html
    assert "Approve this exact version?" not in html


def test_studio_exposes_unified_full_story_timeline():
    html = studio_page().body.decode()
    assert 'id="unifiedStoryTimeline"' in html
    assert 'id="storyTimelineTime"' in html
    assert 'id="storyTimelineTracks"' in html
    assert "async function loadStoryTimeline(notify=true)" in html
    assert "/story-timeline" in html
    assert "function seekStoryTimeline(time)" in html
    assert "await loadStoryTimeline(false)" in html
    assert 'id="storyTimelinePlay"' in html
    assert 'id="storyTimelinePause"' in html
    assert "function startStoryPlayback()" in html
    assert "function storyPlaybackTick()" in html
    assert "function syncStoryPlaybackAudio(time,playing)" in html
    assert "dialogue/cues/'+encodeURIComponent(cue.id)+'/audio" in html
    assert "audio-preview?file='+encodeURIComponent(track.file)" in html
    assert "source_start_seconds" in html
    assert "synchronized audio enabled" in html
    assert "does not save edits, create an MP4, or change approval state" in html


def test_studio_story_timeline_scrubbing_renders_global_animation_frames():
    html = studio_page().body.decode()
    assert "let storySeekSequence=0" in html
    assert "async function seekStoryTimeline(time)" in html
    assert "storyTimelineData.preview_timeline" in html
    assert "time_seconds:target,previous_time_seconds:previousTime" in html
    assert "drawCameraOverview(sceneRequest,frame.camera_viewport" in html
    assert "Rendered '+scene.title+' at '+local.toFixed(2)+'s scene time" in html



def test_story_timeline_pause_invalidates_in_flight_frame_preview():
    html = studio_page().body.decode()
    pause = html.index("function pauseStoryPlayback(){")
    invalidation = html.index("storySeekSequence++;", pause)
    timer_cleanup = html.index("if(storyPlaybackTimer!==null)", pause)
    assert pause < invalidation < timer_cleanup


def test_story_timeline_reload_ignores_older_concurrent_loads():
    html = studio_page().body.decode()
    assert "let storyTimelineData=null,storyTimelineLoadSequence=0" in html
    assert "const loadSequence=++storyTimelineLoadSequence" in html
    assert "if(loadSequence!==storyTimelineLoadSequence)return;storyTimelineData=timeline" in html
    assert "if(loadSequence!==storyTimelineLoadSequence)return;storyTimelineData=null" in html
    assert "if(loadSequence===storyTimelineLoadSequence&&button)button.disabled=false" in html


def test_story_timeline_preview_carries_camera_state_and_resets_on_cuts_or_reverse_seeks():
    html = studio_page().body.decode()
    assert "pauseStoryPlayback();storySeekSequence++;storyCameraState=null;" in html
    assert (
        "let storySeekSequence=0,storyCameraState=null,storyCameraTime=null,"
        "storyCameraSceneId=null"
    ) in html
    assert "const sceneChanged=storyCameraSceneId!==scene.scene_id" in html
    assert "const resetCamera=sceneChanged||storyCameraTime===null||target<storyCameraTime" in html
    assert "previous_time_seconds:previousTime,previous_camera:previousCamera" in html
    assert "storyCameraState=frame.camera_state||null" in html
    assert "storyCameraTime=target" in html
    assert "storyCameraSceneId=scene.scene_id" in html
    assert "storyCameraState=null;storyCameraTime=null;storyCameraSceneId=null;" in html
    assert "storyFramePreviewUrl=null;" in html
    assert "for(const player of storyPlaybackAudioPlayers.values())" in html



def test_studio_scene_selection_ignores_stale_starter_and_preview_responses():
    html = studio_page().body.decode()
    assert "sceneSelectionSequence=0" in html
    assert "const sequence=++sceneSelectionSequence" in html
    assert "if(sequence!==sceneSelectionSequence)return" in html
    assert "async function renderScenePreview(selectionSequence=null)" in html
    assert (
        "if(selectionSequence!==null&&selectionSequence!==sceneSelectionSequence)return"
        in html
    )
    assert "await renderScenePreview(sequence)" in html
    load_compositions = html[
        html.index("async function loadProjectSceneCompositions") :
        html.index("async function autoComposeProjectScenes")
    ]
    assert "sceneSelectionSequence++;" in load_compositions[:250]
    assert (
        "async function loadStoryTimeline(notify=true){if(!s.p)return;sceneSelectionSequence++;"
        in html
    )



def test_studio_supports_keyboard_focus_skip_navigation_and_reduced_motion():
    html = studio_page().body.decode()
    assert 'href="#main-content"' in html
    assert 'class="skip-link"' in html
    assert '<main id="main-content" tabindex="-1">' in html
    assert ":focus-visible{outline:3px solid #91baff;outline-offset:3px}" in html
    assert "@media(prefers-reduced-motion:reduce)" in html
    assert "transition-duration:.01ms!important" in html



def test_studio_project_and_json_controls_have_accessible_names():
    html = studio_page().body.decode()
    assert (
        '<input id="q" aria-label="Search story ID or title" '
        'placeholder="Search story ID or title">'
    ) in html
    assert (
        '<select id="status" aria-label="Filter projects by approval status">'
    ) in html
    assert (
        '<input id="file" type="file" '
        'aria-label="Import StoryRig JSON package" accept="application/json">'
    ) in html
    assert (
        '<textarea id="brief" aria-label="Story brief JSON" spellcheck="false">'
    ) in html
    assert (
        '<textarea id="draft" aria-label="Story draft JSON" spellcheck="false">'
    ) in html


def test_studio_project_pagination_buttons_have_accessible_names():
    html = studio_page().body.decode()
    assert '<button id="prev" aria-label="Previous projects">←</button>' in html
    assert '<button id="next" aria-label="Next projects">→</button>' in html


def test_scene_stage_character_and_ik_handles_support_keyboard_movement():
    html = studio_page().body.decode()
    assert "b.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown ArrowLeft ArrowRight')" in html
    assert "constraint.target.x+direction[0]*step" in html
    assert "c.position.x+direction[0]*step" in html
    assert "const step=event.shiftKey?10:1" in html
    assert "await renderScenePreview(sequence)" in html


def test_environment_handles_support_keyboard_movement_and_focus():
    html = studio_page().body.decode()
    assert (
        "async function moveEnvironmentHandleWithKeyboard(event,shape,isImage,identity)"
        in html
    )
    assert "const step=event.shiftKey?10:1" in html
    assert "shape.x=Math.max(minX,Math.min(maxX,shape.x+direction[0]*step))" in html
    assert "shape.y=Math.max(minY,Math.min(maxY,shape.y+direction[1]*step))" in html
    assert "marker.dataset.environmentShapeIndex=String(index)" in html
    assert "marker.dataset.environmentLayerId=layer.id" in html
    assert (
        "marker.addEventListener('keydown',event=>"
        "moveEnvironmentHandleWithKeyboard(event,shape,false,index))"
        in html
    )
    assert (
        "marker.addEventListener('keydown',event=>"
        "moveEnvironmentHandleWithKeyboard(event,shape,true,layer.id))"
        in html
    )
    assert "target?.focus()" in html
    assert "await renderScenePreview(sequence)" in html



def test_environment_resize_handles_support_keyboard_editing_and_focus_restore():
    html = studio_page().body.decode()
    assert (
        "async function resizeEnvironmentHandleWithKeyboard(event,shape,isImage,identity)"
        in html
    )
    assert "event.shiftKey?10:1" in html
    assert (
        "clampEnvironmentSize(shape,isImage,size.width+(direction[0]*step),"
        "size.height+(direction[1]*step))"
        in html
    )
    assert "handle.dataset.environmentResizeIdentity=String(identity)" in html
    assert "handle.dataset.environmentResizeType=isImage?'image':'shape'" in html
    assert (
        "handle.addEventListener('keydown',event=>"
        "resizeEnvironmentHandleWithKeyboard(event,shape,isImage,identity))"
        in html
    )
    assert "target?.focus()" in html
    assert "await renderScenePreview(sequence)" in html



def test_environment_stage_handles_have_specific_accessible_names():
    html = studio_page().body.decode()
    assert (
        "marker.setAttribute('aria-label','Move environment '+"
        "(shape.kind==='rect'?'rectangle':'ellipse')+' '+(index+1))"
        in html
    )
    assert (
        "const targetName=isImage?'image layer '+identity:"
        "(shape.kind==='rect'?'rectangle':'ellipse')+' '+(identity+1)"
        in html
    )
    assert "handle.title='Resize '+targetName" in html
    assert "handle.setAttribute('aria-label',handle.title)" in html
    assert "marker.setAttribute('aria-label','Move environment image layer '+layer.id)" in html



def test_environment_pointer_drag_keeps_shapes_and_images_inside_scene_bounds():
    html = studio_page().body.decode()
    assert "function clampEnvironmentPosition(shape,isImage,x,y)" in html
    assert "minX=isRect?0:shape.radius_x,minY=isRect?0:shape.radius_y" in html
    assert "sceneState.width-shape.width" in html
    assert "sceneState.height-shape.height" in html
    assert "sceneState.width-shape.radius_x" in html
    assert "sceneState.height-shape.radius_y" in html
    assert (
        "clampEnvironmentPosition(shape,false,environmentShapeDrag.x+"
        in html
    )
    assert (
        "clampEnvironmentPosition(shape,true,environmentDragPointer.x+"
        in html
    )


def test_environment_numeric_edits_use_scene_bound_geometry_clamp():
    html = studio_page().body.decode()
    assert "function clampEnvironmentGeometry(shape,isImage,x,y,width,height)" in html
    assert (
        "Object.assign(shape,clampEnvironmentGeometry(shape,true,values.x,values.y,"
        "values.width,values.height))"
        in html
    )
    assert (
        "const geometry=clampEnvironmentGeometry(shape,false,values.x,values.y,"
        "values.width,values.height)"
        in html
    )

def test_studio_timeline_markers_support_keyboard_time_editing():
    html = studio_page().body.decode()
    assert "function moveTimelineMarkerWithKeyboard(event,item,kind,duration,marker)" in html
    assert "const step=event.shiftKey?1:0.05" in html
    assert "kind==='event'" in html
    assert (
        "marker.addEventListener('keydown',event=>moveTimelineMarkerWithKeyboard("
        "event,frame,'keyframe',duration,marker))"
    ) in html
    assert (
        "marker.addEventListener('keydown',event=>moveTimelineMarkerWithKeyboard("
        "event,item,'event',duration,marker))"
    ) in html
    assert "ArrowLeft ArrowRight Shift+ArrowLeft Shift+ArrowRight" in html


def test_studio_surfaces_production_workflow_audio_quality_diagnostics_safely():
    html = studio_page().body.decode()
    assert 'id="productionDiagnostics"' in html
    assert "function renderProductionAudioDiagnostics(workflow)" in html
    assert "item.textContent=String(metric.file||'WAV file')" in html
    assert "item.textContent=String(warning)" in html
    assert "renderProductionAudioDiagnostics(current)" in html
    assert "renderProductionAudioDiagnostics(detail)" in html
    assert "quality_metrics" in html
    assert "clipped_sample_ratio" in html
    assert "metric.dc_offset" in html
    assert "DC offset" in html
    assert "partial inspection" in html
    assert "metric.truncated_data===true" in html
    assert "TRUNCATED WAV DATA" in html


def test_studio_surfaces_dialogue_scene_coverage_safely():
    html = studio_page().body.decode()
    assert "Dialogue scene coverage" in html
    assert "coverage.covered_scene_count" in html
    assert "coverage.silent_scene_ids" in html
    assert "coverage.scenes" in html
    assert "scene.cue_count" in html
    assert "dialogue cue" in html
    assert "Scenes without dialogue cues:" in html
    assert "coverage.unassigned_cue_ids" in html
    assert "coverage.unassigned_cue_count" in html
    assert "Dialogue cues outside all scene intervals:" in html


def test_studio_dynamic_actions_have_item_specific_accessible_names():
    html = studio_page().body.decode()
    assert "Restore story revision '+r.version" in html
    assert "Edit production audio track '+(index+1)+': '+track.file" in html
    assert "Remove production audio track '+(index+1)+': '+track.file" in html
    assert "Edit voice preset for speaker '+item.id" in html
    assert "Select dialogue cue '+cue.id+' by '+cue.speaker_id" in html
    assert "Monitor dialogue synthesis job '+job.id" in html
    assert "Cancel dialogue synthesis job '+job.id" in html
    assert "Restore dialogue revision '+revision.version" in html



def test_studio_surfaces_final_mp4_quality_diagnostics_safely():
    html = studio_page().body.decode()
    assert "renderStage?.quality_report" in html
    assert "Final MP4 quality check" in html
    assert "renderQuality.black_segments" in html
    assert "renderQuality.silence_segments" in html
    assert "renderQuality.peak_level_dbfs" in html
    assert "renderQuality.clipping_detected===true" in html
    assert "item.textContent=String(warning)" in html

def test_studio_timeline_can_render_a_bounded_contact_sheet():
    html = studio_page().body.decode()
    assert 'id="timelineContactSheet"' in html
    assert 'id="timelineContactSheetResult"' in html
    assert 'id="timelineContactSheetStatus"' in html
    assert "async function renderTimelineContactSheet()" in html
    assert "fetch('/api/v1/scenes/contact-sheet.png'" in html
    assert "scene:readScene(),timeline:timelinePayload()" in html
    assert "sample_count:8,columns:4,thumbnail_width:480" in html
    assert "Regenerate after scene or timeline edits." in html


def test_story_frame_preview_refreshes_after_scene_and_timeline_edits():
    html = studio_page().body.decode()
    assert "activeStoryScene.scene_id===selectedProjectSceneId" in html
    assert "await seekStoryTimeline(storyTime)" in html
    assert "await loadStoryTimeline(false)" in html
    assert "and refreshed the story preview." in html

def test_studio_timeline_preview_ignores_stale_frame_responses():
    html = studio_page().body.decode()
    assert "timelineFrameRequest=0" in html
    assert "const request=++timelineFrameRequest" in html
    assert "if(request!==timelineFrameRequest)return" in html
    assert "if(request===timelineFrameRequest)timelineBusy=false" in html


def test_scene_element_pointer_drags_refresh_live_preview_without_stale_overwrites():
    html = studio_page().body.decode()
    assert "function queueSceneDragPreview()" in html
    assert (
        "setTimeout(()=>{sceneDragPreviewTimer=null;void renderSceneDragPreview()},120)"
    ) in html
    assert "function refreshScenePreviewAfterDrag()" in html
    assert "return renderScenePreview(sequence)" in html
    handles = html[
        html.index("function drawSceneHandles") : html.index("function populateSceneControls")
    ]
    ik_handles = html[
        html.index("function drawIKHandles") : html.index("function populateSceneControls")
    ]
    assert handles.count("queueSceneDragPreview()") >= 3
    assert handles.count("refreshScenePreviewAfterDrag()") >= 3
    assert "queueSceneDragPreview()" in ik_handles
    assert "refreshScenePreviewAfterDrag()" in ik_handles


def test_studio_loose_props_are_directly_draggable_and_keyboard_editable():
    html = studio_page().body.decode()
    handles = html[
        html.index("function drawSceneHandles") : html.index("function populateSceneControls")
    ]
    assert "for(const prop of sceneState.loose_props||[])" in handles
    assert "className='prop-handle'" in handles
    assert "prop.position.x+direction[0]*step" in handles
    assert "prop.position.y+direction[1]*step" in handles
    assert "queueSceneDragPreview()" in handles
    assert "refreshScenePreviewAfterDrag()" in handles
    assert "Move prop '+(prop.definition.name||prop.definition.id)" in handles


def test_live_drag_preview_updates_image_without_replacing_active_handles():
    html = studio_page().body.decode()
    assert "async function renderSceneDragPreview()" in html
    assert "const request=++sceneDragPreviewRequest,scene=readScene()" in html
    assert "let image=stage.querySelector('img')" in html
    assert "stage.prepend(image)" in html
    assert "image.src=scenePreviewUrl;drawCameraOverview(scene,data.camera_viewport)" in html
    assert "void renderSceneDragPreview()" in html
    assert "sceneDragPreviewRequest++" in html


def test_studio_loose_prop_inspector_supports_exact_position_and_layer_order():
    html = studio_page().body.decode()
    assert 'id="loosePropEditor"' in html
    assert 'id="loosePropSelect"' in html
    assert 'id="loosePropX"' in html
    assert 'id="loosePropY"' in html
    assert 'id="loosePropZ"' in html
    assert 'id="loosePropForward"' in html
    assert 'id="loosePropBackward"' in html
    assert "function selectedLooseProp()" in html
    assert "function populateLoosePropControls()" in html
    assert "function applyLoosePropPosition()" in html
    assert "function moveLoosePropLayer(direction)" in html
    assert "prop.z_index=Math.round(z)" in html
    assert "current.prop.z_index=neighborZ;neighbor.prop.z_index=currentZ" in html
    assert "Higher Z renders in front" in html
    assert "$('loosePropForward').onclick=()=>moveLoosePropLayer(1)" in html
    assert "$('loosePropBackward').onclick=()=>moveLoosePropLayer(-1)" in html


def test_studio_loose_prop_inspector_tracks_drag_and_keyboard_positions():
    html = studio_page().body.decode()
    handles = html[
        html.index("function drawSceneHandles") : html.index("function populateSceneControls")
    ]
    assert "populateLoosePropControls()" in handles
    assert "$('loosePropX').value=prop.position.x" in handles
    assert "$('loosePropY').value=prop.position.y" in handles
    assert "populateLoosePropControls();const sequence=++sceneSelectionSequence" in handles
    assert "populateLoosePropControls();drawSceneHandles()" in html


def test_studio_loose_props_can_be_saved_and_reused_from_versioned_library():
    html = studio_page().body.decode()
    assert 'id="loosePropLibrarySearch"' in html
    assert 'id="loosePropLibraryChoice"' in html
    assert 'id="loosePropLibraryApply"' in html
    assert 'id="loosePropLibrarySave"' in html
    assert "async function loadLoosePropLibrary()" in html
    assert "async function saveSelectedLoosePropDesign()" in html
    assert "function applySavedLoosePropDesign()" in html
    assert "'/api/v1/library/props'" in html
    assert "method:'POST',body:JSON.stringify(definition)" in html
    assert "id:'prop_'+randomId" in html
    assert "const instanceId=prop.definition.id,instanceName=prop.definition.name" in html
    assert "id:instanceId,name:instanceName" in html
    assert "save project scenes to persist the design" in html
    assert "loadLoosePropLibrary();loadSceneStarter()" in html


def test_dialogue_studio_can_audition_a_voice_without_saving_audio():
    html = studio_page().body.decode()
    assert 'id="dialogueVoiceAudition"' in html
    assert "async function auditionDialogueVoice()" in html
    assert "/api/v1/dialogue/voices/preview" in html
    assert "Nothing was saved to the project." in html
    assert "$('dialogueVoiceAudition').onclick=auditionDialogueVoice" in html


def test_studio_has_dedicated_story_frame_preview_and_audio_metadata_validation():
    html = studio_page().body.decode()
    assert 'aria-label="Real-time story frame preview"' in html
    assert 'id="storyFramePreview"' in html
    assert "storyFramePreviewUrl=URL.createObjectURL" in html
    assert "storyTimelineData.preview_timeline||{id:'story-preview-'" in html
    assert "performance.now()-storyPlaybackLastFrameAt>=100" in html
    assert "function waitForDialogueAudioMetadata(audio)" in html
    assert "Audio metadata did not load." in html
    assert "async function playDialogueAudio(audio,label)" in html



def test_dialogue_cue_voice_override_defaults_to_inherit_speaker_preset():
    html = studio_page().body.decode()
    assert (
        'id="dialogueVoiceId" list="dialogueVoiceOptions" maxlength="128" '
        'placeholder="None — use speaker preset"'
    ) in html
    assert "Leave cue overrides blank to inherit the speaker preset" in html
    assert "voice=$('dialogueVoiceId').value.trim()||null" in html



def test_studio_explains_when_full_mp4_quality_scan_is_skipped():
    html = studio_page().body.decode()
    assert "Full decode quality scan skipped for faster export." in html
    assert "Final MP4 structural validation still ran." in html



def test_redundant_cue_voice_override_inherits_preset_without_discarding_audio():
    html = studio_page().body.decode()
    assert (
        "$('dialogueVoiceId').value=cue.voice_id&&cue.voice_id!==preset?.voice_id?cue.voice_id:''"
        in html
    )
    assert "existingVoice=existing?.voice_id||existingPreset?.voice_id||null" in html
    assert "existingVoice===nextVoice&&existingRate===nextRate?existing.audio_file:null" in html
