/* Full CharAI human and humanoid creature skin catalogue; pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. */
/* Per-file source headers retained. See third_party/charai/NOTICE and LICENSE-CHARACTERS. */

/* skins/alice.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A curious storybook girl in a sunny yellow dress with a big teal bow, knee socks and a book under her arm.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'alice', look: 'v2',
    body: { height: 1.45, weight: 0.12, neck: 1.05 },
    motion: { weight: 0.2, energy: 0.6, age: 'child' },
    skin: '#d79a72',
    face: {
      eyes: { color: 'green', w: 0.235, h: 0.29 },
      nose: 0, jaw: 0.5, chin: 0.94, cheek: 0.96, smile: 0.25,
      lashes: true, brow: { t: 6, c: '#2a1c2a' },
    },
    hair: { style: 'long', color: '#33222e', fringe: 'full', length: 1.4 },
    hat: { type: 'bow', color: '#1f9e9a' },
    wear: {
      top: { color: '#f7c22c', sleeves: 0.6, length: 1.0, flare: 2.4, collar: 'flat', trim: '#fff8e4', hem: '#fff8e4', buttons: 3 },
      belt: '#1f9e9a',
      legs: { color: '#f7c22c', length: 0.4 },
      socks: { color: '#1f9e9a', length: 0.9 },
      hold: { type: 'book', color: '#8a3f8f', gem: '#f7c22c' },
    },
    shoes: { style: 'shoe', color: '#2b2230' },
  };
});

/* skins/ameliaearhart.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Amelia Earhart: tousled light brown hair, freckles, flying cap with goggles, leather jacket, white scarf, tan breeches, tall boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ameliaearhart', look: 'v2',
    body: { height: 1.73, weight: 0.08, bust: 0.15, neck: 1.05 },
    motion: { weight: 0.4, energy: 0.75, age: 'adult' },
    skin: '#f3c19e',
    face: { eyes: { color: 'grey' }, nose: 13, jaw: 0.56, smile: 0.95, freckles: true, lashes: true, lips: '#c8605a', brow: { t: 8, c: '#8a5a34' } },
    hair: { style: 'short', color: '#c8935a', fringe: 'full' },
    hat: { type: 'aviator', color: '#8a5632', trim: '#ead9b8', lens: '#8fd6e4' },
    wear: {
      top: { color: '#8a5230', sleeves: 1.8, length: 0.2, buttons: 3, buttonColor: '#e8c27a', collar: 'flat', trim: '#ead9b8', cuff: '#6a3c22', pockets: true },
      scarf: { color: '#fbf6ea', length: 1.1 },
      legs: { color: '#d8bd8a', length: 1.6, wide: 0.8, waist: true },
      belt: '#4a2c1c',
    },
    shoes: { style: 'tall', color: '#6a3f26' },
  };
});

/* skins/android.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A calm android woman with porcelain skin, a sleek bob, a slate bodysuit with glowing seams and a round chest light.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'android', look: 'v2',
    body: { height: 1.76, weight: 0.08, neck: 1.08 },
    motion: { weight: 0.4, energy: 0.35, age: 'adult' },
    skin: '#f0e7e4',
    face: { eyes: { color: 'blue', w: 0.215, h: 0.255 }, nose: 0, jaw: 0.49, chin: 0.97, cheek: 0.88, smile: 0.25, brow: { t: 6, c: '#6d7890' }, lashes: true, lips: '#c4798a', blush: 0 },
    hair: { style: 'bob', color: '#d5e2ee', fringe: 'full' },
    wear: { machine: { color: '#4d5873', trim: '#4ff0ea', light: true } },
    shoes: { style: 'boot', color: '#333b52', sole: '#4ff0ea' },
  };
});

/* skins/angel.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A curly-haired angel in a white and gold robe, with feathered wings, a halo and bare feet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'angel', look: 'v2',
    body: { height: 1.68, weight: 0.12 },
    motion: { weight: 0.1, energy: 0.35, age: 'adult' },
    skin: '#c98a60',
    face: { eyes: { color: 'amber', w: 0.23, h: 0.275 }, lashes: true, nose: 14, jaw: 0.52, smile: 0.6, halo: '#ffd23e', blush: 0.6, brow: { t: 7, c: '#4a2a18' } },
    hair: { style: 'curly', color: '#6b3d22' },
    wear: {
      top: { color: '#fbf7ea', sleeves: 1.8, bell: 1.5, length: 1.7, flare: 1.4, trim: '#f2b92c', hem: '#f2b92c', cuff: '#f2b92c' },
      legs: { color: '#fbf7ea', length: 0.4 },
      belt: '#f2b92c', sash: '#f2b92c',
      wings: { type: 'angel', color: '#cfe4ff', size: 1.25 },
    },
    shoes: 'bare',
  };
});

/* skins/angrychef.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A round, furious chef with steaming red cheeks, a black moustache, a tall white hat and a wooden spoon.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'angrychef', look: 'v2',
    body: { height: 1.74, weight: 0.85, head: 1.04, neck: 0.85 },
    motion: { weight: 0.8, energy: 0.85, age: 'adult' },
    skin: '#ee9a7e',
    face: {
      eyes: { color: 'brown', w: 0.175, h: 0.18 },
      nose: 28, jaw: 0.66, cheek: 1.03, smile: -0.85,
      wrinkles: true, moustache: 'curl', beardColor: '#2a1a16', blush: 1, cheekLines: true,
      brow: { t: 14, c: '#2a1a16', tilt: -0.9 },
    },
    hair: { style: 'balding', color: '#2a1a16' },
    hat: { type: 'chef', color: '#fbfaf5', band: '#e4e0d8' },
    wear: {
      top: { color: '#fbfaf5', sleeves: 1.35, length: 0.6, collar: 'round', double: true, lapel: true, under: '#fbfaf5', trim: '#2b2f3a', cuff: true },
      scarf: { color: '#d8332c', length: 0.6 },
      legs: { color: '#3a4152', length: 1.85, wide: 0.6, pattern: 'check', trim: '#c9d0dc' },
    },
    shoes: { style: 'shoe', color: '#241c20' },
  };
});

/* skins/annieoakley.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Annie Oakley: long dark waves, star hat, fringed brown jacket and skirt, row of medals, leggings. No gun.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'annieoakley', look: 'v2',
    body: { height: 1.58, weight: 0.14, bust: 0.3 },
    motion: { weight: 0.4, energy: 0.8, age: 'adult' },
    skin: '#f0bb96',
    face: { eyes: { color: 'brown', w: 0.22, h: 0.27 }, nose: 12, jaw: 0.5, smile: 0.55, lashes: true, lips: '#c8504a', brow: { t: 8, c: '#3a2014' } },
    hair: { style: 'wavy', color: '#47281a', length: 1.7, fringe: 'side' },
    hat: { type: 'cowboy', color: '#e0b878', band: '#7a4628' },
    wear: {
      top: { color: '#a4683a', sleeves: 1.8, length: 0.3, collar: 'flat', trim: '#f2dcae', buttons: 3, buttonColor: '#f2c14e', cuff: '#7a4628' },
      fringe: '#e8c488',
      medals: 5,
      legs: { type: 'skirt', color: '#8a5230', length: 1.15, hem: '#e8c488' },
      socks: { color: '#3f2c3a', length: 0.9 },
      belt: '#4a2c1c',
    },
    shoes: { style: 'boot', color: '#5a3422' },
  };
});

/* skins/anubis.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Anubis, the tall jackal-headed guardian in black and gold, with a blue striped nemes, white kilt and crook.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'anubis', look: 'v2',
    body: { height: 1.9, weight: 0.12, muscle: 0.6, shoulders: 1.12, neck: 1.1 },
    motion: { weight: 0.6, energy: 0.25, age: 'adult' },
    skin: '#3b3550',
    face: {
      beast: {
        size: 1.08, yaw: 48,
        palette: { coat: '#3b3550', cream: '#564d70', inner: '#f0b42a', mark: '#f0b42a' },
        ears: { type: 'prick', lon: 46, lat: 56, len: 1.7, w: 0.42, inner: '#f0b42a' },
        muzzle: { len: 2.05, w0: 0.45, w1: 0.2, u0: -0.28, u1: -0.3, color: '#5a5078', pads: 0 },
        nose: { w: 0.17, h: 0.13, color: '#15111f' },
        eyes: { c: ['#5a3200', '#d98a0c', '#ffe066'], lon: 33, lat: 9, w: 21, h: 20, liner: '#f0b42a', brow: { up: 23, tilt: -6, w: 8, color: '#f0b42a' } },
      },
    },
    hair: { style: 'bald' },
    hat: { type: 'circlet', color: '#f0b42a', gem: '#2aa9b0' },
    wear: {
      top: { color: '#3b3550', sleeves: 0, length: 0.1, collar: 'none' },
      necklace: '#f0b42a',
      pendant: { color: '#2aa9b0', shape: 'ankh' },
      armor: { color: '#f0b42a', trim: '#2456b0', style: 'gold', parts: ['chest', 'bracers', 'belt'] },
      legs: { type: 'skirt', color: '#f8f2e2', length: 0.95 },
      sash: '#2456b0',
      hold: { type: 'crook', color: '#f0b42a', gem: '#2456b0' },
    },
    shoes: { style: 'sandal', color: '#f0b42a' },
  };
});

/* skins/astronaut.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A bright-eyed woman astronaut in a white space suit with ember-orange trim and a bubble helmet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'astronaut', look: 'v2',
    body: { height: 1.76, weight: 0.2, shoulders: 1.02 },
    motion: { weight: 0.5, energy: 0.6, age: 'adult' },
    skin: '#a96b47',
    face: { eyes: { color: 'brown', w: 0.22, h: 0.27 }, nose: 14, jaw: 0.52, smile: 0.8, lashes: true, brow: { t: 8, c: '#2b1b16' }, lips: '#a5453f' },
    hair: { style: 'bob', color: '#2b1b16', fringe: 'side' },
    hat: { type: 'bubble', color: '#e8632c', trim: '#e8632c', lens: '#bfe6ff' },
    wear: {
      top: { color: '#eef0f3', sleeves: 1.8, length: 0.2, collar: 'none' },
      legs: { color: '#eef0f3', length: 1.9, wide: 0.6 },
      suit: { color: '#eef0f3', trim: '#e8632c', pack: true },
      gloves: '#e8632c',
      belt: '#3a4766',
    },
    shoes: { style: 'boot', color: '#e3e6ec', sole: '#e8632c', cuff: '#e8632c' },
  };
});

/* skins/athlete.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/athlete.js - A fast, muscular sprinter: red vest, navy shorts, yellow headband and trainers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'athlete', look: 'v2',
    body: { height: 1.83, weight: 0.12, belly: 0, muscle: 1, shoulders: 1.15, hips: 0.85, arms: 1.04, legs: 1.05, head: 0.96 },
    motion: { weight: 0.4, energy: 0.95, age: 'adult' },
    skin: '#8d5638',
    face: {
      eyes: { color: 'black', w: 0.195, h: 0.235 },
      nose: { bridge: true }, jaw: 0.61, chin: 1.0, cheek: 0.90, smile: 0.75,
      brow: { t: 9, c: '#140d0c' },
    },
    hair: { style: 'buzz', color: '#1b1312' },
    hat: { type: 'headband', color: '#ffd21f' },
    wear: {
      top: { color: '#dc3a2e', sleeves: 0, length: 0.22, collar: 'round', trim: '#ffd21f' },
      legs: { color: '#252a3d', length: 0.7, wide: 0 },
      socks: { color: '#f4f2ea', length: 0.35 },
    },
    shoes: { style: 'sneaker', color: '#ffd21f', sole: '#f7f5ee' },
  };
});

/* skins/babaji.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A round, jolly baba: saffron turban, huge grey beard, cloth over one shoulder and a walking stick.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'babaji', look: 'v2',
    body: { height: 1.66, weight: 0.78, belly: 0.85 },
    motion: { weight: 0.75, energy: 0.5, age: 'adult' },
    skin: '#b97a4e',
    face: { eyes: { color: 'brown', w: 0.19, h: 0.23 }, nose: 25, jaw: 0.62, cheek: 1.0, smile: 0.85, brow: { t: 12, c: '#c9c8cf', tilt: 0.2 }, beard: 'long', moustache: 'big', beardColor: '#cfced6', wrinkles: true, paint: { type: 'naam', color: '#fbf4e0', dot: '#c8242f' } },
    hair: { style: 'balding', color: '#c9c8cf' },
    hat: { type: 'turban', color: '#ee7d22', plain: true },
    wear: {
      legs: { type: 'dhoti', color: '#f4e6c8', length: 1.78, wide: 2 },
      drape: '#ee7d22',
      beads: '#7a3b22',
      cane: '#7a4a2b',
    },
    shoes: { style: 'chappal', color: '#7a4a2b' },
  };
});

/* skins/baker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'baker', look: 'v2',
    body: { height: 1.84, weight: 0.9, belly: 0.5, head: 1.08, shoulders: 1.08, arms: 1.1 },
    motion: { weight: 0.9, energy: 0.55, age: 'adult' },
    skin: '#eda888',
    face: {
      eyes: { color: 'brown', w: 0.19, h: 0.23 },
      nose: 22, jaw: 0.66, cheek: 1.03, smile: 0.7,
      brow: { t: 11, c: '#2a1c16' },
      moustache: true, beardColor: '#2a1c16', cheekLines: true,
    },
    hair: { style: 'short', color: '#2a1c16', fringe: 'none' },
    hat: { type: 'chef', color: '#fdfcf8', band: '#e6e1d4' },
    wear: {
      top: { color: '#fdfcf8', sleeves: 1.35, length: 0.35, collar: 'round', cuff: true, buttons: 3 },
      legs: { color: '#4a4f5e', length: 1.85, wide: 0.6, pattern: 'check', trim: '#8d93a3' },
      apron: '#dcbc82',
      scarf: '#d23b31',
    },
    shoes: { style: 'shoe', color: '#2b2422', sole: '#d23b31' },
  };
});

/* skins/balhanuman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Hanuman as a small boy: round cheeks, a little gold band, orange dhoti, gold arm bands and a happy tail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'balhanuman', look: 'v2',
    body: {"height": 1.06, "weight": 0.45, "belly": 0.35, "head": 1.05},
    motion: {"weight": 0.25, "energy": 1, "age": "child"},
    skin: "#e0924a",
    face: {"vanara": "#fbdcb0", "eyes": {"color": "brown", "w": 0.27, "h": 0.31}, "nose": 12, "jaw": 0.6, "cheek": 1.0, "smile": 1, "brow": {"t": 9, "c": "#5a2c18"}, "paint": {"type": "naam", "color": "#fff3e0", "dot": "#d8332c"}, "earrings": "#f0b42a", "blush": 1},
    hair: {"style": "sage", "color": "#6a3418", "tie": "#f0b42a"},
    wear: {"legs": {"type": "dhoti", "color": "#ef6a1c", "length": 1.2, "wide": 0.8}, "beads": "#d8332c", "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "anklets": {"color": "#f0b42a"}, "armor": {"color": "#f0b42a", "trim": "#b5761a", "style": "gold", "parts": ["bracers"]}, "tail": {"type": "monkey", "color": "#e0924a"}},
    shoes: "bare",
  };
});
