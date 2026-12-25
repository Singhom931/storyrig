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
