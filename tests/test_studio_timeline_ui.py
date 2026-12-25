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
