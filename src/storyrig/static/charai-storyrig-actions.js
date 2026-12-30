/* StoryRig's dialogue and idle acting layer for the vendored CharAI engine. */
(function (g) {
  const actions = g.CharActions = g.CharActions || {};

  actions.storyrig_idle = {
    channel: "body",
    doc: "subtle idle breathing, posture shifts, eye movement and natural blinks",
    loop: [0.35, 2.35],
    release: 0.25,
    face: [
      { from: 0.0, to: 0.34, mouth: "smile", look: [0.18, 0.02] },
      { from: 0.72, to: 0.84, blink: 1, mouth: "smile", look: [0.18, 0.02] },
      { from: 0.84, to: 1.02, blink: 0, mouth: "smile", look: [0.18, 0.02] },
      { from: 1.78, to: 1.9, blink: 1, mouth: "smile", look: [0.12, 0.02] },
      { from: 1.9, to: 2.35, blink: 0, mouth: "smile", look: [0.12, 0.02] },
    ],
    keys: [
      { t: 0.35, head: 2, lean: 1, chest: 1.01 },
      { t: 1.05, head: -2, lean: -1, chest: 1.015 },
      { t: 1.7, head: 1, lean: 0.5, chest: 1.005 },
      { t: 2.35, head: 0, lean: 0, chest: 1 },
    ],
  };

  actions.storyrig_talk = {
    channel: "arms",
    doc: "small conversational hand gestures with timed mouth movement and partner gaze",
    loop: [0.12, 0.72],
    release: 0.18,
    face: [
      { from: 0.0, to: 0.14, mouth: "open", look: [0.55, 0.02] },
      { from: 0.14, to: 0.28, mouth: "neutral", look: [0.55, 0.02] },
      { from: 0.28, to: 0.42, mouth: "o", look: [0.55, 0.02] },
      { from: 0.42, to: 0.56, mouth: "open", look: [0.55, 0.02] },
      { from: 0.56, to: 0.72, mouth: "neutral", look: [0.55, 0.02] },
    ],
    keys: [
      { t: 0.12, armNear: [20, 34, 0], armFar: [18, 30, 0], hands: "relaxed" },
      { t: 0.42, armNear: [28, 42, 0], armFar: [22, 36, 0], hands: "open", head: 1 },
      { t: 0.72, armNear: [20, 34, 0], armFar: [18, 30, 0], hands: "relaxed", head: 0 },
    ],
  };

  actions.storyrig_listen = {
    channel: "arms",
    doc: "attentive listening with partner gaze, a small nod and occasional blink",
    loop: [0.2, 1.8],
    release: 0.2,
    face: [
      { from: 0.0, to: 0.7, mouth: "smile", look: [0.72, 0.04] },
      { from: 0.7, to: 0.84, blink: 1, mouth: "smile", look: [0.72, 0.04] },
      { from: 0.84, to: 1.8, blink: 0, mouth: "smile", look: [0.72, 0.04] },
    ],
    keys: [
      { t: 0.2, head: 2, armNear: [12, 26, 0], armFar: [12, 24, 0] },
      { t: 0.85, head: -3, armNear: [12, 26, 0], armFar: [12, 24, 0] },
      { t: 1.45, head: 1, armNear: [12, 26, 0], armFar: [12, 24, 0] },
      { t: 1.8, head: 0 },
    ],
  };
})(typeof self !== "undefined" ? self : this);
