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

/* skins/balram.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Balaram, the elder brother of Krishna: very fair and broad, blue dhoti, coral shoulder cloth, a crown, and his plough on his shoulder.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'balram', look: 'v2',
    body: {"height": 1.9, "weight": 0.45, "belly": 0.15, "muscle": 0.8, "shoulders": 1.14},
    motion: {"weight": 0.8, "energy": 0.45, "age": "adult"},
    skin: "#f7d6bc",
    face: {"eyes": {"color": "blue", "w": 0.2, "h": 0.235}, "nose": 0, "jaw": 0.66, "cheek": 0.98, "smile": 0.45, "brow": {"t": 11, "c": "#2a1c1a"}, "earrings": "#f0b42a", "bindi": "#d8332c"},
    hair: {"style": "wavy", "color": "#2a1c1a", "length": 1.2, "fringe": "none"},
    hat: {"type": "mukut", "color": "#f0b42a", "gem": "#2a62c8", "trim": "#d8332c", "tall": 0.9},
    wear: {"legs": {"type": "dhoti", "color": "#2f5fc0", "length": 1.8, "wide": 1.1}, "stole": {"color": "#f26a5a", "trim": "#f6cf5a"}, "necklace": "#f0b42a", "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "anklets": {"color": "#f0b42a"}, "hold": {"type": "plough", "hand": "far", "color": "#9a5a2a", "gem": "#f0b42a"}},
    shoes: "bare",
  };
});

/* skins/baseballplayer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Baseball player: stubble, navy cap, cream kit with navy pinstripes, navy knee socks, bat over the shoulder.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'baseballplayer', look: 'v2',
    body: { height: 1.8, weight: 0.28, muscle: 0.55, shoulders: 1.06 },
    motion: { weight: 0.5, energy: 0.8, age: 'adult' },
    skin: '#b87a50',
    face: { eyes: { color: 'brown' }, nose: 20, jaw: 0.66, smile: 0.7, brow: { t: 11, c: '#1d1416' }, beard: 'stubble', beardColor: '#1d1416' },
    hair: { style: 'short', color: '#1d1416', fringe: 'none' },
    hat: { type: 'cap', color: '#24386c', peak: '#16244a' },
    wear: {
      top: { color: '#f6efda', sleeves: 0.8, length: 0.12, pattern: 'pinstripes', trim: '#24386c', number: '21', cuff: '#24386c', collar: 'round' },
      legs: { color: '#f6efda', length: 1.15, pattern: 'pinstripes', trim: '#24386c', waist: true },
      socks: { color: '#24386c', length: 0.9 },
      belt: '#24386c',
      hold: { type: 'bat', color: '#d9a45c' },
    },
    shoes: { style: 'sneaker', color: '#24386c' },
  };
});

/* skins/basketballstar.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Basketball star: very tall, headband, sleeveless crimson-orange kit number 7, long shorts, high sneakers, basketball.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'basketballstar', look: 'v2',
    body: { height: 2.05, weight: 0.14, belly: 0, muscle: 0.55, legs: 1.1, arms: 1.08, shoulders: 1.08, neck: 1.08, head: 0.94, feet: 1.12 },
    motion: { weight: 0.5, energy: 0.85, age: 'adult' },
    skin: '#955c3a',
    face: { eyes: { color: 'brown' }, nose: 20, jaw: 0.56, chin: 1.05, smile: 0.8, lips: '#a85848', brow: { t: 9, c: '#1d1416' }, beard: 'goatee', beardColor: '#1d1416' },
    hair: { style: 'buzz', color: '#1d1416' },
    hat: { type: 'headband', color: '#fbf6ea' },
    wear: {
      top: { color: '#e4482c', sleeves: 0, length: 0.12, number: '7', trim: '#ffd23f', collar: 'round' },
      legs: { color: '#e4482c', length: 0.9, wide: 1.1, cuff: '#ffd23f', waist: true },
      belt: '#ffd23f',
      socks: { color: '#fbf6ea', length: 0.5 },
      hold: { type: 'basketball' },
    },
    shoes: { style: 'sneaker', color: '#e4482c', sole: '#fbf6ea' },
  };
});

/* skins/benfranklin.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Benjamin Franklin: stout, bald crown, long grey side hair, round glasses, brown coat, cream waistcoat, white stockings, buckle shoes, kite with a key.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'benfranklin', look: 'v2',
    body: { height: 1.7, weight: 0.6, belly: 0.6 },
    motion: { weight: 0.7, energy: 0.5, age: 'adult' },
    skin: '#f0b996',
    face: { eyes: { color: 'blue', w: 0.19, h: 0.23 }, nose: 19, jaw: 0.66, cheek: 1.02, smile: 0.7, wrinkles: true, glasses: '#8a6a2a', brow: { t: 9, c: '#a89c92' } },
    hair: { style: 'balding', color: '#c9c3bc', length: 1.5 },
    wear: {
      top: { color: '#fbf6ea' },
      tailcoat: { color: '#8f5532', under: '#f0dfb4', cuffs: '#a86a40', buttons: '#f2c14e', frock: true },
      cravat: '#fdfaf2',
      legs: { color: '#5a3c34', length: 1.15, waist: true },
      socks: { color: '#fbf4e4', length: 0.9 },
      hold: { type: 'kite', color: '#d8503c' },
    },
    shoes: { style: 'shoe', color: '#2c2028' },
  };
});

/* skins/bigfoot.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A shy giant of the forest, shaggy red-brown fur from head to ankle and big bare feet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'bigfoot', look: 'v2',
    body: { height: 2.2, weight: 0.5, belly: 0.1, muscle: 0.7, shoulders: 1.15, arms: 1.18, hands: 1.2, feet: 1.25, legs: 0.92, hunch: 0.25 },
    motion: { weight: 1, energy: 0.4, age: 'adult' },
    skin: '#b98a68',
    face: { eyes: { color: 'brown', w: 0.18, h: 0.21, gap: 25 }, nose: 0, smile: 0.4, beast: { type: 'ape', palette: { coat: '#93502c', face: '#c99a78', mark: '#4a2418' } }, brow: { tilt: 0.3 } },
    hair: { style: 'bald', color: '#93502c' },
    wear: {
      fur: { color: '#93502c', full: true },
    },
    shoes: 'bare',
  };
});

/* skins/bigman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/bigman.js - Bigman, very fat, shy and kind: brown curls, blue smock, mustard neckerchief, big boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'bigman', look: 'v2',
    body: { height: 1.8, weight: 1, belly: 1, head: 1.02, shoulders: 1.02, hips: 1.08, feet: 1.15, hands: 1.08 },
    motion: { weight: 1, energy: 0.3, age: 'adult' },
    skin: '#f2bd9a',
    face: {
      eyes: { color: 'green', w: 0.215, h: 0.25 },
      nose: 21, jaw: 0.60, chin: 0.92, cheek: 1.03, smile: 0.35,
      brow: { t: 8, c: '#5b3620' },
      cheekLines: true,
    },
    hair: { style: 'curly', color: '#7a4a26' },
    wear: {
      top: { color: '#4a7fc4', sleeves: 1.35, length: 0.75, loose: 1.6, flare: 0.8, collar: 'flat', trim: '#2f5a94', cuff: '#2f5a94', pockets: true },
      legs: { color: '#6a5443', length: 1.85, wide: 0.9 },
      braces: '#f0ae22',
    },
    shoes: { style: 'boot', color: '#4a2f22', sole: '#f0ae22', cuff: '#f0ae22' },
  };
});

/* skins/biker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Biker: big gentle man, red dotted bandana, sunglasses, braided grey-ginger beard, black leather vest, tattooed arms, jeans, boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'biker', look: 'v2',
    body: { height: 1.92, weight: 0.72, belly: 0.5, muscle: 0.8, shoulders: 1.14, hands: 1.1 },
    motion: { weight: 0.9, energy: 0.45, age: 'adult' },
    skin: '#e2a47c',
    face: { eyes: { color: 'blue' }, nose: 26, jaw: 0.68, smile: 0.7, sunglasses: '#1d1a22', brow: { t: 13, c: '#a87860' }, beard: 'braided', beardColor: '#c4a28a', moustache: 'big' },
    hair: { style: 'balding', color: '#b4968a', length: 1.3 },
    hat: { type: 'bandana', color: '#c8322f', pattern: 'dots' },
    wear: {
      top: { color: '#e4ded2', sleeves: 0.6, length: 0.1 },
      vest: '#26222c',
      tattoo: { color: '#1f6f8a', type: 'anchor' },
      legs: { color: '#47619a', length: 1.85, wide: 0.3, waist: true },
      belt: '#2a2024',
    },
    shoes: { style: 'boot', color: '#2a2024', sole: '#14101a' },
  };
});

/* skins/bountyhunter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A space bounty hunter in rust and slate armour with a round visor helmet, a jetpack and a long scarf.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'bountyhunter', look: 'v2',
    body: { height: 1.84, weight: 0.2, shoulders: 1.12, muscle: 0.5 },
    motion: { weight: 0.75, energy: 0.45, age: 'adult' },
    skin: '#b5795a',
    face: { eyes: { color: 'amber', w: 0.2, h: 0.235 }, nose: 16, jaw: 0.66, smile: 0.15, brow: { t: 11, c: '#2a1c18' }, beard: 'stubble', beardColor: '#3a2a24' },
    hair: { style: 'buzz', color: '#2a1c18' },
    hat: { type: 'jet', color: '#b4532e', trim: '#e9c27a', lens: '#59d8d0', band: '#4d5a70' },
    wear: {
      top: { color: '#46526a', sleeves: 1.8, length: 0.2, collar: 'turtle' },
      legs: { color: '#3a4358', length: 1.85, wide: 0.3 },
      armor: { color: '#b4532e', trim: '#e9c27a', style: 'scifi' },
      back: { type: 'jetpack', color: '#7c889c', gem: '#f08a3c' },
      scarf: { color: '#e8b23c', length: 1.3 },
      gloves: '#2c3242',
    },
    shoes: { style: 'plated', color: '#8e3f26', sole: '#2c3242' },
  };
});

/* skins/brahma.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Brahma: the creator with three faces and white beards, warm red-brown skin, white and red cloth, scripture, rosary, lotus and water pot.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'brahma', look: 'v2',
    body: { height: 1.78, weight: 0.42, belly: 0.25, shoulders: 1.06 },
    motion: { weight: 0.65, energy: 0.25, age: 'elder' },
    skin: '#bd6a48',
    face: { eyes: { color: 'brown', w: 0.18, h: 0.21 }, nose: 18, jaw: 0.55, smile: 0.4, brow: { t: 11, c: '#f1efe8' }, beard: 'long', moustache: true, beardColor: '#f1efe8', heads: 2, paint: { type: 'tilak', color: '#fff3e0', dot: '#d8332c' }, earrings: '#f0b42a' },
    hair: { style: 'long', length: 1.5, color: '#e9e6df', fringe: 'none' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#c8302c', trim: '#2f9e8f', tall: 0.8 },
    wear: {
      arms: { back: [{ hold: 'scripture', side: 'far' }, { hold: { type: 'lotus', color: '#f27ea6' }, side: 'near' }] },
      legs: { type: 'dhoti', color: '#f7f1e2', length: 1.82, wide: 1.2 },
      waistcloth: { color: '#b8252c', trim: '#f6cf5a' },
      stole: { color: '#b8252c', trim: '#f6cf5a' },
      beads: '#6a3018',
      hold: { type: 'goldpot', hand: 'far' },
    },
    shoes: 'bare',
  };
});

/* skins/bram.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'bram', look: 'v2',
    body: { height: 1.78, weight: 1, head: 1.1 },
    motion: { weight: 0.75, energy: 0.45, age: 'adult' },
    skin: '#f0ae88',
    face: { eyes: { color: 'blue', w: 0.175, h: 0.215 }, nose: 25, beard: 'full', jaw: 0.70, cheek: 1.0, brow: { t: 13, c: '#b2502a', y: 19 } },
    hair: { style: 'short', color: '#d2652f' }, hat: { type: 'beanie', color: '#e86a3a' },
    wear: {
      top: { color: '#f3ead6', sleeves: 1.35, stripes: '#264270', collar: 'turtle' },
      legs: { color: '#7a6a4c', length: 1.22, wide: 0.9, cuff: '#a3926c' },
      braces: '#d8433f',
    },
    shoes: 'bare',
  }
;
});

/* skins/captain.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'captain', look: 'v2',
    body: { height: 1.76, weight: 0.6, hunch: 0.25, head: 1.08, shoulders: 1.1 },
    motion: { weight: 0.8, energy: 0.3, age: 'elder' },
    skin: '#dd9c78',
    face: {
      eyes: { color: 'blue', w: 0.175, h: 0.215 },
      nose: 26, jaw: 0.66, cheek: 0.98, smile: 0,
      brow: { t: 13, c: '#eceae4' },
      beard: 'full', moustache: true, beardColor: '#f4f2ec', wrinkles: true,
    },
    hair: { style: 'short', color: '#eceae4', fringe: 'none' },
    hat: { type: 'peaked', color: '#22386a', band: '#e8ae2c', peak: '#15161c' },
    wear: {
      top: { color: '#22386a', sleeves: 1.8, length: 0.7, collar: 'none', lapel: true, under: '#f6f3ea', double: true, trim: '#e8ae2c', cuff: '#e8ae2c' },
      legs: { color: '#8b909c', length: 1.85, wide: 0.4 },
      cane: '#8a5327',
    },
    shoes: { style: 'boot', color: '#241a17' },
  };
});

/* skins/catstreamer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A cosy young streamer with lilac hair, cat ears, headphones, an oversized cream hoodie and long striped socks.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'catstreamer', look: 'v2',
    body: { height: 1.58, weight: 0.16, head: 1.1 },
    motion: { weight: 0.15, energy: 0.6, age: 'adult' },
    skin: '#f3c4a8',
    face: {
      eyes: { color: 'violet', w: 0.24, h: 0.29 }, nose: 0, jaw: 0.5, chin: 0.92, cheek: 0.99, smile: 0.6, lashes: true, blush: 1,
      brow: { t: 6, c: '#7a5aa8' }, ears: 'cat', earColor: '#6236b0',
    },
    hair: { style: 'long', color: '#b794e6', length: 1.4 },
    hat: { type: 'headphones', color: '#4a3f6e', band: '#5ee0c8' },
    wear: {
      top: { color: '#fbefd8', sleeves: 1.92, length: 0.42, loose: 1.4, collar: 'hood', trim: '#e6d2ae', emblem: { type: 'paw', color: '#b794e6' } },
      legs: { color: '#4a3f6e', length: 0.75, wide: 0.7 },
      socks: { color: '#b794e6', length: 0.9 },
    },
    shoes: { style: 'sneaker', color: '#5ee0c8', sole: '#fbefd8' },
  };
});

/* skins/chaiwala.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The friendly tea seller: checked scarf, rolled sleeves and a steel kettle always in his hand.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'chaiwala', look: 'v2',
    body: { height: 1.70, weight: 0.16 },
    motion: { weight: 0.35, energy: 0.8, age: 'adult' },
    skin: '#a86c44',
    face: { eyes: { color: 'brown', w: 0.205, h: 0.25 }, nose: 18, jaw: 0.54, smile: 0.9, brow: { t: 9, c: '#1e1620', tilt: 0.2 }, moustache: true, beard: 'stubble', beardColor: '#1e1620' },
    hair: { style: 'quiff', color: '#1e1620' },
    wear: {
      top: { color: '#5fb3c4', sleeves: 1.3, length: 0.85, flare: 0.3, buttons: 2, cuff: true, collar: 'round' },
      legs: { color: '#efe6d2', length: 1.85, wide: 0.8 },
      scarf: { color: '#d8402f', length: 1.5, stripe: '#fbf4e0' },
      hold: { type: 'kettle', color: '#b9c4d0', gem: '#8f9db0' },
    },
    shoes: { style: 'chappal', color: '#6b3b2c' },
  };
});

/* skins/cheerleader.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Cheerleader: pigtails with a bow, violet and yellow outfit with pleated skirt, pompoms, white sneakers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cheerleader', look: 'v2',
    body: { height: 1.64, weight: 0.12, bust: 0.25 },
    motion: { weight: 0.3, energy: 1, age: 'adult' },
    skin: '#e0a47c',
    face: { eyes: { color: 'blue', w: 0.225, h: 0.275 }, nose: 11, jaw: 0.5, smile: 1, lashes: true, lips: '#d8504a', brow: { t: 7, c: '#8a5a24' } },
    hair: { style: 'pigtails', color: '#e8b04a', tie: '#7a4ab8' },
    hat: { type: 'bow', color: '#7a4ab8' },
    wear: {
      top: { color: '#7a4ab8', sleeves: 0, length: 0.14, chevron: '#ffd23f', collar: 'round', trim: '#ffd23f' },
      legs: { waist: true, type: 'skirt', color: '#7a4ab8', length: 0.6, wide: 1.2, pleats: true, hem: '#ffd23f' },
      belt: '#ffd23f',
      socks: { color: '#fbf6ea', length: 0.4 },
      hold: { type: 'pompoms', color: '#ffd23f' },
    },
    shoes: { style: 'sneaker', color: '#fbf6ea' },
  };
});

/* skins/classic-athlete.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-athlete.js - a muscular athlete. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-athlete'] = { name: 'classic-athlete', extends: 'classic-mannequin',
  build: { heads: 7.6, muscle: 1, shoulders: 1.05, chest: 1.0, waist: 0.72 }, motion: { energy: 1, weight: 0.4 }, palette: { suit: '#c23b3b', suitShade: '#982828', hair: '#1f1a18', skin: '#a8714f', skinShade: '#8a5a3e' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-baker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-baker'] = { name: 'classic-baker', extends: 'classic-mannequin',
    build:   { heads: 5.5, belly: 0.6, chest: 1.05, waist: 1.0, hips: 0.98, seat: 0.1, arm: 0.17, leg: 0.3, neck: 0.14, headWidth: 0.95 },
    motion:  { weight: 0.95, energy: 0.35 },
    palette: { mouth: '#7a2a30', mouthIn: '#4a1018', eye: '#1c1612', skin: '#e8a98c', hair: '#1c1612', shoe: '#1a1a1a', suit: '#fbfaf5', white: '#fbfaf5', cream: '#efe3c0', check: '#3a3d4a', rose: '#e07a7a', band: '#c9b88a' },
    swaps:   {
      mouth: { open: { d: 'M0.3 0.18A0.075 0.08 0 1 0 0.45 0.18A0.075 0.08 0 1 0 0.3 0.18Z', fill: 'mouthIn' }, closed: { d: 'M0.3 0.2Q0.36 0.18 0.42 0.2', stroke: 'mouth', w: 0.025 } },
      eye: { open: { d: 'M0.24 0.58A0.04 0.05 0 1 0 0.32 0.58A0.04 0.05 0 1 0 0.24 0.58Z', fill: 'eye', look: 1 }, closed: { d: 'M0.23 0.57Q0.28 0.54 0.33 0.57', stroke: 'eye', w: 0.022 }, happy: { d: 'M0.23 0.56Q0.28 0.62 0.33 0.56', stroke: 'eye', w: 0.026 } },
      brow: { neutral: { d: 'M0.2 0.68Q0.27 0.7 0.34 0.68', stroke: 'hair', w: 0.04 }, up: { d: 'M0.2 0.72Q0.27 0.76 0.34 0.73', stroke: 'hair', w: 0.04 }, down: { d: 'M0.19 0.72Q0.27 0.7 0.35 0.65', stroke: 'hair', w: 0.045 } } },
    parts:   {
      head: [
        { d: 'M-0.45 0.55C-0.5 0.2 -0.3 -0.02 0.05 -0.02C0.3 -0.02 0.5 0.1 0.52 0.3C0.56 0.5 0.52 0.85 0.3 0.97C0.1 1.03 -0.3 1.02 -0.45 0.8C-0.5 0.7 -0.46 0.6 -0.45 0.55Z', fill: 'skin' },
        { d: 'M-0.2 0.12C0 -0.12 0.3 -0.08 0.4 0.12C0.2 0.04 -0.05 0.04 -0.2 0.12Z', fill: 'skinShade' },
        { d: 'M0.2 0.42a0.1 0.07 0 1 0 0.001 0Z', fill: 'rose' },
        { swap: 'brow' }, { swap: 'eye' }, { swap: 'mouth' },
        { d: 'M0.56 0.3C0.5 0.24 0.3 0.24 0.16 0.24C0.1 0.36 0.28 0.4 0.36 0.34C0.44 0.4 0.62 0.4 0.6 0.32C0.58 0.3 0.58 0.3 0.56 0.3ZM0.2 0.26C0.1 0.2 0.12 0.14 0.2 0.18C0.26 0.2 0.24 0.24 0.2 0.26Z', fill: 'hair' } ],
      hair: [
        { d: 'M-0.48 0.7C-0.5 0.5 -0.4 0.4 -0.3 0.42C-0.32 0.55 -0.3 0.65 -0.3 0.75C-0.4 0.78 -0.45 0.75 -0.48 0.7Z', fill: 'hair' },
        { d: 'M-0.36 0.92C-0.2 1.02 0.1 1.04 0.32 0.95C0.1 0.97 -0.15 0.95 -0.36 0.92Z', fill: 'hairShade' },
        { d: 'M-0.52 0.9C-0.5 1.02 -0.3 1.3 0 1.3C0.3 1.3 0.5 1.1 0.5 0.9C0.2 1.0 -0.2 1.0 -0.52 0.9Z', fill: 'white' },
        { d: 'M-0.58 0.88C-0.3 0.96 0.2 0.96 0.58 0.88C0.58 0.96 0.5 1.0 0.4 1.0C0 1.05 -0.4 1.05 -0.52 1.0Z', fill: 'whiteShade' },
        { d: 'M-0.35 1.2C-0.3 1.55 0.4 1.55 0.4 1.2C0.45 1.0 -0.4 1.0 -0.35 1.2Z', fill: 'white' } ],
      torso: [
        { cover: true, loose: 0.03, fill: 'white' },
        { cover: [0, 0.62], loose: 0.04, fill: 'cream' } ],
      skirt: { skirt: true, length: 0.55, flare: 0.1, top: 0.0, loose: 0.03, fill: 'cream', hem: { fill: 'band', w: 0.04 } },
      arm: { cover: [0, 0.3], flat: 'end', loose: 0.03, fill: 'white' },
      leg: [ { cover: [0, 1], loose: 0.02, fill: 'check' } ] },
    chains:  { } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-bigman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-bigman.js - a fat man. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-bigman'] = { name: 'classic-bigman', extends: 'classic-mannequin',
  build: { heads: 5.6, belly: 0.55, chest: 1.05, waist: 1.02, hips: 0.98, seat: 0.1, arm: 0.17, leg: 0.3, neck: 0.15, headWidth: 0.9 }, motion: { weight: 0.9, energy: 0.35 }, palette: { suit: '#5c7fa8', suitShade: '#46638a', hair: '#3b2c25' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-captain.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  var btn = function (x, y) { return { d: 'M' + (x-0.025) + ' ' + y + 'A0.025 0.025 0 1 0 ' + (x+0.025) + ' ' + y + 'A0.025 0.025 0 1 0 ' + (x-0.025) + ' ' + y + 'Z', fill: 'gold' }; };
  (g.CharSkins = g.CharSkins || {})['classic-captain'] = { name: 'classic-captain', extends: 'classic-mannequin',
    build:   { heads: 6, belly: 0.62, chest: 1.05, waist: 1.0, hips: 0.98, seat: 0.1, arm: 0.15, leg: 0.26, neck: 0.14 },
    motion:  { age: 'elder', weight: 0.9, energy: 0.3, posture: 0.6 },
    palette: { skin: '#d49a78', hair: '#f2f2f0', suit: '#1c2f55', shoe: '#141414', coat: '#1c2f55', trousers: '#7b7f87',
      gold: '#d9a521', beard: '#f4f4f2', brow: '#e6e6e4', wood: '#7a4a24', cap: '#1c2f55', ink: '#2a1a14' },
    parts: {
      hair: [
        { d: 'M-0.1 0.5C-0.15 0.3 -0.05 0.05 0.2 -0.08C0.45 -0.18 0.7 0.0 0.62 0.2C0.58 0.3 0.5 0.3 0.42 0.32C0.3 0.4 0.15 0.44 -0.1 0.5Z', fill: 'beard' },
        { d: 'M0.26 0.27C0.36 0.33 0.52 0.32 0.58 0.23C0.48 0.19 0.34 0.2 0.26 0.27Z', fill: 'beard' },
        { d: 'M0.16 0.7C0.24 0.82 0.42 0.82 0.5 0.7C0.42 0.74 0.26 0.74 0.16 0.7Z', fill: 'brow' },
        { d: 'M-0.52 0.82C-0.5 1.16 0.46 1.16 0.5 0.84Z', fill: 'cap' },
        { d: 'M-0.55 0.8L0.52 0.8C0.62 0.8 0.68 0.84 0.7 0.88L0.5 0.9L-0.55 0.9Z', fill: 'capShade' },
        { d: 'M0.12 0.88A0.07 0.07 0 1 0 0.26 0.88A0.07 0.07 0 1 0 0.12 0.88Z', fill: 'gold' },
        { d: 'M0.06 0.52C0.1 0.5 0.16 0.5 0.2 0.52', stroke: 'ink', w: 0.015 }
      ],
      torso: [ { cover: [0, 1.1], loose: 0.04, fill: 'coat' }, btn(0.3, 0.9), btn(0.34, 0.6), btn(0.34, 0.3) ],
      skirt: { skirt: true, top: 0.2, length: 0.5, flare: 0.1, fill: 'coat', hem: { fill: 'gold', w: 0.03 } },
      arm: [ { cover: [0, 0.95], loose: 0.03, fill: 'coat' }, { cover: [0.8, 0.97], loose: 0.05, fill: 'gold' } ],
      leg: [ { cover: [0, 1], loose: 0.02, fill: 'trousers' }, { cover: [0.8, 1.02], loose: 0.03, flat: 'start', fill: 'shoe' } ],
      holdNear: { use: 'cane', length: 2.7, upright: true, d: 'M-0.025 0.05L0.025 0.05L0.025 -2.7L-0.025 -2.7Z', fill: 'wood' }
    },
    chains: { } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-duchess.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-duchess'] = { name: 'classic-duchess', extends: 'classic-mannequin',
    build:   { heads: 7.8, chest: 0.72, waist: 0.52, hips: 0.78, arm: 0.1, leg: 0.16, neck: 0.085, bust: 0.06 },
    motion:  { weight: 0.1, energy: 0.5, posture: -0.5 },
    palette: { skin: '#f0cfb8', hair: '#c9ccd6', suit: '#5a2a4e', shoe: '#2a1a24', gown: '#5a2a4e', glove: '#f6f4f0',
      lilac: '#b9a0d8', ribbon: '#6b3a78', pearl: '#f3efe6', bag: '#3a2a30', ink: '#3a2430', lip: '#a8465a' },
    parts: {
      hairBack: [ { d: 'M-0.4 0.45C-0.7 0.4 -0.72 0.05 -0.45 0.02C-0.2 0.0 -0.15 0.3 -0.3 0.5Z', fill: 'hair' } ],
      hair: [
        { d: 'M0.18 0.74C0.28 0.8 0.42 0.78 0.5 0.72C0.4 0.74 0.28 0.72 0.18 0.74Z', fill: 'hairShade' },
        { d: 'M-0.45 0.9C-0.45 1.6 0.45 1.6 0.45 0.9Z', fill: 'lilac' },
        { d: 'M-0.45 0.9L0.45 0.9L0.44 1.0L-0.44 1.0Z', fill: 'ribbon' },
        { d: 'M-0.95 0.86C-0.5 0.8 0.5 0.8 1.0 0.88C0.9 0.97 0.5 0.95 0 0.96C-0.5 0.96 -0.9 0.95 -0.95 0.86Z', fill: 'lilac' },
        { d: 'M-0.95 0.86C-0.5 0.8 0.5 0.8 1.0 0.88C0.5 0.84 -0.5 0.84 -0.95 0.86Z', fill: 'lilacShade' },
        { d: 'M-0.44 0.97L0.44 0.97L0.44 1.05L-0.44 1.05Z', fill: 'ribbon' }
      ],
      torso: { cover: [0, 1.1], loose: 0.02, fill: 'gown' },
      skirt: { skirt: true, top: 0.3, length: 1.0, flare: 0.3, fill: 'gown', hem: { fill: 'ribbon', w: 0.05 } },
      arm: [ { cover: [0, 0.97], loose: 0.02, fill: 'gown' }, { cover: [0.72, 1.0], loose: 0.03, fill: 'glove' } ],
      holdNear: { d: 'M0.05 -0.02L0.3 -0.02L0.3 -0.3L0.05 -0.3Z', fill: 'bag' }
    },
    chains: {
      earring: { bone: 'head', at: [0.0, 0.42], rest: 270, seg: [0.2, 0.16], width: [0.02, 0.02, 0.02], fill: 'pearl', layer: 'head', stiff: 0.1,
        end: { d: 'M0 -0.06A0.045 0.06 0 1 0 0 0.06A0.045 0.06 0 1 0 0 -0.06Z', fill: 'pearl' } }
    } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-gramps.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-gramps'] = { name: 'classic-gramps', extends: 'classic-mannequin',
    build:   { heads: 6.5, belly: 0.1, chest: 0.8, waist: 0.7, arm: 0.1, leg: 0.17, neck: 0.1 },
    motion:  { age: 'elder', posture: 0.8, energy: 0.25, weight: 0.3 },
    palette: { skin: '#e6b99b', hair: '#f1f1ec', shoe: '#7a4a3a', suit: '#7d8189', cardi: '#7b4f33', shirt: '#f1e6c8', trou: '#7d8189',
               outline: '#3a2a2a', white: '#ffffff', glass: '#4a4a52', stache: '#f6f6f2' },
    parts:   {
      hairBack: [ { d: 'M-0.1 0.78C-0.38 0.82 -0.52 0.7 -0.5 0.45C-0.48 0.25 -0.35 0.22 -0.2 0.3C-0.28 0.45 -0.2 0.65 -0.1 0.78Z', fill: 'hair' } ],
      head: [
        { d: 'M-0.45 0.5C-0.45 0.15 -0.2 0 0.1 0C0.28 0 0.34 0.05 0.4 0.12C0.5 0.2 0.46 0.3 0.5 0.4C0.5 0.44 0.46 0.45 0.44 0.47C0.46 0.5 0.46 0.55 0.46 0.6C0.46 0.85 0.25 1 0 1C-0.28 1 -0.45 0.85 -0.45 0.5Z', fill: 'skin' },
        { d: 'M-0.1 0.5C-0.18 0.55 -0.18 0.36 -0.08 0.34Z', fill: 'skinShade' },
        { swap: 'brow' }, { swap: 'eye' }, { swap: 'mouth' } ],
      hair: [
        { d: 'M-0.45 0.55C-0.45 0.38 -0.38 0.28 -0.28 0.3C-0.26 0.42 -0.28 0.55 -0.2 0.65C-0.3 0.66 -0.42 0.64 -0.45 0.55Z', fill: 'hair' },
        { d: 'M0.16 0.62C0.3 0.74 0.46 0.7 0.52 0.62C0.52 0.78 0.3 0.8 0.16 0.7Z', fill: 'hair' },
        { d: 'M0.2 0.24C0.3 0.32 0.5 0.3 0.56 0.22C0.52 0.14 0.4 0.17 0.3 0.15C0.2 0.14 0.14 0.2 0.2 0.24Z', fill: 'stache' },
        { d: 'M0.265 0.52A0.1 0.1 0 1 0 0.465 0.52A0.1 0.1 0 1 0 0.265 0.52Z', stroke: 'glass', w: 0.025 },
        { d: 'M0.265 0.52C0.1 0.52 -0.1 0.5 -0.2 0.46', stroke: 'glass', w: 0.02 }
      ],
      torso: [
        { cover: [0.85, 1.08], loose: 0.01, fill: 'shirt' },
        { cover: [0, 0.92], loose: 0.04, fill: 'cardi' } ],
      skirt: { skirt: true, length: 0.2, top: 0.3, flare: 0.1, fill: 'cardi' },
      arm: { cover: [0, 0.95], loose: 0.03, fill: 'cardi' },
      leg: [ { cover: [0, 1], loose: 0.02, fill: 'trou' },
             { cover: [0.88, 1.02], loose: 0.03, flat: 'start', fill: 'shoe' } ]
    },
    chains:  { } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-gran.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-gran.js - RIG.md recipes in one skin: hat, glasses, earrings, cane, cardigan over a blouse, coat tails.
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-gran'] = { name: 'classic-gran', extends: 'classic-mannequin',
    build: { heads: 6.4, belly: 0.12, bust: 0.06, hide: ['hair'] },
    motion: { age: 'elder', energy: 0.3 },
    palette: { suit: '#c9b7d6', blouse: '#efe6f2', cardi: '#6d5a8c', hat: '#3b3350', frame: '#2b2b2b', gold: '#d9a93a', wood: '#7a5230', hair: '#d9d6cf' },
    parts: {
      torso: [{ cover: true, fill: 'blouse' }, { cover: true, loose: 0.04, fill: 'cardi' }],
      arm: { cover: [0, 0.92], loose: 0.03, fill: 'cardi' },
      skirt: { skirt: true, top: 0.3, length: 0.7, flare: 0.15, fill: 'cardi', shade: 'cardiShade' },
      hair: [{ d: 'M-0.5 0.62C-0.55 0.95 -0.2 1.05 0.2 0.98L0.1 0.84C-0.15 0.9 -0.35 0.78 -0.42 0.55Z', fill: 'hair' },
        { d: 'M-0.55 0.92C-0.5 1.3 0.45 1.3 0.5 0.92Z', fill: 'hat' }, { d: 'M-0.62 0.9L0.62 0.9L0.6 0.97L-0.6 0.97Z', fill: 'hatShade' },
        { d: 'M0.18 0.55A0.08 0.08 0 1 0 0.34 0.55A0.08 0.08 0 1 0 0.18 0.55Z', stroke: 'frame', w: 0.02 }, { d: 'M0.18 0.55L-0.04 0.52', stroke: 'frame', w: 0.018 }],
      holdNear: { upright: true, d: 'M-0.025 0.05L0.025 0.05L0.025 -2.9L-0.025 -2.9Z', fill: 'wood' },
    },
    chains: { earring: { bone: 'head', at: [-0.06, 0.4], rest: 270, seg: [0.06, 0.05], width: [0.02, 0.02, 0.02], fill: 'gold', layer: 'head', stiff: 0.2,
      end: { d: 'M0 -0.04A0.04 0.04 0 1 0 0 0.04A0.04 0.04 0 1 0 0 -0.04Z', fill: 'gold' } } } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-kai.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-kai.js - Kai, a small ten-year-old boy: messy dark hair with a cowlick, a knitted red
// scarf (knot in front, long tail behind), a blue tunic with a belt and a sword strap, short
// sleeves and leather bracers, oatmeal trousers, brown boots, a wooden sword on his back.
// Format: see skins/tess.js (top comment). Drawn with a thin ink outline (outline > 0).
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const oval = (x, y, rx, ry) => `M${x - rx} ${y}A${rx} ${ry} 0 1 0 ${x + rx} ${y}A${rx} ${ry} 0 1 0 ${x - rx} ${y}Z`;
  const EX = 0.34, EY = 0.52;          // eye centre (head frame)
  const D2R = Math.PI / 180;
  // sword on the back: guard point and angle (torso frame); the hilt points up and back
  const SG = [-0.27, 0.53], SA = 140;
  const gx = SG[0] + 0.08 * Math.cos((SA + 90) * D2R), gy = SG[1] + 0.08 * Math.sin((SA + 90) * D2R);

  return {
    name: 'classic-kai',
    // small for his age: a big head, short torso and limbs
    proportions: {
      head: 1, neck: 0.07, torso: 0.6, shoulderDrop: 0.12,
      upperArm: 0.34, foreArm: 0.32, thigh: 0.5, shin: 0.46,
      ankleHeight: 0.1,
      heel: [-0.12, -0.1], toe: [0.34, -0.1],
      footGround: [[-0.13, -0.1], [0.4, -0.1], [-0.145, -0.07], [0.43, -0.075], [0.44, -0.04], [0.42, 0.0]],
      farShoulder: [-0.05, -0.015],
      radius: { hip: 0.16, knee: 0.08, hem: 0.12, shoulder: 0.085, elbow: 0.065, wrist: 0.052, neck: 0.068 },
    },
    headTop: 1.22,
    outline: 0.022,
    farShade: 0.82,
    palette: {
      skin: '#f2c29b', skinShade: '#d99b78',
      hair: '#2d2433', hairShade: '#1a141f', hairLight: '#50425c',
      top: '#3d6fb8', topShade: '#2b5392', trim: '#efe0b0',
      bottom: '#d2bd94', bottomShade: '#ad9770',
      shoe: '#8c5a35', shoeShade: '#6a4127', shoeLight: '#b07a4c', sole: '#43291b',
      belt: '#6b4226', buckle: '#e8b84a', strap: '#7d4f2c', strapShade: '#5e3a20',
      accent: '#d4372d', accentShade: '#a5261f', stripe: '#f06b55',
      wood: '#cf9f62', woodShade: '#a87a45', grip: '#5a3720',
      eye: '#22181c', white: '#ffffff', mouth: '#6e2430', tongue: '#e0707a', cheek: '#ee9a86', freckle: '#c98466',
      outline: '#2a1c22', shade: 0.82,
    },

    parts: {
      // ---- arms: short tunic sleeve over a bare arm; leather bracer on the forearm ----
      // soft limbs: `arm` and `leg` are whole limbs, one continuous tube from shoulder (hip) through
      // elbow (knee) to wrist (ankle) with one unbroken outline. tube = radii at the three joints;
      // from/to = fractions of the limb length (sleeve 0..0.31, bracer 0.76..0.98).
      arm: [
        { tube: [0.07, 0.06, 0.05], fill: 'skin' },
        { tube: [0.07, 0.06, 0.05], inset: -0.35, fill: 'skinShade' },
        { tube: [0.097, 0.088, 0.08], to: 0.31, flat: 'end', fill: 'top' },
        { tube: [0.097, 0.088, 0.08], to: 0.31, flat: 'end', inset: -0.38, fill: 'topShade' },
        { tube: [0.07, 0.07, 0.062], from: 0.76, to: 0.98, flat: 'both', fill: 'strap' },
        { tube: [0.07, 0.07, 0.062], from: 0.76, to: 0.98, flat: 'both', inset: -0.4, fill: 'strapShade' },
      ],
      // per-bone parts still work and draw on top of the tube: details that follow one bone
      upperArm: [{ d: 'M0.6 -0.26Q0.585 0 0.6 0.26', stroke: 'trim', w: 0.06 }],
      foreArm: [{ d: 'M0.62 -0.2L0.7 0.2M0.74 -0.2L0.82 0.2', stroke: 'trim', w: 0.035 }],     // lacing
      // ---- legs: oatmeal trousers tucked into brown boots with a folded cuff ----
      leg: [
        { tube: [0.145, 0.09, 0.064], fill: 'bottom' },
        { tube: [0.145, 0.09, 0.064], inset: -0.36, from: 0.1, fill: 'bottomShade' },
        { tube: [0.09, 0.084, 0.076], from: 0.77, to: 1.01, flat: 'start', fill: 'shoe' },
        { tube: [0.09, 0.084, 0.076], from: 0.8, to: 1.01, flat: 'start', inset: -0.4, fill: 'shoeShade' },
      ],
      shin: [
        { d: 'M0.47 -0.25Q0.45 0 0.47 0.25L0.62 0.23Q0.605 0 0.62 -0.23Z', fill: 'shoeLight' },   // folded cuff
      ],
      foot: [
        { d: 'M-0.105 0.12L-0.125 -0.02C-0.13 -0.06 -0.12 -0.075 -0.1 -0.075L0.3 -0.075C0.39 -0.075 0.435 -0.055 0.435 -0.015C0.435 0.035 0.38 0.065 0.3 0.07C0.21 0.075 0.12 0.08 0.075 0.105L0.065 0.12Z', fill: 'shoe' },
        { d: 'M-0.105 0.12L-0.125 -0.02C-0.13 -0.06 -0.12 -0.075 -0.1 -0.075L-0.03 -0.075C-0.05 -0.02 -0.05 0.06 -0.035 0.12Z', fill: 'shoeShade' },
        { d: 'M0.1 0.08L0.15 0.04M0.15 0.075L0.2 0.035', stroke: 'shoeShade', w: 0.016 },         // laces
        { d: 'M-0.135 -0.055L0.41 -0.055C0.445 -0.055 0.45 -0.08 0.445 -0.1L-0.125 -0.1C-0.14 -0.09 -0.145 -0.07 -0.135 -0.055Z', fill: 'sole' },
      ],
      pelvis: { d: 'M-0.19 0.06C-0.21 -0.09 -0.15 -0.19 0 -0.2C0.14 -0.19 0.2 -0.11 0.19 0.03C0.12 0.11 -0.12 0.11 -0.19 0.06Z', fill: 'bottom' },
      neck: [
        { d: 'M-0.072 -0.05L-0.078 0.17C-0.03 0.21 0.05 0.21 0.072 0.17L0.068 -0.05Z', fill: 'skin' },
        { d: 'M-0.072 -0.05L-0.078 0.17C-0.06 0.19 -0.04 0.2 -0.02 0.2L-0.015 -0.05Z', fill: 'skinShade' },
      ],
      // ---- torso: tunic, back shade, hem trim, sword strap, belt, scarf wrap and knot ----
      torso: [
        { d: 'M0.14 0.6C0.22 0.5 0.25 0.36 0.25 0.22C0.26 0.1 0.27 -0.05 0.28 -0.2L0.29 -0.25C0.15 -0.29 -0.12 -0.29 -0.29 -0.25C-0.27 -0.1 -0.25 0.05 -0.25 0.2C-0.25 0.38 -0.24 0.52 -0.17 0.6C-0.08 0.65 0.08 0.65 0.14 0.6Z', fill: 'top' },
        { d: 'M-0.17 0.6C-0.24 0.52 -0.25 0.38 -0.25 0.2C-0.25 0.05 -0.27 -0.1 -0.29 -0.25L-0.2 -0.265C-0.19 -0.1 -0.17 0.05 -0.165 0.2C-0.16 0.36 -0.15 0.5 -0.12 0.61Z', fill: 'topShade' },
        { d: 'M0.282 -0.215C0.15 -0.255 -0.12 -0.255 -0.282 -0.215', stroke: 'trim', w: 0.028 },
        { d: 'M0.06 0.6L0.16 0.57L-0.21 0.04L-0.26 0.12Z', fill: 'strap' },                     // sword strap
        { d: 'M-0.255 -0.005C-0.1 -0.02 0.12 -0.02 0.268 -0.01L0.266 0.075C0.12 0.065 -0.1 0.065 -0.252 0.08Z', fill: 'belt' },
        { d: 'M0.15 -0.028L0.236 -0.028L0.236 0.092L0.15 0.092Z', fill: 'buckle' },
        { d: 'M0.17 -0.004L0.216 -0.004L0.216 0.068L0.17 0.068Z', fill: 'belt' },
        // scarf: wrap, underside shade, knit stripe, knot and a short front tail
        { d: 'M-0.21 0.54C-0.25 0.68 -0.12 0.78 0.04 0.77C0.16 0.76 0.23 0.68 0.2 0.57C0.1 0.51 -0.12 0.5 -0.21 0.54Z', fill: 'accent' },
        { d: 'M-0.21 0.54C-0.12 0.5 0.1 0.51 0.2 0.57C0.205 0.6 0.205 0.62 0.2 0.64C0.1 0.58 -0.1 0.58 -0.205 0.61Z', fill: 'accentShade' },
        { d: 'M-0.21 0.67C-0.08 0.63 0.1 0.64 0.2 0.69', stroke: 'stripe', w: 0.022 },
        { d: 'M0.19 0.58C0.25 0.5 0.26 0.42 0.23 0.34L0.15 0.36C0.18 0.43 0.17 0.5 0.13 0.56Z', fill: 'accent' },
        { d: 'M0.2 0.44L0.155 0.45', stroke: 'stripe', w: 0.02 },
        { d: oval(0.19, 0.59, 0.065, 0.058), fill: 'accentShade' },
      ],
      // ---- head ----
      head: [
        { d: 'M-0.12 0.1C0 0.03 0.2 0.02 0.32 0.09C0.4 0.14 0.44 0.22 0.45 0.3C0.455 0.34 0.46 0.36 0.47 0.38C0.5 0.39 0.555 0.41 0.55 0.46C0.545 0.5 0.5 0.51 0.48 0.53C0.49 0.7 0.44 0.86 0.3 0.96C0.14 1.06 -0.18 1.06 -0.34 0.92C-0.5 0.78 -0.52 0.52 -0.42 0.36C-0.34 0.24 -0.22 0.14 -0.12 0.1Z', fill: 'skin' },
        { d: 'M-0.12 0.1C0 0.03 0.2 0.02 0.32 0.09C0.2 0.08 0.05 0.1 -0.06 0.16Z', fill: 'skinShade' },
        { d: oval(0.26, 0.345, 0.07, 0.04), fill: 'cheek', opacity: 0.7 },
        { d: oval(0.2, 0.41, 0.011, 0.011) + oval(0.245, 0.425, 0.011, 0.011) + oval(0.29, 0.405, 0.011, 0.011) + oval(0.225, 0.385, 0.009, 0.009), fill: 'freckle' },
        { swap: 'mouth' },
        { swap: 'eye' },
        // messy hair: spiky fringe, tufts sticking out at the back and the top
        { d: 'M0.46 1.06Q0.56 0.98 0.55 0.76Q0.48 0.8 0.43 0.84Q0.44 0.78 0.4 0.73Q0.34 0.8 0.28 0.84Q0.27 0.78 0.24 0.74Q0.17 0.78 0.11 0.8Q0.06 0.68 0.07 0.52Q-0.02 0.56 -0.08 0.62Q-0.2 0.5 -0.22 0.3Q-0.26 0.22 -0.28 0.15Q-0.32 0.22 -0.38 0.25Q-0.42 0.18 -0.47 0.13Q-0.48 0.26 -0.52 0.36Q-0.62 0.42 -0.69 0.48Q-0.62 0.56 -0.58 0.62Q-0.67 0.72 -0.71 0.82Q-0.6 0.83 -0.53 0.88Q-0.57 1.0 -0.53 1.09Q-0.43 1.05 -0.35 1.06Q-0.3 1.18 -0.2 1.24Q-0.14 1.15 -0.06 1.12Q0.04 1.22 0.15 1.23Q0.18 1.12 0.26 1.08Q0.38 1.13 0.46 1.06Z', fill: 'hair' },
        { d: 'M-0.22 0.3Q-0.26 0.22 -0.28 0.15Q-0.32 0.22 -0.38 0.25Q-0.42 0.18 -0.47 0.13Q-0.48 0.26 -0.52 0.36Q-0.62 0.42 -0.69 0.48Q-0.5 0.5 -0.37 0.45Q-0.27 0.4 -0.22 0.3Z', fill: 'hairShade' },
        { d: 'M-0.32 0.98Q-0.12 1.07 0.1 1.01', stroke: 'hairLight', w: 0.026 },
        { d: 'M-0.46 0.74Q-0.4 0.87 -0.26 0.92', stroke: 'hairLight', w: 0.022 },
        { d: 'M0.33 0.96Q0.4 0.92 0.44 0.86', stroke: 'hairLight', w: 0.02 },
        // ear over the hair
        { d: 'M-0.04 0.35C0.04 0.36 0.07 0.46 0.035 0.54C0.005 0.6 -0.09 0.6 -0.115 0.51C-0.135 0.43 -0.095 0.35 -0.04 0.35Z', fill: 'skin' },
        { d: 'M-0.04 0.41C-0.005 0.43 0.005 0.5 -0.03 0.53C-0.065 0.51 -0.075 0.45 -0.04 0.41Z', fill: 'skinShade' },
        { swap: 'brow' },
      ],
    },

    grip: [0.1, 0.0],
    handZ: -1,

    swaps: {
      hand: {
        relaxed: [
          { d: 'M0 -0.048C0.05 -0.066 0.125 -0.07 0.175 -0.048C0.215 -0.03 0.232 0.014 0.21 0.045C0.195 0.066 0.165 0.066 0.15 0.045C0.125 0.04 0.092 0.045 0.072 0.05C0.04 0.056 0.01 0.05 0 0.043Z', fill: 'skin' },
          { d: 'M0.035 0.037C0.07 0.08 0.112 0.095 0.138 0.082C0.154 0.07 0.138 0.053 0.115 0.048C0.092 0.043 0.062 0.03 0.035 0.037Z', fill: 'skinShade' },
        ],
        fist: [
          { d: 'M0 -0.05C0.065 -0.075 0.14 -0.07 0.172 -0.028C0.192 0.016 0.172 0.072 0.122 0.078C0.074 0.083 0.03 0.07 0 0.046Z', fill: 'skin' },
          { d: 'M0.17 -0.028C0.14 -0.034 0.128 0.0 0.138 0.033M0.165 0.038C0.14 0.038 0.128 0.055 0.133 0.072', stroke: 'skinShade', w: 0.014 },
          { d: 'M0.04 0.038C0.075 0.064 0.118 0.066 0.145 0.05C0.128 0.033 0.09 0.027 0.04 0.038Z', fill: 'skinShade' },
        ],
        open: [
          { d: 'M0.12 -0.035L0.19 -0.066M0.125 -0.012L0.222 -0.028', stroke: 'skinShade', w: 0.032 },
          { d: 'M0 -0.048C0.05 -0.06 0.1 -0.06 0.128 -0.045L0.133 0.048C0.08 0.058 0.03 0.058 0 0.043Z', fill: 'skin' },
          { d: 'M0.12 0.012L0.234 0.014M0.112 0.036L0.218 0.062', stroke: 'skin', w: 0.033 },
          { d: 'M0.035 0.037L0.098 0.102', stroke: 'skin', w: 0.036 },
        ],
        point: [
          { d: 'M0 -0.048C0.058 -0.068 0.125 -0.064 0.15 -0.027C0.166 0.013 0.15 0.053 0.114 0.058C0.073 0.063 0.03 0.058 0 0.043Z', fill: 'skin' },
          { d: 'M0.125 0.032L0.252 0.038', stroke: 'skin', w: 0.032 },
          { d: 'M0.04 0.032C0.072 0.053 0.104 0.057 0.13 0.048C0.114 0.034 0.083 0.027 0.04 0.032Z', fill: 'skinShade' },
        ],
        grip: [
          { d: 'M0 -0.048C0.062 -0.07 0.135 -0.066 0.164 -0.032C0.183 0 0.176 0.043 0.156 0.062C0.125 0.08 0.062 0.075 0 0.045Z', fill: 'skin' },
          { d: 'M0.116 -0.06C0.104 -0.02 0.104 0.032 0.12 0.07M0.146 -0.045C0.135 -0.01 0.135 0.032 0.148 0.066', stroke: 'skinShade', w: 0.011 },
        ],
      },
      eye: {
        open: [
          { d: oval(EX, EY, 0.05, 0.072), fill: 'eye', look: 1 },
          { d: oval(EX + 0.017, EY + 0.028, 0.018, 0.02), fill: 'white', look: 1 },
          { d: oval(EX - 0.014, EY - 0.03, 0.008, 0.008), fill: 'white', look: 1 },
          { d: `M${EX - 0.062} ${EY + 0.06}Q${EX} ${EY + 0.105} ${EX + 0.058} ${EY + 0.058}`, stroke: 'eye', w: 0.026 },
        ],
        wide: [
          { d: oval(EX, EY + 0.008, 0.066, 0.094), fill: 'white' },
          { d: oval(EX + 0.01, EY, 0.036, 0.052), fill: 'eye', look: 1 },
          { d: oval(EX + 0.021, EY + 0.02, 0.012, 0.014), fill: 'white', look: 1 },
          { d: `M${EX - 0.07} ${EY + 0.085}Q${EX} ${EY + 0.135} ${EX + 0.066} ${EY + 0.082}`, stroke: 'eye', w: 0.022 },
        ],
        narrow: [   // focused, determined: a flat heavy upper lid over the pupil
          { d: oval(EX, EY - 0.008, 0.05, 0.062), fill: 'eye', look: 1 },
          { d: oval(EX + 0.016, EY + 0.004, 0.015, 0.015), fill: 'white', look: 1 },
          { d: `M${EX - 0.08} ${EY + 0.1}L${EX - 0.08} ${EY + 0.028}L${EX + 0.07} ${EY + 0.012}L${EX + 0.07} ${EY + 0.1}Z`, fill: 'skin' },
          { d: `M${EX - 0.064} ${EY + 0.028}L${EX + 0.062} ${EY + 0.014}`, stroke: 'eye', w: 0.028 },
        ],
        closed: [
          { d: `M${EX - 0.06} ${EY + 0.012}Q${EX} ${EY - 0.035} ${EX + 0.056} ${EY + 0.012}`, stroke: 'eye', w: 0.026 },
        ],
        happy: [
          { d: `M${EX - 0.058} ${EY - 0.02}Q${EX} ${EY + 0.07} ${EX + 0.054} ${EY - 0.02}`, stroke: 'eye', w: 0.03 },
        ],
        sad: [
          { d: oval(EX, EY - 0.012, 0.048, 0.064), fill: 'eye', look: 1 },
          { d: oval(EX + 0.014, EY - 0.03, 0.013, 0.014), fill: 'white', look: 1 },
          { d: `M${EX - 0.08} ${EY + 0.12}L${EX - 0.08} ${EY + 0.012}Q${EX} ${EY + 0.05} ${EX + 0.07} ${EY + 0.022}L${EX + 0.07} ${EY + 0.12}Z`, fill: 'skin' },
          { d: `M${EX - 0.072} ${EY + 0.016}Q${EX} ${EY + 0.05} ${EX + 0.062} ${EY + 0.024}`, stroke: 'eye', w: 0.022 },
        ],
      },
      // thick, expressive brows
      brow: {
        neutral: { d: 'M0.27 0.66Q0.33 0.69 0.41 0.67', stroke: 'hair', w: 0.048 },
        up: { d: 'M0.27 0.7Q0.33 0.75 0.41 0.72', stroke: 'hair', w: 0.048 },
        down: { d: 'M0.26 0.695Q0.33 0.685 0.42 0.63', stroke: 'hair', w: 0.052 },
        worried: { d: 'M0.27 0.645Q0.33 0.665 0.4 0.715', stroke: 'hair', w: 0.046 },
      },
      mouth: {
        neutral: { d: 'M0.37 0.28Q0.41 0.276 0.442 0.29', stroke: 'mouth', w: 0.022 },
        smile: [{ d: 'M0.34 0.315Q0.39 0.25 0.446 0.29', stroke: 'mouth', w: 0.024 },
          { d: 'M0.333 0.335L0.35 0.308', stroke: 'skinShade', w: 0.015 }],
        open: [
          { d: 'M0.452 0.31C0.42 0.32 0.375 0.325 0.345 0.332C0.35 0.255 0.4 0.205 0.447 0.215C0.458 0.25 0.46 0.28 0.452 0.31Z', fill: 'mouth' },
          { d: 'M0.375 0.26C0.39 0.232 0.425 0.222 0.445 0.23C0.447 0.246 0.435 0.258 0.413 0.262C0.398 0.265 0.382 0.264 0.375 0.26Z', fill: 'tongue' },
          { d: 'M0.452 0.31C0.42 0.316 0.39 0.322 0.37 0.326L0.372 0.31C0.4 0.306 0.43 0.302 0.454 0.297Z', fill: 'white' },
        ],
        o: [{ d: oval(0.425, 0.272, 0.025, 0.036), fill: 'mouth' }, { d: oval(0.428, 0.259, 0.012, 0.012), fill: 'tongue' }],
        worried: { d: 'M0.355 0.27Q0.38 0.295 0.405 0.282Q0.43 0.27 0.448 0.29', stroke: 'mouth', w: 0.021 },
        grit: [
          { d: 'M0.355 0.315L0.452 0.31L0.452 0.252L0.36 0.26Z', fill: 'mouth' },
          { d: 'M0.365 0.305L0.446 0.302L0.446 0.262L0.369 0.268Z', fill: 'white' },
          { d: 'M0.365 0.284L0.446 0.282', stroke: 'skinShade', w: 0.008 },
        ],
        sad: { d: 'M0.35 0.262Q0.4 0.3 0.448 0.288', stroke: 'mouth', w: 0.021 },
      },
    },

    // chains, drawn in this order. The sword pieces are rigid (stiff: 1).
    chains: {
      scarf: { bone: 'torso', at: [-0.17, 0.63], rest: 222, curl: 5, seg: [0.14, 0.14, 0.13, 0.12], width: [0.14, 0.13, 0.13, 0.12, 0.12],
        fill: 'accent', shade: 0.4, shadeSide: 1, layer: 'back', stiff: 0.1, tip: 0,
        end: { d: 'M0 -0.05L0.07 -0.065M0 0L0.08 0M0 0.05L0.07 0.065', stroke: 'accent', w: 0.022 } },
      blade: { bone: 'torso', at: SG, rest: SA + 180, seg: [0.3, 0.3], width: [0.085, 0.085, 0.07], fill: 'wood', shade: 0.35, shadeSide: 1, layer: 'back', stiff: 1, tip: 0.035 },
      hilt: { bone: 'torso', at: SG, rest: SA, seg: [0.12, 0.12], width: [0.055, 0.05, 0.05], fill: 'grip', layer: 'back', stiff: 1, tip: 0,
        end: { d: oval(0.02, 0, 0.045, 0.045), fill: 'wood' } },
      guard: { bone: 'torso', at: [gx, gy], rest: SA - 90, seg: [0.16], width: [0.055, 0.055], fill: 'woodShade', layer: 'back', stiff: 1, tip: 0.012 },
      cowlick: { bone: 'head', at: [-0.08, 1.13], rest: 75, curl: -40, seg: [0.09, 0.08], width: [0.08, 0.05, 0.015], fill: 'hair', layer: 'head', stiff: 0.45, tip: 0.02 },
      // separate hair tufts at the back of the head: each one is its own spring chain
      tuftHi: { bone: 'head', at: [-0.5, 0.86], rest: 160, curl: 22, seg: [0.11, 0.09], width: [0.12, 0.08, 0.02], fill: 'hair', layer: 'back', stiff: 0.4, limit: 70, tip: 0.03 },
      tuftLo: { bone: 'head', at: [-0.56, 0.6], rest: 200, curl: 18, seg: [0.1, 0.08], width: [0.11, 0.07, 0.02], fill: 'hairShade', layer: 'back', stiff: 0.35, limit: 70, tip: 0.03 },
      // a leather pouch bouncing on a short strap at the back of the belt (end drawn upright: endUpright)
      pouch: { bone: 'torso', at: [-0.24, 0.05], rest: 262, seg: [0.1], width: [0.035, 0.03], fill: 'strap', layer: 'back', stiff: 0.25, limit: 60, tip: 0,
        endUpright: true, end: [{ d: 'M-0.09 0.02L0.09 0.02L0.085 -0.13Q0 -0.17 -0.085 -0.13Z', fill: 'belt' }, { d: 'M-0.09 0.02L0.09 0.02L0.08 -0.04L-0.08 -0.04Z', fill: 'strapShade' }] },
      // the tunic's lower edge is a wide, short chain: it sways and flares as he moves
      hem: { bone: 'torso', at: [0.0, -0.12], rest: 268, seg: [0.08, 0.08], width: [0.53, 0.56, 0.6], fill: 'top', shade: 0.3, shadeSide: 1, layer: 'torso', stiff: 0.65, limit: 18, tip: 0,
        endUpright: true, end: { d: 'M-0.29 0.01L0.29 0.01', stroke: 'trim', w: 0.028 } },
    },
    // spring overlap on the body (0 = off, 1 = default, up to 2): arms lag and settle, the head
    // nods on landings, the torso squashes on impact and bends against sudden starts and stops
    springs: { arms: 1, head: 1, torso: 1 },
  };
});

/* skins/classic-mannequin.js */
// skins/classic-mannequin.js - the neutral human. Its whole body is generated from numbers (`build`):
// copy this file, or write a skin with extends: 'classic-mannequin' and change only build numbers, motion,
// palette, and add your own head, hair and garments. Every field: docs/RIG.md.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'classic-mannequin',
    // height 5 heads; every other number has a default that follows `heads` (docs/RIG.md)
    build: { heads: 5 },
    motion: { weight: 0.3, energy: 0.5, age: 'adult', posture: 0 },
    outline: 0.03,
    // shades (skinShade, suitShade) are made from these unless a skin sets them
    palette: { skin: '#e8c3a2', suit: '#8a94a6', shoe: '#5b4a42', sole: '#3a2f2a', hair: '#5a4636' },
  };
});

/* skins/classic-nora.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-nora'] = { name: 'classic-nora', extends: 'classic-mannequin',
    build: { heads: 7, chest: 0.8, waist: 0.6, hips: 0.85 },
    motion: { energy: 0.7 },
    palette: { shirt: '#e2574c', jeans: '#3d5a8a', boot: '#5a3a28', hair: '#5a3a28' },
    parts: {
      torso: { cover: true, loose: 0.02, fill: 'shirt' },
      arm: { cover: [0, 0.3], loose: 0.02, flat: 'end', fill: 'shirt' },
      leg: [{ cover: [0, 1], loose: 0.02, fill: 'jeans' }, { cover: [0, 1], loose: 0.02, inset: -0.35, fill: 'jeansShade' },
        { cover: [0.8, 1.02], loose: 0.03, flat: 'start', fill: 'boot' }],
      hair: { d: 'M-0.5 0.6C-0.55 1.0 0.1 1.15 0.42 0.82C0.2 0.9 -0.1 0.85 -0.3 0.7Z', fill: 'hair' },
    },
    chains: { tail: { bone: 'head', at: [-0.45, 0.85], rest: 200, seg: [0.25, 0.22], width: [0.16, 0.14, 0.04],
      fill: 'hair', layer: 'back', stiff: 0.35 } } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-oldman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-oldman.js - a stooped old man. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-oldman'] = { name: 'classic-oldman', extends: 'classic-mannequin',
  build: { heads: 6.6, belly: 0.14, chest: 0.84, arm: 0.11, leg: 0.19 }, motion: { age: 'elder', posture: 0.7, energy: 0.3 }, palette: { suit: '#7a6b56', suitShade: '#5e5140', hair: '#d8d4cc', skin: '#e2b99a' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-ren.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-ren.js - a second character made by recolouring the shared tess skin.
// `extends` takes every part of the named skin; only the keys given here change.
// The palette keys are the base skin's (see the palette block in skins/tess.js).
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-ren'] = {
    name: 'classic-ren', extends: 'classic-tess',
    palette: {
      skin: '#c98d62', skinShade: '#a8714b', cheek: '#d9826b',
      hair: '#231a16', hairShade: '#120d0b',
      top: '#efe2c0', topShade: '#cdbd98',          // sleeves
      dress: '#3f6fa0', dressShade: '#2f5680',      // tunic
      bottom: '#3d4a3a', bottomShade: '#2c3629',
      shoe: '#5a4636', shoeShade: '#3e3025',
      accent: '#e0b24a', accentShade: '#bf9233',    // scarf, cuffs
    },
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);

/* skins/classic-skye.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  var E = function (x, y, a, b) { return 'M' + (x - a) + ' ' + y + 'A' + a + ' ' + b + ' 0 1 0 ' + (x + a) + ' ' + y + 'A' + a + ' ' + b + ' 0 1 0 ' + (x - a) + ' ' + y + 'Z'; };
  var L = function (x, y, a, c) { return 'M' + (x - a) + ' ' + y + 'Q' + x + ' ' + (y + c) + ' ' + (x + a) + ' ' + y; };
  var X = 0.25, Y = 0.21;
  var S = 1.35; var M = function (a, b, tongue) { a *= S; b *= S; var r = [{ d: E(X, Y, a, b), fill: 'mouthIn' }]; if (tongue) r.push({ d: E(X, Y - b * 0.5, a * 0.6, b * 0.4), fill: 'tongue' }); return r; };
  var T = function (a, b) { return { d: 'M' + (X - a) + ' ' + (Y + b) + 'L' + (X + a) + ' ' + (Y + b) + 'L' + (X + a) + ' ' + (Y + b - 0.02) + 'L' + (X - a) + ' ' + (Y + b - 0.02) + 'Z', fill: 'white' }; };
  var mouth = {
    rest: { d: L(X, Y, 0.05, -0.008), stroke: 'mouth', w: 0.022 },
    mbp: { d: L(X, Y, 0.055, 0), stroke: 'mouth', w: 0.034 },
    ah: M(0.055, 0.07, 1), ee: [{ d: E(X, Y, 0.08, 0.028), fill: 'mouthIn' }, T(0.07, 0.02)],
    oh: M(0.045, 0.06, 1), oo: M(0.025, 0.03), wq: M(0.034, 0.04),
    fv: [{ d: L(X, Y, 0.05, 0), stroke: 'mouth', w: 0.022 }, { d: 'M' + (X - 0.04) + ' ' + Y + 'L' + (X + 0.04) + ' ' + Y + 'L' + (X + 0.035) + ' ' + (Y - 0.03) + 'L' + (X - 0.035) + ' ' + (Y - 0.03) + 'Z', fill: 'white' }],
    l: [{ d: E(X, Y, 0.05, 0.04), fill: 'mouthIn' }, { d: E(X, Y + 0.02, 0.025, 0.014), fill: 'tongue' }],
    neutral: { d: L(X, Y, 0.045, -0.006), stroke: 'mouth', w: 0.022 },
    smile: { d: L(X, Y + 0.01, 0.06, -0.05), stroke: 'mouth', w: 0.024 },
    open: M(0.05, 0.05, 1), o: M(0.032, 0.045),
    worried: { d: 'M' + (X - 0.05) + ' ' + Y + 'Q' + (X - 0.02) + ' ' + (Y + 0.03) + ' ' + X + ' ' + Y + 'T' + (X + 0.05) + ' ' + Y, stroke: 'mouth', w: 0.022 },
    grit: [{ d: E(X, Y, 0.065, 0.03), fill: 'mouthIn' }, T(0.06, 0.02)],
    sad: { d: L(X, Y - 0.01, 0.05, 0.05), stroke: 'mouth', w: 0.024 } };
  var eyeAt = function (a, b) { return [{ d: E(0.3, 0.55, a, b), fill: 'eye', look: 1 }, { d: E(0.315, 0.56, a * 0.4, b * 0.4), fill: 'white', look: 1 }]; };
  var eye = { open: eyeAt(0.05, 0.065), wide: eyeAt(0.06, 0.085), narrow: eyeAt(0.05, 0.03),
    closed: { d: 'M0.25 0.55Q0.3 0.51 0.35 0.55', stroke: 'eye', w: 0.022 }, happy: { d: 'M0.25 0.54Q0.3 0.6 0.35 0.54', stroke: 'eye', w: 0.026 },
    sad: [{ d: E(0.3, 0.54, 0.05, 0.05), fill: 'eye', look: 1 }, { d: 'M0.24 0.58Q0.3 0.6 0.36 0.54', stroke: 'suitShade', w: 0.03 }] };
  var brow = { neutral: { d: 'M0.24 0.68Q0.3 0.7 0.37 0.68', stroke: 'hair', w: 0.03 }, up: { d: 'M0.24 0.73Q0.3 0.77 0.37 0.74', stroke: 'hair', w: 0.03 },
    down: { d: 'M0.23 0.72Q0.3 0.7 0.38 0.65', stroke: 'hair', w: 0.034 }, worried: { d: 'M0.24 0.66Q0.3 0.69 0.37 0.73', stroke: 'hair', w: 0.03 } };
  (g.CharSkins = g.CharSkins || {})['classic-skye'] = { name: 'classic-skye', extends: 'classic-mannequin',
    build:   { heads: 6.2, chest: 0.7, waist: 0.55, hips: 0.66, arm: 0.1, leg: 0.17 },
    motion:  { energy: 0.45, weight: 0.3, posture: 0.1 },
    palette: { white: '#ffffff', mouth: '#9a3d4a', mouthIn: '#5a1a24', tongue: '#e0707c', eye: '#1d1d24', skin: '#f0c4a4', suit: '#f0c4a4', suitShade: '#d79f80', hair: '#1fb5a8', hoodie: '#8a8d94', jeans: '#1d1d24', shoe: '#f4f4f4', pack: '#7b3fb8', cord: '#222222', phones: '#222222' },
    swaps: { mouth: mouth, eye: eye, brow: brow },
    parts:   {
      hairBack: [ { d: 'M-0.42 0.5C-0.5 0.9 -0.3 1.05 0 1.05C0.3 1.05 0.48 0.9 0.45 0.62C0.3 0.8 0 0.75 -0.2 0.55Z', fill: 'hair' } ],
      hair: [
        { d: 'M-0.45 0.5C-0.52 1 -0.2 1.08 0.1 1.06C0.4 1.03 0.52 0.85 0.5 0.62C0.45 0.5 0.4 0.5 0.36 0.6C0.3 0.75 0.1 0.82 -0.1 0.78C-0.3 0.72 -0.4 0.6 -0.45 0.5Z', fill: 'hair' },
        { d: 'M-0.2 0C-0.2 -0.2 0.2 -0.2 0.2 0', stroke: 'phones', w: 0.05 },
        { d: 'M-0.25 0.05L-0.05 0.05L-0.05 -0.15L-0.25 -0.15Z', fill: 'phones' },
        { d: 'M0.5 0.62C0.46 0.5 0.4 0.42 0.34 0.38C0.3 0.5 0.3 0.6 0.36 0.66Z', fill: 'hair' } ],
      torso: [
        { cover: [-0.08, 1], loose: 0.06, fill: 'hoodie' },
        { d: 'M0.0 0.35L0.4 0.35L0.36 0.7L0.04 0.7Z', fill: 'hoodieShade' },
        { d: 'M-0.35 1.5C-0.5 1.6 -0.4 1.8 -0.2 1.75C0 1.7 0.1 1.6 0.1 1.5Z', fill: 'hoodieShade' } ],
      pelvis: [ { d: 'M-0.4 0.1L0.4 0.1L0.4 -0.15L-0.4 -0.15Z', fill: 'jeans' } ],
      arm: { cover: [0, 0.95], loose: 0.04, fill: 'hoodie' },
      leg: [ { cover: [0, 1], loose: 0.01, fill: 'jeans' },
             { cover: [0.82, 1.03], loose: 0.05, flat: 'start', fill: 'shoe' } ]
    },
    chains:  {
      locks: { bone: 'head', at: [-0.3, 0.6], rest: 250, seg: [0.35, 0.3, 0.25],
        width: [0.34, 0.34, 0.26, 0.14], fill: 'hair', layer: 'back', stiff: 0.2 },
      pack: { bone: 'torso', at: [-0.35, 1.2], rest: 180, seg: [0.07], width: [0.1, 0.1], fill: 'pack', layer: 'back', stiff: 0.5,
        end: [ { d: 'M0.05 0.1C-0.25 0.1 -0.4 0 -0.4 -0.2L-0.4 -0.7C-0.4 -0.85 -0.25 -0.9 0.05 -0.9Z', fill: 'pack' }, { d: 'M-0.05 -0.45L-0.3 -0.45L-0.3 -0.75L-0.05 -0.75Z', fill: 'packShade' } ], endUpright: true }
    } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-tallwoman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-tallwoman.js - a tall thin woman in an ankle-length dress. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-tallwoman'] = { name: 'classic-tallwoman', extends: 'classic-mannequin',
  build: { heads: 7.6, chest: 0.72, waist: 0.52, hips: 0.78, bust: 0.07, arm: 0.095, leg: 0.16, neck: 0.085 }, motion: { weight: 0.1, energy: 0.5 }, parts: { torso: { cover: true, fill: 'dress' }, skirt: { skirt: true, length: 1, flare: 0.25, fill: 'dress', shade: 'dressShade', hem: { fill: 'hemBand', w: 0.12 } } }, palette: { dress: '#7d4a8f', dressShade: '#613671', hemBand: '#e2c35a', suit: '#7d4a8f', suitShade: '#613671', hair: '#a8452a' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-teen.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-teen.js - a teenager. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-teen'] = { name: 'classic-teen', extends: 'classic-mannequin',
  build: { heads: 6.2, leg: 0.18, arm: 0.11, chest: 0.78 }, motion: { energy: 0.8 }, palette: { suit: '#3f8f6b', suitShade: '#2f6f52', hair: '#2a2020' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-tess.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-tess.js - Tess, the reference skin. Copy this file to draw a new character.
// UMD: registers CharSkins.tess in the browser, module.exports in Node.
//
// Style: flat, no outline, limited palette, one darker shade plane per colour ('<key>Shade').
// Coordinates are y-up. Frames (see rig.js "Skins"):
//   limbs (upperArm, foreArm, thigh, shin): x runs 0..1 along the bone. The `cap` shorthand
//     draws a tapered capsule with radii in head units, so it fits any bone length.
//   torso, pelvis: origin = pelvis centre; neck: origin = neck base; head: origin = top of the
//     neck. x forward (the way she faces), y up, 1 unit = 1 head height.
//   foot: origin = ankle, x along the sole. hand swaps: origin = wrist, x along the fingers,
//     +y = thumb side. Both in head units.
// To restyle: change `palette`; to re-proportion: change `proportions` (parts follow bones).
//
// Newer features (all optional; skins/kai.js uses every one, AUTHORING.md "Writing a skin" has
// the full field list and recipes):
//   parts.arm, parts.leg  soft limbs: { tube: [r0, r1, r2], from, to, flat, inset, fill } is ONE
//     continuous shape from shoulder (hip) through elbow (knee) to wrist (ankle), no hinge, one
//     outline. from/to are fractions of the whole limb (sleeves, cuffs, boots).
//   torso  is bent along a short spine and squashed/stretched keeping its area by the engine;
//     draw it as a few closed paths in the torso frame.
//   chains  are simulated springs (hair tufts, scarf tail, backpack, skirt hem): stiff, limit,
//     gravity, drag, wind, inertia, freq, end + endUpright (a pack hanging on its strap).
//   springs: { arms, head, torso }  how much the body overlaps and settles (default 1 each).
//   outline: 0.04 with palette.outline gives a thick ink line round every part.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  // ellipse path helper (a skin is plain data; this only shortens repeated ovals)
  const oval = (x, y, rx, ry) => `M${x - rx} ${y}A${rx} ${ry} 0 1 0 ${x + rx} ${y}A${rx} ${ry} 0 1 0 ${x - rx} ${y}Z`;

  // eye centre and the mouth corner live here so the whole face can be nudged at once
  const EX = 0.31, EY = 0.52;

  return {
    name: 'classic-tess',
    // bone lengths in head heights (head = 1). A child: big head, short limbs.
    proportions: {
      head: 1, neck: 0.07, torso: 0.66, shoulderDrop: 0.12,
      upperArm: 0.37, foreArm: 0.35, thigh: 0.53, shin: 0.5,
      ankleHeight: 0.1,
      heel: [-0.12, -0.1], toe: [0.34, -0.1],          // pivots used by the gait (foot frame)
      footGround: [[-0.13, -0.1], [0.4, -0.1], [-0.145, -0.07], [0.43, -0.075], [0.44, -0.04], [0.42, 0.0]],
      farShoulder: [-0.05, -0.015],
      radius: { hip: 0.16, knee: 0.085, hem: 0.12, shoulder: 0.085, elbow: 0.068, wrist: 0.055, neck: 0.07 },
    },
    headTop: 1.1,                 // top of the hair above the head origin (for height and framing)
    outline: 0,                   // 0 = flat. Set e.g. 0.03 (head units) for an outlined look.
    farShade: 0.84,               // far arm and leg are darkened by this factor
    palette: {
      skin: '#f7c8a6', skinShade: '#e4a283',
      hair: '#7b3a2c', hairShade: '#57261c',
      top: '#3f8f88', topShade: '#2f716c',              // sleeves (long-sleeved top)
      dress: '#f0b23e', dressShade: '#d29028',          // pinafore over the top
      bottom: '#2e3b63', bottomShade: '#222c4c',
      shoe: '#d9573f', shoeShade: '#b2422e', sole: '#f6e9d1',
      accent: '#e2554a', accentShade: '#bf4137',         // scarf, cuffs, scrunchie
      eye: '#2a1a17', white: '#ffffff', mouth: '#7a2b2e', tongue: '#e8737a', cheek: '#f29c87',
      outline: '#2a1b18', shade: 0.82,
    },

    parts: {
      // ---- arms: long teal sleeves with a mustard cuff; the hand sits under the cuff ----
      upperArm: [
        { cap: [0.088, 0.07], fill: 'top' },
        { cap: [0.088, 0.07], inset: -0.38, from: 0.15, fill: 'topShade' },      // back-edge shade
      ],
      foreArm: [
        { cap: [0.07, 0.06], fill: 'top' },
        { cap: [0.07, 0.06], inset: -0.36, to: 0.8, fill: 'topShade' },
        { d: 'M0.82 -0.2Q0.805 0 0.82 0.2L0.97 0.185Q0.985 0 0.97 -0.185Z', fill: 'accent' },   // cuff (bone units)
      ],
      // ---- legs: navy leggings, boots with a cream fleece cuff ----
      thigh: [
        { cap: [0.15, 0.1, 0.086], fill: 'bottom' },
        { cap: [0.15, 0.1, 0.086], inset: -0.36, from: 0.2, fill: 'bottomShade' },
      ],
      shin: [
        { cap: [0.086, 0.078, 0.058], mid: 0.35, fill: 'bottom' },                 // calf bulge
        { cap: [0.086, 0.078, 0.058], mid: 0.35, inset: -0.36, to: 0.6, fill: 'bottomShade' },
        { cap: [0.074, 0.07], from: 0.62, to: 1.02, fill: 'shoe' },               // boot shaft
        { d: 'M0.58 -0.17Q0.565 0 0.58 0.17L0.665 0.17Q0.68 0 0.665 -0.17Z', fill: 'sole' },   // fleece cuff (bone units)
      ],
      foot: [
        // boot upper: shaft at the back, rounded toe in front
        { d: 'M-0.105 0.12L-0.125 -0.02C-0.13 -0.06 -0.12 -0.075 -0.1 -0.075L0.31 -0.075C0.39 -0.075 0.43 -0.06 0.43 -0.02C0.43 0.03 0.37 0.06 0.29 0.065C0.2 0.07 0.12 0.075 0.075 0.1L0.065 0.12Z', fill: 'shoe' },
        { d: 'M-0.105 0.12L-0.125 -0.02C-0.13 -0.06 -0.12 -0.075 -0.1 -0.075L-0.03 -0.075C-0.05 -0.02 -0.05 0.06 -0.035 0.12Z', fill: 'shoeShade' },
        { d: 'M0.1 0.075L0.16 0.0', stroke: 'sole', w: 0.022 },                     // strap
        // sole with a small heel block
        { d: 'M-0.135 -0.06L0.41 -0.06C0.44 -0.06 0.445 -0.08 0.44 -0.1L-0.125 -0.1C-0.14 -0.09 -0.145 -0.07 -0.135 -0.06Z', fill: 'sole' },
      ],
      pelvis: { d: 'M-0.19 0.06C-0.21 -0.09 -0.15 -0.19 0 -0.2C0.14 -0.19 0.2 -0.11 0.19 0.03C0.12 0.11 -0.12 0.11 -0.19 0.06Z', fill: 'bottom' },
      neck: [
        { d: 'M-0.075 -0.05L-0.08 0.17C-0.03 0.21 0.05 0.21 0.075 0.17L0.07 -0.05Z', fill: 'skin' },
        { d: 'M-0.075 -0.05L-0.08 0.17C-0.06 0.19 -0.04 0.2 -0.02 0.2L-0.015 -0.05Z', fill: 'skinShade' },
      ],
      // ---- torso: A-line jumper (tunic), back shade plane, the scarf wrap on top ----
      torso: [
        { d: 'M0.2 -0.24C0.26 -0.06 0.27 0.12 0.25 0.3C0.24 0.45 0.2 0.58 0.1 0.66C0.02 0.7 -0.1 0.7 -0.16 0.66C-0.24 0.6 -0.26 0.44 -0.25 0.28C-0.25 0.1 -0.27 -0.07 -0.29 -0.22C-0.14 -0.27 0.08 -0.27 0.2 -0.24Z', fill: 'dress' },
        { d: 'M-0.16 0.64C-0.24 0.58 -0.26 0.44 -0.25 0.28C-0.25 0.1 -0.27 -0.07 -0.29 -0.22C-0.25 -0.235 -0.21 -0.245 -0.17 -0.25C-0.15 -0.07 -0.13 0.13 -0.13 0.3C-0.13 0.45 -0.14 0.56 -0.16 0.64Z', fill: 'dressShade' },
        { d: 'M0.05 0.18C0.1 0.17 0.16 0.17 0.2 0.18L0.205 0.03C0.16 0.02 0.1 0.02 0.055 0.03Z', fill: 'dressShade' },   // pocket
        // scarf wrapped round the neck (the trailing tail is the `scarf` chain below)
        { d: 'M-0.19 0.6C-0.22 0.72 -0.1 0.8 0.03 0.79C0.14 0.78 0.2 0.71 0.17 0.62C0.1 0.58 -0.1 0.56 -0.19 0.6Z', fill: 'accent' },
        { d: 'M-0.19 0.6C-0.1 0.56 0.1 0.58 0.17 0.62C0.18 0.65 0.18 0.67 0.175 0.69C0.1 0.65 -0.08 0.64 -0.185 0.67Z', fill: 'accentShade' },
      ],
      // ---- head: drawn in order; {swap} entries place the face swaps between layers ----
      head: [
        // face and skull: round cranium, small button nose, soft chin
        { d: 'M-0.1 0.1C0.02 0.04 0.18 0.02 0.3 0.08C0.38 0.11 0.42 0.18 0.42 0.24C0.44 0.27 0.46 0.29 0.46 0.32C0.47 0.35 0.47 0.37 0.47 0.39C0.5 0.4 0.54 0.42 0.535 0.46C0.53 0.5 0.49 0.52 0.47 0.55C0.47 0.7 0.44 0.84 0.32 0.94C0.16 1.04 -0.14 1.03 -0.32 0.9C-0.46 0.78 -0.48 0.56 -0.4 0.4C-0.34 0.28 -0.22 0.16 -0.1 0.1Z', fill: 'skin' },
        { d: 'M-0.1 0.1C0.02 0.04 0.18 0.02 0.3 0.08C0.18 0.075 0.05 0.1 -0.05 0.155Z', fill: 'skinShade' },   // under the jaw
        { d: oval(0.25, 0.34, 0.075, 0.045), fill: 'cheek', opacity: 0.75 },
        { swap: 'mouth' },
        { swap: 'eye' },
        // bob with a scalloped fringe; the back hangs to the jaw
        { d: 'M0.46 0.7C0.5 0.84 0.42 0.99 0.26 1.06C0.06 1.14 -0.26 1.11 -0.43 0.95C-0.54 0.84 -0.55 0.62 -0.5 0.45C-0.47 0.35 -0.43 0.27 -0.45 0.19C-0.39 0.17 -0.31 0.2 -0.24 0.26C-0.19 0.36 -0.16 0.42 -0.12 0.52C-0.08 0.62 0.02 0.68 0.12 0.68C0.18 0.74 0.22 0.7 0.27 0.66C0.31 0.71 0.36 0.7 0.4 0.65C0.43 0.67 0.45 0.68 0.46 0.7Z', fill: 'hair' },
        { d: 'M-0.45 0.19C-0.39 0.17 -0.31 0.2 -0.24 0.26C-0.22 0.31 -0.2 0.35 -0.19 0.39C-0.28 0.33 -0.37 0.3 -0.455 0.3C-0.45 0.26 -0.445 0.22 -0.45 0.19Z', fill: 'hairShade' },
        { d: 'M0.3 0.99C0.2 0.92 0.16 0.82 0.15 0.71', stroke: 'hairShade', w: 0.02 },                // fringe parting
        { d: 'M-0.05 0.97C-0.2 0.9 -0.3 0.74 -0.33 0.5', stroke: 'hairShade', w: 0.018 },
        // ear tucked over the hair
        { d: 'M-0.03 0.36C0.03 0.37 0.06 0.45 0.03 0.52C0 0.57 -0.08 0.57 -0.1 0.5C-0.12 0.43 -0.08 0.36 -0.03 0.36Z', fill: 'skin' },
        { d: 'M-0.035 0.42C-0.005 0.44 0.005 0.49 -0.025 0.52C-0.055 0.5 -0.065 0.45 -0.035 0.42Z', fill: 'skinShade' },
        // scrunchie at the root of the ponytail
        { d: oval(-0.36, 0.99, 0.055, 0.06), fill: 'accent' },
        { d: oval(-0.37, 0.975, 0.03, 0.035), fill: 'accentShade' },
        { swap: 'brow' },
      ],
    },

    // grip point of a held prop, in the hand frame
    grip: [0.1, 0.0],
    handZ: -1,       // hands are drawn under the sleeve cuff

    swaps: {
      // hands: origin = wrist, x along the fingers, +y = thumb side. About 0.23 long.
      hand: {
        relaxed: [
          { d: 'M0 -0.045C0.05 -0.062 0.12 -0.066 0.17 -0.046C0.21 -0.03 0.226 0.012 0.204 0.042C0.19 0.062 0.16 0.062 0.145 0.042C0.12 0.036 0.09 0.042 0.07 0.046C0.04 0.052 0.01 0.046 0 0.04Z', fill: 'skin' },
          { d: 'M0.135 -0.01C0.16 -0.012 0.185 -0.004 0.2 0.01', stroke: 'skinShade', w: 0.012 },
          { d: 'M0.035 0.035C0.07 0.075 0.11 0.09 0.135 0.078C0.15 0.066 0.135 0.05 0.112 0.045C0.09 0.04 0.06 0.028 0.035 0.035Z', fill: 'skinShade' },   // thumb
        ],
        fist: [
          { d: 'M0 -0.045C0.06 -0.068 0.13 -0.064 0.16 -0.025C0.18 0.015 0.16 0.065 0.115 0.07C0.07 0.075 0.03 0.064 0 0.042Z', fill: 'skin' },
          { d: 'M0.16 -0.025C0.13 -0.03 0.12 0.0 0.13 0.03M0.155 0.035C0.13 0.035 0.12 0.05 0.125 0.065', stroke: 'skinShade', w: 0.012 },
          { d: 'M0.04 0.035C0.07 0.058 0.11 0.06 0.135 0.045C0.12 0.03 0.085 0.025 0.04 0.035Z', fill: 'skinShade' },   // thumb across
        ],
        open: [
          { d: 'M0.12 -0.035L0.185 -0.062M0.125 -0.012L0.215 -0.026', stroke: 'skinShade', w: 0.03 },                 // far fingers
          { d: 'M0 -0.045C0.05 -0.056 0.1 -0.056 0.125 -0.042L0.13 0.045C0.08 0.054 0.03 0.054 0 0.04Z', fill: 'skin' }, // palm
          { d: 'M0.12 0.012L0.228 0.014M0.112 0.034L0.212 0.058', stroke: 'skin', w: 0.031 },                          // near fingers
          { d: 'M0.035 0.035L0.095 0.098', stroke: 'skin', w: 0.034 },                                                 // thumb out
        ],
        point: [
          { d: 'M0 -0.045C0.055 -0.064 0.12 -0.06 0.145 -0.025C0.16 0.012 0.145 0.05 0.11 0.055C0.07 0.06 0.03 0.055 0 0.04Z', fill: 'skin' },
          { d: 'M0.12 0.03L0.245 0.036', stroke: 'skin', w: 0.03 },                                                    // index finger
          { d: 'M0.145 -0.025C0.12 -0.025 0.11 0.0 0.12 0.02', stroke: 'skinShade', w: 0.011 },
          { d: 'M0.04 0.03C0.07 0.05 0.1 0.054 0.125 0.045C0.11 0.032 0.08 0.025 0.04 0.03Z', fill: 'skinShade' },
        ],
        grip: [   // fingers wrapped round a handle that runs into the screen
          { d: 'M0 -0.045C0.06 -0.066 0.13 -0.062 0.158 -0.03C0.176 0 0.17 0.04 0.15 0.058C0.12 0.075 0.06 0.07 0 0.042Z', fill: 'skin' },
          { d: 'M0.112 -0.056C0.1 -0.02 0.1 0.03 0.115 0.066M0.14 -0.042C0.13 -0.01 0.13 0.03 0.142 0.062', stroke: 'skinShade', w: 0.01 },
          { d: 'M0.03 0.03C0.06 0.08 0.1 0.095 0.125 0.085C0.135 0.075 0.12 0.06 0.1 0.055C0.08 0.05 0.05 0.03 0.03 0.03Z', fill: 'skinShade' },
        ],
      },
      // eyes (head frame). `look: 1` parts follow the eye darts.
      eye: {
        open: [
          { d: oval(EX, EY, 0.052, 0.079), fill: 'eye', look: 1 },
          { d: oval(EX + 0.016, EY + 0.03, 0.018, 0.02), fill: 'white', look: 1 },
          { d: oval(EX - 0.014, EY - 0.032, 0.008, 0.008), fill: 'white', look: 1 },
          { d: `M${EX - 0.07} ${EY + 0.065}C${EX - 0.04} ${EY + 0.1} ${EX + 0.03} ${EY + 0.1} ${EX + 0.06} ${EY + 0.06}`, stroke: 'eye', w: 0.022 },
          { d: `M${EX - 0.065} ${EY + 0.07}L${EX - 0.1} ${EY + 0.085}`, stroke: 'eye', w: 0.016 },        // lash flick
        ],
        wide: [
          { d: oval(EX, EY + 0.005, 0.064, 0.092), fill: 'white' },
          { d: oval(EX + 0.01, EY, 0.04, 0.058), fill: 'eye', look: 1 },
          { d: oval(EX + 0.022, EY + 0.022, 0.013, 0.015), fill: 'white', look: 1 },
          { d: `M${EX - 0.075} ${EY + 0.08}C${EX - 0.04} ${EY + 0.12} ${EX + 0.03} ${EY + 0.12} ${EX + 0.065} ${EY + 0.08}`, stroke: 'eye', w: 0.02 },
          { d: `M${EX - 0.07} ${EY + 0.088}L${EX - 0.105} ${EY + 0.105}`, stroke: 'eye', w: 0.015 },
        ],
        closed: [
          { d: `M${EX - 0.065} ${EY + 0.01}C${EX - 0.035} ${EY - 0.03} ${EX + 0.03} ${EY - 0.03} ${EX + 0.058} ${EY + 0.01}`, stroke: 'eye', w: 0.022 },
          { d: `M${EX - 0.06} ${EY}L${EX - 0.095} ${EY - 0.012}`, stroke: 'eye', w: 0.016 },
        ],
        happy: [
          { d: `M${EX - 0.062} ${EY - 0.02}C${EX - 0.035} ${EY + 0.045} ${EX + 0.03} ${EY + 0.045} ${EX + 0.056} ${EY - 0.02}`, stroke: 'eye', w: 0.026 },
        ],
        sad: [
          { d: oval(EX, EY - 0.012, 0.05, 0.068), fill: 'eye', look: 1 },
          { d: oval(EX + 0.014, EY - 0.03, 0.013, 0.014), fill: 'white', look: 1 },
          { d: `M${EX - 0.08} ${EY + 0.12}L${EX - 0.08} ${EY + 0.015}C${EX - 0.04} ${EY + 0.045} ${EX + 0.03} ${EY + 0.04} ${EX + 0.07} ${EY + 0.02}L${EX + 0.07} ${EY + 0.12}Z`, fill: 'skin' },
          { d: `M${EX - 0.075} ${EY + 0.018}C${EX - 0.04} ${EY + 0.045} ${EX + 0.03} ${EY + 0.04} ${EX + 0.062} ${EY + 0.022}`, stroke: 'eye', w: 0.02 },
        ],
      },
      brow: {
        neutral: { d: 'M0.245 0.69C0.285 0.715 0.335 0.715 0.375 0.695', stroke: 'hairShade', w: 0.03 },
        up: { d: 'M0.245 0.725C0.285 0.765 0.335 0.765 0.375 0.74', stroke: 'hairShade', w: 0.03 },
        down: { d: 'M0.245 0.72C0.29 0.72 0.34 0.7 0.38 0.665', stroke: 'hairShade', w: 0.032 },
        worried: { d: 'M0.24 0.685C0.28 0.69 0.33 0.715 0.37 0.75', stroke: 'hairShade', w: 0.03 },
      },
      // mouths sit on the front of the face, back corner at about x = 0.37
      mouth: {
        neutral: { d: 'M0.39 0.285C0.42 0.282 0.445 0.288 0.462 0.295', stroke: 'mouth', w: 0.02 },
        smile: [{ d: 'M0.36 0.32C0.385 0.275 0.435 0.265 0.465 0.288', stroke: 'mouth', w: 0.021 },
          { d: 'M0.352 0.335L0.37 0.31', stroke: 'skinShade', w: 0.014 }],
        open: [
          { d: 'M0.468 0.305C0.44 0.312 0.39 0.322 0.362 0.33C0.37 0.26 0.42 0.215 0.462 0.225C0.474 0.25 0.476 0.28 0.468 0.305Z', fill: 'mouth' },
          { d: 'M0.395 0.26C0.41 0.235 0.44 0.228 0.46 0.235C0.462 0.25 0.45 0.262 0.43 0.266C0.415 0.268 0.4 0.266 0.395 0.26Z', fill: 'tongue' },
          { d: 'M0.468 0.305C0.44 0.31 0.41 0.316 0.39 0.32L0.392 0.305C0.42 0.302 0.45 0.298 0.47 0.293Z', fill: 'white' },
        ],
        o: [{ d: oval(0.443, 0.275, 0.024, 0.034), fill: 'mouth' }, { d: oval(0.446, 0.262, 0.012, 0.012), fill: 'tongue' }],
        worried: { d: 'M0.37 0.27C0.39 0.292 0.41 0.293 0.43 0.282C0.445 0.274 0.456 0.28 0.466 0.29', stroke: 'mouth', w: 0.02 },
        grit: [
          { d: 'M0.37 0.315L0.468 0.31L0.468 0.255L0.375 0.262Z', fill: 'mouth' },
          { d: 'M0.38 0.305L0.462 0.302L0.462 0.265L0.384 0.27Z', fill: 'white' },
          { d: 'M0.38 0.286L0.462 0.284', stroke: 'skinShade', w: 0.008 },
        ],
        sad: { d: 'M0.36 0.26C0.385 0.295 0.435 0.302 0.465 0.29', stroke: 'mouth', w: 0.02 },
      },
    },

    // spring chains (simulated). bone: head|neck|torso|pelvis; at: anchor in that bone's frame;
    // rest: direction in degrees in the bone frame (180 = straight back, 270 = straight down);
    // seg: segment lengths; width: one per point; curl: extra bend per segment in degrees;
    // stiff: 0 = hangs and streams freely, 1 = rigid; limit: max swing from rest (deg); shade: width
    // of the shade strip (0..1); layer: which draw layer (rig.js LAYERS). More fields: AUTHORING.md.
    chains: {
      ponytail: { bone: 'head', at: [-0.38, 0.98], rest: 165, curl: 24, seg: [0.15, 0.15, 0.13, 0.11],
        width: [0.11, 0.2, 0.19, 0.14, 0.04], fill: 'hair', shade: 0.45, shadeSide: 1, layer: 'back', stiff: 0.55, tip: 0.02 },
      scarf: { bone: 'torso', at: [-0.15, 0.66], rest: 228, curl: 4, seg: [0.13, 0.13, 0.13, 0.11],
        width: [0.13, 0.12, 0.12, 0.12, 0.13], fill: 'accent', shade: 0.4, shadeSide: 1, layer: 'back', stiff: 0.15, tip: 0 },
    },
  };
});

/* skins/classic-titan.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-titan'] = { name: 'classic-titan', extends: 'classic-mannequin',
    build:   { heads: 7.5, muscle: 1, shoulders: 1.1, chest: 1.05, waist: 0.7, neck: 0.14 },
    motion:  { weight: 0.45, energy: 1 },
    palette: { skin: '#c98a5e', suit: '#c98a5e', hair: '#1f1612', shoe: '#f2f2f2', vest: '#d62a2a', shorts: '#1c1c22', sock: '#ffffff', band: '#f5f5f5', num: '#ffffff', suitShade: '#a8694a' },
    parts:   {
      head: [
        { d: 'M-0.38 0.55C-0.4 0.85 -0.25 1 0.05 1C0.35 1 0.5 0.85 0.5 0.6L0.5 0.3C0.5 0.12 0.42 0 0.3 0L-0.15 0C-0.3 0 -0.36 0.2 -0.38 0.55Z', fill: 'skin' },
        { d: 'M0.5 0.5C0.55 0.45 0.55 0.4 0.5 0.36Z', fill: 'skin' },
        { d: 'M-0.1 0.5C-0.12 0.58 -0.15 0.6 -0.2 0.6C-0.25 0.5 -0.2 0.4 -0.1 0.42Z', fill: 'skinShade' },
        { swap: 'brow' }, { swap: 'eye' }, { swap: 'mouth' } ],
      hair: [
        { d: 'M-0.42 0.5L-0.4 0.92L-0.3 1.04L0.3 1.04L0.46 0.9L0.5 0.78C0.4 0.82 0.25 0.8 0.1 0.76C-0.1 0.7 -0.25 0.6 -0.3 0.45Z', fill: 'hair' },
        { d: 'M-0.43 0.6L0.5 0.78L0.5 0.66L-0.42 0.5Z', fill: 'band' },
        { d: 'M-0.43 0.55L-0.2 0.5L-0.28 0.4Z', fill: 'band' }
      ],
      torso: [
        { cover: [0, 0.12], loose: 0.04, fill: 'shorts' },
        { cover: [0.1, 0.98], loose: 0.03, fill: 'vest' },
        { d: 'M-0.12 1.15L0.14 1.15L0.14 1.1L0.0 0.75L-0.06 0.75L0.06 1.1L-0.12 1.1Z', fill: 'num' }
      ],
      leg: [ { cover: [0, 0.38], loose: 0.03, fill: 'shorts' },
             { cover: [0.8, 1.02], loose: 0.02, flat: 'start', fill: 'sock' } ]
    },
    chains:  { } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-toddler.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/classic-toddler.js - a toddler, 2.3 heads. Numbers only: extends the mannequin.
(function (g) { (g.CharSkins = g.CharSkins || {})['classic-toddler'] = { name: 'classic-toddler', extends: 'classic-mannequin',
  build: { heads: 2.3 }, motion: { age: 'baby', energy: 0.8, weight: 0.2 }, palette: { suit: '#e3a23c', suitShade: '#c38428', hair: '#c9a06a' }, }; })(typeof self !== 'undefined' ? self : this);

/* skins/classic-tot.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-tot'] = { name: 'classic-tot', extends: 'classic-mannequin',
    build:   { heads: 2.3 },
    motion:  { age: 'baby', energy: 0.8, weight: 0.2 },
    palette: { skin: '#f2c4a0', hair: '#e8c97a', shoe: '#f2c4a0', romper: '#f5c518', blush: '#ee8f84', outline: '#3a2a2a', white: '#ffffff' },
    parts:   {
      head: [
        { d: 'M-0.5 0.55C-0.5 0.18 -0.25 0 0.08 0C0.4 0 0.54 0.2 0.54 0.5C0.54 0.82 0.3 1 -0.02 1C-0.35 1 -0.5 0.85 -0.5 0.55Z', fill: 'skin' },
        { d: 'M-0.12 0.5C-0.2 0.55 -0.2 0.38 -0.1 0.36Z', fill: 'skinShade' },
        { d: 'M0.2 0.3C0.28 0.34 0.3 0.24 0.22 0.22C0.16 0.22 0.15 0.28 0.2 0.3Z', fill: 'blush', opacity: 0.8 },
        { swap: 'brow' }, { swap: 'eye' }, { swap: 'mouth' } ],
      hair: [
        { d: 'M-0.3 0.95C-0.1 1.02 0.2 1.0 0.35 0.9', stroke: 'hair', w: 0.045 },
        { d: 'M-0.1 0.98C0 1.1 0.15 1.12 0.15 1.04C0.15 0.98 0.06 0.98 0.07 1.03', stroke: 'hair', w: 0.045 },
        { d: 'M-0.35 0.85C-0.45 0.8 -0.47 0.7 -0.45 0.62', stroke: 'hair', w: 0.04 }
      ],
      torso: { cover: true, loose: 0.03, fill: 'romper' },
      arm: { cover: [0, 0.3], flat: 'end', fill: 'romper' },
      leg: { cover: [0, 0.35], fill: 'romper' }
    },
    swaps: { eye: {
      open: [ { d: 'M0.2 0.5A0.075 0.095 0 1 0 0.35 0.5A0.075 0.095 0 1 0 0.2 0.5Z', fill: 'outline' }, { d: 'M0.25 0.55A0.022 0.03 0 1 0 0.295 0.55A0.022 0.03 0 1 0 0.25 0.55Z', fill: 'white' } ],
      closed: [ { d: 'M0.2 0.48C0.24 0.44 0.31 0.44 0.35 0.48', stroke: 'outline', w: 0.045 } ],
      happy: [ { d: 'M0.2 0.47C0.24 0.54 0.31 0.54 0.35 0.47', stroke: 'outline', w: 0.045 } ] } },
    chains:  { } };
})(typeof self !== 'undefined' ? self : this);

/* skins/classic-vera.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (g) {
  (g.CharSkins = g.CharSkins || {})['classic-vera'] = { name: 'classic-vera', extends: 'classic-mannequin',
    build:   { heads: 7.6, chest: 0.72, waist: 0.52, hips: 0.78, arm: 0.1, leg: 0.16, neck: 0.085, bust: 0.06 },
    motion:  { weight: 0.1, energy: 0.5 },
    palette: { skin: '#6b4430', hair: '#16100e', shoe: '#2a2024', suit: '#0f8a5f', suitShade: '#0b6f4c', emerald: '#0f8a5f', gold: '#d9a93a' },
    parts:   {
      hair: [
        { d: 'M-0.5 0.5C-0.55 1.05 0 1.12 0.45 0.82C0.2 0.9 -0.05 0.88 -0.2 0.7C-0.3 0.6 -0.4 0.5 -0.5 0.5Z', fill: 'hair' },
        { d: 'M-0.3 0.95C-0.45 0.95 -0.5 1.2 -0.36 1.3C-0.2 1.4 0 1.35 0 1.2C0.02 1.0 -0.15 0.9 -0.3 0.95Z', fill: 'hair' },
        { d: 'M-0.3 1.2C-0.2 1.28 -0.05 1.28 0 1.2C-0.1 1.22 -0.2 1.2 -0.3 1.2Z', fill: 'hairShade' } ],
      torso: { cover: [0.0, 1.0], fill: 'emerald' },
      arm: { cover: [0, 0.97], loose: 0.03, fill: 'emerald' },
      skirt: { skirt: true, length: 0.93, flare: 0.12, fill: 'emerald', hem: { fill: 'gold', w: 0.07 } } },
    chains:  {
      strand: { bone: 'head', at: [-0.4, 0.8], rest: 230, seg: [0.25, 0.25], width: [0.07, 0.06, 0.03], fill: 'hair', stiff: 0.15 },
      earring: { bone: 'head', at: [0.0, 0.42], rest: 270, seg: [0.18, 0.15], width: [0.04, 0.07, 0.07], fill: 'gold', stiff: 0.1 } } };
})(typeof self !== 'undefined' ? self : this);

/* skins/cleopatra.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A queen of the Nile with a glossy black bob, a gold cobra circlet, a broad gold and turquoise collar and a white gown.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cleopatra', look: 'v2',
    body: { height: 1.68, weight: 0.15, bust: 0.35, neck: 1.1 },
    motion: { weight: 0.35, energy: 0.35, age: 'adult' },
    skin: '#a9663c',
    face: {
      eyes: { color: 'amber', w: 0.23, h: 0.24 },
      nose: { bridge: true }, jaw: 0.49, chin: 0.98, cheek: 0.9, smile: 0.3,
      lashes: true, lips: '#a32e3c', earrings: '#f4bc2c', blush: 0.5,
      brow: { t: 7, c: '#171220' },
    },
    hair: { style: 'bob', color: '#1b1626', fringe: 'full' },
    hat: { type: 'circlet', color: '#f4bc2c', gem: '#17a7a0' },
    wear: {
      top: { color: '#fbf5e6', sleeves: 0, length: 1.75, flare: 1.1, collar: 'none', trim: '#f4bc2c', hem: '#f4bc2c' },
      shawl: '#17a7a0',
      necklace: '#f4bc2c',
      pendant: { color: '#17a7a0', shape: 'ankh' },
      armor: { color: '#f4bc2c', trim: '#17a7a0', style: 'gold', parts: ['bracers', 'belt'] },
      sash: '#17a7a0',
      legs: { color: '#fbf5e6', length: 0.4 },
    },
    shoes: { style: 'sandal', color: '#d99a1e' },
  };
});

/* skins/cowardlylion.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The Cowardly Lion of the book: upright, great golden mane, worried brows, dark green waistcoat, red bow, tufted tail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cowardlylion', look: 'v2',
    body: { height: 1.86, weight: 0.5, belly: 0.35, muscle: 0.4, hunch: 0.2 },
    motion: { weight: 0.7, energy: 0.5, age: 'adult' },
    skin: '#e3ac54',
    face: { eyes: { color: 'brown' }, smile: 0.5, beast: { size: 1.12, palette: { coat: '#e3ac54', cream: '#fff0d0', mark: '#7a4420', inner: '#f3c6a0' }, skull: [[0, 0, 0, 0.98], [0.12, -0.32, -0.32, 0.62], [0.12, -0.32, 0.32, 0.62]], ears: { type: 'round', lon: 62, lat: 46, len: 0.42, w: 0.3, dir: [-0.12, 0.8, 0.56], fur: '#fff2de', over: true }, ruff: [{ f: -0.34, r: 1.75, u: -0.16, n: 21, spike: 0.13, long: 0.3, seed: 1, color: '#a8581f' }, { f: -0.18, r: 1.52, u: -0.08, n: 19, spike: 0.13, long: 0.24, seed: 5, color: '#c4742a' }, { f: -0.04, r: 1.3, u: 0, n: 17, spike: 0.11, long: 0.2, seed: 3, color: '#dc9438' }], muzzle: { len: 1.2, w0: 0.52, w1: 0.38, u0: -0.3, u1: -0.36, wide: 0.13, color: '#fff3dc', gape: 30, bridge: '#e3ac54', chin: 1 }, nose: { w: 0.24, h: 0.18, color: '#8a4438', rim: '#e8a48c' }, eyes: { lon: 31, lat: 8, w: 23, h: 27, c: ['#3a1c10', '#8a4a20', '#e0a860'], iris: 1.15, pupil: 0.55, brow: { up: 27, tilt: 1, w: 11, color: '#8f4a20' } } } },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#e3ac54', sleeves: 0, length: 0.02 },
      vest: { color: '#2f6b48', buttons: '#f2c14e' },
      legs: { color: '#e3ac54', length: 1.86, waist: true },
      bowtie: '#c8433a',
      tail: { type: 'cat', color: '#e3ac54', tip: '#a8581f' },
    },
    shoes: 'bare',
  };
});

/* skins/cowboy.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A lanky, easy-going cowboy with a tan hat, red bandana, blue shirt, leather vest and a star badge.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cowboy', look: 'v2',
    body: { height: 1.8, weight: 0.04, legs: 1.1, arms: 1.04, neck: 1.1 },
    motion: { weight: 0.55, energy: 0.3, age: 'adult' },
    skin: '#cf9268',
    face: {
      eyes: { color: 'blue', w: 0.185, h: 0.22 }, nose: 22, jaw: 0.6, chin: 1.08, cheek: 0.85, smile: 0.4,
      brow: { t: 10, c: '#5a371c' }, beard: 'stubble', beardColor: '#5a371c', cheekLines: true,
    },
    hair: { style: 'short', color: '#7a4a22', fringe: 'side' },
    hat: { type: 'cowboy', color: '#c99552', band: '#6a3a22' },
    wear: {
      top: { color: '#3f7fc4', sleeves: 1.8, collar: 'flat', buttons: 3, trim: '#dceafa' },
      vest: '#7a4426',
      legs: { color: '#3d4f74', length: 1.85, wide: 0.25 },
      belt: '#5a3018', scarf: { color: '#d8362f', length: 0.6 }, pendant: { color: '#ffd23f', shape: 'star' },
    },
    shoes: { style: 'cowboy', color: '#8a4a22', sole: '#3a1f10' },
  };
});

/* skins/cowgirl.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Cowgirl: long red-brown plait, coral hat and shirt, denim jeans, big buckle, coral boots, lasso, cheerful.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cowgirl', look: 'v2',
    body: { height: 1.7, weight: 0.2, bust: 0.35, hips: 1.05 },
    motion: { weight: 0.45, energy: 0.9, age: 'adult' },
    skin: '#e8aa80',
    face: { eyes: { color: 'green' }, nose: 13, jaw: 0.54, smile: 0.95, lashes: true, freckles: true, lips: '#d8584e', brow: { t: 8, c: '#8a3a1c' } },
    hair: { style: 'braid', color: '#a8421f', length: 2.0, tie: '#ffd23f', fringe: 'side' },
    hat: { type: 'cowboy', color: '#f4706a', band: '#fbf0dc' },
    wear: {
      top: { color: '#f4706a', sleeves: 1.35, length: 0.1, collar: 'flat', trim: '#fbf0dc', cuff: '#fbf0dc', buttons: 3, buttonColor: '#fbf0dc' },
      scarf: { color: '#fbf0dc', length: 0.6 },
      legs: { color: '#4a74b0', length: 1.85, wide: 0.2, waist: true, cuff: '#8fb0dc' },
      belt: '#6a3c22',
      pouch: { color: '#8a5230' },
      hold: { type: 'lasso', color: '#e8c478' },
    },
    shoes: { style: 'cowboy', color: '#e4584e', sole: '#7a2c28' },
  };
});

/* skins/cyberhacker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A cool young hacker with a magenta sidecut, a neon visor and a black jacket with glowing trim.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'cyberhacker', look: 'v2',
    body: { height: 1.66, weight: 0.08 },
    motion: { weight: 0.3, energy: 0.75, age: 'adult' },
    skin: '#e6b48f',
    face: { eyes: { color: 'violet' }, nose: 12, jaw: 0.5, smile: 0.35, mask: { type: 'visorband', color: '#3ff0e0' }, brow: { t: 8, c: '#7a1c56' }, earrings: '#3ff0e0', lips: '#8e3a72' },
    hair: { style: 'sidecut', color: '#e82f9a', fringe: 'side' },
    wear: {
      top: { color: '#262838', sleeves: 1.8, length: 0.45, loose: 1.6, collar: 'none', lapel: true, under: '#e82f9a', trim: '#3ff0e0', cuff: '#3ff0e0', hem: '#3ff0e0' },
      legs: { color: '#474b66', length: 1.85, wide: 0.7, cuff: '#e82f9a' },
      highcollar: '#262838',
      gloves: '#1c1d28',
      belt: '#e82f9a',
    },
    shoes: { style: 'sneaker', color: '#eef2f6', sole: '#3ff0e0' },
  };
});

/* skins/dadi.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A small, sharp grandmother in a cream sari with a blue border, round glasses and a silver bun.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dadi', look: 'v2',
    body: { height: 1.50, weight: 0.38, belly: 0.15, hunch: 0.3 },
    motion: { weight: 0.5, energy: 0.3, age: 'elder' },
    skin: '#b27a54',
    face: { eyes: { color: 'brown', w: 0.18, h: 0.21 }, nose: 18, jaw: 0.56, smile: 0.7, brow: { t: 7, c: '#d6d4da' }, glasses: '#2a2438', wrinkles: true, earrings: '#f2c14e', bindi: '#8a2036' },
    hair: { style: 'bun', color: '#d6d4da' },
    wear: {
      top: { color: '#2f5fa8', sleeves: 0.7, length: 0.1, collar: 'round' },
      legs: { type: 'skirt', color: '#f6ecd6', length: 1.88, wide: 0.5, hem: '#2f5fa8' },
      sari: { color: '#f6ecd6', trim: '#2f5fa8' },
      bangles: { color: '#f2b63c', trim: '#f2b63c' },
      cane: '#7a4a2b',
    },
    shoes: { style: 'slipper', color: '#8a4a34' },
  };
});

/* skins/demonhunter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A scarred demon hunter with long black hair, a dark coat with an ember hem, a bandolier and a katana.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'demonhunter', look: 'v2',
    body: { height: 1.75, weight: 0.1, shoulders: 1.1, muscle: 0.4, legs: 1.06 },
    motion: { weight: 0.45, energy: 0.4, age: 'adult' },
    skin: '#e8bd9c',
    face: { eyes: { color: 'amber', w: 0.2, h: 0.215 }, nose: { bridge: true }, jaw: 0.6, chin: 1.04, cheek: 0.86, scar: true, smile: -0.3, blush: 0, brow: { t: 12, c: '#17141f' } },
    hair: { style: 'long', color: '#231f30', length: 2.6, fringe: 'side' },
    wear: {
      top: { color: '#d9d2c4', sleeves: 1.8 },
      legs: { color: '#544c5e', length: 1.85 },
      robe: { color: '#2e2b44', trim: '#e4572e', open: true, length: 0.85 },
      bandolier: '#a4683a', belt: '#e4572e',
      hold: { type: 'katana', color: '#e4572e', gem: '#f2b63c', blade: '#dfe8f2' },
    },
    shoes: { style: 'tall', color: '#4a2c2a', cuff: '#e4572e' },
  };
});

/* skins/dj.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A DJ in a neon windbreaker with big headphones, shutter shades and a fat gold chain.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dj', look: 'v2',
    body: { height: 1.72, weight: 0.3, belly: 0.1 },
    motion: { weight: 0.4, energy: 0.85, age: 'adult' },
    skin: '#7a482e',
    face: {
      eyes: { color: 'brown' },
      nose: 20, jaw: 0.56, cheek: 0.96, smile: 0.75,
      beard: 'goatee', beardColor: '#1a1014', sunglasses: '#ff3f8e',
      brow: { t: 10, c: '#1a1014' },
    },
    hair: { style: 'buzz', color: '#1a1014' },
    hat: { type: 'headphones', color: '#f4f2f8', band: '#27d6d0' },
    wear: {
      top: { color: '#8a3ce6', sleeves: 1.8, length: 0.4, loose: 2, collar: 'turtle', trim: '#c8f534', cuff: '#c8f534', hem: '#27d6d0', pockets: true },
      vest: '#17c4c0',
      necklace: '#f8c32c',
      pendant: { color: '#f8c32c', shape: 'star' },
      legs: { color: '#27293a', length: 1.85, wide: 1.1, cuff: '#27d6d0' },
    },
    shoes: { style: 'sneaker', color: '#c8f534', sole: '#ffffff' },
  };
});

/* skins/doctor.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A kind doctor in a teal headscarf and glasses, a white coat over teal scrubs, with a stethoscope and clipboard.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'doctor', look: 'v2',
    body: { height: 1.7, weight: 0.25, bust: 0.25 },
    motion: { weight: 0.45, energy: 0.45, age: 'adult' },
    skin: '#c4875c',
    face: {
      eyes: { color: 'brown', w: 0.21, h: 0.255 },
      nose: 14, jaw: 0.52, cheek: 0.93, smile: 0.65,
      lashes: true, lips: '#a5484c', glasses: '#8a3a4a',
      brow: { t: 8, c: '#2a1a14' },
    },
    hair: { style: 'bun', color: '#2a1a14' },
    hat: { type: 'hood', color: '#1c8a92', point: 0 },
    wear: {
      top: { color: '#2ba7a4', sleeves: 1.8, length: 0.45, collar: 'none' },
      robe: { color: '#fbfaf6', trim: '#cfd8e2', open: true, length: 1 },
      stethoscope: true,
      legs: { color: '#1f8688', length: 1.85, wide: 0.6 },
      hold: { type: 'clipboard', color: '#b9793f' },
    },
    shoes: { style: 'sneaker', color: '#e86a72', sole: '#fff6ec' },
  };
});

/* skins/dorothy.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Dorothy of the 1900 book: two plaits, pink sunbonnet, blue and white gingham dress, white socks, silver shoes, basket.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dorothy', look: 'v2',
    body: { height: 1.34, weight: 0.14 },
    motion: { weight: 0.2, energy: 0.8, age: 'child' },
    skin: '#f6c6a4',
    face: { eyes: { color: 'blue', w: 0.235, h: 0.285 }, nose: 12, jaw: 0.52, smile: 0.7, lashes: true, lips: '#c2606a', freckles: true, brow: { t: 7, c: '#6a3f26' } },
    hair: { style: 'twinbraids', color: '#7a4526', tie: '#2f6cc0', length: 2.1 },
    hat: { type: 'bonnet', color: '#f29db2', trim: '#ffd9e2', band: '#e8708c' },
    wear: {
      top: { color: '#4f88d0', pattern: 'gingham', trim: '#fdf8ee', sleeves: 0.55, length: 0.1, collar: 'flat' },
      legs: { type: 'skirt', color: '#4f88d0', length: 1.08, wide: 1.6, pattern: 'gingham', trim: '#fdf8ee', waist: true },
      socks: { color: '#fbf3e6', length: 0.55 },
      hold: { type: 'basket', color: '#c98f4e' },
    },
    shoes: { style: 'shoe', color: '#c3d0e4', sole: '#7c8cab' },
  };
});

/* skins/duchess.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/duchess.js - The Duchess, tall and haughty: swept-up grey hair, plum gown, wide lilac hat, lilac gloves, pearls.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'duchess', look: 'v2',
    body: { height: 1.82, weight: 0.12, bust: 0.35, neck: 1.15, head: 0.95, shoulders: 0.95 },
    motion: { weight: 0.3, energy: 0.3, age: 'elder' },
    skin: '#f3d6c8',
    face: {
      eyes: { color: 'violet', w: 0.175, h: 0.2 },
      nose: 17, jaw: 0.47, chin: 1.08, cheek: 0.85, smile: -0.55,
      brow: { t: 5.5, c: '#77737f' },
      lips: '#9e2b56', lashes: true, earrings: '#f7f3ea', wrinkles: true,
    },
    hair: { style: 'chignon', color: '#bfc0ca', fringe: 'side' },
    hat: { type: 'widehat', color: '#c6a8ea', band: '#5e2258', feather: '#f7f3ea' },
    wear: {
      top: { color: '#5e2258', sleeves: 1.8, length: 1.75, flare: 2.2, collar: 'turtle', trim: '#c6a8ea', hem: '#c6a8ea' },
      legs: { color: '#5e2258', length: 0.4 },
      belt: '#c6a8ea',
      gloves: '#c6a8ea',
      necklace: '#f7f3ea',
    },
    shoes: { style: 'shoe', color: '#35143a' },
  };
});

/* skins/dulha.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The groom: a happy man with a short black beard, mustard kurta, pink stole over one shoulder and a pink dhoti.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dulha', look: 'v2',
    body: { height: 1.78, weight: 0.26, shoulders: 1.06 },
    motion: { weight: 0.45, energy: 0.6, age: 'adult' },
    skin: '#c2825a',
    face: { eyes: { color: 'brown' }, nose: 16, jaw: 0.6, smile: 0.8, brow: { t: 9, c: '#171016' }, beard: 'goatee', moustache: true, beardColor: '#171016', paint: { type: 'tilak', color: '#c8242f', dot: '#c8242f' } },
    hair: { style: 'short', color: '#171016' },
    wear: {
      top: { color: '#e2a41c', sleeves: 1.8, length: 1.0, collar: 'round', trim: '#fff0cc', buttons: 3, cuff: '#fff0cc' },
      legs: { type: 'dhoti', color: '#ee7ba4', length: 1.82, wide: 0.7 },
      drape: { color: '#e64c86', trim: '#ffd76a' },
    },
    shoes: { style: 'slipper', color: '#8a3a26' },
  };
});

/* skins/dulhan.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The bride: orange-red sari with a cream flowered border, pink dupatta, red flowers round a low bun, green bangles.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dulhan', look: 'v2',
    body: { height: 1.66, weight: 0.18, bust: 0.33, hips: 1.08 },
    motion: { weight: 0.35, energy: 0.45, age: 'adult' },
    skin: '#d39566',
    face: { eyes: { color: 'brown', w: 0.23, h: 0.275 }, nose: 0, jaw: 0.48, smile: 0.6, brow: { t: 6, c: '#1e1218' }, lashes: true, lips: '#c4263c', earrings: '#f0b42a', bindi: '#c8242f', tikka: '#d8243c', nosering: '#ffcf5a' },
    hair: { style: 'chignon', color: '#1e1218', tie: '#f0b42a', flowers: '#d81f38' },
    wear: {
      top: { color: '#c22a22', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#ffe9bc' },
      legs: { type: 'skirt', color: '#e8461f', length: 1.9, wide: 0.6, hem: '#ffe9bc' },
      sari: { color: '#e8461f', trim: '#ffe9bc' },
      stole: { color: '#f0609a', trim: '#ffe9bc' },
      necklace: '#f0b42a',
      beads: { color: '#f0b42a', arms: false, wrists: false },
      bangles: { color: '#1f9a52', trim: '#f0b42a' },
    },
    shoes: { style: 'chappal', color: '#c22a22' },
  };
});

/* skins/durga.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Durga, the warrior goddess: red and pink sari, tall golden crown, third eye, eight arms with her weapons and a lotus.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'durga', look: 'v2',
    body: { height: 1.84, weight: 0.22, muscle: 0.35, bust: 0.35, hips: 1.08, shoulders: 1.04, arms: 1.1 },
    motion: { weight: 0.5, energy: 0.5, age: 'adult' },
    skin: '#e9a86e',
    face: { eyes: { color: 'brown', w: 0.225, h: 0.27 }, nose: 0, jaw: 0.51, smile: 0.35, brow: { t: 8, c: '#24141c' }, lashes: true, lips: '#c0243a', earrings: '#f0b42a', thirdeye: true, nosering: '#ffcf5a' },
    hair: { style: 'long', color: '#1f1420', fringe: 'none', length: 1.9 },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#d8243c', trim: '#2f9e8f', tall: 1.35 },
    wear: {
      arms: { back: ['sabre', { hold: { type: 'lotus', color: '#f46a94' } }, 'discus', 'conch', 'mace', 'shield'] },
      back: { type: 'bow', color: '#8a5a2a', gem: '#f0b42a' },
      top: { color: '#c0185a', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#f0b42a' },
      legs: { type: 'skirt', color: '#cc1f2f', length: 1.9, wide: 0.6, hem: '#f0b42a' },
      sari: { color: '#cc1f2f', trim: '#f0b42a' },
      necklace: '#f0b42a',
      garland: { color: '#fff3dc', second: '#e8487a', length: 1.0 },
      bangles: { color: '#f0b42a', trim: '#cc1f2f' },
      anklets: { color: '#f0b42a' },
      hold: { type: 'trident', hand: 'far', color: '#a8702a' },
    },
    shoes: 'bare',
  };
});

/* skins/dwarfsmith.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A very stout little dwarf smith with a braided red beard, goggles, a leather apron, bare strong arms and a hammer.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'dwarfsmith', look: 'v2',
    body: { height: 1.22, weight: 0.75, muscle: 1, shoulders: 1.15, head: 1.04, hands: 1.15, feet: 1.1 },
    motion: { weight: 1, energy: 0.5, age: 'adult' },
    skin: '#d8936a',
    face: {
      eyes: { color: 'brown', w: 0.18, h: 0.21 }, nose: 28, jaw: 0.7, cheek: 1.02, smile: 0.5, blush: 1,
      brow: { t: 13, c: '#a8331c' }, beard: 'braided', moustache: 'big', beardColor: '#c4411f', wrinkles: true,
    },
    hair: { style: 'balding', color: '#c4411f' },
    hat: { type: 'goggles', color: '#d9a03c', band: '#4a3020', lens: '#8fe0f0' },
    wear: {
      top: { color: '#4f7a8a', sleeves: 0.35, length: 0.35, collar: 'round' },
      legs: { color: '#4c4250', length: 1.85, wide: 0.7 },
      apron: '#8a5530', belt: '#3a2418',
      armor: { color: '#6a4228', trim: '#d9a03c', style: 'leather', parts: ['bracers'] },
      hold: { type: 'hammer', color: '#9aa6b4', gem: '#8a5328', blade: '#b8c2ce' },
    },
    shoes: { style: 'boot', color: '#33231a' },
  };
});

/* skins/elfking.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// An elf king with long pale hair, pointed ears, a gold leaf crown and an emerald robe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'elfking', look: 'v2',
    body: { height: 1.86, weight: 0.08, shoulders: 1.08, neck: 1.1, legs: 1.06 },
    motion: { weight: 0.4, energy: 0.25, age: 'adult' },
    skin: '#f3d3bd',
    face: { eyes: { color: 'green', w: 0.2, h: 0.215 }, nose: { bridge: true }, jaw: 0.5, chin: 1.07, cheek: 0.86, ears: 'elf', smile: 0.1, brow: { t: 8, c: '#9a7a3a' } },
    hair: { style: 'long', color: '#fbeaa0', length: 2.0, fringe: 'none' },
    hat: { type: 'laurel', color: '#ffc62e', gem: '#3fd68a' },
    wear: {
      top: { color: '#f1e4b0', sleeves: 1.8, length: 1.7, flare: 1, collar: 'none', trim: '#e8ae2c', hem: '#e8ae2c' },
      legs: { color: '#1f7a54', length: 0.4 },
      robe: { color: '#17805a', trim: '#f2c14e', open: true, length: 1.7, bell: 1.4 },
      highcollar: '#f2c14e', belt: '#e8ae2c',
      pendant: { color: '#3fd68a', shape: 'diamond' },
    },
    shoes: { style: 'tall', color: '#6b4a2c', cuff: '#e8ae2c' },
  };
});

/* skins/elfmage.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A serene elf mage with long silver hair, a deep green robe with gold trim, a circlet and a glowing staff.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'elfmage', look: 'v2',
    body: { height: 1.76, weight: 0.02, neck: 1.12, legs: 1.06, shoulders: 0.94 },
    motion: { weight: 0.15, energy: 0.2, age: 'adult' },
    skin: '#f0cdb4',
    face: {
      eyes: { color: 'green', w: 0.21, h: 0.24 }, nose: { bridge: true }, jaw: 0.47, chin: 1.04, cheek: 0.86, smile: 0.2,
      brow: { t: 6, c: '#9aa4b8' }, ears: 'elf', lashes: true,
    },
    hair: { style: 'long', color: '#dfe6f2', length: 2.2, fringe: 'side' },
    hat: { type: 'circlet', color: '#f2c14e', gem: '#4ee0b0' },
    wear: {
      top: { color: '#dcecd2', sleeves: 1.8, length: 1.2, flare: 1, trim: '#f2c14e' },
      legs: { color: '#2c5a46', length: 1.85 },
      robe: { color: '#1f6b4a', trim: '#f2c14e', open: true, length: 1.75, bell: 1.4 },
      belt: '#f2c14e',
      hold: { type: 'staff', color: '#8a5a30', gem: '#5affc4' },
    },
    shoes: { style: 'boot', color: '#6a4526' },
  };
});

/* skins/factoryworker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// 1940s factory woman: red dotted headscarf knotted in front, dark curls, red lips, rolled denim-blue shirt, wrench.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'factoryworker', look: 'v2',
    body: { height: 1.68, weight: 0.24, bust: 0.35, muscle: 0.55 },
    motion: { weight: 0.5, energy: 0.8, age: 'adult' },
    skin: '#f3c09c',
    face: { eyes: { color: 'blue' }, nose: 13, jaw: 0.56, smile: 0.5, lashes: true, lips: '#c8262a', brow: { t: 9, c: '#3a2018', tilt: -0.3 } },
    hair: { style: 'curls', color: '#3a2018', fringe: 'side' },
    hat: { type: 'bandana', color: '#d42e2e', pattern: 'dots', knot: 'front' },
    wear: {
      top: { color: '#4f7fc0', sleeves: 1.3, length: 0.1, collar: 'flat', cuff: '#86ace0', buttons: 3, buttonColor: '#e8eef6', pockets: true },
      legs: { color: '#2f446e', length: 1.85, wide: 0.45, waist: true },
      belt: '#6a4028',
      hold: { type: 'wrench' },
    },
    shoes: { style: 'boot', color: '#6a4028' },
  };
});

/* skins/fairy.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A tiny barefoot fairy with pointed ears, bright wings, a petal-pink dress and a wand.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'fairy', look: 'v2',
    body: { height: 1.10, weight: 0.05, neck: 0.95 },
    motion: { weight: 0.05, energy: 0.95, age: 'child' },
    skin: '#8a5638',
    face: { eyes: { color: 'amber', w: 0.245, h: 0.295 }, lashes: true, nose: 0, jaw: 0.48, smile: 0.9, ears: 'elf', freckles: true, blush: 1, brow: { t: 6, c: '#2a1830' } },
    hair: { style: 'curly', color: '#3a2140' },
    hat: { type: 'circlet', color: '#fff0a8', gem: '#8fe3ff' },
    wear: {
      top: { color: '#e8579a', sleeves: 0, length: 0.8, flare: 2.4, ragged: true, trim: '#ffd3e4' },
      legs: { color: '#e8579a', length: 0.4 },
      belt: '#f2c14e',
      wings: { type: 'fairy', color: '#ffd98a', size: 1.25 },
      hold: { type: 'wand', color: '#f2c14e', gem: '#fff07a' },
    },
    shoes: 'bare',
  };
});

/* skins/finn.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'finn', look: 'v2',
    body: { height: 1.27, weight: 0, belly: 0, legs: 1.06, feet: 1.1, shoulders: 0.9 },
    motion: { weight: 0.15, energy: 0.9, age: 'child' },
    skin: '#e9ac82',
    face: {
      eyes: { color: 'green', w: 0.235, h: 0.285 },
      nose: 14, jaw: 0.5, chin: 0.93, cheek: 0.92, smile: 0.7,
      brow: { t: 8, c: '#8a3f1c' },
      freckles: true,
    },
    hair: { style: 'short', color: '#b8541f', cowlick: true, fringe: 'side' },
    wear: {
      top: { color: '#e9dfc4', sleeves: 1.35, length: 0.3, loose: 0.2, collar: 'round', trim: '#d9432f', stripes: '#4f7a4a' },
      legs: { color: '#6e5338', length: 0.95, wide: 0.8, cuff: '#8a7048' },
      socks: { color: '#d9432f', length: 0.62 },
      strap: { color: '#3d2b1f', bag: '#d9432f' },
    },
    shoes: { style: 'sneaker', color: '#4a3526', sole: '#e9dfc4' },
  };
});

/* skins/firefighter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A firefighter woman in a tan turnout coat with bright yellow stripes, a red helmet, tall boots and an axe on her back.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'firefighter', look: 'v2',
    body: { height: 1.8, weight: 0.3, belly: 0, muscle: 0.5, shoulders: 1.08, bust: 0.2 },
    motion: { weight: 0.65, energy: 0.65, age: 'adult' },
    skin: '#8d5637',
    face: {
      eyes: { color: 'brown', w: 0.215, h: 0.25 },
      nose: 16, jaw: 0.6, cheek: 0.92, smile: 0.4,
      lashes: true, lips: '#9c3f42',
      brow: { t: 9, c: '#1e1310' },
    },
    hair: { style: 'ponytail', color: '#1e1310', fringe: 'side' },
    hat: { type: 'fire', color: '#d92f27', trim: '#f6c22c' },
    wear: {
      top: { color: '#b07c3c', sleeves: 1.8, length: 0.8, loose: 1.5, collar: 'turtle', trim: '#e6f23a', cuff: '#e6f23a', hem: '#e6f23a', buttons: 3 },
      belt: '#e6f23a',
      gloves: '#3a2c28',
      legs: { color: '#8f6432', length: 1.85, wide: 1.2, cuff: '#e6f23a' },
      back: { type: 'axe', color: '#d92f27', gem: '#8a5327' },
    },
    shoes: { style: 'tall', color: '#24202a', cuff: '#f6c22c' },
  };
});

/* skins/flightinventor.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Flying-armour inventor, our own: a Black woman engineer in teal and copper powered armour, warm chest light, open visor, copper wrench.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'flightinventor', look: 'v2',
    body: { height: 1.76, weight: 0.18, bust: 0.3, muscle: 0.3 },
    motion: { weight: 0.6, energy: 0.7, age: 'adult' },
    skin: '#8a5434',
    face: { eyes: { color: 'amber', w: 0.225, h: 0.27 }, nose: 14, jaw: 0.52, smile: 0.8, lashes: true, lips: '#a8483f', brow: { t: 8, c: '#2a1a1c' } },
    hair: { style: 'curly', color: '#2a1a1c' },
    hat: { type: 'powered', color: '#1f8088', trim: '#d2854c', lens: '#16505a' },
    wear: {
      flightarmor: { color: '#1f8088', trim: '#d2854c', glow: '#ffd27a' },
      gloves: '#d2854c',
      hold: { type: 'wrench', color: '#d2854c' },
    },
    shoes: { style: 'boot', color: '#1f8088', sole: '#8a4a2a' },
  };
});

/* skins/gamer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A sleepy teenage gamer in headphones and a numbered hoodie, holding a mug of coffee.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'gamer', look: 'v2',
    body: { height: 1.70, weight: 0.05, hunch: 0.3, head: 1.05, neck: 0.95 },
    motion: { weight: 0.3, energy: 0.3, age: 'adult' },
    skin: '#f0c3a0',
    face: { eyes: { color: 'green', w: 0.22, h: 0.24 }, nose: 14, jaw: 0.52, bags: true, smile: 0.25, freckles: true, brow: { t: 8, c: '#5a3620' } },
    hair: { style: 'short', color: '#7a4a28', cowlick: true, fringe: 'full' },
    hat: { type: 'headphones', color: '#2b2e4a', band: '#38e0d0' },
    wear: {
      top: { color: '#7b55d9', sleeves: 1.8, length: 0.4, loose: 2, collar: 'hood', number: '7', cuff: '#38e0d0', trim: '#38e0d0' },
      legs: { color: '#5b6072', length: 1.85, wide: 0.8, cuff: '#3d4152' },
      hold: { type: 'coffee', color: '#f2b63c' },
    },
    shoes: { style: 'sneaker', color: '#f4f1ea', sole: '#38e0d0' },
  };
});

/* skins/ganesha.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Ganesha: elephant head with one broken tusk, round belly, orange dhoti and four arms with axe, lotus, sweets and blessing.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ganesha', look: 'v2',
    body: { height: 1.52, weight: 0.85, belly: 0.85, head: 1.04, legs: 0.92 },
    motion: { weight: 0.6, energy: 0.5, age: 'adult' },
    skin: '#e9a08c',
    face: {
      smile: 0.6, eyes: { color: 'brown' },
      beast: { trunk: { side: 'far', len: 0.95 }, tusks: { color: '#fff8ea', broken: 'near' }, ears: { type: 'fan' }, palette: { coat: '#e9a08c', inner: '#f8c2b4' } },
      paint: { type: 'tilak', color: '#fff3e0', dot: '#d8332c' },
    },
    hair: { style: 'bald' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#d8332c', trim: '#1f9d8a', tall: 0.85 },
    wear: {
      arms: { back: [{ hold: 'axe', side: 'far' }, { hold: { type: 'lotus', color: '#f27ea6' }, side: 'near' }] },
      legs: { type: 'dhoti', color: '#f07a1e', length: 1.78, wide: 1.1 },
      stole: { color: '#c8302c', trim: '#f6cf5a' },
      beads: { color: '#f0b42a', neck: false },
      hold: { type: 'sweets', hand: 'far' },
      anklets: { color: '#f0b42a' },
    },
    shoes: 'bare',
  };
});

/* skins/genie.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A big violet genie with flame hair, a curled moustache, gold bracers, a red sash and a smoke tail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'genie', look: 'v2',
    body: { height: 1.95, weight: 0.45, muscle: 0.9, shoulders: 1.15, belly: 0.1, head: 0.95 },
    motion: { weight: 0.6, energy: 0.65, age: 'adult' },
    skin: '#9a78d8',
    face: { eyes: { color: 'violet', w: 0.2, h: 0.23 }, nose: 22, jaw: 0.66, chin: 1.05, smile: 0.9, moustache: 'curl', beardColor: '#1c2250', earrings: '#ffcb3d', brow: { t: 12, c: '#1c2250' } },
    hair: { style: 'flame', color: '#ff8fa0', tie: '#ffe08a' },
    wear: {
      vest: '#f4e6d0',
      top: { color: '#9a78d8', sleeves: 0, length: 0.2, collar: 'none' },
      armor: { color: '#ffcb3d', trim: '#c2532c', style: 'gold', parts: ['bracers'] },
      sash: '#2f8f7a', belt: '#2f8f7a', necklace: '#ffcb3d',
      lower: 'smoke', lowerColor: '#9a78d8', lowerTrim: '#d8c6ff',
    },
  };
});

/* skins/ghost.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A friendly little ghost: a pale mint sheet with rosy cheeks and a pink bow.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ghost', look: 'v2',
    body: { height: 1.55, weight: 0.35, belly: 0, head: 1.08 },
    motion: { weight: 0.05, energy: 0.6, age: 'child' },
    skin: '#dcf5ec',
    face: { kind: 'ghost', color: '#dcf5ec', eyes: { color: 'violet', w: 0.24, h: 0.3 }, smile: 0.7, blush: 1 },
    hat: { type: 'bow', color: '#f0679a' },
    hair: { style: 'bald' },
    wear: { lower: 'ghost', lowerColor: '#dcf5ec', lowerTrim: '#a9ddd2' },
  };
});

/* skins/gladiator.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A powerful tanned gladiator with a red-crested helmet, gold shoulder, leather skirt, sandals, shield and spear.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'gladiator', look: 'v2',
    body: { height: 1.84, weight: 0.32, belly: 0, muscle: 1, shoulders: 1.15, hips: 0.92, neck: 0.9 },
    motion: { weight: 0.75, energy: 0.55, age: 'adult' },
    skin: '#bd7a4c',
    face: {
      eyes: { color: 'amber', w: 0.19, h: 0.22 }, nose: 20, jaw: 0.7, smile: 0.25, blush: 0,
      brow: { t: 12, c: '#2a1a12' }, beard: 'stubble', beardColor: '#2a1a12',
    },
    hair: { style: 'buzz', color: '#2a1a12' },
    hat: { type: 'galea', color: '#e2a93a', plume: '#d8342c' },
    wear: {
      top: { color: '#ecdfc4', sleeves: 0, length: 0.3 },
      legs: { type: 'skirt', color: '#8a4a28', length: 0.75, pattern: 'check', trim: '#6a351c' },
      armor: { color: '#e2a93a', trim: '#b97f22', style: 'gold', parts: ['shoulders', 'bracers', 'belt', 'greaves'] },
      bandolier: '#6a351c',
      back: { type: 'shield', color: '#b8332c', gem: '#f2bc3c' },
      hold: { type: 'spear', color: '#7a4a24', gem: '#d8342c', blade: '#dfe6ee' },
    },
    shoes: { style: 'sandal', color: '#6a351c' },
  };
});

/* skins/gnome.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A round old gnome with a tall red hat, a long white beard, a blue tunic and curled shoes.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'gnome', look: 'v2',
    body: { height: 0.95, weight: 0.75, head: 1.08, legs: 0.9, hands: 1.08 },
    motion: { weight: 0.6, energy: 0.6, age: 'elder' },
    skin: '#eba98a',
    face: { eyes: { color: 'blue', w: 0.2, h: 0.23 }, nose: 28, cheek: 1.03, smile: 0.8, blush: 1, wrinkles: true, beard: 'long', moustache: 'big', beardColor: '#f6f4ee', brow: { t: 13, c: '#f6f4ee' } },
    hair: { style: 'balding', color: '#f0ede6' },
    hat: { type: 'gnome', color: '#d9362f' },
    wear: {
      top: { color: '#3473c4', sleeves: 1.8, length: 0.65, flare: 1, trim: '#f2c14e', cuff: '#f2c14e', hem: '#f2c14e' },
      legs: { color: '#6b4a32', length: 1.85 },
      belt: '#3a2418',
    },
    shoes: { style: 'curl', color: '#8a4a24' },
  };
});

/* skins/goblin.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A skinny little goblin with huge ears, a fanged grin, a patched tunic and a lantern.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'goblin', look: 'v2',
    body: { height: 1.15, weight: 0, head: 1.12, hunch: 0.35, arms: 1.1, hands: 1.12, feet: 1.15 },
    motion: { weight: 0.1, energy: 0.95, age: 'child' },
    skin: '#8aab4e',
    face: { eyes: { color: 'amber', white: '#fff6a8', w: 0.24, h: 0.27 }, nose: 20, jaw: 0.46, chin: 1.06, cheek: 0.86, fangs: true, smile: 1, blush: 0, ears: 'goblin', brow: { t: 10, c: '#33421c' } },
    hair: { style: 'mohawk', color: '#5a3a6e' },
    wear: {
      top: { color: '#a8713f', sleeves: 0.6, length: 0.65, flare: 0.8, ragged: true },
      legs: { color: '#6a4b63', length: 1.2 },
      patches: '#e0a83c', belt: '#3c2618',
      hold: { type: 'lantern', color: '#6d7482', gem: '#ffd24a' },
    },
    shoes: 'bare',
  };
});

/* skins/gramps.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/gramps.js - Gramps, stooped, cheerful and forgetful: bald crown, white sides, glasses, brown jacket, mustard scarf.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'gramps', look: 'v2',
    body: { height: 1.64, weight: 0.4, belly: 0.3, hunch: 0.55, head: 1.12, legs: 0.93 },
    motion: { weight: 0.5, energy: 0.45, age: 'elder' },
    skin: '#e9a684',
    face: {
      eyes: { color: 'brown', w: 0.2, h: 0.245 },
      nose: 27, jaw: 0.57, chin: 0.94, cheek: 1.03, smile: 0.8,
      brow: { t: 11, c: '#f1efe8' },
      glasses: '#2d5d73', wrinkles: true, cheekLines: true,
    },
    hair: { style: 'balding', color: '#f1efe8' },
    wear: {
      top: { color: '#7d4a2c', sleeves: 1.8, length: 0.55, collar: 'flat', lapel: true, under: '#f3e7c6', trim: '#f3e7c6', buttons: 3, pockets: true },
      legs: { color: '#6f7787', length: 1.8, wide: 0.6, cuff: true },
      bowtie: '#eeaa1d',
      socks: { color: '#eeaa1d', length: 0.6 },
    },
    shoes: { style: 'slipper', color: '#8f2f2f' },
  };
});

/* skins/gran.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/gran.js - Gran, a small stooped old lady: lilac dress, plum shawl, dark beret, round glasses, cane.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'gran', look: 'v2',
    body: { height: 1.5, weight: 0.4, belly: 0.15, bust: 0.1, hunch: 0.45, head: 1.08 },
    motion: { weight: 0.55, energy: 0.35, age: 'elder' },
    skin: '#eebb9a',
    face: {
      eyes: { color: 'blue', w: 0.2, h: 0.24 },
      nose: 16, jaw: 0.56, chin: 0.95, cheek: 1.02, smile: 0.55, wrinkles: true, cheekLines: true,
      brow: { t: 7, c: '#a8a3a6' },
      lips: '#b4586a', glasses: '#3b3350', earrings: '#e8b642',
    },
    hair: { style: 'chignon', color: '#e9e6e1', fringe: 'side' },
    hat: { type: 'beret', color: '#3b3350' },
    wear: {
      top: { color: '#bfa3d9', sleeves: 1.8, length: 1.3, flare: 1.2, collar: 'round', trim: '#f4eef8' },
      legs: { color: '#bfa3d9', length: 0.4 },
      socks: { color: '#efe6f2', length: 0.9 },
      shawl: '#70518f',
      cane: '#7a5230',
    },
    shoes: { style: 'shoe', color: '#3b3350' },
  };
});

/* skins/greenalien.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A small curious green alien with huge dark eyes, antennae and a silver-violet suit.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'greenalien', look: 'v2',
    body: { height: 1.3, weight: 0.05, shoulders: 0.9, neck: 1.1 },
    motion: { weight: 0.15, energy: 0.6, age: 'child' },
    skin: '#8fd45e',
    face: { kind: 'alien', color: '#8fd45e', horns: 'antennae', hornColor: '#8fd45e', smile: 0.5 },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#a79bd8', sleeves: 1.8, length: 0.2, collar: 'turtle', trim: '#e3e6f4', cuff: '#e3e6f4', emblem: { type: 'star', color: '#ffe066', back: 'disc' } },
      legs: { color: '#8578bd', length: 1.85, wide: 0.1 },
      highcollar: '#d9dcef',
      belt: '#e3e6f4',
    },
    shoes: { style: 'boot', color: '#d9dcef', sole: '#6d5fa8' },
  };
});

/* skins/greyalien.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Roswell grey alien, our own design: small and thin, smooth grey skin, very big head, black almond eyes, plain silver one-piece suit.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'greyalien', look: 'v2',
    body: { height: 1.2, weight: 0, head: 1.15, neck: 1.15, shoulders: 0.82, hands: 1.1 },
    motion: { weight: 0.1, energy: 0.45, age: 'child' },
    skin: '#aeb4be',
    face: { kind: 'alien', color: '#aeb4be', smile: 0.3, eyes: { color: 'black' } },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#dfe6ee', sleeves: 1.85, length: 0.1, collar: 'round', trim: '#8fa4bc' },
      legs: { color: '#dfe6ee', length: 1.9, waist: true },
      belt: '#8fa4bc',
    },
    shoes: { style: 'boot', color: '#c4cfdc', sole: '#8fa4bc' },
  };
});

/* skins/grumpyboss.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A short-tempered, wide, bald boss with a big grey moustache, pinstripe suit, red tie and braces.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'grumpyboss', look: 'v2',
    body: { height: 1.7, weight: 0.8, shoulders: 1.12, neck: 0.85, legs: 0.92, head: 1.04 },
    motion: { weight: 0.95, energy: 0.3, age: 'adult' },
    skin: '#e59f82',
    face: {
      eyes: { color: 'black', w: 0.175, h: 0.17 },
      nose: 28, jaw: 0.7, cheek: 1.02, smile: -1,
      moustache: 'big', beardColor: '#6e6a72', wrinkles: true,
      brow: { t: 13, c: '#55515a', tilt: -0.9 },
    },
    hair: { style: 'bald', color: '#6e6a72' },
    wear: {
      top: { color: '#3d4260', sleeves: 1.8, length: 0.35, collar: 'flat', lapel: true, under: '#f6f3ea', pattern: 'check', trim: '#5d648a', buttons: 2 },
      tie: '#d42b2b',
      legs: { color: '#3d4260', length: 1.85, wide: 0.6 },
    },
    shoes: { style: 'shoe', color: '#2a1a16' },
  };
});

/* skins/hanuman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Hanuman: the strong and devoted monkey god, broad bare chest, gold crown, red waist cloth, long tail and mace.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'hanuman', look: 'v2',
    body: {"height": 1.84, "weight": 0.34, "belly": 0, "muscle": 1, "shoulders": 1.15, "arms": 1.04, "neck": 0.9},
    motion: {"weight": 0.7, "energy": 0.6, "age": "adult"},
    skin: "#e0924a",
    face: {"vanara": "#f8d6a6", "eyes": {"color": "amber", "w": 0.2, "h": 0.22}, "nose": 15, "jaw": 0.66, "chin": 1.03, "cheek": 0.96, "smile": 0.55, "brow": {"t": 13, "c": "#5a2c18"}, "paint": {"type": "tilak", "color": "#d8332c"}, "earrings": "#f0b42a", "blush": 0.6},
    hair: {"style": "wavy", "color": "#5a2c18", "fringe": "none"},
    hat: {"type": "mukut", "color": "#f0b42a", "gem": "#d8332c", "tall": 0.75},
    wear: {"legs": {"type": "dhoti", "color": "#f4a52a", "length": 1.15, "wide": 0.6}, "waistcloth": {"color": "#d0302a", "trim": "#f6cf5a"}, "necklace": "#f0b42a", "beads": "#8a2a22", "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "anklets": {"color": "#f0b42a"}, "tail": {"type": "monkey", "color": "#e0924a"}, "hold": {"type": "mace", "hand": "far"}},
    shoes: "bare",
  };
});

/* skins/harriettubman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Harriet Tubman: short and strong, plain red tied headwrap, ochre shawl, dark plum dress, sturdy boots, lantern.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'harriettubman', look: 'v2',
    body: { height: 1.56, weight: 0.3, belly: 0.05, bust: 0.4, shoulders: 1.06, muscle: 0.3 },
    motion: { weight: 0.7, energy: 0.5, age: 'adult' },
    skin: '#7d4b30',
    face: { eyes: { color: 'brown', w: 0.205, h: 0.245 }, nose: 15, jaw: 0.62, smile: 0.3, blush: 0.4, lips: '#8a4034', brow: { t: 9, c: '#241618', tilt: -0.15 } },
    hair: { style: 'curly', color: '#241618' },
    hat: { type: 'headwrap', color: '#b23a30' },
    wear: {
      top: { color: '#63304f', sleeves: 1.8, length: 0.1, collar: 'round', trim: '#f0e2c4', cuff: '#f0e2c4', buttons: 3 },
      legs: { type: 'skirt', color: '#63304f', length: 1.85, wide: 1, waist: true },
      belt: '#3a2230',
      shawl: '#d2973c',
      hold: { type: 'lantern', color: '#4a3a34', gem: '#ffd36a' },
    },
    shoes: { style: 'boot', color: '#3a2a26' },
  };
});

/* skins/headlesshorseman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The Headless Horseman: no head, high collar and mist, plum frock coat, cape, tall boots, glowing pumpkin.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'headlesshorseman', look: 'v2',
    body: { height: 1.86, weight: 0.24, muscle: 0.3, shoulders: 1.12 },
    motion: { weight: 0.7, energy: 0.5, age: 'adult' },
    skin: '#8f86a8',
    face: { kind: 'none', collar: '#3a2440', lining: '#a44ab0', mist: '#b9a6ec', embers: '#ffb347', clasp: '#f0b42a' },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#d8cfe0', sleeves: 1.8 },
      tailcoat: { color: '#66305e', under: '#2e2438', cuffs: '#2e2438', buttons: '#f0b42a', length: 1.15, frock: true },
      cape: { color: '#2c2138', length: 1.15 },
      legs: { color: '#3a3248', length: 1.6 },
      gloves: '#2e2438',
      hold: { type: 'pumpkin', color: '#f0802a', gem: '#ffd95a', hand: 'near' },
    },
    shoes: { style: 'tall', color: '#1c1620' },
  };
});

/* skins/healer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A gentle healer in a white and mint robe with a gem circlet, a heart emblem and a book of remedies.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'healer', look: 'v2',
    body: { height: 1.66, weight: 0.3, belly: 0, bust: 0.35 },
    motion: { weight: 0.3, energy: 0.25, age: 'adult' },
    skin: '#b57a56',
    face: {
      eyes: { color: 'brown', w: 0.225, h: 0.27 }, nose: 16, jaw: 0.52, cheek: 0.98, smile: 0.55, lashes: true, blush: 1,
      brow: { t: 7, c: '#2e1a12' }, lips: '#a4514a',
    },
    hair: { style: 'braid', color: '#3a2118', length: 1.8, fringe: 'side', tie: '#38b596' },
    hat: { type: 'circlet', color: '#f2c14e', gem: '#ff6f7d' },
    wear: {
      top: { color: '#f8f5ea', sleeves: 1.8, length: 1.6, flare: 1.4, collar: 'round', trim: '#38b596', hem: '#38b596', bell: 1.2, emblem: { type: 'heart', color: '#ef5f6f', back: 'disc' } },
      legs: { color: '#f8f5ea', length: 0.4 },
      shawl: '#7fd6bc', belt: '#38b596',
      hold: { type: 'book', color: '#2f8f78', gem: '#f2c14e' },
    },
    shoes: { style: 'boot', color: '#2f8f78' },
  };
});

/* skins/hoodthief.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A hooded thief with glowing eyes, a face cloth, crossed belts and a lantern.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'hoodthief', look: 'v2',
    body: { height: 1.68, weight: 0.08, shoulders: 1.05, legs: 1.06, hunch: 0.15 },
    motion: { weight: 0.2, energy: 0.45, age: 'adult' },
    skin: '#44303e',
    face: { eyes: { color: 'amber', glow: '#ffd75a', w: 0.205, h: 0.22 }, mask: { type: 'ninja', color: '#1f4a50' }, brow: { t: 9, c: '#15262b' }, jaw: 0.5, smile: 0 },
    hair: { style: 'bald' },
    hat: { type: 'hood', color: '#2a7072', trim: '#e0b154', shadow: false, point: 0.7 },
    wear: {
      top: { color: '#2a5d63', sleeves: 1.8, length: 0.55, flare: 1, ragged: true, trim: '#e0b154' },
      legs: { color: '#453a4e', length: 1.85 },
      bandolier: '#8a5a32', belt: '#8a5a32', gloves: '#6e4630',
      cape: { color: '#1f4a50', length: 0.8 },
      hold: { type: 'lantern', color: '#c8913a', gem: '#ffe27a' },
    },
    shoes: { style: 'tall', color: '#6e4630', cuff: '#a5714a' },
  };
});

/* skins/huckfinn.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Huckleberry Finn: thin, dark messy hair, ragged straw hat, torn oversized blue-grey shirt, patched trousers on a rope, bare feet, fishing rod.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'huckfinn', look: 'v2',
    body: { height: 1.5, weight: 0.04, legs: 1.05 },
    motion: { weight: 0.2, energy: 0.6, age: 'child' },
    skin: '#d9a078',
    face: { eyes: { color: 'grey', w: 0.22, h: 0.25 }, nose: 13, jaw: 0.48, cheek: 0.88, smile: 0.45, freckles: true, brow: { t: 8, c: '#33231c' } },
    hair: { style: 'short', color: '#3a261c', fringe: 'full', cowlick: true },
    hat: { type: 'straw', color: '#c99a48', ragged: true, band: '#6a4a30' },
    wear: {
      top: { color: '#7b93a8', sleeves: 1.55, length: 0.42, loose: 1.6, ragged: true, collar: 'round', trim: '#5a7188', cuff: true },
      legs: { color: '#6e5a44', length: 1.5, wide: 0.5, waist: true },
      patches: '#b0613a',
      belt: '#e0c184',
      hold: { type: 'fishingrod', color: '#8a5a34' },
    },
    shoes: 'bare',
  };
});

/* skins/jazztrumpeter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Jazz trumpeter, New Orleans 1930s: burgundy double-breasted suit, small-brim hat, bow tie, white handkerchief, golden trumpet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'jazztrumpeter', look: 'v2',
    body: { height: 1.72, weight: 0.48, belly: 0.2, shoulders: 1.05 },
    motion: { weight: 0.55, energy: 0.75, age: 'adult' },
    skin: '#6c4130',
    face: { eyes: { color: 'brown', w: 0.21, h: 0.255 }, nose: 25, jaw: 0.62, chin: 0.95, cheek: 1.03, smile: 1, lips: '#94483e', brow: { t: 9, c: '#171012' }, blush: 0.6 },
    hair: { style: 'buzz', color: '#171012' },
    hat: { type: 'fedora', color: '#4a2430', band: '#f2c14e' },
    wear: {
      top: { color: '#8e2440', sleeves: 1.8, length: 0.45, lapel: true, under: '#fbf3df', double: true, cuff: '#fbf3df' },
      bowtie: '#f2c14e',
      legs: { color: '#7a1f38', length: 1.85, wide: 0.45 },
      hold: { type: 'trumpet', hand: 'far' },
      hold2: { type: 'handkerchief', hand: 'near' },
    },
    shoes: { style: 'shoe', color: '#2a1a18', sole: '#fbf3df' },
  };
});

/* skins/jogi.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A wandering sadhu: skin grey with ash, matted hair coiled high, white forehead lines, a trident.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'jogi', look: 'v2',
    body: { height: 1.78, weight: 0.12, belly: 0, muscle: 0.45, shoulders: 1.05 },
    motion: { weight: 0.45, energy: 0.4, age: 'adult' },
    skin: '#b3a49c',
    face: { eyes: { color: 'amber', w: 0.195, h: 0.235 }, nose: 19, jaw: 0.54, cheek: 0.88, smile: 0.2, brow: { t: 10, c: '#4a3a34', tilt: -0.25 }, beard: 'long', moustache: 'big', beardColor: '#5b473d', paint: { type: 'tilak', color: '#f6f1e6', dot: '#c8242f' }, earrings: '#c98a3c' },
    hair: { style: 'jata', length: 2.1, color: '#5b473d', tie: '#8a4424' },
    wear: {
      legs: { type: 'dhoti', color: '#c8452a', length: 1.35, wide: 1.6 },
      beads: '#8a4424',
      hold: { type: 'trident', color: '#c98a3c' },
    },
    shoes: 'bare',
  };
});

/* skins/johnhenry.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// John Henry: powerful railroad man, sand work shirt with rolled sleeves, braces, red neckerchief, steel hammer.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'johnhenry', look: 'v2',
    body: { height: 1.98, weight: 0.34, belly: 0, muscle: 1, shoulders: 1.2, hands: 1.08 },
    motion: { weight: 0.9, energy: 0.5, age: 'adult' },
    skin: '#7a4a30',
    face: { eyes: { color: 'brown', w: 0.2, h: 0.24 }, nose: 24, jaw: 0.7, chin: 1.04, cheek: 0.92, smile: 0.55, brow: { t: 12, c: '#1d1416' }, beard: 'stubble', beardColor: '#1d1416', lips: '#8a4438' },
    hair: { style: 'buzz', color: '#1d1416' },
    wear: {
      top: { color: '#e0bd84', sleeves: 1.3, length: 0.1, collar: 'flat', cuff: '#c59a60', buttons: 3, buttonColor: '#7a5230' },
      legs: { color: '#74492f', length: 1.85, wide: 0.35, waist: true },
      braces: '#3a4a6a', belt: '#3a2418',
      scarf: { color: '#c8382f', length: 0.6 },
      hold: { type: 'steelhammer', color: '#b8793f', gem: '#6d788a' },
    },
    shoes: { style: 'boot', color: '#3a261e', sole: '#1c120e' },
  };
});

/* skins/johnnyappleseed.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Johnny Appleseed: thin and merry, tin pot hat, long brown hair and beard, sacking shirt, ragged trousers, bare feet, seed sack.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'johnnyappleseed', look: 'v2',
    body: { height: 1.74, weight: 0.04, neck: 1.08 },
    motion: { weight: 0.3, energy: 0.75, age: 'adult' },
    skin: '#e8ab80',
    face: { eyes: { color: 'green' }, nose: 20, jaw: 0.52, cheek: 0.86, smile: 0.85, brow: { t: 9, c: '#6a3c20' }, beard: 'full', beardColor: '#8a4e2a' },
    hair: { style: 'long', color: '#8a4e2a', length: 1.3, fringe: 'none' },
    hat: { type: 'pot', color: '#93a1ad' },
    wear: {
      top: { color: '#cda971', sleeves: 1.4, length: 0.45, ragged: true, collar: 'round', trim: '#8a6a40', cuff: '#a8844f' },
      patches: '#c8503a',
      legs: { color: '#5d7a45', length: 1.35, cuff: '#7d9a5a' },
      belt: '#e8d29a',
      hold: { type: 'sack', color: '#a8743f', hand: 'far' },
    },
    shoes: 'bare',
  };
});

/* skins/kai.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/kai.js - Kai, a lively boy of about ten: cowlick, long red scarf, blue tunic, wooden toy sword.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kai', look: 'v2',
    body: { height: 1.36, weight: 0.12, head: 1.04 },
    motion: { weight: 0.25, energy: 0.9, age: 'child' },
    skin: '#f2c29b',
    face: {
      eyes: { color: 'brown', w: 0.235, h: 0.285 },
      nose: 13, jaw: 0.56, chin: 0.96, smile: 0.6, freckles: true,
      brow: { t: 9, c: '#2d2433' },
    },
    hair: { style: 'short', color: '#2d2433', fringe: 'side', cowlick: true },
    wear: {
      top: { color: '#3d6fb8', sleeves: 1.35, length: 0.6, flare: 1, collar: 'round', trim: '#2b5392' },
      legs: { color: '#dcc79c', length: 1.85, wide: 0.6 },
      belt: '#6b4226',
      scarf: { color: '#d4372d', length: 1.7 },
      sword: true,
    },
    shoes: { style: 'boot', color: '#8c5a35', sole: '#43291b', cuff: '#b07a4c' },
  };
});

/* skins/kali.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Kali, the fierce and protecting mother: deep blue skin, long loose black hair, maroon sari, red hibiscus garland, four arms.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kali', look: 'v2',
    body: { height: 1.78, weight: 0.16, muscle: 0.5, bust: 0.3, hips: 1.04 },
    motion: { weight: 0.45, energy: 0.65, age: 'adult' },
    skin: '#35698c',
    face: { eyes: { color: 'amber', w: 0.235, h: 0.27 }, nose: 0, jaw: 0.47, chin: 0.98, smile: 0.2, brow: { t: 9, c: '#0e0a16', tilt: -0.45 }, lashes: true, lips: '#d0243c', earrings: '#f0b42a', thirdeye: true, bindi: false },
    hair: { style: 'curls', color: '#120e1a', length: 2.6, fringe: 'none' },
    wear: {
      arms: { back: ['sabre', { pose: 'bless' }] },
      top: { color: '#5e1030', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#e0a02c' },
      legs: { type: 'skirt', color: '#74123a', length: 1.85, wide: 0.6, hem: '#e0a02c' },
      sari: { color: '#74123a', trim: '#e0a02c' },
      garland: { color: '#e0262f', second: '#ff5a48', leaf: '#3f8a45', length: 1.8 },
      necklace: '#f0b42a',
      bangles: { color: '#f0b42a', trim: '#e0262f' },
      anklets: { color: '#f0b42a' },
      hold: { type: 'trident', hand: 'far', color: '#a8702a' },
    },
    shoes: 'bare',
  };
});

/* skins/kartikeya.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Kartikeya: the young warrior, golden skin, peacock-feather crown, red dhoti, green waist cloth and a tall spear.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kartikeya', look: 'v2',
    body: { height: 1.77, weight: 0.14, belly: 0, muscle: 0.55, shoulders: 1.06, head: 1.03 },
    motion: { weight: 0.35, energy: 0.75, age: 'adult' },
    skin: '#e8b05e',
    face: { eyes: { color: 'amber', w: 0.21, h: 0.24 }, nose: 0, jaw: 0.58, chin: 1.0, blush: 0.4, smile: 0.5, brow: { t: 11, c: '#2a1812', tilt: -0.3 }, earrings: '#f0b42a', bindi: '#c8302c' },
    hair: { style: 'curls', length: 1.1, color: '#2a1812' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#1f8a55', trim: '#d8332c', tall: 0.85, feather: true },
    wear: {
      legs: { type: 'dhoti', color: '#cf2f28', length: 1.7, wide: 0.5 },
      waistcloth: { color: '#1f8a55', trim: '#f6cf5a' },
      sash: '#1f8a55',
      beads: { color: '#f0b42a' },
      anklets: { color: '#f0b42a' },
      hold: { type: 'spear', hand: 'far', color: '#8a4a22' },
    },
    shoes: 'bare',
  };
});

/* skins/kingarthur.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A noble king with a short beard, gold crown, steel plate armour, royal blue cape and sword.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kingarthur', look: 'v2',
    body: { height: 1.84, weight: 0.3, belly: 0, muscle: 0.6, shoulders: 1.12 },
    motion: { weight: 0.75, energy: 0.4, age: 'adult' },
    skin: '#e0a47c',
    face: { eyes: { color: 'blue', w: 0.2, h: 0.245 }, nose: 18, jaw: 0.64, smile: 0.4, brow: { t: 11, c: '#6b3f1e' }, beard: 'full', moustache: true, beardColor: '#8a5428' },
    hair: { style: 'wavy', color: '#8a5428', fringe: 'none', length: 1.2 },
    hat: { type: 'crown', color: '#f5c02c', gem: '#e23b4e', trim: '#3f8fe0' },
    wear: {
      top: { color: '#2b4fb8', sleeves: 1.8, length: 0.7, collar: 'none', trim: '#f5c02c', hem: '#f5c02c' },
      legs: { color: '#59627a', length: 1.85 },
      armor: { color: '#c3cddc', trim: '#f5c02c', style: 'plate' },
      cape: { color: '#2b4fb8', length: 1.05 },
      furcollar: '#f6f2e8',
      hold: { type: 'sword', color: '#6b3b22', blade: '#e6eef8', gem: '#f5c02c' },
    },
    shoes: { style: 'plated', color: '#aab5c8', sole: '#59627a' },
  };
});

/* skins/kisan.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A village farmer: bright red turban, white moustache, plain shirt and dhoti, and a long bamboo stick.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kisan', look: 'v2',
    body: { height: 1.76, weight: 0.14, shoulders: 1.05 },
    motion: { weight: 0.5, energy: 0.45, age: 'adult' },
    skin: '#96603c',
    face: { eyes: { color: 'brown', w: 0.185, h: 0.225 }, nose: 22, jaw: 0.58, cheek: 0.88, smile: 0.5, brow: { t: 11, c: '#e4e0dc' }, moustache: 'big', beardColor: '#e4e0dc', wrinkles: true },
    hair: { style: 'short', color: '#d6d2cf' },
    hat: { type: 'turban', color: '#d8283a', band: '#f2b63c', plain: true },
    wear: {
      top: { color: '#fbf4e0', sleeves: 1.5, length: 0.7, flare: 0.3, buttons: 2, collar: 'round' },
      legs: { type: 'dhoti', color: '#f1e4c6', length: 1.6, wide: 2 },
      hold: { type: 'pole', color: '#c9964a' },
    },
    shoes: { style: 'curl', color: '#8a4a2b', bell: '#8a4a2b' },
  };
});

/* skins/knight.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A noble knight in steel plate over a blue tunic, with an ember plume, a sword and a shield.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'knight', look: 'v2',
    body: { height: 1.84, weight: 0.3, belly: 0, muscle: 0.6, shoulders: 1.12 },
    motion: { weight: 0.8, energy: 0.45, age: 'adult' },
    skin: '#eab691',
    face: {
      eyes: { color: 'green', w: 0.2, h: 0.245 }, nose: 20, jaw: 0.68, chin: 1.03, smile: 0.4,
      brow: { t: 10, c: '#8a5a24' },
    },
    hair: { style: 'short', color: '#c08a3e' },
    hat: { type: 'knight', color: '#b9c3d0', plume: '#f0672c' },
    wear: {
      top: { color: '#2b5cb0', sleeves: 1.8, length: 0.6, collar: 'round', trim: '#f2bc3c', emblem: { type: 'star', color: '#f2bc3c', back: 'shield' } },
      legs: { color: '#6d7789', length: 1.95 },
      armor: { color: '#b9c3d0', trim: '#f2bc3c', style: 'plate', parts: ['shoulders', 'bracers', 'belt', 'greaves'] },
      back: { type: 'shield', color: '#2b5cb0', gem: '#f2bc3c' },
      hold: { type: 'sword', gem: '#f2bc3c', blade: '#e4ebf2' },
    },
    shoes: { style: 'plated', color: '#8f9aab' },
  };
});

/* skins/krishna.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Krishna, the flute player: blue skin, dark curls, a peacock-feather crown, yellow dhoti, red shoulder cloth and a white garland.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'krishna', look: 'v2',
    body: {"height": 1.74, "weight": 0.14, "muscle": 0.25},
    motion: {"weight": 0.3, "energy": 0.6, "age": "adult"},
    skin: "#78b4ea",
    face: {"eyes": {"color": "brown", "w": 0.23, "h": 0.275}, "nose": 0, "jaw": 0.5, "smile": 0.75, "brow": {"t": 7, "c": "#1c1830"}, "lashes": true, "lips": "#c4566a", "earrings": "#f0b42a", "paint": {"type": "naam", "color": "#fff3e0", "dot": "#d8332c"}},
    hair: {"style": "curls", "color": "#1f1a33", "length": 1.15},
    hat: {"type": "mukut", "color": "#f0b42a", "gem": "#d8332c", "tall": 0.65, "feather": true},
    wear: {"legs": {"type": "dhoti", "color": "#f7c531", "length": 1.75, "wide": 0.7}, "stole": {"color": "#d8332c", "trim": "#f6cf5a"}, "garland": {"color": "#fff6e6", "second": "#f4a9b8", "length": 1.7}, "hold": {"type": "flute", "hand": "near"}, "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "anklets": {"color": "#f0b42a"}},
    shoes: "bare",
  };
});

/* skins/kubera.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Kubera, keeper of treasure: very round and jolly, warm gold skin, moustache, green dhoti, many necklaces and a pot of coins.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'kubera', look: 'v2',
    body: { height: 1.52, weight: 1, belly: 1, shoulders: 1.08, head: 1.1, neck: 0.85, legs: 0.9 },
    motion: { weight: 0.85, energy: 0.35, age: 'adult' },
    skin: '#e8a74c',
    face: { eyes: { color: 'brown', w: 0.19, h: 0.22 }, nose: 22, jaw: 0.7, cheek: 1.03, chin: 0.92, smile: 0.8, brow: { t: 10, c: '#3a2014' }, moustache: 'curl', beardColor: '#2c1a14', earrings: '#ffd23c', paint: { type: 'tilak', color: '#c8242f', dot: '#c8242f' } },
    hair: { style: 'long', color: '#2c1a14', fringe: 'none', length: 1.1 },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#1f9d6a', trim: '#d8243c', tall: 0.7 },
    wear: {
      legs: { type: 'dhoti', color: '#17804f', length: 1.78, wide: 1.4 },
      waistcloth: { color: '#c8322f', trim: '#ffd23c' },
      stole: { color: '#c8322f', trim: '#ffd23c' },
      necklace: '#ffd23c',
      beads: { color: '#f6e3b0' },
      garland: { color: '#ffd23c', second: '#1f9d6a', length: 0.7 },
      bangles: { color: '#ffd23c', trim: '#17804f' },
      anklets: { color: '#ffd23c' },
      hold: { type: 'goldpot', hand: 'far' },
    },
    shoes: 'bare',
  };
});

/* skins/ladyliberty.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Lady Liberty come alive: copper green all over, rayed diadem, pleated long gown with a drape, torch and tablet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ladyliberty', look: 'v2',
    body: { height: 2.05, weight: 0.2, bust: 0.35, neck: 1.05 },
    motion: { weight: 0.9, energy: 0.3, age: 'adult' },
    skin: '#8fd0b8',
    face: { eyes: { color: 'green' }, nose: 16, jaw: 0.54, smile: 0.25, lashes: true, blush: 0.15, blushColor: '#4a9a88', lips: '#4f9c86', brow: { t: 8, c: '#3f8a78' } },
    hair: { style: 'wavy', color: '#5fa890', length: 1.1, fringe: 'none' },
    hat: { type: 'liberty', color: '#6fb9a0' },
    wear: {
      top: { color: '#72bda4', sleeves: 0.7, length: 1.8, flare: 1.3, trim: '#4f9c86', collar: 'round' },
      legs: { type: 'skirt', color: '#72bda4', length: 1.7 },
      toga: { color: '#94d4bd', trim: '#4f9c86' },
      belt: '#4f9c86',
      hold: { type: 'torch', color: '#4f9c86', gem: '#f2c14e', hand: 'far', raise: true },
      hold2: { type: 'tablet', color: '#a6dcc8', hand: 'near' },
    },
    shoes: { style: 'sandal', color: '#4f9c86' },
  };
});

/* skins/lakshman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Lakshman, the younger brother of Rama: fair, slim and alert, in orange-red, with bow and quiver.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'lakshman', look: 'v2',
    body: {"height": 1.76, "weight": 0.08, "belly": 0, "muscle": 0.45},
    motion: {"weight": 0.4, "energy": 0.7, "age": "adult"},
    skin: "#eab48a",
    face: {"eyes": {"color": "brown", "w": 0.215, "h": 0.255}, "nose": 0, "jaw": 0.52, "smile": 0.2, "brow": {"t": 9, "c": "#2a1a14", "tilt": -0.2}, "earrings": "#f0b42a", "paint": {"type": "naam", "color": "#d8332c", "dot": "#fff3e0"}},
    hair: {"style": "bun", "color": "#2e1d16", "tie": "#d8332c", "fringe": "none"},
    wear: {"legs": {"type": "dhoti", "color": "#d9442a", "length": 1.75, "wide": 0.5}, "stole": {"color": "#e8622a", "trim": "#f6cf5a"}, "necklace": "#f0b42a", "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "hold": {"type": "bow", "hand": "far", "color": "#b9702a"}, "back": {"type": "quiver", "color": "#3f6a3a", "gem": "#f6cf5a"}},
    shoes: "bare",
  };
});

/* skins/lakshmi.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Lakshmi: red and gold sari, crown and golden aura, four arms with two lotuses, a pot of gold and blessing.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'lakshmi', look: 'v2',
    body: { height: 1.68, weight: 0.2, bust: 0.35, hips: 1.08 },
    motion: { weight: 0.35, energy: 0.4, age: 'adult' },
    skin: '#eab58a',
    face: { eyes: { color: 'brown', w: 0.225, h: 0.27 }, nose: 0, jaw: 0.48, smile: 0.6, brow: { t: 6, c: '#2a1614' }, lashes: true, lips: '#c8202e', earrings: '#f6c23a', bindi: '#c8242f', nosering: '#ffcf5a', aura: { color: '#f8cc52', rays: true } },
    hair: { style: 'wavy', length: 1.7, color: '#2a1614', fringe: 'none' },
    hat: { type: 'mukut', color: '#f6b92c', gem: '#d81f36', trim: '#1f8a6a', tall: 0.95 },
    wear: {
      arms: { back: [{ hold: { type: 'lotus', color: '#f58cb0' }, side: 'far' }, { hold: { type: 'lotus', color: '#f58cb0' }, side: 'near' }] },
      top: { color: '#c4162c', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#f6b92c' },
      legs: { type: 'skirt', color: '#d01c30', length: 1.9, wide: 0.6, hem: '#f6b92c' },
      sari: { color: '#d01c30', trim: '#f6b92c' },
      necklace: '#f6c23a',
      bangles: { color: '#f6b92c', trim: '#c4162c' },
      hold: { type: 'goldpot', hand: 'far' },
    },
    shoes: 'bare',
  };
});

/* skins/lavagiant.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The Lava Giant: a huge angry man of dark stone with glowing cracks, hair of flame and torn rust-red shorts.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'lavagiant', look: 'v2',
    body: { height: 2.2, weight: 0.75, belly: 0.05, muscle: 1, shoulders: 1.3, hands: 1.2, head: 0.98 },
    motion: { weight: 1, energy: 0.9, age: 'adult' },
    skin: '#5d5462',
    face: { eyes: { color: 'amber', w: 0.19, h: 0.2, glow: '#ffb03a' }, nose: 22, jaw: 0.74, smile: -0.7, blush: 0, tusks: true, brow: { t: 14, c: '#2f2a3a', tilt: -0.9 } },
    hair: { style: 'flame', color: '#f0642a', tie: '#ffd257' },
    wear: {
      cracks: '#ff9a2e',
      legs: { color: '#9a4030', length: 0.92, wide: 0.5, waist: true },
      belt: '#2f2a3a',
    },
    shoes: 'bare',
  };
});

/* skins/lincoln.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Abraham Lincoln: very tall and thin, tall black top hat, chin beard without moustache, black tailcoat, waistcoat, bow tie.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'lincoln', look: 'v2',
    body: { height: 2.04, weight: 0.05, belly: 0, muscle: 0.15, shoulders: 1.02, legs: 1.06, neck: 1.08 },
    motion: { weight: 0.6, energy: 0.35, age: 'adult' },
    skin: '#e2ab86',
    face: { eyes: { color: 'grey', w: 0.19, h: 0.225 }, nose: { bridge: true }, jaw: 0.56, chin: 1.08, cheek: 0.84, smile: 0.2, wrinkles: true, blush: 0.3, brow: { t: 12, c: '#2c2024', tilt: 0.35 }, beard: 'chin', beardColor: '#2c2024' },
    hair: { style: 'short', color: '#2c2024', fringe: 'side' },
    hat: { type: 'tophat', color: '#2c2a3a', band: '#55506a', tall: 1.4 },
    wear: {
      top: { color: '#fbf6ea' },
      tailcoat: { color: '#34323f', under: '#5a5466', buttons: '#c9a24a' },
      bowtie: '#1c1a24',
      watchchain: '#f0b42a',
      legs: { color: '#4a4756', length: 1.88, waist: true },
    },
    shoes: { style: 'shoe', color: '#241f2a' },
  };
});

/* skins/littledevil.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A tiny mischievous red devil child with little horns, fangs, a pointed tail and a trident.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'littledevil', look: 'v2',
    body: { height: 1.05, weight: 0.3 },
    motion: { weight: 0.15, energy: 0.95, age: 'child' },
    skin: '#e4544a',
    face: {
      eyes: { color: 'amber', w: 0.235, h: 0.28 }, nose: 12, jaw: 0.5, chin: 0.93, smile: 0.9,
      brow: { t: 9, c: '#2a1620' }, fangs: true, ears: 'elf', horns: 'small', hornColor: '#f6e3b0',
    },
    hair: { style: 'spiky', color: '#33202e', fringe: 'short' },
    wear: {
      top: { color: '#2e2a3c', sleeves: 0, length: 0.2, collar: 'none', trim: '#f2b63c', emblem: { type: 'flame', color: '#ffc53d' } },
      legs: { color: '#2e2a3c', length: 0.7, wide: 0.7, cuff: '#f2b63c' },
      belt: '#f2b63c',
      tail: { type: 'devil', color: '#b8323a', tip: '#7a1f30' },
      hold: { type: 'trident', color: '#4a3550', blade: '#f2b63c' },
    },
    shoes: 'bare',
  };
});

/* skins/littlekrishna.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Krishna as a small boy: pale blue, curls with a peacock feather and a gold band, an orange-yellow dhoti and a big cheeky smile.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'littlekrishna', look: 'v2',
    body: {"height": 1.04, "weight": 0.35, "belly": 0.3, "head": 1.06},
    motion: {"weight": 0.2, "energy": 0.95, "age": "child"},
    skin: "#90c6f2",
    face: {"eyes": {"color": "brown", "w": 0.24, "h": 0.29}, "nose": 0, "jaw": 0.55, "cheek": 1.03, "chin": 0.92, "smile": 1, "brow": {"t": 6, "c": "#241c36"}, "lashes": true, "blush": 1, "earrings": "#f0b42a", "paint": {"type": "naam", "color": "#fff3e0", "dot": "#d8332c"}},
    hair: {"style": "curls", "color": "#241c36", "length": 1.1, "feather": true},
    hat: {"type": "circlet", "color": "#f0b42a", "gem": "#d8332c"},
    wear: {"legs": {"type": "dhoti", "color": "#f9a21f", "length": 1.4, "wide": 0.8}, "beads": "#d8332c", "waistcloth": {"color": "#d8332c", "trim": "#f6cf5a"}, "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "anklets": {"color": "#f0b42a"}},
    shoes: "bare",
  };
});

/* skins/madscientist.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A wild-haired old scientist with goggles, a white lab coat, green gloves and a bubbling flask.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'madscientist', look: 'v2',
    body: { height: 1.72, weight: 0.08, hunch: 0.3, head: 1.08 },
    motion: { weight: 0.3, energy: 0.95, age: 'adult' },
    skin: '#eab592',
    face: {
      eyes: { color: 'green', w: 0.22, h: 0.27 }, nose: 24, jaw: 0.48, chin: 1.04, cheek: 0.86, smile: 0.9,
      brow: { t: 12, c: '#eef0f4' }, wrinkles: true,
    },
    hair: { style: 'heroic', color: '#eef0f4', fringe: 'none' },
    hat: { type: 'goggles', color: '#7a4a2c', lens: '#8fe3f0', band: '#4a3326', trim: '#e0a63a' },
    wear: {
      top: { color: '#7b55a8', sleeves: 1.8, length: 0.1, collar: 'round' },
      legs: { color: '#4a4f63', length: 1.85 },
      robe: { color: '#f4f6f8', trim: '#c4cfdc', open: true, length: 1 },
      bowtie: '#e8703a',
      gloves: '#46b060',
      hold: { type: 'flask', color: '#ff5fa8', hand: 'near' },
    },
    shoes: { style: 'shoe', color: '#2b2430' },
  };
});

/* skins/magicalgirl.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A sparkling magical girl with pink twintails, a tiara, a cream and pink bow dress, tall boots and a star wand.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'magicalgirl', look: 'v2',
    body: { height: 1.55, weight: 0.12, head: 1.08, legs: 1.02 },
    motion: { weight: 0.1, energy: 0.95, age: 'child' },
    skin: '#f6c6a6',
    face: {
      eyes: { color: 'violet', w: 0.24, h: 0.3 }, nose: 0, jaw: 0.48, chin: 0.93, cheek: 0.98, smile: 0.9, lashes: true, blush: 1,
      cheekLines: true, brow: { t: 6, c: '#c2477c' }, earrings: '#ffd23f',
    },
    hair: { style: 'twintails', color: '#ff74ae', length: 2.0, tie: '#ffd23f' },
    hat: { type: 'tiara', color: '#ffd23f', gem: '#42c8e8' },
    wear: {
      top: { color: '#fff3e2', sleeves: 0.5, length: 0.75, flare: 3, collar: 'flat', trim: '#ff5f9e', hem: '#ff5f9e' },
      legs: { color: '#fff3e2', length: 0.4 },
      bowtie: '#ff3f88', belt: '#ff5f9e', gloves: '#ff9cc4',
      hold: { type: 'wand', color: '#ff5f9e', gem: '#ffd23f' },
    },
    shoes: { style: 'tall', color: '#ff5f9e', sole: '#fff3e2' },
  };
});

/* skins/maharaja.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A proud king: jewelled turban with a plume, long embroidered coat, pearls and a curled moustache.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'maharaja', look: 'v2',
    body: { height: 1.80, weight: 0.34, belly: 0.1, shoulders: 1.08 },
    motion: { weight: 0.6, energy: 0.45, age: 'adult' },
    skin: '#b87a50',
    face: { eyes: { color: 'brown', w: 0.195, h: 0.235 }, nose: 19, jaw: 0.60, smile: 0.4, brow: { t: 11, c: '#241a20', tilt: -0.3 }, moustache: 'curl', beard: 'full', beardColor: '#241a20', earrings: '#f2c14e', paint: { type: 'naam', color: '#f2c14e', dot: '#c8242f' } },
    hair: { style: 'short', color: '#241a20' },
    hat: { type: 'turban', color: '#c8283f', trim: '#f2c14e', gem: '#2fae7a', feather: '#fbf4e0' },
    wear: {
      top: { color: '#1f4a8c', sleeves: 1.8, length: 1.05, flare: 0.8, collar: 'turtle', trim: '#f2c14e', hem: '#f2c14e', pattern: 'flowers' },
      legs: { color: '#fbf4e0', length: 1.9 },
      necklace: '#fbf6ea',
      pendant: { color: '#2fae7a', chain: '#f2c14e' },
      sash: '#c8283f',
    },
    shoes: { style: 'curl', color: '#c8283f', bell: '#f2c14e' },
  };
});

/* skins/maharani.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A queen in a red and gold sari, with a jewel in her parting, a nose ring and stacks of bangles.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'maharani', look: 'v2',
    body: { height: 1.68, weight: 0.2, bust: 0.35, hips: 1.08 },
    motion: { weight: 0.4, energy: 0.45, age: 'adult' },
    skin: '#c98a5c',
    face: { eyes: { color: 'brown', w: 0.215, h: 0.26 }, nose: 0, jaw: 0.49, smile: 0.5, brow: { t: 7, c: '#1e1620' }, lashes: true, lips: '#b8283a', earrings: '#f2c14e', bindi: '#c8242f', tikka: '#2fae7a', nosering: '#ffcf5a' },
    hair: { style: 'chignon', color: '#1e1620', tie: '#fbf6ea' },
    wear: {
      top: { color: '#1f7a5c', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#f2b63c' },
      legs: { type: 'skirt', color: '#c8243c', length: 1.9, wide: 0.5, hem: '#f2b63c' },
      sari: { color: '#c8243c', trim: '#f2b63c' },
      necklace: '#f2c14e',
      bangles: { color: '#f2b63c', trim: '#c8243c' },
    },
    shoes: { style: 'slipper', color: '#f2b63c' },
  };
});

/* skins/mannequin.js */
// skins/mannequin.js - the Mannequin, the plain base person to copy from: bald, calm, all in quiet grey-blue.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'mannequin', look: 'v2',
    body: { height: 1.72, weight: 0.2 },
    motion: { weight: 0.3, energy: 0.5, age: 'adult' },
    skin: '#bccad7',
    face: {
      eyes: { color: 'grey', w: 0.215, h: 0.265 },
      nose: 0, jaw: 0.54, chin: 0.985, cheek: 0.92, smile: 0, blush: 0,
      brow: { t: 7, c: '#5d6f84' },
    },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#7b90a8', sleeves: 1.8, length: 0.35, collar: 'round', trim: '#66798f' },
      legs: { color: '#52647b', length: 1.85, wide: 0.3 },
    },
    shoes: { style: 'shoe', color: '#38475a' },
  };
});

/* skins/medusa.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Medusa with a head of friendly little snakes, sage skin, slit golden eyes, a dark green toga dress and gold bracers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'medusa', look: 'v2',
    body: { height: 1.76, weight: 0.15, bust: 0.35, neck: 1.1 },
    motion: { weight: 0.3, energy: 0.4, age: 'adult' },
    skin: '#a9c995',
    face: {
      eyes: { color: 'amber', w: 0.225, h: 0.25, slit: 0.35 },
      nose: 0, jaw: 0.47, chin: 1.03, cheek: 0.87, smile: 0.45,
      lashes: true, lips: '#7a3466', earrings: '#f4bc2c', blush: 0,
      brow: { t: 7, c: '#2c5a34' },
    },
    hair: { style: 'snakes', color: '#4fae4a', tie: '#f4bc2c' },
    wear: {
      top: { color: '#2f7a56', sleeves: 0, length: 1.75, flare: 1.4, collar: 'none', trim: '#f4bc2c', hem: '#f4bc2c' },
      toga: '#1c5240',
      belt: '#f4bc2c',
      armor: { color: '#f4bc2c', trim: '#8a5a12', style: 'gold', parts: ['bracers'] },
      legs: { color: '#2f7a56', length: 0.4 },
    },
    shoes: { style: 'sandal', color: '#d99a1e' },
  };
});

/* skins/mermaid.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A mermaid with long midnight-blue hair, a shell-pink top, a pearl pendant and a coral tail with golden fins.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'mermaid', look: 'v2',
    body: { height: 1.70, weight: 0.1, bust: 0.4 },
    motion: { weight: 0.2, energy: 0.55, age: 'adult' },
    skin: '#b9764e',
    face: { eyes: { color: 'violet', w: 0.23, h: 0.275 }, lashes: true, nose: 13, jaw: 0.5, smile: 0.8, lips: '#c4485a', earrings: '#f6f3ea', brow: { t: 6, c: '#26305e' } },
    hair: { style: 'wavy', color: '#33407e', length: 2.6, fringe: 'side' },
    hat: { type: 'circlet', color: '#f7c545', gem: '#fdfbff' },
    wear: {
      top: { color: '#bfe6df', sleeves: 0.6, length: 0.1, trim: '#2fa39a', collar: 'round' },
      necklace: '#fdfbff',
      lower: 'fish', lowerColor: '#f0705a', lowerTrim: '#f7c545',
    },
  };
});

/* skins/mia.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'mia', look: 'v2',
    body: { height: 1.2, weight: 0.15, head: 1.0 },
    motion: { weight: 0.15, energy: 0.8, age: 'adult' },
    skin: '#f5c39d',
    face: { eyes: { color: 'amber', w: 0.235, h: 0.285 }, cheekLines: true, mouth: 1 },
    hair: { style: 'bob', color: '#2b3157', cowlick: true },
    wear: {
      legs: { color: '#4a5683', length: 1.8 },
      top: { color: '#e9a62c', sleeves: 1.72, length: 0.55, loose: 1, flare: 0.8, buttons: 3, pockets: true, collar: 'flat', cuff: '#f6c25a' },
    },
    shoes: { style: 'boot', color: '#cf4348', sole: '#5a3050', cuff: '#f4e6cc' },
  }
;
});

/* skins/monkeyking.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The monkey king, a cheeky golden-furred hero in gold armour with a red sash, a circlet and a gold-ended staff.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'monkeyking', look: 'v2',
    body: { height: 1.62, weight: 0.15, head: 1.08, arms: 1.1, legs: 0.95, muscle: 0.4 },
    motion: { weight: 0.3, energy: 0.9, age: 'adult' },
    skin: '#b9722a',
    face: {
      smile: 0.8,
      beast: {
        size: 1.12,
        palette: { coat: '#b9722a', cream: '#f8d9a8', inner: '#f0ac8c', mark: '#4a2418' },
        skull: [[0, 0, 0, 1], [0.12, -0.3, 0.3, 0.68], [0.12, -0.3, -0.3, 0.68]],
        ears: { type: 'round', lon: 92, lat: 8, out: 1.0, len: 0.55, w: 0.42, inner: '#f0ac8c' },
        muzzle: { len: 1.18, w0: 0.52, w1: 0.38, u0: -0.4, u1: -0.42, wide: 0.2, color: '#f8d9a8', pads: 0 },
        nose: { w: 0.16, h: 0.09, color: '#6a3420' },
        eyes: { c: ['#3a1c08', '#9a4a10', '#f2b038'], lon: 27, lat: 8, w: 22, h: 24, brow: { up: 24, tilt: -6, w: 10, color: '#4a2418' } },
        patches: [
          { color: 'cream', pts: [[0, 24, 0.95], [22, 40, 1], [52, 24, 1], [48, -8, 1], [56, -40, 1], [0, -68, 1], [-56, -40, 1], [-48, -8, 1], [-52, 24, 1], [-22, 40, 1]] },
        ],
        ruff: { r: 1.04, f: -0.22, u: -0.04, n: 17, spike: 0.24, color: '#d99434' },
      },
    },
    hair: { style: 'bald' },
    hat: { type: 'circlet', color: '#f4bc2c', gem: '#d8332c' },
    wear: {
      top: { color: '#c22f27', sleeves: 1.8, length: 0.4, collar: 'none', trim: '#f4bc2c', cuff: '#f4bc2c' },
      armor: { color: '#f0b42a', trim: '#8a4a12', style: 'gold', parts: ['chest', 'shoulders', 'bracers', 'belt', 'tassets'] },
      sash: '#d8332c',
      legs: { color: '#8e2420', length: 1.8, wide: 0.9 },
      tail: { type: 'monkey', color: '#b9722a' },
      hold: { type: 'staff', color: '#b52a22', gem: '#f4bc2c' },
    },
    shoes: { style: 'tall', color: '#2a1c22', cuff: '#f4bc2c' },
  };
});

/* skins/mothman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A tall quiet night figure with glowing red eyes, feathery antennae and folded moth wings.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'mothman', look: 'v2',
    body: { height: 2.02, weight: 0.2, muscle: 0.3, shoulders: 1.05 },
    motion: { weight: 0.4, energy: 0.3, age: 'adult' },
    skin: '#5a4a50',
    face: { eyes: { color: 'black' }, smile: 0.2, beast: { type: 'moth', palette: { coat: '#51424a', ruff: '#9a8680' }, glow: '#ff3b2f' } },
    hair: { style: 'bald', color: '#51424a' },
    wear: {
      fur: { color: '#51424a', full: true },
      wings: { type: 'moth', color: '#7a6258' },
    },
    shoes: 'bare',
  };
});

/* skins/mummy.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A gentle old mummy wrapped all over in sand-coloured bandages, with one bright eye and gold bracelets.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'mummy', look: 'v2',
    body: { height: 1.8, weight: 0.15, hunch: 0.25, shoulders: 1.05 },
    motion: { weight: 0.7, energy: 0.2, age: 'adult' },
    skin: '#dcc897',
    face: { kind: 'mummy', color: '#dcc897', glow: '#52d6c4', eyes: { color: 'amber', w: 0.24, h: 0.29 }, smile: 0.4 },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#cdb581', sleeves: 1.8, length: 0.25, collar: 'none' },
      legs: { color: '#cdb581', length: 1.9, wide: 0.1 },
      wraps: '#eadbb0',
      armor: { color: '#eeb52f', trim: '#2a9d9a', style: 'gold', parts: ['bracers', 'belt'] },
    },
    shoes: { style: 'wrap', color: '#e0cd9c' },
  };
});

/* skins/narasimha.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Narasimha, the lion-headed protector: golden mane, bare chest, orange dhoti, discus and conch in the upper hands.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'narasimha', look: 'v2',
    body: { height: 1.9, weight: 0.3, belly: 0, muscle: 0.95, shoulders: 1.18, hands: 1.08 },
    motion: { weight: 0.8, energy: 0.55, age: 'adult' },
    skin: '#e3a852',
    face: {
      eyes: { color: 'amber' }, smile: 0.2, earrings: '#f0b42a',
      beast: {
        size: 1.14,
        palette: { coat: '#e3a852', cream: '#fff0d0', mark: '#5b2a22', inner: '#f3c6a0' },
        skull: [[0, 0, 0, 0.98], [0.12, -0.32, -0.32, 0.62], [0.12, -0.32, 0.32, 0.62]],
        ears: { type: 'round', lon: 66, lat: 44, len: 0.46, w: 0.30, dir: [-0.12, 0.80, 0.56], fur: '#fff2de' },
        ruff: [{ f: -0.30, r: 1.74, u: -0.04, n: 15, spike: 0.24, long: 0.14, seed: 1, color: '#9c4520' }, { f: -0.06, r: 1.34, u: 0.0, n: 13, spike: 0.24, long: 0.16, seed: 3, color: '#cd7428' }],
        muzzle: { len: 1.2, w0: 0.50, w1: 0.37, u0: -0.30, u1: -0.36, wide: 0.13, color: '#fff3dc', gape: 30, bridge: '#e3a852', chin: 1 },
        nose: { w: 0.22, h: 0.18, color: '#8a4438', rim: '#e8a48c' },
        eyes: { lon: 31, lat: 8, w: 20, h: 21, c: ['#7a3a14', '#d98a28', '#ffe07a'], iris: 1.05, pupil: 0.46, mark: '#5b2a22', liner: 'mark', brow: { up: 21, tilt: 0.3, w: 9, color: '#7c3520' } },
        patches: [{ color: 'cream', pts: [[-40, -24], [-64, -16], [-100, -30], [-100, -80], [100, -80], [100, -30], [64, -16], [40, -24], [18, -40], [-18, -40]] }],
      },
    },
    hair: { style: 'bald' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#d8243c', tall: 0.7 },
    wear: {
      arms: { back: ['discus', 'conch'] },
      legs: { type: 'dhoti', color: '#ec6a1e', length: 1.78, wide: 0.9 },
      waistcloth: { color: '#a8202c', trim: '#ffd23c' },
      necklace: '#f0b42a',
      garland: { color: '#fff3dc', second: '#e8487a', length: 1.0 },
      bangles: { color: '#f0b42a', trim: '#a8202c' },
      anklets: { color: '#f0b42a' },
    },
    shoes: 'bare',
  };
});

/* skins/nighthero.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A lean, calm night hero in a plum-charcoal suit with a smooth cowl, a moon emblem and an ember cape.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'nighthero', look: 'v2',
    body: { height: 1.84, weight: 0.12, muscle: 0.5, shoulders: 1.08, legs: 1.06 },
    motion: { weight: 0.4, energy: 0.3, age: 'adult' },
    skin: '#e8b592',
    face: {
      eyes: { color: 'blue', w: 0.2, h: 0.215 }, nose: { bridge: true }, jaw: 0.64, chin: 1.07, cheek: 0.86, smile: -0.1,
      brow: { t: 10, c: '#2a2030' }, mask: { type: 'cowl', color: '#4a3a5c', trim: '#c9b6e6' }, blush: 0,
    },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#4a3a5c', sleeves: 1.8, collar: 'round', trim: '#8e7aaa', emblem: { type: 'moon', color: '#ffd978' } },
      legs: { color: '#3a2d49', length: 1.95 },
      belt: '#ffc94d', gloves: '#8e7aaa',
      cape: { color: '#d9542b', length: 1.15 },
    },
    shoes: { style: 'tall', color: '#8e7aaa', sole: '#241c2e' },
  };
});

/* skins/ninja.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A slim, quick ninja in ink-blue wraps with a face mask, a long red sash and a katana on the back.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ninja', look: 'v2',
    body: { height: 1.68, weight: 0.05, legs: 1.04 },
    motion: { weight: 0.1, energy: 0.8, age: 'adult' },
    skin: '#e6b08a',
    face: {
      eyes: { color: 'black', w: 0.215, h: 0.215 }, nose: 0, smile: 0, blush: 0,
      brow: { t: 11, c: '#161a2a' }, mask: { type: 'ninja', color: '#2f4270' },
    },
    hair: { style: 'ponytail', color: '#1c1f2e', fringe: 'short', tie: '#d8363a' },
    wear: {
      top: { color: '#2f4270', sleeves: 1.8, length: 0.35, collar: 'none', trim: '#7f93c4' },
      legs: { color: '#27375f', length: 1.6, wide: 0.9 },
      belt: '#d8363a', sash: '#d8363a',
      scarf: { color: '#d8363a', length: 1.7 },
      back: { type: 'katana', color: '#d8363a', gem: '#e8b33c' },
    },
    shoes: { style: 'wrap', color: '#c9c2b4' },
  };
});

/* skins/nora.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/nora.js - Nora, a practical woman of about thirty: red T-shirt, blue jeans, broad belt, boots, ponytail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'nora', look: 'v2',
    body: { height: 1.7, weight: 0.22, muscle: 0.3, bust: 0.35 },
    motion: { weight: 0.35, energy: 0.65, age: 'adult' },
    skin: '#e3a57a',
    face: {
      eyes: { color: 'grey', w: 0.21, h: 0.25 },
      nose: { bridge: true }, jaw: 0.61, chin: 1.0, cheek: 0.9, smile: 0.4, lips: '#b05248', lashes: true,
      brow: { t: 8.5, c: '#452616' },
    },
    hair: { style: 'ponytail', color: '#6a3a22', fringe: 'side', tie: '#d9382f' },
    wear: {
      top: { color: '#d9382f', sleeves: 0.6, length: 0.28, collar: 'round', trim: '#a82822' },
      legs: { color: '#3f5f92', length: 1.85, wide: 0.25 },
      belt: '#5a3524',
    },
    shoes: { style: 'boot', color: '#7a4a2c', sole: '#3c2418', cuff: '#d9382f' },
  };
});

/* skins/ogre.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A huge gentle ogre with sandy-olive skin, one horn, a big moustache and a patchwork vest.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ogre', look: 'v2',
    body: { height: 2.05, weight: 1, belly: 1, shoulders: 1.15, muscle: 0.5, head: 1.05, neck: 0.85, legs: 0.88, hands: 1.15, feet: 1.15, hunch: 0.25 },
    motion: { weight: 1, energy: 0.3, age: 'adult' },
    skin: '#b3a466',
    face: { eyes: { color: 'brown', w: 0.165, h: 0.19 }, nose: 28, jaw: 0.7, chin: 0.95, cheek: 1.03, tusks: true, smile: 0.4, moustache: 'big', beardColor: '#6a3c22', ears: 'goblin', horns: 'small', hornColor: '#f1e6c8', brow: { t: 13, c: '#6a3c22' } },
    hair: { style: 'balding', color: '#6a3c22' },
    wear: {
      top: { color: '#6f8a86', sleeves: 0.6, length: 0.15 },
      vest: '#a2543a', patches: '#e8ae3c',
      legs: { color: '#5a6b8c', length: 1.15, wide: 0.6, cuff: '#46546e' },
      belt: '#5a3820',
    },
    shoes: 'bare',
  };
});

/* skins/oldman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/oldman.js - The Old Man, thin and very stooped, slow and wise: long white hair, pointed beard, long olive coat, orange sash, cane.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'oldman', look: 'v2',
    body: { height: 1.74, weight: 0, hunch: 0.85, head: 1.02, shoulders: 0.9, arms: 1.05 },
    motion: { weight: 0.3, energy: 0.15, age: 'elder' },
    skin: '#bd805a',
    face: {
      eyes: { color: 'black', w: 0.175, h: 0.205 },
      nose: 23, jaw: 0.47, chin: 1.08, cheek: 0.84, smile: 0.2,
      brow: { t: 12, c: '#f6f4ee' },
      beard: 'goatee', moustache: true, beardColor: '#f6f4ee', wrinkles: true,
    },
    hair: { style: 'long', color: '#f6f4ee', length: 1.5, fringe: 'none' },
    wear: {
      top: { color: '#6d7336', sleeves: 1.8, length: 1.35, flare: 0.7, loose: 0.6, collar: 'flat', trim: '#aab06a', cuff: '#aab06a' },
      legs: { color: '#4d3b30', length: 1.85, wide: 0.2 },
      belt: '#e0672a',
      scarf: { color: '#e0672a', length: 1 },
      cane: '#5d3a22',
    },
    shoes: { style: 'sandal', color: '#4d2e1e' },
  };
});

/* skins/orcwarrior.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A huge, friendly green orc warrior with tusks, a topknot, bone shoulder armour, leather and a big axe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'orcwarrior', look: 'v2',
    body: { height: 1.98, weight: 0.55, belly: 0.15, muscle: 1, shoulders: 1.15, head: 0.95, neck: 0.85, arms: 1.08, hands: 1.15, legs: 0.93 },
    motion: { weight: 1, energy: 0.45, age: 'adult' },
    skin: '#7faa55',
    face: {
      eyes: { color: 'amber', w: 0.185, h: 0.205 }, nose: 26, jaw: 0.7, chin: 1.0, cheek: 1.0, smile: 0.7, blush: 0,
      brow: { t: 13, c: '#27301c' }, tusks: true, ears: 'goblin', earrings: '#e8b33c',
    },
    hair: { style: 'topknot', color: '#2a2428', tie: '#d8502f' },
    wear: {
      top: { color: '#6a4030', sleeves: 0, length: 0.4, collar: 'none' },
      legs: { color: '#4a3a44', length: 1.7, wide: 0.9, cuff: '#8a6a44' },
      armor: { color: '#ece0c2', trim: '#d8502f', style: 'leather', parts: ['shoulders', 'bracers', 'belt'] },
      belt: '#3a2418', bandolier: '#3a2418', necklace: '#f2ead4',
      hold: { type: 'axe', color: '#6a4224', gem: '#d8502f', blade: '#aab6c4' },
    },
    shoes: { style: 'boot', color: '#3a2a20', cuff: '#c9a77a' },
  };
});

/* skins/otto.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'otto', look: 'v2',
    body: { height: 2.02, weight: 0, hunch: 1, arms: 1.08, shoulders: 0.85, hips: 0.85 },
    motion: { weight: 0.3, energy: 0.2, age: 'elder' },
    skin: '#e0b091',
    face: {
      eyes: { color: 'grey', w: 0.175, h: 0.215 },
      nose: 20, jaw: 0.5, chin: 1.03, cheek: 0.84,
      brow: { t: 11, c: '#d9d7d2' },
      wrinkles: true, cheekLines: true,
      glasses: '#c8901e',
      moustache: true, beardColor: '#e4e2dc',
    },
    hair: { style: 'balding', color: '#e4e2dc' },
    wear: {
      top: { color: '#e9e2cc', sleeves: 1.35, length: 0.1, collar: 'flat' },
      legs: { type: 'trousers', color: '#2f3b52', length: 1.95, wide: 0.3 },
      apron: '#7a4a2b',
    },
    shoes: { style: 'boot', color: '#3a241c', sole: '#e3a21f' },
  };
});

/* skins/parvati.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Parvati: a kind goddess in a magenta and green sari, a small crown, long dark hair and a lotus.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'parvati', look: 'v2',
    body: { height: 1.7, weight: 0.24, bust: 0.35, hips: 1.08 },
    motion: { weight: 0.4, energy: 0.4, age: 'adult' },
    skin: '#dba076',
    face: { eyes: { color: 'brown', w: 0.22, h: 0.265 }, nose: 0, jaw: 0.5, cheek: 0.96, smile: 0.55, brow: { t: 6.5, c: '#24161c' }, lashes: true, lips: '#c2355f', earrings: '#f0b42a', bindi: '#c8242f', nosering: '#f6c94a' },
    hair: { style: 'braid', length: 2.0, color: '#24161c', fringe: 'none', tie: '#f0b42a' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#c8246e', trim: '#2f9e6f', tall: 0.6 },
    wear: {
      top: { color: '#1f8a55', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#f0b42a' },
      legs: { type: 'skirt', color: '#c42a74', length: 1.9, wide: 0.5, hem: '#1f8a55' },
      sari: { color: '#c42a74', trim: '#f0b42a' },
      necklace: '#f0b42a',
      bangles: { color: '#f0b42a', trim: '#1f8a55' },
      hold: { type: 'lotus', hand: 'far', color: '#f79ab8' },
    },
    shoes: 'bare',
  };
});

/* skins/paulbunyan.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Paul Bunyan: giant lumberjack, knit cap, huge dark beard, red plaid shirt, braces, blue trousers, long axe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'paulbunyan', look: 'v2',
    body: { height: 2.2, weight: 0.62, belly: 0.2, muscle: 0.95, shoulders: 1.15, hands: 1.15, feet: 1.15, head: 1.06 },
    motion: { weight: 1, energy: 0.5, age: 'adult' },
    skin: '#e8ad86',
    face: { eyes: { color: 'brown', w: 0.2, h: 0.24 }, nose: 26, jaw: 0.7, smile: 0.7, brow: { t: 13, c: '#33211c' }, beard: 'long', beardColor: '#3a241c' },
    hair: { style: 'short', color: '#3a241c' },
    hat: { type: 'beanie', color: '#e9a13c', band: '#c57c24' },
    wear: {
      top: { color: '#d23b32', pattern: 'plaid', trim: '#2a1c26', sleeves: 1.35, length: 0.12, collar: 'flat', cuff: '#a82a2a' },
      legs: { color: '#3f5f9a', length: 1.8, waist: true, cuff: '#7d9ac8' },
      braces: '#8a5a34', belt: '#4a2c1c',
      hold: { type: 'longaxe', color: '#b8803f', gem: '#d23b32' },
    },
    shoes: { style: 'boot', color: '#7a4a2a', sole: '#2a1a12' },
  };
});

/* skins/pecosbill.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Pecos Bill: tall-tale super cowboy, huge pale hat, ginger moustache, turquoise shirt, red neckerchief, fringed chaps, lasso.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'pecosbill', look: 'v2',
    body: { height: 2.0, weight: 0.24, muscle: 0.75, shoulders: 1.18, legs: 1.06 },
    motion: { weight: 0.6, energy: 0.9, age: 'adult' },
    skin: '#dfa075',
    face: { eyes: { color: 'green' }, nose: 22, jaw: 0.68, chin: 1.06, smile: 0.9, moustache: 'big', beardColor: '#e8762a', brow: { t: 12, c: '#c85a1c' }, freckles: true },
    hair: { style: 'wavy', color: '#e0701f', length: 1.1, fringe: 'side' },
    hat: { type: 'cowboy', color: '#f6ead0', band: '#1f9a9a' },
    wear: {
      top: { color: '#1fb3ad', sleeves: 1.8, length: 0.12, collar: 'flat', trim: '#f6ead0', cuff: '#f6ead0', buttons: 3, buttonColor: '#f6ead0' },
      scarf: { color: '#d8332f', length: 0.8 },
      legs: { color: '#6a452c', length: 1.85, waist: true },
      chaps: { color: '#c98a48', trim: '#f6ead0' },
      belt: '#5a3018',
      hold: { type: 'lasso', color: '#e8c478' },
    },
    shoes: { style: 'cowboy', color: '#7a3a22', sole: '#2a150c' },
  };
});

/* skins/pia.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'pia', look: 'v2',
    body: { height: 1.55, weight: 0.5, muscle: 0.3, belly: 0, hips: 1.1 },
    motion: { weight: 0.5, energy: 0.95, age: 'child' },
    skin: '#a8673f',
    face: {
      eyes: { color: 'brown', w: 0.23, h: 0.275 },
      nose: 16, jaw: 0.58, cheek: 1.05, cheekLines: true,
      brow: { t: 8, c: '#2a1a14' },
      smile: 0.8, freckles: true, lips: '#8f3f3a',
    },
    hair: { style: 'ponytail', color: '#2a1a14', fringe: 'side', tie: '#ff7a1a' },
    hat: { type: 'headband', color: '#ff7a1a' },
    wear: {
      top: { color: '#1f8a5b', sleeves: 0.6, length: 0.35, stripes: '#f4f1e6', collar: 'round' },
      legs: { type: 'trousers', color: '#1f2440', length: 0.8, wide: 0.5 },
      socks: '#f4f1e6',
    },
    shoes: { style: 'sneaker', color: '#ff7a1a', sole: '#f4f1e6' },
  };
});

/* skins/pirate.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A swaggering pirate with a tricorn, eyepatch, curled moustache, plum long coat, striped shirt and cutlass.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'pirate', look: 'v2',
    body: { height: 1.78, weight: 0.3, shoulders: 1.06 },
    motion: { weight: 0.55, energy: 0.65, age: 'adult' },
    skin: '#c98a62',
    face: {
      eyes: { color: 'grey', w: 0.205, h: 0.245 }, nose: 24, jaw: 0.6, chin: 1.06, cheek: 0.86, smile: 0.7,
      brow: { t: 11, c: '#2a1a14' }, moustache: 'curl', beard: 'stubble', beardColor: '#2a1a14', eyepatch: '#1d1a22', earrings: '#f2bc3c',
    },
    hair: { style: 'wavy', color: '#33201a', length: 1.2, fringe: 'none' },
    hat: { type: 'tricorn', color: '#34263c', band: '#e8b33c', trim: '#e8b33c', badge: true },
    wear: {
      top: { color: '#f6efe0', sleeves: 1.8, collar: 'round', stripes: '#c8403a' },
      robe: { color: '#7a2b58', trim: '#e8b33c', open: true, length: 1.2, bell: 0.4 },
      legs: { color: '#3b3346', length: 1.5 },
      belt: '#e8b33c', sash: '#d8433f',
      hold: { type: 'sword', gem: '#e8b33c', blade: '#dfe6ee' },
    },
    shoes: { style: 'tall', color: '#3a241a', sole: '#1c120e' },
  };
});

/* skins/policeofficer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A cheerful, sturdy police officer in a navy uniform with a peaked police cap, gold badge, tie and belt.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'policeofficer', look: 'v2',
    body: { height: 1.8, weight: 0.35, belly: 0.1, muscle: 0.4, shoulders: 1.08 },
    motion: { weight: 0.65, energy: 0.45, age: 'adult' },
    skin: '#e6a87e',
    face: {
      eyes: { color: 'blue', w: 0.2, h: 0.24 },
      nose: 18, jaw: 0.68, cheek: 0.94, smile: 0.45,
      beard: 'stubble', beardColor: '#8a5a3a',
      brow: { t: 10, c: '#5a3418' },
    },
    hair: { style: 'short', color: '#7a4a22', fringe: 'none' },
    hat: { type: 'police', color: '#22356e', band: '#15192c', trim: '#f4bc2c' },
    wear: {
      top: { color: '#2a427f', sleeves: 1.8, length: 0.1, collar: 'flat', trim: '#8fb4ea', pockets: true },
      tie: '#141828',
      badge: 'shield',
      belt: '#17141c',
      legs: { color: '#1f2d58', length: 1.85, wide: 0.4 },
    },
    shoes: { style: 'boot', color: '#17141c' },
  };
});

/* skins/prince.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A prince in a cream coat with gold trim, a red sash, a crown, tall boots and a short cape.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'prince', look: 'v2',
    body: { height: 1.78, weight: 0.1, shoulders: 1.12, legs: 1.06, muscle: 0.2 },
    motion: { weight: 0.35, energy: 0.6, age: 'adult' },
    skin: '#eab28c',
    face: { eyes: { color: 'blue', w: 0.21, h: 0.245 }, nose: { bridge: true }, jaw: 0.62, chin: 1.04, smile: 0.7, brow: { t: 9, c: '#7a4a1c' } },
    hair: { style: 'short', color: '#b9782f', fringe: 'side' },
    hat: { type: 'crown', color: '#f7c233', gem: '#d8344c', trim: '#3f8fe0' },
    wear: {
      top: { color: '#f7efd8', sleeves: 1.8, length: 0.6, flare: 0.8, trim: '#e8ae2c', cuff: '#e8ae2c', hem: '#e8ae2c', double: true, collar: 'none' },
      legs: { color: '#33508c', length: 1.85 },
      sash: '#d8344c', belt: '#e8ae2c',
      cape: { color: '#2f5fb8', length: 0.55 },
    },
    shoes: { style: 'tall', color: '#3a2420', cuff: '#e8ae2c' },
  };
});

/* skins/princess.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A princess with long dark braids in a rose ball gown, with a tiara, necklace and gloves.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'princess', look: 'v2',
    body: { height: 1.62, weight: 0.12, bust: 0.3, neck: 1.08, hips: 1.15 },
    motion: { weight: 0.2, energy: 0.5, age: 'adult' },
    skin: '#8a5638',
    face: { eyes: { color: 'brown', w: 0.23, h: 0.28 }, lashes: true, nose: 13, jaw: 0.5, cheek: 0.96, smile: 0.7, lips: '#b83a5c', earrings: '#ffd34e', blush: 0.7, brow: { t: 6, c: '#24140f' } },
    hair: { style: 'locs', color: '#2a1a18', length: 1.8, fringe: 'none', tie: '#ffd34e' },
    hat: { type: 'tiara', color: '#ffd34e', gem: '#3fd6e8' },
    wear: {
      top: { color: '#ec5f8e', sleeves: 0.45, bell: 1.8, length: 1.75, flare: 4, trim: '#ffd9e6', hem: '#ffd9e6', collar: 'round' },
      legs: { color: '#ec5f8e', length: 0.4 },
      belt: '#ffd34e', cape: { color: '#b8336e', length: 0.9 }, necklace: '#ffd34e', gloves: '#fff3f7',
    },
    shoes: { style: 'shoe', color: '#ffd34e' },
  };
});

/* skins/priya.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A lively schoolgirl in a yellow kurta with a pink scarf, a long plait and jingling bangles.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'priya', look: 'v2',
    body: { height: 1.38, weight: 0.16 },
    motion: { weight: 0.2, energy: 0.9, age: 'child' },
    skin: '#c08055',
    face: { eyes: { color: 'brown', w: 0.235, h: 0.285 }, nose: 0, jaw: 0.50, smile: 0.9, brow: { t: 7, c: '#1e1620' }, lashes: true, bindi: '#d8306a', earrings: '#f2c14e' },
    hair: { style: 'braid', length: 2.2, color: '#1e1620', fringe: 'side', tie: '#e8408a' },
    wear: {
      top: { color: '#f6b52e', sleeves: 1.25, length: 1.12, flare: 0.9, collar: 'round', trim: '#e8408a', hem: '#e8408a', pattern: 'dots' },
      legs: { color: '#1f9a8c', length: 1.85, wide: 1 },
      dupatta: { color: '#e8408a', trim: '#ffe08a' },
      bangles: { color: '#1f9a8c', trim: '#f2b63c' },
    },
    shoes: { style: 'curl', color: '#e8408a', bell: '#f2b63c' },
  };
});

/* skins/pumpkinhead.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A tall lanky pumpkin-headed man with a glowing grin, vine-green scarf, long brown coat and a lantern.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'pumpkinhead', look: 'v2',
    body: { height: 1.8, weight: 0.02, hips: 0.86, legs: 1.1, head: 1.1, shoulders: 0.95 },
    motion: { weight: 0.25, energy: 0.65, age: 'adult' },
    skin: '#ee8420',
    face: { kind: 'pumpkin', color: '#ee8420', glow: '#ffd94a', smile: 1 },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#7a4a2c', sleeves: 1.8, length: 0.95, flare: 1.4, ragged: true, collar: 'none', lapel: true, under: '#d9a640', buttons: 3, trim: '#c98f3c' },
      legs: { color: '#3b3346', length: 1.85, wide: 0 },
      scarf: { color: '#4f9a3c', length: 1.4, stripe: '#9fcf4a' },
      hold: { type: 'lantern', color: '#4a3b2c', gem: '#ffd34d' },
    },
    shoes: { style: 'curl', color: '#3a2618', sole: '#c98f3c' },
  };
});

/* skins/quarterback.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Football quarterback: wide pads, teal and orange jersey 12, helmet with face bars, cream trousers, football.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'quarterback', look: 'v2',
    body: { height: 1.9, weight: 0.34, belly: 0, muscle: 0.8, shoulders: 1.16 },
    motion: { weight: 0.7, energy: 0.8, age: 'adult' },
    skin: '#c98a5e',
    face: { eyes: { color: 'brown' }, nose: 18, jaw: 0.7, smile: 0.6, brow: { t: 11, c: '#3a241c' } },
    hair: { style: 'buzz', color: '#3a241c' },
    hat: { type: 'football', color: '#178a8c', stripe: '#f4861f', trim: '#eef1f4' },
    wear: {
      pads: true,
      top: { color: '#178a8c', sleeves: 0.7, length: 0.14, trim: '#f4861f', number: '12', cuff: '#f4861f' },
      legs: { color: '#f3e8cf', length: 1.3, waist: true },
      socks: { color: '#f4861f', length: 0.85 },
      belt: '#f4861f',
      hold: { type: 'football', color: '#9a4a28' },
    },
    shoes: { style: 'sneaker', color: '#2c2a3a' },
  };
});

/* skins/rama.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Rama: deep blue skin, a high knot of hair, saffron dhoti and shoulder cloth, with his bow in hand and a quiver on his back.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'rama', look: 'v2',
    body: {"height": 1.86, "weight": 0.2, "belly": 0, "muscle": 0.6, "shoulders": 1.1},
    motion: {"weight": 0.55, "energy": 0.45, "age": "adult"},
    skin: "#4f86c6",
    face: {"eyes": {"color": "brown", "w": 0.205, "h": 0.245}, "nose": 0, "jaw": 0.6, "smile": 0.35, "brow": {"t": 9, "c": "#161426"}, "earrings": "#f0b42a", "paint": {"type": "naam", "color": "#fff3e0", "dot": "#d8332c"}},
    hair: {"style": "sage", "length": 1.15, "color": "#1a1628", "tie": "#f0b42a", "fringe": "none"},
    wear: {"legs": {"type": "dhoti", "color": "#f28c1c", "length": 1.8, "wide": 0.8}, "drape": "#f6a21e", "beads": "#7a3b22", "necklace": "#f0b42a", "bangles": {"color": "#f0b42a", "trim": "#b5761a"}, "hold": {"type": "bow", "hand": "far", "color": "#8a4a22"}, "back": {"type": "quiver", "color": "#8a3a26", "gem": "#f6cf5a"}},
    shoes: "bare",
  };
});

/* skins/reaper.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A cheerful skeleton reaper in a black hooded robe with violet edges, leaning on a scythe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'reaper', look: 'v2',
    body: { height: 1.88, weight: 0.05, shoulders: 1.08, head: 1.04 },
    motion: { weight: 0.3, energy: 0.3, age: 'adult' },
    skin: '#eee9da',
    face: { kind: 'skull', color: '#eee9da', glow: '#7ef0d0', smile: 0.6 },
    hat: { type: 'hood', color: '#322b47', trim: '#8a74c4', point: 0.7 },
    hair: { style: 'bald' },
    wear: {
      top: { color: '#322b47', sleeves: 1.8, length: 1.75, flare: 2, bell: 1.4, ragged: true, collar: 'none', trim: '#8a74c4', hem: '#8a74c4' },
      legs: { color: '#322b47', length: 1.6 },
      belt: '#8a74c4',
      hold: { type: 'scythe', color: '#8a5a34', blade: '#cfd8e6', gem: '#8a74c4' },
    },
    shoes: { style: 'boot', color: '#1d1929' },
  };
});

/* skins/redhood.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Little Red Hood, a curly-haired girl in a bright red hooded cape, a cream dress and a lantern for the dark woods.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'redhood', look: 'v2',
    body: { height: 1.38, weight: 0.2 },
    motion: { weight: 0.2, energy: 0.7, age: 'child' },
    skin: '#e8b08a',
    face: {
      eyes: { color: 'brown', w: 0.24, h: 0.29 },
      nose: 12, jaw: 0.52, chin: 0.92, cheek: 1.0, smile: 0.5,
      blush: 1, freckles: true, lashes: true,
      brow: { t: 6, c: '#5a2e18' },
    },
    hair: { style: 'braid', color: '#8a4a20', fringe: 'full', length: 1.5, tie: '#f6b23c' },
    hat: { type: 'hood', color: '#dd2c2a', trim: '#f6b23c', point: 0.45 },
    wear: {
      cape: { color: '#dd2c2a', length: 0.9 },
      top: { color: '#f8ecd2', sleeves: 1.8, length: 1.1, flare: 2, collar: 'flat', trim: '#dd2c2a', hem: '#dd2c2a' },
      belt: '#7a4526',
      legs: { color: '#f8ecd2', length: 0.4 },
      socks: { color: '#fbf6ea', length: 0.7 },
      hold: { type: 'lantern', color: '#4a3a34', gem: '#ffd45a' },
    },
    shoes: { style: 'boot', color: '#6b3a24' },
  };
});

/* skins/ren.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/ren.js - Ren, a small quick girl of about six: black high bunch, blue dungarees, yellow scarf and boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ren', look: 'v2',
    body: { height: 1.08, weight: 0.08, head: 1.05, feet: 1.05 },
    motion: { weight: 0.1, energy: 0.95, age: 'child' },
    skin: '#c98d62',
    face: {
      eyes: { color: 'black', w: 0.25, h: 0.3 },
      nose: 12, jaw: 0.49, chin: 0.91, cheek: 0.98, smile: 0.65,
      brow: { t: 8, c: '#1d1a22' },
    },
    hair: { style: 'highpony', color: '#231c24', fringe: 'short', tie: '#f7c51e' },
    wear: {
      top: { color: '#f3ead2', sleeves: 1.35, collar: 'round', trim: '#d9cba8' },
      legs: { color: '#3566a8', length: 1.45, wide: 0.3 },
      bib: '#3566a8',
      scarf: { color: '#f7c51e', length: 1.2 },
      socks: { color: '#f3ead2', length: 0.62 },
    },
    shoes: { style: 'sneaker', color: '#f7c51e', sole: '#fbf3dc' },
  };
});

/* skins/ripvanwinkle.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Rip Van Winkle: just woken, huge grey beard, floppy old hat, patched faded green coat, breeches, stockings, walking stick.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'ripvanwinkle', look: 'v2',
    body: { height: 1.7, weight: 0.3, belly: 0.3, hunch: 0.45 },
    motion: { weight: 0.55, energy: 0.2, age: 'elder' },
    skin: '#e8b394',
    face: { eyes: { color: 'grey', w: 0.2, h: 0.2 }, nose: 27, smile: 0.1, bags: true, wrinkles: true, brow: { t: 13, c: '#c9c6c0', tilt: 0.55 }, beard: 'long', beardLength: 2.2, beardColor: '#d6d3cc', moustache: 'big' },
    hair: { style: 'long', color: '#c9c6c0', length: 1.3, fringe: 'none' },
    hat: { type: 'sunhat', color: '#8a6a48', band: '#5a3f2a' },
    wear: {
      top: { color: '#6f9474', sleeves: 1.8, length: 0.9, flare: 0.6, lapel: true, under: '#e8dcc0', buttons: 3, buttonColor: '#a8844f', cuff: '#57775c' },
      patches: '#b8743f',
      legs: { color: '#8a6444', length: 1.15 },
      socks: { color: '#e4dcc6', length: 0.9 },
      belt: '#4a3020',
      cane: '#8a5a34',
    },
    shoes: { style: 'shoe', color: '#4a2e20' },
  };
});

/* skins/rishi.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A wise forest sage: silver topknot with prayer beads, long beard, saffron shoulder cloth and dhoti.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'rishi', look: 'v2',
    body: { height: 1.84, weight: 0.24, belly: 0, muscle: 0.7, shoulders: 1.1 },
    motion: { weight: 0.55, energy: 0.35, age: 'adult' },
    skin: '#cf9468',
    face: { eyes: { color: 'brown', w: 0.19, h: 0.23 }, nose: 20, jaw: 0.58, smile: 0.35, brow: { t: 11, c: '#d9dade' }, beard: 'long', moustache: 'big', beardColor: '#dfe0e6', wrinkles: true, paint: { type: 'tilak', color: '#c8352b' } },
    hair: { style: 'sage', length: 1.9, color: '#d3d5dc', tie: '#7a3b22' },
    wear: {
      legs: { type: 'dhoti', color: '#e8722a', length: 1.78, wide: 2 },
      drape: '#e8722a',
      beads: '#7a3b22',
    },
    shoes: 'bare',
  };
});

/* skins/robinhood.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A merry archer in a forest-green tunic and feathered cap, with a bow, a quiver and tall boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'robinhood', look: 'v2',
    body: { height: 1.76, weight: 0.1, shoulders: 1.04 },
    motion: { weight: 0.3, energy: 0.85, age: 'adult' },
    skin: '#e3a67c',
    face: { eyes: { color: 'green', w: 0.215, h: 0.26 }, nose: 16, jaw: 0.54, smile: 1, brow: { t: 9, c: '#8a4a1c' }, moustache: 'curl', beardColor: '#a3561f' },
    hair: { style: 'short', color: '#a3561f', fringe: 'side' },
    hat: { type: 'robin', color: '#2f7d3f', feather: '#e8432f', band: '#1f5a2e' },
    wear: {
      top: { color: '#2f7d3f', sleeves: 1.8, length: 0.6, flare: 1, collar: 'flat', trim: '#c9a24a', ragged: true },
      legs: { color: '#8a6a3c', length: 1.85, wide: 0 },
      belt: '#6b3b22',
      cape: { color: '#1f5a3a', length: 0.6 },
      back: { type: 'quiver', color: '#8a4a25', gem: '#e8432f' },
      hold: { type: 'bow', color: '#b0742f' },
    },
    shoes: { style: 'tall', color: '#6b3b22', cuff: '#a0662f' },
  };
});

/* skins/robotpal.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A small cream-coloured helper robot with teal joints and a happy screen face.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'robotpal', look: 'v2',
    body: { height: 1.4, weight: 0.45, belly: 0, head: 1.08 },
    motion: { weight: 0.6, energy: 0.7, age: 'child' },
    skin: '#f2e8cf',
    face: { kind: 'robot', color: '#f2e8cf', screen: '#17323a', glow: '#5ff2dc', smile: 1 },
    hair: { style: 'bald' },
    wear: { machine: { color: '#f2e8cf', joint: '#2aa7a0', trim: '#f08a3c' } },
    shoes: { style: 'plated', color: '#2aa7a0', sole: '#1d5f63' },
  };
});

/* skins/robotpilot.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A keen giant-robot pilot in a white and ember pilot suit with a jet helmet and chest panel.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'robotpilot', look: 'v2',
    body: { height: 1.72, weight: 0.15, bust: 0.25, legs: 1.04 },
    motion: { weight: 0.45, energy: 0.65, age: 'adult' },
    skin: '#c88a63',
    face: {
      eyes: { color: 'brown', w: 0.22, h: 0.265 }, nose: 12, jaw: 0.53, smile: 0.45, lashes: true,
      brow: { t: 8, c: '#231712' },
    },
    hair: { style: 'bob', color: '#2b1c18', fringe: 'side' },
    hat: { type: 'jet', color: '#f3f1ea', band: '#f0672c', trim: '#f0672c', lens: '#3fd0e0' },
    wear: {
      top: { color: '#f3f1ea', sleeves: 1.8, collar: 'turtle', trim: '#f0672c' },
      legs: { color: '#f3f1ea', length: 1.95 },
      suit: { color: '#f3f1ea', trim: '#f0672c' },
      belt: '#f0672c', gloves: '#f0672c',
    },
    shoes: { style: 'tall', color: '#f0672c', sole: '#3a3f55' },
  };
});

/* skins/rockstar.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A lanky rock star with a huge hot-pink mohawk, star face paint, black leather jacket, ripped jeans and a guitar.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'rockstar', look: 'v2',
    body: { height: 1.78, weight: 0.05, legs: 1.08 },
    motion: { weight: 0.45, energy: 0.9, age: 'adult' },
    skin: '#eab594',
    face: {
      eyes: { color: 'violet', w: 0.205, h: 0.245 },
      nose: 12, jaw: 0.5, chin: 1.04, cheek: 0.84, smile: 0.55,
      paint: { type: 'star', color: '#1c1830' }, earrings: '#d9dde6',
      brow: { t: 9, c: '#2a1a30' },
    },
    hair: { style: 'mohawk', color: '#f0309a' },
    wear: {
      top: { color: '#2a2634', sleeves: 1.8, length: 0.2, collar: 'flat', lapel: true, under: '#f4efe4', trim: '#cfd4de', cuff: '#cfd4de' },
      belt: '#cfd4de',
      legs: { color: '#4a78c0', length: 1.85, wide: 0.1, cuff: '#8fb4e8' },
      hold: { type: 'guitar', color: '#e5302c', gem: '#f8f0dc' },
    },
    shoes: { style: 'boot', color: '#1d1a24', sole: '#f0309a' },
  };
});

/* skins/rosa.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'rosa', look: 'v2',
    body: { height: 1.72, weight: 0.8, belly: 0.3, bust: 0.9, shoulders: 1.06, hips: 1.1 },
    motion: { weight: 0.75, energy: 0.45, age: 'adult' },
    skin: '#e8b08c',
    face: {
      eyes: { color: 'brown', w: 0.2, h: 0.245 },
      jaw: 0.62, chin: 1.02, cheek: 1.01, smile: 0.55,
      brow: { t: 7, c: '#2a1a1f' },
      lips: '#b81f3d', lashes: true, earrings: '#f2b83c',
    },
    hair: { style: 'bun', color: '#2a1a22', fringe: 'side' },
    wear: {
      top: { color: '#8e1f4f', sleeves: 1.8, length: 1.75, flare: 1.4, collar: 'round', trim: '#f2b83c' },
      legs: { color: '#8e1f4f', length: 0.4 },
      belt: '#f2b83c',
      cape: { color: '#f2b83c', length: 0.5 },
    },
    shoes: { style: 'shoe', color: '#f2b83c' },
  };
});

/* skins/sailortoon.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// 1930s cartoon sailor, our own: black-and-cream old-cartoon look, white gloves, sailor cap, striped shirt, wide black trousers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'sailortoon', look: 'v2',
    body: { height: 1.58, weight: 0.3, belly: 0.15, head: 1.15, legs: 0.92, feet: 1.2 },
    motion: { weight: 0.3, energy: 1, age: 'adult' },
    skin: '#f8e3bc',
    face: { eyes: { color: 'black', w: 0.245, h: 0.33 }, nose: 16, jaw: 0.56, cheek: 1.03, smile: 1, blushColor: '#e8a07a', brow: { t: 6, c: '#2a2226', tilt: 0.2 } },
    hair: { style: 'short', color: '#2a2226', fringe: 'short', cowlick: true },
    hat: { type: 'sailor', color: '#fbf3dc', trim: '#2a2630' },
    wear: {
      top: { color: '#fbf3dc', sleeves: 0.7, stripes: '#2a2630', length: 0.1 },
      tie: '#2a2630',
      gloves: '#fffaee',
      legs: { color: '#2a2630', length: 1.85, wide: 1.4, waist: true },
      belt: '#fbf3dc',
    },
    shoes: { style: 'shoe', color: '#2a2630', sole: '#fbf3dc' },
  };
});

/* skins/samurai.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A sturdy, calm samurai in crimson lamellar armour and a gold-crested helmet, holding a katana.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'samurai', look: 'v2',
    body: { height: 1.76, weight: 0.42, belly: 0.1, muscle: 0.4, shoulders: 1.12, legs: 0.94 },
    motion: { weight: 0.75, energy: 0.25, age: 'adult' },
    skin: '#dba57c',
    face: {
      eyes: { color: 'brown', w: 0.19, h: 0.19 }, nose: 16, jaw: 0.66, cheek: 0.9, smile: -0.15, blush: 0,
      brow: { t: 12, c: '#221a18' }, moustache: 'big', beardColor: '#2a201e',
    },
    hair: { style: 'short', color: '#221a18', fringe: 'none' },
    hat: { type: 'kabuto', color: '#a8262c', trim: '#f2bc3c' },
    wear: {
      top: { color: '#3a3346', sleeves: 1.8, collar: 'round' },
      legs: { color: '#3a3346', length: 1.85, wide: 1.2 },
      armor: { color: '#c42f34', trim: '#f2bc3c', style: 'lamellar' },
      hold: { type: 'katana', color: '#2a2030', gem: '#f2bc3c', blade: '#dfe6ee' },
    },
    shoes: { style: 'wrap', color: '#e8dcc0' },
  };
});

/* skins/santa.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A very round, jolly Santa with a long white beard, little glasses, red fur-trimmed coat and black boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'santa', look: 'v2',
    body: { height: 1.76, weight: 0.95, belly: 1, head: 1.06, legs: 0.9 },
    motion: { weight: 0.95, energy: 0.6, age: 'elder' },
    skin: '#eeae8c',
    face: { eyes: { color: 'blue', w: 0.18, h: 0.22 }, nose: 27, jaw: 0.66, cheek: 1.03, smile: 1, blush: 1, cheekLines: true, brow: { t: 12, c: '#ffffff' }, glasses: '#c9952c', beard: 'long', moustache: 'big', beardColor: '#fbfaf6' },
    hair: { style: 'short', color: '#fbfaf6', fringe: 'none' },
    hat: { type: 'santa', color: '#d22f35', band: '#fbfaf6', trim: '#fbfaf6' },
    wear: {
      top: { color: '#d22f35', sleeves: 1.8, length: 0.8, loose: 1, flare: 1, collar: 'none', trim: '#fbfaf6', cuff: '#fbfaf6', hem: '#fbfaf6', buttons: 3 },
      legs: { color: '#b4252e', length: 1.7, wide: 0.9 },
      belt: '#23181c',
      furcollar: '#fbfaf6',
      gloves: '#2f7d4a',
    },
    shoes: { style: 'boot', color: '#23181c', cuff: '#fbfaf6' },
  };
});

/* skins/saraswati.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Saraswati: white sari with blue and gold trim, veena, scripture and rosary, white flowers in her long hair.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'saraswati', look: 'v2',
    body: { height: 1.71, weight: 0.12, bust: 0.3, hips: 1.02, neck: 1.06 },
    motion: { weight: 0.3, energy: 0.45, age: 'adult' },
    skin: '#e6b48c',
    face: { eyes: { color: 'blue', w: 0.22, h: 0.265 }, nose: 0, jaw: 0.47, chin: 1.0, smile: 0.5, brow: { t: 6, c: '#1a1a2a' }, lashes: true, lips: '#c4506a', earrings: '#f0b42a', bindi: '#2f5fc0', tikka: '#2f5fc0' },
    hair: { style: 'long', length: 2.0, color: '#1c1a2c', fringe: 'none', flowers: '#ffffff' },
    wear: {
      arms: { back: [{ hold: 'scripture', side: 'far' }, { hold: 'rosary', side: 'near' }] },
      top: { color: '#fbfaf4', sleeves: 0.6, length: 0.1, collar: 'round', trim: '#2f6fc4' },
      legs: { type: 'skirt', color: '#fbfaf4', length: 1.9, wide: 0.5, hem: '#2f6fc4' },
      sari: { color: '#fbfaf4', trim: '#e9b23a' },
      necklace: '#f0b42a',
      bangles: { color: '#f0b42a', trim: '#2f6fc4' },
      hold: { type: 'veena', color: '#b5622a' },
    },
    shoes: 'bare',
  };
});

/* skins/scarecrow.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The Scarecrow of the book: painted sack face, pointed blue hat, faded blue clothes stuffed with straw, blue boot tops.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'scarecrow', look: 'v2',
    body: { height: 1.72, weight: 0.24, belly: 0.15, legs: 1.04 },
    motion: { weight: 0.1, energy: 0.85, age: 'adult' },
    skin: '#dcb878',
    face: { kind: 'sack', color: '#e6c78c', painted: '#2f6fb0', straw: true, eyes: { color: 'black', w: 0.2, h: 0.245 }, smile: 0.9, brow: { t: 7, c: '#5a3a2a', tilt: 0.4 } },
    hair: { style: 'bald' },
    hat: { type: 'wizard', color: '#3f74b8', band: '#e8b04a', trim: '#f6d27a' },
    wear: {
      top: { color: '#6c9cca', sleeves: 1.7, length: 0.3, ragged: true, loose: 1.2, buttons: 3, trim: '#3f74b8' },
      legs: { color: '#8aa5bd', length: 1.7, wide: 0.6, waist: true },
      patches: '#d8a24a',
      straw: true,
      belt: '#a8743c',
    },
    shoes: { style: 'tall', color: '#35629c', sole: '#4a3226' },
  };
});

/* skins/secretagent.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A cool secret agent with a sleek bob, sunglasses, black suit, white shirt, ember tie and pendant.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'secretagent', look: 'v2',
    body: { height: 1.78, weight: 0.12, bust: 0.3, legs: 1.08, shoulders: 1.03 },
    motion: { weight: 0.35, energy: 0.45, age: 'adult' },
    skin: '#eec0a0',
    face: {
      eyes: { color: 'grey', w: 0.2, h: 0.23 }, nose: { bridge: true }, jaw: 0.5, smile: 0.35, lashes: true,
      lips: '#c23b45', sunglasses: '#171a26', earrings: '#f26a3c', brow: { t: 7, c: '#2a1c20' },
    },
    hair: { style: 'bob', color: '#8c2f26', fringe: 'side' },
    wear: {
      top: { color: '#2c2e3e', sleeves: 1.8, length: 0.5, lapel: true, under: '#f8f6f0', buttons: 2, collar: 'none', trim: '#5a5e78', cuff: '#f8f6f0' },
      legs: { color: '#2c2e3e', length: 1.85, wide: 0.15 },
      tie: '#f26a3c', pendant: { color: '#f2bc3c', shape: 'diamond' },
    },
    shoes: { style: 'shoe', color: '#14151f', sole: '#f26a3c' },
  };
});

/* skins/sherlock.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A lean, sharp detective in a deerstalker and a check cape coat, with a pipe and a magnifying glass.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'sherlock', look: 'v2',
    body: { height: 1.83, weight: 0, shoulders: 0.98, neck: 1.1, legs: 1.06 },
    motion: { weight: 0.4, energy: 0.55, age: 'adult' },
    skin: '#eab994',
    face: { eyes: { color: 'grey', w: 0.195, h: 0.235 }, nose: { bridge: true }, jaw: 0.5, chin: 1.07, cheek: 0.84, smile: 0.15, brow: { t: 9, c: '#3b2619' }, pipe: '#8a5327' },
    hair: { style: 'short', color: '#3b2619', fringe: 'side' },
    hat: { type: 'deerstalker', color: '#a98553', band: '#6f4f31', trim: '#6f4f31' },
    wear: {
      top: { color: '#a98553', sleeves: 1.8, length: 1.1, flare: 1, collar: 'flat', buttons: 3, pattern: 'check', trim: '#6f4f31' },
      legs: { color: '#3d3b45', length: 1.85, wide: 0.1 },
      cape: { color: '#8a6a42', length: 0.45 },
      scarf: '#a8323c',
      hold: { type: 'magnifier', color: '#5a3a22', blade: '#e0a63a' },
    },
    shoes: { style: 'shoe', color: '#3a241a' },
  };
});

/* skins/shiva.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Shiva: ash-blue skin, matted hair with the moon and the stream, third eye, cobra, tiger skin, rudraksha beads and trident.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'shiva', look: 'v2',
    body: { height: 1.88, weight: 0.2, belly: 0, muscle: 0.75, shoulders: 1.12, neck: 1.05 },
    motion: { weight: 0.55, energy: 0.35, age: 'adult' },
    skin: '#a9bfd4',
    face: { eyes: { color: 'brown', w: 0.2, h: 0.235 }, nose: 0, jaw: 0.6, chin: 1.0, smile: 0.35, brow: { t: 9, c: '#2a2230' }, thirdeye: true, paint: { type: 'tilak', color: '#f7f4ec' }, earrings: '#c98a2f' },
    hair: { style: 'jata', length: 1.7, color: '#4a3128', tie: '#7a3b22', moon: true, stream: true },
    wear: {
      legs: { type: 'dhoti', color: '#e3a23c', length: 1.2, wide: 0.6, pattern: 'tiger' },
      drape: { color: '#e3a23c', pattern: 'tiger', trim: '#7a3b22' },
      beads: '#8a3f22',
      snake: { color: '#4f8a5c' },
      hold: { type: 'trident', hand: 'far', color: '#e0a83a' },
    },
    shoes: 'bare',
  };
});

/* skins/sita.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Sita: gentle, in a leaf-green and gold sari, flowers round her low knot, a jewel in her parting and gold bangles.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'sita', look: 'v2',
    body: {"height": 1.68, "weight": 0.14, "bust": 0.3, "hips": 1.04},
    motion: {"weight": 0.3, "energy": 0.35, "age": "adult"},
    skin: "#e2a374",
    face: {"eyes": {"color": "brown", "w": 0.225, "h": 0.275}, "nose": 0, "jaw": 0.49, "smile": 0.5, "brow": {"t": 6, "c": "#22141a"}, "lashes": true, "lips": "#c4405a", "earrings": "#f0b42a", "bindi": "#c8242f", "tikka": "#d8304a", "nosering": "#ffcf5a"},
    hair: {"style": "chignon", "color": "#241418", "tie": "#f0b42a", "flowers": "#fff2e4"},
    wear: {"top": {"color": "#2f8a45", "sleeves": 0.6, "length": 0.1, "collar": "round", "trim": "#f0b42a"}, "legs": {"type": "skirt", "color": "#4aa24c", "length": 1.9, "wide": 0.5, "hem": "#f0b42a"}, "sari": {"color": "#4aa24c", "trim": "#f0b42a"}, "necklace": "#f0b42a", "bangles": {"color": "#f0b42a", "trim": "#2f8a45"}},
    shoes: {"style": "slipper", "color": "#f0b42a"},
  };
});

/* skins/skateboarder.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A teenage skater girl in a mustard beanie, long copper hair, an open check shirt, baggy shorts and a skateboard.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'skateboarder', look: 'v2',
    body: { height: 1.68, weight: 0.08, head: 1.05 },
    motion: { weight: 0.25, energy: 0.8, age: 'adult' },
    skin: '#f0bd98',
    face: {
      eyes: { color: 'green', w: 0.225, h: 0.265 },
      nose: 12, jaw: 0.5, cheek: 0.93, smile: 0.3,
      lashes: true, freckles: true,
      brow: { t: 7, c: '#8a3a18' },
    },
    hair: { style: 'long', color: '#b9501f', fringe: 'side', length: 1.6 },
    hat: { type: 'beanie', color: '#f2b11e', band: '#d99410' },
    wear: {
      top: { color: '#d63a3a', sleeves: 1.35, length: 0.6, loose: 1.5, collar: 'none', lapel: true, under: '#f6f1e4', pattern: 'check', trim: '#4a1c30', cuff: true },
      legs: { color: '#4f6a8a', length: 1.05, wide: 2 },
      socks: { color: '#f6f1e4', length: 0.9 },
      hold: { type: 'skateboard', color: '#22b5ae', gem: '#f2b11e' },
    },
    shoes: { style: 'sneaker', color: '#2b2a36', sole: '#f6f1e4' },
  };
});

/* skins/skeleton.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A dancing gentleman skeleton in a top hat, a bow tie and black clothes printed with bones.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'skeleton', look: 'v2',
    body: { height: 1.74, weight: 0, legs: 1.08, shoulders: 1.02 },
    motion: { weight: 0.05, energy: 0.9, age: 'adult' },
    skin: '#f4f0e4',
    hair: { style: 'bald' },
    face: { kind: 'skull', color: '#f4f0e4', smile: 0.9 },
    hat: { type: 'tophat', color: '#3d3564', band: '#e0364a' },
    wear: {
      top: { color: '#322c4c', sleeves: 1.8, length: 0.35, collar: 'none' },
      legs: { color: '#322c4c', length: 1.85 },
      bones: '#f4f0e4', bowtie: '#e0364a',
    },
    shoes: { style: 'shoe', color: '#e0364a', sole: '#f4f0e4' },
  };
});

/* skins/skye.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/skye.js - Skye, a music-loving city girl of about twenty: teal bob, headphones, grey hoodie, purple backpack.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'skye', look: 'v2',
    body: { height: 1.66, weight: 0.08, shoulders: 0.95, neck: 1.05 },
    motion: { weight: 0.25, energy: 0.55, age: 'adult' },
    skin: '#f4cbb0',
    face: {
      eyes: { color: 'violet', w: 0.225, h: 0.27 },
      nose: 0, jaw: 0.47, chin: 0.95, cheek: 0.9, smile: 0.3, lashes: true, lips: '#a44a68',
      brow: { t: 6.5, c: '#12736c' },
    },
    hair: { style: 'bob', color: '#1cae9f', fringe: 'side' },
    hat: { type: 'headphones', color: '#8a46c8' },
    wear: {
      top: { color: '#9a9ea8', sleeves: 1.8, length: 0.4, loose: 0.3, collar: 'hood', trim: '#7d818c', pockets: true },
      legs: { color: '#23232d', length: 1.85, wide: 0.05 },
      backpack: '#8a46c8',
    },
    shoes: { style: 'sneaker', color: '#f4f4f6', sole: '#c9c6d4' },
  };
});

/* skins/spikefighter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A fired-up young martial artist with huge swept-back teal hair, a white and teal fighting top, sash and wrist wraps.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'spikefighter', look: 'v2',
    body: { height: 1.7, weight: 0.16, belly: 0, muscle: 0.75, shoulders: 1.08 },
    motion: { weight: 0.45, energy: 1, age: 'adult' },
    skin: '#e9ae84',
    face: {
      eyes: { color: 'violet', w: 0.22, h: 0.255 }, nose: 0, jaw: 0.54, chin: 0.97, smile: 0.75,
      brow: { t: 12, c: '#0f6f78' },
    },
    hair: { style: 'heroic', color: '#19c3c0' },
    wear: {
      top: { color: '#f6f4ee', sleeves: 0, length: 0.4, collar: 'none', trim: '#12908f', emblem: { type: 'flame', color: '#12908f' } },
      legs: { color: '#12908f', length: 1.7, wide: 1.5 },
      belt: '#23285a', sash: '#23285a',
      armor: { color: '#23285a', trim: '#3a4488', style: 'leather', parts: ['bracers'] },
    },
    shoes: { style: 'boot', color: '#23285a', sole: '#f6f4ee', cuff: '#f6f4ee' },
  };
});

/* skins/starcommander.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A calm, seasoned starship commander with grey temples, a navy double-breasted uniform and a gold medal.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'starcommander', look: 'v2',
    body: { height: 1.8, weight: 0.3, belly: 0, shoulders: 1.14 },
    motion: { weight: 0.65, energy: 0.3, age: 'adult' },
    skin: '#6e4430',
    face: { eyes: { color: 'brown', w: 0.19, h: 0.23 }, nose: 22, jaw: 0.66, cheek: 0.92, smile: 0.45, brow: { t: 11, c: '#3a3134' }, wrinkles: true, lips: '#7d3f38' },
    hair: { style: 'short', color: '#b9bac2', fringe: 'none' },
    hat: { type: 'peaked', color: '#243a72', band: '#f0b930', peak: '#141724' },
    wear: {
      top: { color: '#243a72', sleeves: 1.8, length: 0.55, collar: 'turtle', double: true, trim: '#f0b930', cuff: '#f0b930' },
      legs: { color: '#1c2748', length: 1.85, wide: 0.15 },
      sash: '#c8313f',
      belt: '#f0b930',
      medal: true,
    },
    shoes: { style: 'tall', color: '#181a24' },
  };
});

/* skins/starshield.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Star-shield hero, our own: a woman in a cream, burgundy and teal panel suit, finned burgundy helmet, pointed shield with one gold star.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'starshield', look: 'v2',
    body: { height: 1.8, weight: 0.2, bust: 0.35, muscle: 0.55, shoulders: 1.08 },
    motion: { weight: 0.55, energy: 0.8, age: 'adult' },
    skin: '#c98a62',
    face: { eyes: { color: 'green' }, nose: 14, jaw: 0.56, smile: 0.5, lashes: true, lips: '#a8404a', brow: { t: 8, c: '#4a2a20', tilt: -0.3 } },
    hair: { style: 'ponytail', color: '#4a2a20' },
    hat: { type: 'hero', color: '#7a2440', trim: '#2a9a94', fins: true },
    wear: {
      hero: { color: '#f3e6c8', second: '#7a2440', trim: '#2a9a94', style: 'panels' },
      gloves: '#2a9a94',
      belt: '#2a9a94',
      hold: { type: 'starshield', color: '#7a2440', gem: '#f6c23c', blade: '#f3e6c8' },
    },
    shoes: { style: 'boot', color: '#7a2440' },
  };
});

/* skins/stickblue.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickblue', look: 'v2', body: { height: 1.6, head: 1.28, legs: 0.88, neck: 0.8 }, motion: { weight: 0.35, energy: 0.7, age: 'adult' },
    skin: '#2b5fd0', stick: { body: 'solid', eyeStyle: 'big', ink: '#16306e', limbs: '#2b5fd0', fill: '#2b5fd0', faceLine: '#ffffff', browColor: '#ffffff' }, face: { smile: 0.6 }, hair: { style: 'quiff', color: '#ffb52e' },
    wear: {} };
});

/* skins/stickboss.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickboss', look: 'v2', body: { height: 1.68, head: 1.3, legs: 0.86, neck: 0.8 }, motion: { weight: 0.6, energy: 0.4, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: -0.1, brow: { tilt: -0.5 } }, hair: { style: 'side', color: '#2a2430' },
    wear: { top: { color: '#3a4260', sleeves: 1.85, open: true, under: '#ffffff', length: 0.14 }, legs: { type: 'trousers', color: '#2f3650' }, tie: '#d8433a' }, shoes: { style: 'plain', color: '#5a3a28' } };
});

/* skins/stickboy.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickboy', look: 'v2', body: { height: 1.2, head: 1.42, legs: 0.9, neck: 0.8 }, motion: { weight: 0.2, energy: 0.9, age: 'child' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.8, blush: 1 }, hair: { style: 'spiky', color: '#8a5228' },
    wear: { top: { color: '#3f8fd6', sleeves: 0.45, stripes: '#ffffff' }, legs: { type: 'shorts', color: '#39415c', length: 0.7 } }, shoes: { style: 'sneaker', color: '#e8503a' } };
});

/* skins/stickbuilder.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickbuilder', look: 'v2', body: { height: 1.58, head: 1.32, legs: 0.86, neck: 0.8 }, motion: { weight: 0.45, energy: 0.6, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.8, blush: 0.8, lashes: true }, hair: { style: 'ponytail', color: '#7a4422', tie: '#e8503a' }, hat: { type: 'hardhat', color: '#ffc52e' },
    wear: { top: { color: '#ef7a2f', sleeves: 0.6, stripes: '#ffe98a' }, legs: { type: 'trousers', color: '#3f5f9a' } }, shoes: { style: 'boot', color: '#7a5230' } };
});

/* skins/stickchamp.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickchamp', look: 'v2', body: { height: 1.76, head: 1.06, legs: 0.9, neck: 0.8, muscle: 0.72 }, motion: { weight: 0.6, energy: 0.7, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: 0.6, lashes: true }, hair: { style: 'ponytail', color: '#c8642a', tie: '#38b0a0' }, hat: { type: 'headband', color: '#38b0a0' },
    wear: { top: { color: '#38b0a0' }, legs: { type: 'shorts', color: '#2f3650', length: 0.6 } } };
});

/* skins/stickchef.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickchef', look: 'v2', body: { height: 1.6, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.5, energy: 0.5, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.8, moustache: '#5a3020', blush: 1 }, hair: { style: 'bald' }, hat: { type: 'chef', color: '#ffffff' },
    wear: { top: { color: '#ffffff', sleeves: 1.5, buttons: true, length: 0.1 }, legs: { type: 'trousers', color: '#5c6478' }, scarf: '#e0483e' }, shoes: { style: 'plain', color: '#39343f' } };
});

/* skins/stickcool.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickcool', look: 'v2', body: { height: 1.6, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.3, energy: 0.7, age: 'adult' },
    skin: '#ffffff', stick: { body: 'oval', eyeStyle: 'dots' }, face: { smile: 0.8, glasses: 'shades' }, hair: { style: 'curly', color: '#2a2230' },
    wear: {}, shoes: { style: 'sneaker', color: '#38b0a0' } };
});

/* skins/stickdad.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickdad', look: 'v2', body: { height: 1.68, head: 1.3, legs: 0.86, neck: 0.8 }, motion: { weight: 0.5, energy: 0.4, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.7, moustache: '#4a2f22', glasses: 'round' }, hair: { style: 'side', color: '#4a2f22' },
    wear: { top: { color: '#a8d4ea', sleeves: 0.7, length: 0.08 }, legs: { type: 'trousers', color: '#8a6a4a' }, tie: '#c8343f' }, shoes: { style: 'plain', color: '#4a2f22' } };
});

/* skins/stickdoctor.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickdoctor', look: 'v2', body: { height: 1.56, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.3, energy: 0.5, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big', lips: '#c4506a' }, face: { smile: 0.8, lashes: true, blush: 0.8 }, hair: { style: 'bun', color: '#3a2420', tie: '#38b0a0' },
    wear: { top: { color: '#ffffff', sleeves: 1.8, open: true, under: '#7fd0c8', length: 0.42, loose: 0.6, mark: { type: 'cross', color: '#e0483e' } }, legs: { type: 'trousers', color: '#4fa8a0' } }, shoes: { style: 'plain', color: '#ffffff' } };
});

/* skins/stickfighter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickfighter', look: 'v2', body: { height: 1.56, head: 1.26, legs: 0.9, neck: 0.8 }, motion: { weight: 0.25, energy: 0.8, age: 'adult' },
    skin: '#1d1b26', stick: { body: 'solid', eyeStyle: 'big', ink: '#1d1b26', waist: 0.032 }, face: { smile: 0.4, lashes: true }, hair: { style: 'ponytail', color: '#c2334f', tie: '#ffd24a' },
    wear: { belt: '#ffd24a' } };
});

/* skins/stickgamer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickgamer', look: 'v2', body: { height: 1.52, head: 1.36, legs: 0.86, neck: 0.8 }, motion: { weight: 0.3, energy: 0.5, age: 'teen' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big', iris: '#3f9f7a' }, face: { smile: 0.6 }, hair: { style: 'short', color: '#2f2a3c' }, hat: { type: 'headphones', color: '#2f2a3c', trim: '#38d0a8' },
    wear: { top: { color: '#38a88a', sleeves: 1.8, loose: 1, hood: true, length: 0.12 }, legs: { type: 'trousers', color: '#39415c' } }, shoes: { style: 'sneaker', color: '#ffffff' } };
});

/* skins/stickgirl.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickgirl', look: 'v2', body: { height: 1.14, head: 1.44, legs: 0.9, neck: 0.8 }, motion: { weight: 0.2, energy: 0.9, age: 'child' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.9, blush: 1, lashes: true }, hair: { style: 'pigtails', color: '#e2a03a', tie: '#e8497a' },
    wear: { top: { color: '#ef6f9a', sleeves: 0.35 }, legs: { type: 'skirt', color: '#ef6f9a', length: 0.8, wide: 1.2, dots: '#ffffff' } }, shoes: { style: 'plain', color: '#7a4fc0' } };
});

/* skins/stickgraduate.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickgraduate', look: 'v2', body: { height: 1.52, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.25, energy: 0.6, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: 0.9, lashes: true, blush: 0.8 }, hair: { style: 'bob', color: '#241a1c' }, hat: { type: 'gradcap', color: '#2c3a6a', trim: '#f2b632' },
    wear: { top: { color: '#2c3a6a', sleeves: 1.4, under: '#ffffff' }, legs: { type: 'skirt', color: '#2c3a6a', length: 1.3, wide: 0.9 } } };
});

/* skins/stickgrandma.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickgrandma', look: 'v2', body: { height: 1.44, head: 1.36, legs: 0.86, neck: 0.8 }, motion: { weight: 0.5, energy: 0.25, age: 'old' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true, lips: '#c4506a' }, face: { smile: 0.8, wrinkles: true, blush: 0.8, glasses: 'round' }, hair: { style: 'bun', color: '#d6d9e2', tie: '#8a5ab8' },
    wear: { top: { color: '#8a5ab8', sleeves: 1.8 }, legs: { type: 'skirt', color: '#8a5ab8', length: 1.35, wide: 0.9, trim: '#e4c8f4' }, scarf: '#f0c24a' } };
});

/* skins/stickgrandpa.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickgrandpa', look: 'v2', body: { height: 1.5, head: 1.36, legs: 0.86, neck: 0.8 }, motion: { weight: 0.5, energy: 0.25, age: 'old' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.6, beard: '#e9ebf0', wrinkles: true, glasses: 'round' }, hair: { style: 'bald' },
    wear: { top: { color: '#4f8a6a', sleeves: 1.8, buttons: '#f6e2a8' }, legs: { type: 'trousers', color: '#7a6a5a' }, cane: '#a9713e' } };
});

/* skins/stickhero.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickhero', look: 'v2', body: { height: 1.66, head: 1.26, legs: 0.9, neck: 0.8 }, motion: { weight: 0.4, energy: 0.8, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: 0.7 }, hair: { style: 'quiff', color: '#23304f' },
    wear: { top: { color: '#2f9e6e', sleeves: 1.85, length: 0.02, mark: { type: 'star', color: '#ffd24a' } }, legs: { type: 'trousers', color: '#2f9e6e' }, belt: '#ffd24a', cape: '#ef7a2f' }, shoes: { style: 'boot', color: '#ef7a2f' } };
});

/* skins/stickman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickman', look: 'v2', body: { height: 1.6, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.3, energy: 0.6, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: 0.8 }, hair: { style: 'strands' },
    wear: {} };
});

/* skins/stickmuscle.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickmuscle', look: 'v2', body: { height: 1.9, head: 0.98, legs: 0.86, neck: 0.8, muscle: 1 }, motion: { weight: 0.8, energy: 0.5, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big' }, face: { smile: 0.1, brow: { tilt: -0.8 } }, hair: { style: 'mohawk', color: '#d8433a' },
    wear: { legs: { type: 'shorts', color: '#3a63c8' } } };
});

/* skins/stickninja.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickninja', look: 'v2', body: { height: 1.62, head: 1.26, legs: 0.9, neck: 0.8 }, motion: { weight: 0.3, energy: 0.8, age: 'adult' },
    skin: '#1d1b26', stick: { body: 'solid', eyeStyle: 'big', ink: '#1d1b26' }, face: { smile: 0.2 }, hair: { style: 'bald' }, hat: { type: 'headband', color: '#19a6a0' },
    wear: { belt: '#19a6a0' } };
});

/* skins/stickqueen.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickqueen', look: 'v2', body: { height: 1.56, head: 1.32, legs: 0.86, neck: 0.8 }, motion: { weight: 0.35, energy: 0.4, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big', eyeSize: 0.92, lips: '#b8325a' }, face: { smile: 0.7, lashes: true, blush: 0.9 }, hair: { style: 'curly', color: '#7a3b1e' }, hat: { type: 'crown', color: '#f6c23a', gem: '#c8346a' },
    wear: { top: { color: '#8a3aa8', sleeves: 1.2 }, legs: { type: 'skirt', color: '#8a3aa8', length: 1.6, wide: 1.6, trim: '#f6c23a' }, cape: '#c8346a' } };
});

/* skins/stickrocker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickrocker', look: 'v2', body: { height: 1.56, head: 1.32, legs: 0.86, neck: 0.8 }, motion: { weight: 0.3, energy: 0.9, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big', lips: '#7a2a6a' }, face: { smile: 0.6, lashes: true }, hair: { style: 'spiky', color: '#c83a8a' },
    wear: { top: { color: '#2a2634', sleeves: 0.4, mark: { type: 'bolt', color: '#ffd24a' } }, legs: { type: 'skirt', color: '#d8433a', length: 0.6, wide: 0.9 }, hold: { type: 'guitar', color: '#ef8a2f' } }, shoes: { style: 'boot', color: '#2a2634' } };
});

/* skins/stickshadow.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickshadow', look: 'v2', body: { height: 1.66, head: 1.34, legs: 0.9, neck: 0.8 }, motion: { weight: 0.2, energy: 0.7, age: 'adult' },
    skin: '#17151d', stick: { body: 'solid', eyeStyle: 'glow', eyeColor: '#5ff0d0', ink: '#17151d', grin: true, hands: 'glove' }, face: { smile: 0.8 }, hair: { style: 'bald' }, hat: { type: 'beanie', color: '#7a4fd0', pom: '#5ff0d0' },
    wear: {}, shoes: { style: 'sneaker', color: '#ffffff' } };
});

/* skins/stickskater.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickskater', look: 'v2', body: { height: 1.48, head: 1.36, legs: 0.86, neck: 0.8 }, motion: { weight: 0.25, energy: 0.9, age: 'teen' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'dots', nose: true }, face: { smile: 0.7, blush: 0.8 }, hair: { style: 'bob', color: '#d8642f' }, hat: { type: 'beanie', color: '#3b6fd0', trim: '#ffd24a' },
    wear: { top: { color: '#ffd24a', sleeves: 0.6, loose: 1.4, length: 0.2, mark: { type: 'bolt', color: '#3b6fd0' } }, legs: { type: 'shorts', color: '#39415c', length: 0.85, wide: 1 }, hold: { type: 'skateboard', color: '#e8503a' } }, shoes: { style: 'sneaker', color: '#e8503a' } };
});

/* skins/stickwoman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'stickwoman', look: 'v2', body: { height: 1.56, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.25, energy: 0.6, age: 'adult' },
    skin: '#ffffff', stick: { body: 'line', eyeStyle: 'big', eyeSize: 0.94, lips: '#d8405a' }, face: { smile: 0.8, lashes: true, blush: 1 }, hair: { style: 'long', color: '#5a3020' },
    wear: { top: { color: '#f2a03a', sleeves: 0.35 }, legs: { type: 'skirt', color: '#f2a03a', length: 0.9, wide: 1 } } };
});

/* skins/superhero.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A big cheerful superhero in a teal suit with a sun emblem, a long marigold cape and a domino mask.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'superhero', look: 'v2',
    body: { height: 1.88, weight: 0.3, muscle: 0.9, belly: 0, shoulders: 1.15, hips: 0.92 },
    motion: { weight: 0.6, energy: 0.6, age: 'adult' },
    skin: '#b3714a',
    face: {
      eyes: { color: 'brown', w: 0.2, h: 0.245 }, nose: 18, jaw: 0.68, chin: 1.04, smile: 0.85,
      brow: { t: 11, c: '#24150f' }, mask: { type: 'domino', color: '#123f4a' },
    },
    hair: { style: 'quiff', color: '#2a1a14' },
    wear: {
      top: { color: '#14888c', sleeves: 1.8, collar: 'round', trim: '#f4ecd8', emblem: { type: 'sun', color: '#f2a922', back: 'disc' } },
      legs: { color: '#14888c', length: 1.95 },
      belt: '#f2a922', gloves: '#f4ecd8',
      cape: { color: '#f2a922', length: 1.1 },
    },
    shoes: { style: 'tall', color: '#f4ecd8', sole: '#8a6a3c' },
  };
});

/* skins/superheroine.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A confident superheroine in a violet suit with a bolt emblem, gold bracers, a short coral cape and a gem circlet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'superheroine', look: 'v2',
    body: { height: 1.74, weight: 0.2, muscle: 0.55, bust: 0.4, shoulders: 1.04, legs: 1.06 },
    motion: { weight: 0.35, energy: 0.75, age: 'adult' },
    skin: '#7a4a32',
    face: {
      eyes: { color: 'amber', w: 0.215, h: 0.26 }, nose: 14, jaw: 0.52, smile: 0.55,
      brow: { t: 8, c: '#1c100c' }, lashes: true, lips: '#a8404a', earrings: '#f2bc3c',
    },
    hair: { style: 'afro', color: '#2b1a16' },
    hat: { type: 'circlet', color: '#f2bc3c', gem: '#ff6f61' },
    wear: {
      top: { color: '#6a3fb0', sleeves: 1.8, collar: 'round', trim: '#f2bc3c', emblem: { type: 'bolt', color: '#ffd23f' } },
      legs: { color: '#54308f', length: 1.95 },
      armor: { color: '#f2bc3c', trim: '#d8962a', style: 'gold', parts: ['bracers', 'belt'] },
      cape: { color: '#ff6f61', length: 0.6 },
    },
    shoes: { style: 'tall', color: '#f2bc3c', sole: '#8a5a20' },
  };
});

/* skins/surya.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Surya, the sun: golden-red skin, a crown and a disc of rays, yellow and red cloth, a lotus in each upper hand.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'surya', look: 'v2',
    body: { height: 1.82, weight: 0.2, muscle: 0.6, shoulders: 1.1 },
    motion: { weight: 0.45, energy: 0.55, age: 'adult' },
    skin: '#e9824a',
    face: { eyes: { color: 'amber', w: 0.215, h: 0.26 }, nose: 0, jaw: 0.57, smile: 0.55, brow: { t: 8, c: '#6a2414' }, earrings: '#ffd23c', aura: { color: '#ffc93c', rays: true }, paint: { type: 'tilak', color: '#c8242f', dot: '#c8242f' } },
    hair: { style: 'long', color: '#4a1c14', fringe: 'none', length: 1.4 },
    hat: { type: 'mukut', color: '#ffbe2c', gem: '#d8243c', trim: '#d8243c', tall: 0.95, rays: true },
    wear: {
      arms: { back: [{ hold: { type: 'lotus', color: '#f0587a' }, side: 'near' }, { hold: { type: 'lotus', color: '#f0587a' }, side: 'far' }] },
      legs: { type: 'dhoti', color: '#ffc928', length: 1.8, wide: 1 },
      drape: '#d42c24',
      waistcloth: { color: '#d42c24', trim: '#ffd85a' },
      necklace: '#ffd23c',
      beads: { color: '#ffd23c' },
      bangles: { color: '#ffd23c', trim: '#d42c24' },
      anklets: { color: '#ffd23c' },
    },
    shoes: 'bare',
  };
});

/* skins/swordhero.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A brave young adventurer with tousled hair, a sunny red tunic, sword and round shield.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'swordhero', look: 'v2',
    body: { height: 1.66, weight: 0.15, head: 1.05 },
    motion: { weight: 0.35, energy: 0.8, age: 'adult' },
    skin: '#c98a5c',
    face: {
      eyes: { color: 'brown', w: 0.23, h: 0.28 }, nose: 12, jaw: 0.52, chin: 0.95, smile: 0.5,
      brow: { t: 9, c: '#241a26' },
    },
    hair: { style: 'short', color: '#2f2430', cowlick: true },
    wear: {
      top: { color: '#c8442f', sleeves: 1.35, length: 0.6, flare: 1, collar: 'round', trim: '#ffd978', hem: '#ffd978', cuff: '#ffd978' },
      legs: { color: '#efe2c2', length: 1.85 },
      belt: '#6a3f22', strap: { color: '#6a3f22', bag: '#a8682f' },
      back: { type: 'shield', color: '#2f8f7a', gem: '#ffd978' },
      hold: { type: 'sword', gem: '#f2bc3c', blade: '#e4ebf2' },
    },
    shoes: { style: 'boot', color: '#7a4724', cuff: '#a8682f' },
  };
});

/* skins/tallwoman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/tallwoman.js - Very tall, slim and dreamy: long auburn waves, wide purple dress, a very long turquoise scarf.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tallwoman', look: 'v2',
    body: { height: 1.95, weight: 0.02, bust: 0.2, neck: 1.1, legs: 1.1, arms: 1.08, head: 0.96, shoulders: 0.9, feet: 1.08 },
    motion: { weight: 0.2, energy: 0.45, age: 'adult' },
    skin: '#f5cbae',
    face: {
      eyes: { color: 'green', w: 0.235, h: 0.28 },
      nose: 13, jaw: 0.47, chin: 0.93, cheek: 0.93, smile: 0.45,
      brow: { t: 6, c: '#8d3a22' },
      lips: '#d2647a', lashes: true, freckles: true,
    },
    hair: { style: 'wavy', color: '#b04a26', length: 2.1, fringe: 'side' },
    wear: {
      top: { color: '#7b4bb3', sleeves: 1.8, length: 1.45, flare: 2.8, collar: 'round', trim: '#3fd0c0', hem: '#3fd0c0' },
      legs: { color: '#7b4bb3', length: 0.4 },
      belt: '#3fd0c0', necklace: '#3fd0c0',
    },
    shoes: { style: 'shoe', color: '#3fd0c0' },
  };
});

/* skins/teacher.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A warm teacher with a silver-streaked bun, round glasses, a grey cardigan, plaid skirt, lanyard and book.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'teacher', look: 'v2',
    body: { height: 1.66, weight: 0.35, belly: 0.1, bust: 0.4, hips: 1.06 },
    motion: { weight: 0.45, energy: 0.4, age: 'adult' },
    skin: '#eab892',
    face: {
      eyes: { color: 'green', w: 0.2, h: 0.245 },
      nose: 14, jaw: 0.54, cheek: 0.98, smile: 0.7,
      lashes: true, lips: '#b04a58', glasses: '#c23a40', earrings: '#f2c14e', cheekLines: true,
      brow: { t: 7, c: '#6e5a54' },
    },
    hair: { style: 'chignon', color: '#8a6a5e', fringe: 'side' },
    wear: {
      top: { color: '#8e93a2', sleeves: 1.8, length: 0.55, loose: 1, collar: 'none', lapel: true, under: '#fbf4e6', buttons: 3, pockets: true, cuff: '#7a7f8e' },
      lanyard: '#f2a91e',
      legs: { type: 'skirt', color: '#2f6a5a', length: 1.25, pattern: 'check', trim: '#f2d27a' },
      hold: { type: 'book', color: '#c23a40', gem: '#f2d27a' },
    },
    shoes: { style: 'shoe', color: '#6b3424' },
  };
});

/* skins/teen.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/teen.js - a lanky boy of about fifteen: dark quiff, loose green hoodie, dark trousers, big orange trainers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'teen', look: 'v2',
    body: { height: 1.74, weight: 0, belly: 0, legs: 1.1, arms: 1.06, shoulders: 0.94, hips: 0.9, neck: 1.1, head: 0.98, feet: 1.15, hunch: 0.22 },
    motion: { weight: 0.35, energy: 0.6, age: 'adult' },
    skin: '#dba278',
    face: {
      eyes: { color: 'amber', w: 0.19, h: 0.22 },
      nose: 19, jaw: 0.52, chin: 1.07, cheek: 0.85, smile: 0.15,
      brow: { t: 10.5, c: '#211a26' },
    },
    hair: { style: 'quiff', color: '#241d2b' },
    wear: {
      top: { color: '#4c9a58', sleeves: 1.8, length: 0.52, loose: 1.6, collar: 'hood', trim: '#f4872a', number: '7' },
      legs: { color: '#2c3044', length: 1.82, wide: 0.15 },
      socks: { color: '#f4872a', length: 0.5 },
    },
    shoes: { style: 'sneaker', color: '#f4872a', sole: '#f7f2e6' },
  };
});

/* skins/tess.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/tess.js - Tess, a small girl of about seven: chestnut pigtails, yellow tunic, red scarf and trainers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tess', look: 'v2',
    body: { height: 1.17, weight: 0.14, head: 1.03 },
    motion: { weight: 0.15, energy: 0.85, age: 'child' },
    skin: '#f7c8a6',
    face: {
      eyes: { color: 'brown', w: 0.24, h: 0.295 },
      nose: 0, jaw: 0.52, chin: 0.93, cheek: 1.02, smile: 0.6, cheekLines: true, lashes: true,
      brow: { t: 6.5, c: '#6a2f22' },
    },
    hair: { style: 'pigtails', color: '#8a3b25', fringe: 'full', tie: '#e2453a' },
    wear: {
      top: { color: '#f6bd35', sleeves: 1.8, length: 0.65, flare: 0.9, collar: 'round', trim: '#d99a1f' },
      legs: { color: '#34406b', length: 1.85, wide: 0.1 },
      scarf: '#e2453a',
    },
    shoes: { style: 'sneaker', color: '#e2453a', sole: '#fbf1dc' },
  };
});

/* skins/thor.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Thor as in the old stories, a huge red-haired, red-bearded thunder god with a fur collar, iron belt and short hammer.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'thor', look: 'v2',
    body: { height: 1.92, weight: 0.45, belly: 0, muscle: 1, shoulders: 1.15, hands: 1.1, head: 1.02 },
    motion: { weight: 0.9, energy: 0.6, age: 'adult' },
    skin: '#e3a37c',
    face: {
      eyes: { color: 'blue', w: 0.19, h: 0.22 },
      nose: 22, jaw: 0.7, cheek: 0.94, smile: 0.35,
      beard: 'long', moustache: 'big', beardColor: '#d4501e',
      brow: { t: 12, c: '#b33c12' },
    },
    hair: { style: 'wavy', color: '#d4501e', fringe: 'side', length: 1.5 },
    wear: {
      top: { color: '#7a4a2c', sleeves: 0.6, length: 0.8, flare: 1, collar: 'none', trim: '#e2b04a', hem: '#e2b04a' },
      furcollar: '#e8dcc4',
      belt: '#8d97a6',
      armor: { color: '#8d97a6', trim: '#4a5262', style: 'plate', parts: ['bracers', 'belt'] },
      cape: { color: '#2d5f8f', length: 0.9 },
      gloves: '#4a3226',
      legs: { color: '#3c4a5e', length: 1.85, wide: 0.5 },
      hold: { type: 'hammer', color: '#aab4c2', gem: '#6b3f26', blade: '#aab4c2' },
    },
    shoes: { style: 'tall', color: '#3a2a22', cuff: '#e8dcc4' },
  };
});

/* skins/timetraveller.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A Victorian lady time traveller in a brown long coat and top hat with a brass clock on a chain.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'timetraveller', look: 'v2',
    body: { height: 1.74, weight: 0.15, bust: 0.35 },
    motion: { weight: 0.4, energy: 0.6, age: 'adult' },
    skin: '#f0c2a0',
    face: { eyes: { color: 'green', w: 0.22, h: 0.27 }, nose: 14, jaw: 0.5, smile: 0.6, lashes: true, lips: '#b0454a', brow: { t: 7, c: '#7a3318' }, monocle: '#e0a63a', freckles: true },
    hair: { style: 'wavy', color: '#a84a22', fringe: 'side', length: 1.6 },
    hat: { type: 'tophat', color: '#3c2a24', band: '#2f8f86', trim: '#e0a63a' },
    wear: {
      top: { color: '#f3ead6', sleeves: 1.8, length: 0.1, collar: 'flat' },
      vest: '#2f8f86',
      robe: { color: '#80502f', trim: '#c98f3c', open: true, length: 1.6 },
      legs: { color: '#4a3540', length: 1.85, wide: 0.1 },
      pendant: { color: '#f2c14e', shape: 'gear' },
      belt: '#3c2a24',
    },
    shoes: { style: 'tall', color: '#3c2a24', cuff: '#c98f3c' },
  };
});

/* skins/tinwoodman.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The tin man of the old book: a barrel body, a round riveted head, a funnel hat and an axe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tinwoodman', look: 'v2',
    body: { height: 1.82, weight: 0.3 },
    motion: { weight: 0.7, energy: 0.35, age: 'adult' },
    skin: '#b7c3cd',
    face: { kind: 'tin', color: '#b7c3cd', eyes: { color: 'blue', w: 0.19, h: 0.23 }, smile: 0.45, brow: { t: 8, c: '#4a5570', tilt: 0.35 } },
    hair: { style: 'bald' },
    hat: { type: 'funnel', color: '#a9b7c3' },
    wear: {
      machine: { tin: true, color: '#b7c3cd', joint: '#5a6478', trim: '#d9e1e8', heart: '#d8433f' },
      hold: { type: 'axe', color: '#a8703c', blade: '#e4ebf2' },
    },
    shoes: 'bare',
  };
});

/* skins/tiredworker.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A worn-out office worker with bags under his eyes, stubble, messy hair, a loose tie, a lanyard and a huge coffee.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tiredworker', look: 'v2',
    body: { height: 1.74, weight: 0.12, hunch: 0.4 },
    motion: { weight: 0.8, energy: 0.08, age: 'adult' },
    skin: '#dfae90',
    face: {
      eyes: { color: 'grey', w: 0.2, h: 0.2 },
      nose: 18, jaw: 0.54, chin: 1.04, cheek: 0.86, smile: -0.35,
      bags: true, beard: 'stubble', beardColor: '#4a3228', blush: 0,
      brow: { t: 8, c: '#4a3228' },
    },
    hair: { style: 'short', color: '#5a3a28', cowlick: true },
    wear: {
      top: { color: '#dbe8f4', sleeves: 1.35, length: 0.3, loose: 0.3, collar: 'flat', cuff: true, buttons: 3 },
      tie: '#8a2f4a',
      lanyard: '#2a8ab8',
      belt: '#3a2a26',
      legs: { color: '#5a5668', length: 1.9, wide: 0.9 },
      hold: { type: 'coffee', color: '#e0662c', gem: '#fbf4e6' },
    },
    shoes: { style: 'shoe', color: '#4a3026' },
  };
});

/* skins/titan.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/titan.js - Titan, a huge broad giant: fair flat-top, square jaw, red number 7 vest, black shorts, long white socks.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'titan', look: 'v2',
    body: { height: 2.12, weight: 0.55, belly: 0, muscle: 1, shoulders: 1.15, arms: 1.1, hands: 1.14, feet: 1.14, head: 0.9, neck: 0.87 },
    motion: { weight: 0.95, energy: 0.6, age: 'adult' },
    skin: '#e6a77c',
    face: {
      eyes: { color: 'blue', w: 0.17, h: 0.205 },
      nose: 17, jaw: 0.70, chin: 1.08, cheek: 0.97, smile: 0.3,
      brow: { t: 13, c: '#8a5a20' },
      beard: 'stubble', beardColor: '#a8763a',
    },
    hair: { style: 'buzz', color: '#b9822f' },
    hat: { type: 'headband', color: '#fbfaf6' },
    wear: {
      top: { color: '#d62f2a', sleeves: 0, length: 0.15, collar: 'round', trim: '#fbfaf6', number: '7' },
      legs: { color: '#1d1c24', length: 0.8, wide: 0.7 },
      socks: { color: '#fbfaf6', length: 0.9 },
    },
    shoes: { style: 'sneaker', color: '#d62f2a', sole: '#fbfaf6' },
  };
});

/* skins/toddler.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/toddler.js - a child of about three: fair curls, ochre jumper, teal trousers, little red boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'toddler', look: 'v2',
    body: { height: 0.95, weight: 0.15, belly: 0, head: 1.02, legs: 1.12 },
    motion: { weight: 0.45, energy: 0.7, age: 'child' },
    skin: '#eab08c',
    face: {
      eyes: { color: 'green', w: 0.225, h: 0.265 },
      nose: 15, jaw: 0.66, chin: 0.95, cheek: 1.03, smile: -0.15, freckles: true,
      brow: { t: 10, c: '#a8782f' },
    },
    hair: { style: 'short', color: '#eccb7c', fringe: 'side', cowlick: true },
    wear: {
      top: { color: '#c67c1e', sleeves: 1.8, length: 0.18, loose: 0, collar: 'round', trim: '#cf3f32' },
      legs: { color: '#24565c', length: 1.85, wide: 0.35 },
    },
    shoes: { style: 'boot', color: '#cf3f32', sole: '#5e241f' },
  };
});

/* skins/tomsawyer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Tom Sawyer: tousled sandy hair, freckles, straw hat, cream shirt, one brace, rolled brown trousers, bare feet, wide paintbrush.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tomsawyer', look: 'v2',
    body: { height: 1.42, weight: 0.14 },
    motion: { weight: 0.2, energy: 0.9, age: 'child' },
    skin: '#f2bd96',
    face: { eyes: { color: 'green', w: 0.23, h: 0.28 }, nose: 14, jaw: 0.56, smile: 1, freckles: true, brow: { t: 8, c: '#9a5a2a', tilt: -0.25 } },
    hair: { style: 'short', color: '#d08a34', fringe: 'full', cowlick: true },
    hat: { type: 'straw', color: '#efc25c', band: '#c8433a' },
    wear: {
      top: { color: '#fbf1d8', sleeves: 1.4, length: 0.1, collar: 'flat', cuff: true, buttons: 3, trim: '#e2cfa4' },
      strap: { color: '#7a4226', bag: false },
      legs: { color: '#8a5a3a', length: 1.35, cuff: '#a87a54', waist: true },
      belt: '#5a3624',
      hold: { type: 'paintbrush', color: '#b8793c' },
    },
    shoes: 'bare',
  };
});

/* skins/toongus.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toongus', look: 'v2', body: { height: 1.66, head: 1.34, legs: 0.86, neck: 0.8 }, motion: { weight: 0.6, energy: 0.5, age: 'adult' },
    skin: '#e79a5e', stick: { body: 'line', eyeStyle: 'huge', fill: '#e79a5e', iris: '#6a4a22' }, face: { smile: -0.3, brow: { tilt: -0.75 }, moustache: '#5a2f1c' }, hair: { style: 'bald' }, hat: { type: 'cap', color: '#2f6f5a', peak: '#1f4f40' },
    wear: { top: { color: '#c8433a', sleeves: 0, length: 0.08, loose: 1.6 } } };
});

/* skins/toonkid.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toonkid', look: 'v2', body: { height: 1.16, head: 1.46, legs: 0.9, neck: 0.8 }, motion: { weight: 0.2, energy: 0.95, age: 'child' },
    skin: '#f8d4b0', stick: { body: 'line', eyeStyle: 'huge', fill: '#f8d4b0', iris: '#4f9a4a' }, face: { smile: 1, blush: 1 }, hair: { style: 'spiky', color: '#e8862f' },
    wear: { top: { color: '#7ac043', sleeves: 0, stripes: '#ffffff' } }, shoes: { style: 'sneaker', color: '#3f6fd0' } };
});

/* skins/toonmax.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toonmax', look: 'v2', body: { height: 1.56, head: 1.4, legs: 0.88, neck: 0.8 }, motion: { weight: 0.3, energy: 0.7, age: 'adult' },
    skin: '#f6c9a4', stick: { body: 'line', eyeStyle: 'huge', fill: '#f6c9a4', iris: '#3a8fc4' }, face: { smile: 0.9 }, hair: { style: 'side', color: '#4a2c1e' }, hat: { type: 'headband', color: '#e8503a' },
    wear: { top: { color: '#2fa8c8', sleeves: 0, length: 0.04 } } };
});

/* skins/toonnana.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toonnana', look: 'v2', body: { height: 1.4, head: 1.42, legs: 0.88, neck: 0.8 }, motion: { weight: 0.5, energy: 0.3, age: 'old' },
    skin: '#f0c0a0', stick: { body: 'line', eyeStyle: 'huge', fill: '#f0c0a0', iris: '#6a7fa8', lips: '#b8325a' }, face: { smile: 0.8, wrinkles: true, blush: 0.8 }, hair: { style: 'bun', color: '#e6e8ef', tie: '#c8346a' },
    wear: { top: { color: '#4fa39a', sleeves: 0 }, legs: { type: 'skirt', color: '#4fa39a', length: 1.25, wide: 0.9, dots: '#ffffff' } }, shoes: { style: 'plain', color: '#c8346a' } };
});

/* skins/toonrita.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toonrita', look: 'v2', body: { height: 1.52, head: 1.4, legs: 0.88, neck: 0.8 }, motion: { weight: 0.25, energy: 0.7, age: 'adult' },
    skin: '#c98a5c', stick: { body: 'line', eyeStyle: 'huge', fill: '#c98a5c', iris: '#5a3a22', lips: '#c8344f' }, face: { smile: 0.8, lashes: true, blush: 0.9, blushColor: '#e8705a' }, hair: { style: 'ponytail', color: '#2a1c1c', tie: '#ffd24a' },
    wear: { top: { color: '#ffc63a', sleeves: 0 }, legs: { type: 'skirt', color: '#ffc63a', length: 0.75, wide: 1.1 } } };
});

/* skins/toonzed.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) { const s = factory(); if (typeof module === 'object' && module.exports) module.exports = s; else (root.CharSkins = root.CharSkins || {})[s.name] = s; })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return { name: 'toonzed', look: 'v2', body: { height: 1.62, head: 1.38, legs: 0.9, neck: 0.8 }, motion: { weight: 0.3, energy: 0.5, age: 'teen' },
    skin: '#8a5a3c', stick: { body: 'line', eyeStyle: 'huge', fill: '#8a5a3c', iris: '#3a2418' }, face: { smile: 0.5 }, hair: { style: 'curly', color: '#1f1719' },
    wear: { top: { color: '#8a5ad0', sleeves: 0, mark: { type: 'bolt', color: '#ffd24a' } }, hold: { type: 'phone', color: '#2f2a3c' } }, shoes: { style: 'sneaker', color: '#ffffff' } };
});

/* skins/tot.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/tot.js - Tot, a toddler of one or two: one blond baby curl, yellow romper with a blue collar, bare feet.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'tot', look: 'v2',
    body: { height: 0.8, weight: 0.4, head: 1.05 },
    motion: { weight: 0.2, energy: 0.85, age: 'child' },
    skin: '#f6c6a4',
    face: {
      eyes: { color: 'blue', w: 0.25, h: 0.3 },
      nose: 12, jaw: 0.6, chin: 0.9, cheek: 1.03, smile: 0.8, cheekLines: true,
      brow: { t: 5, c: '#c39a55' },
    },
    hair: { style: 'wisp', color: '#e3b84f' },
    wear: {
      top: { color: '#f8cb22', sleeves: 0.6, length: 0.1, loose: 0.6, collar: 'round', trim: '#3f9fc4', buttons: 2 },
      legs: { color: '#f8cb22', length: 1.35, wide: 0.5 },
    },
    shoes: 'bare',
  };
});

/* skins/treasurehunter.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A freckled treasure hunter with a ponytail, cream shirt, khaki shorts, a satchel and a glowing torch.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'treasurehunter', look: 'v2',
    body: { height: 1.72, weight: 0.18, bust: 0.3, legs: 1.04 },
    motion: { weight: 0.35, energy: 0.75, age: 'adult' },
    skin: '#e8ab80',
    face: {
      eyes: { color: 'green', w: 0.22, h: 0.27 }, nose: 12, jaw: 0.52, smile: 0.7, freckles: true, lashes: true,
      brow: { t: 8, c: '#6a331a' },
    },
    hair: { style: 'ponytail', color: '#a4461f', fringe: 'side', tie: '#2f8f83' },
    wear: {
      top: { color: '#f4ead0', sleeves: 1.35, collar: 'flat', buttons: 3, pockets: true, trim: '#c9a86a' },
      legs: { color: '#a98d55', length: 0.8, wide: 0.6, cuff: '#8a7040' },
      belt: '#5a3520', scarf: '#2f8f83',
      strap: { color: '#5a3520', bag: '#b06a34' },
      socks: { color: '#2f8f83', length: 0.55 },
      hold: { type: 'torch', color: '#6a4526', gem: '#e8b33c' },
    },
    shoes: { style: 'boot', color: '#6a3f24', sole: '#2e1d12' },
  };
});

/* skins/unclesam.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Uncle Sam: tall and lean, white goatee, striped top hat with stars, navy tailcoat, red bow tie, striped trousers.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'unclesam', look: 'v2',
    body: { height: 1.94, weight: 0.08, belly: 0, muscle: 0.2, shoulders: 1.02, legs: 1.06 },
    motion: { weight: 0.45, energy: 0.6, age: 'adult' },
    skin: '#f0bd98',
    face: { eyes: { color: 'blue', w: 0.2, h: 0.245 }, nose: 21, jaw: 0.56, chin: 1.07, cheek: 0.86, smile: 0.35, wrinkles: true, brow: { t: 13, c: '#fbf8f2', tilt: -0.25 }, beard: 'point', beardColor: '#fbf8f2' },
    hair: { style: 'balding', color: '#f6f3ee', length: 1.15 },
    hat: { type: 'tophat', color: '#fbf6ea', stripe: '#d23b3a', stars: true, band: '#28407e', tall: 1.2 },
    wear: {
      top: { color: '#fbf3df', sleeves: 1.8 },
      tailcoat: { color: '#2b3f7c', under: '#f6ecd2', cuffs: '#d23b3a', buttons: '#f2c14e' },
      bowtie: '#d23b3a',
      legs: { color: '#fbf6ea', length: 1.9, pattern: 'stripes', trim: '#d23b3a' },
    },
    shoes: { style: 'shoe', color: '#3a2a30' },
  };
});

/* skins/vampire.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A tall pale vampire with sleek hair, fangs, a black suit, a crimson vest and a high-collared cape.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'vampire', look: 'v2',
    body: { height: 1.80, weight: 0.08, shoulders: 1.12, neck: 1.08, legs: 1.07 },
    motion: { weight: 0.3, energy: 0.35, age: 'adult' },
    skin: '#d5c6e6',
    face: { eyes: { color: 'amber', white: '#f8f2ff', w: 0.2, h: 0.215 }, nose: { bridge: true }, jaw: 0.48, chin: 1.08, cheek: 0.84, fangs: true, smile: 0.5, blush: 0, lips: '#8a2d55', ears: 'elf', brow: { t: 8, c: '#211a35' } },
    hair: { style: 'buzz', fringe: 'none', color: '#2b2346' },
    wear: {
      top: { color: '#f4f0f8', sleeves: 1.8 },
      vest: '#b8203c',
      legs: { color: '#3a3552', length: 1.85 },
      robe: { color: '#2b2740', trim: '#6b6390', open: true, length: 0.7 },
      cape: { color: '#c41f3e', length: 1.0 }, highcollar: '#d4233f',
      pendant: { color: '#ffcb3d', shape: 'diamond' },
    },
    shoes: { style: 'shoe', color: '#1c1826' },
  };
});

/* skins/veer.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Veer, a legendary archer king of our own: rayed sun crown, great moustache, white dhoti, purple stole and a golden bow.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'veer', look: 'v2',
    body: { height: 1.9, weight: 0.3, belly: 0, muscle: 0.75, shoulders: 1.14 },
    motion: { weight: 0.65, energy: 0.45, age: 'adult' },
    skin: '#b9774a',
    face: { eyes: { color: 'brown', w: 0.19, h: 0.23 }, nose: 18, jaw: 0.66, chin: 1.04, smile: 0.3, brow: { t: 11, c: '#1c1014', tilt: -0.25 }, moustache: 'curl', beardColor: '#1c1014', earrings: '#f0b42a', paint: { type: 'tilak', color: '#c8242f', dot: '#c8242f' } },
    hair: { style: 'long', color: '#1c1014', fringe: 'none', length: 1.5 },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#6a2c9c', trim: '#c8322f', tall: 0.65, rays: true },
    wear: {
      legs: { type: 'dhoti', color: '#f8f1de', length: 1.8, wide: 0.9 },
      stole: { color: '#6a2c9c', trim: '#f0b42a' },
      waistcloth: { color: '#8e1c32', trim: '#f0b42a' },
      necklace: '#f0b42a',
      bangles: { color: '#f0b42a', trim: '#8e1c32' },
      back: { type: 'quiver', color: '#8e1c32', gem: '#f0b42a' },
      hold: { type: 'bow', hand: 'far', color: '#e8a820' },
    },
    shoes: { style: 'curl', color: '#8e1c32' },
  };
});

/* skins/vera.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// skins/vera.js - Vera, tall and graceful: long locs, emerald gown with gold hem, belt and necklace.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'vera', look: 'v2',
    body: { height: 1.8, weight: 0.08, bust: 0.35, neck: 1.14, legs: 1.06, head: 0.95, shoulders: 0.95 },
    motion: { weight: 0.15, energy: 0.35, age: 'adult' },
    skin: '#7a4a35',
    face: {
      eyes: { color: 'amber', w: 0.205, h: 0.235 },
      nose: { bridge: true }, jaw: 0.50, chin: 1.04, cheek: 0.90, smile: 0.35,
      brow: { t: 7, c: '#170e12' },
      lips: '#a5334d', lashes: true, earrings: '#f0bd3c',
    },
    hair: { style: 'locs', color: '#22161c', length: 1.5, fringe: 'none', tie: '#f0bd3c' },
    wear: {
      top: { color: '#0f7d5a', sleeves: 0.62, length: 1.75, flare: 0.8, collar: 'round', trim: '#f0bd3c', hem: '#f0bd3c' },
      legs: { color: '#0f7d5a', length: 0.4 },
      belt: '#f0bd3c',
      necklace: '#f0bd3c',
    },
    shoes: { style: 'shoe', color: '#0a4a38', sole: '#f0bd3c' },
  };
});

/* skins/viking.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A huge, jolly viking with a horned helmet, a great ginger braided beard, a fur collar, leather armour and an axe.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'viking', look: 'v2',
    body: { height: 1.9, weight: 0.8, muscle: 0.7, shoulders: 1.15, legs: 0.94 },
    motion: { weight: 0.95, energy: 0.6, age: 'adult' },
    skin: '#e9a883',
    face: {
      eyes: { color: 'blue', w: 0.185, h: 0.22 }, nose: 28, jaw: 0.7, cheek: 1.02, smile: 0.8, blush: 1,
      brow: { t: 13, c: '#c4561f' }, beard: 'braided', moustache: 'big', beardColor: '#e07a30',
    },
    hair: { style: 'long', color: '#d96f2a', length: 1.2, fringe: 'none' },
    hat: { type: 'horned', color: '#8e99a8', trim: '#f2e6c8', band: '#c98a3c' },
    wear: {
      top: { color: '#3f6b66', sleeves: 1.35, length: 0.5 },
      legs: { color: '#5a4636', length: 1.85, wide: 0.8 },
      armor: { color: '#8a5a34', trim: '#d9a24a', style: 'leather', parts: ['chest', 'bracers', 'belt'] },
      furcollar: '#ece0c8',
      hold: { type: 'axe', color: '#7a4a24', gem: '#d9a24a', blade: '#cfd8e2' },
    },
    shoes: { style: 'boot', color: '#4a2f1e', cuff: '#ece0c8' },
  };
});

/* skins/vishnu.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Vishnu: blue, a tall crown, yellow dhoti, a long garland and four arms with discus, conch, mace and lotus.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'vishnu', look: 'v2',
    body: { height: 1.86, weight: 0.22, belly: 0, muscle: 0.55, shoulders: 1.08 },
    motion: { weight: 0.5, energy: 0.35, age: 'adult' },
    skin: '#4f86c6',
    face: { eyes: { color: 'brown', w: 0.21, h: 0.25 }, nose: 0, jaw: 0.56, chin: 1.0, smile: 0.45, brow: { t: 8, c: '#171230' }, earrings: '#f0b42a', paint: { type: 'naam', color: '#fff0c0', dot: '#d8332c' } },
    hair: { style: 'long', length: 1.4, color: '#1b1626', fringe: 'none' },
    hat: { type: 'mukut', color: '#f0b42a', gem: '#d8332c', trim: '#2f9e8f', tall: 1.5 },
    wear: {
      arms: { back: [{ hold: 'discus', side: 'far' }, { hold: 'conch', side: 'near' }] },
      legs: { type: 'dhoti', color: '#f7c320', length: 1.75, wide: 0.7 },
      waistcloth: { color: '#d8432c', trim: '#f6cf5a' },
      garland: { color: '#fff3e0', second: '#e05a7a', length: 1.8 },
      beads: { color: '#f0b42a', arms: true, wrists: false },
      hold: { type: 'mace', hand: 'far' },
      anklets: { color: '#f0b42a' },
      bangles: { color: '#f0b42a', trim: '#b5761a' },
    },
    shoes: 'bare',
  };
});

/* skins/waitress.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Diner waitress: mint dress with white collar and apron, paper cap, curled dark hair, red lips, tray with shake and burger.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'waitress', look: 'v2',
    body: { height: 1.64, weight: 0.24, bust: 0.45, hips: 1.08 },
    motion: { weight: 0.4, energy: 0.8, age: 'adult' },
    skin: '#d99c76',
    face: { eyes: { color: 'brown' }, nose: 13, jaw: 0.52, cheek: 0.98, smile: 0.8, lashes: true, lips: '#d22c34', brow: { t: 7, c: '#2a1a18' }, earrings: '#fbf8f0' },
    hair: { style: 'curls', color: '#2c1c1c', fringe: 'side' },
    hat: { type: 'diner', color: '#fbf8f0', trim: '#e2505a' },
    wear: {
      top: { color: '#7fd0b8', sleeves: 0.6, length: 0.1, collar: 'flat', trim: '#fbf8f0', cuff: '#fbf8f0', buttons: 2, buttonColor: '#fbf8f0' },
      legs: { type: 'skirt', color: '#7fd0b8', length: 1.15, wide: 0.7, hem: '#fbf8f0' },
      apron: '#fbf8f0',
      belt: '#fbf8f0',
      socks: { color: '#fbf6ea', length: 0.3 },
      hold: { type: 'tray', load: 'both' },
    },
    shoes: { style: 'sneaker', color: '#fbf6ea', sole: '#e2505a' },
  };
});

/* skins/wallclimber.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// Wall-climbing teen hero, our own: a gecko hero in a lime and charcoal scale suit, smooth hood, big orange goggle eyes, little gecko tail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'wallclimber', look: 'v2',
    body: { height: 1.66, weight: 0.08, muscle: 0.3, legs: 1.05 },
    motion: { weight: 0.2, energy: 0.95, age: 'adult' },
    skin: '#e3a57c',
    face: { eyes: { color: 'brown' }, nose: 12, jaw: 0.5, smile: 0.9, brow: { t: 8, c: '#3a2a24' } },
    hair: { style: 'short', color: '#3a2a24' },
    hat: { type: 'hero', color: '#8cc63a', trim: '#3a404c', lens: '#ff9a2e' },
    wear: {
      hero: { color: '#8cc63a', second: '#3a404c', trim: '#ff9a2e', style: 'scales' },
      gloves: '#3a404c',
      belt: '#ff9a2e',
      tail: { type: 'cat', color: '#8cc63a', tip: '#3a404c' },
    },
    shoes: { style: 'boot', color: '#3a404c' },
  };
});

/* skins/washington.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// George Washington: white rolled and tied hair, black tricorn, navy coat with buff facings and gold buttons, buff waistcoat and breeches, tall boots.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'washington', look: 'v2',
    body: { height: 1.9, weight: 0.28, belly: 0.05, muscle: 0.4, shoulders: 1.1 },
    motion: { weight: 0.75, energy: 0.35, age: 'adult' },
    skin: '#efbb98',
    face: { eyes: { color: 'blue', w: 0.195, h: 0.235 }, nose: 16, jaw: 0.68, chin: 1.04, smile: 0.15, brow: { t: 10, c: '#a89c94', tilt: -0.2 } },
    hair: { style: 'queue', color: '#f3f0ec', tie: '#23233a' },
    hat: { type: 'tricorn', color: '#26243a', band: '#f2c14e', trim: '#f2c14e' },
    wear: {
      top: { color: '#fbf6ea' },
      tailcoat: { color: '#27377a', under: '#eed49a', facings: '#eed49a', cuffs: '#eed49a', buttons: '#f2c14e', length: 1.15 },
      jabot: '#fdfaf2',
      legs: { color: '#eed49a', length: 1.6, waist: true },
    },
    shoes: { style: 'tall', color: '#2a2630' },
  };
});

/* skins/werewolf.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A friendly werewolf with a grey-brown wolf head, a torn check shirt, torn jeans and a tail.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'werewolf', look: 'v2',
    body: { height: 1.90, weight: 0.3, shoulders: 1.18, muscle: 0.7, hunch: 0.3, hands: 1.15, feet: 1.15 },
    motion: { weight: 0.75, energy: 0.6, age: 'adult' },
    skin: '#8d7766',
    hair: { style: 'bald' },
    face: { beast: {
      size: 1, yaw: 34,
      palette: { coat: '#8d7766', cream: '#e8dccb', inner: '#d99c94', mark: '#3a2c2a' },
      ears: { type: 'prick', lon: 56, lat: 50, len: 0.95, w: 0.42, tip: 0.3 },
      muzzle: { len: 1.55, w0: 0.5, w1: 0.26, color: '#e8dccb' },
      nose: { w: 0.19, h: 0.15 },
      eyes: { lon: 30, lat: 9, w: 19, h: 20, c: ['#4a2a08', '#d08a14', '#ffe25a'] },
      cheek: { n: 3, from: 6, to: -60, color: 'coat' }, teeth: 1,
    } },
    wear: {
      top: { color: '#c23f36', sleeves: 1.35, length: 0.35, pattern: 'check', trim: '#4a1f28', ragged: true, collar: 'flat' },
      legs: { color: '#44679c', length: 1.5, wide: 0.3, cuff: false },
      fur: '#8d7766', belt: '#4a3020',
      tail: { type: 'wolf', color: '#8d7766', tip: '#e8dccb' },
    },
    shoes: 'bare',
  };
});

/* skins/wickedwitch.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// The Wicked Witch of the West of the book: small and old, pale skin, one eye with a patch, little plaits, tall pale-yellow hat, frilled ochre and mulberry jacket, umbrella.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'wickedwitch', look: 'v2',
    body: { height: 1.45, weight: 0.08, hunch: 0.45, neck: 0.9 },
    motion: { weight: 0.45, energy: 0.55, age: 'elder' },
    skin: '#e9c8b4',
    face: { eyes: { color: 'violet', w: 0.19, h: 0.22 }, nose: 14, jaw: 0.46, chin: 1.08, cheek: 0.84, smile: -0.8, wrinkles: true, eyepatch: '#2a1c2a', lips: '#8e4a62', blush: 0.3, brow: { t: 8, c: '#8a8290', tilt: -0.9 } },
    hair: { style: 'twinbraids', color: '#a9a2ae', tie: '#8a2f62', length: 1.3 },
    hat: { type: 'tophat', color: '#efdc8a', band: '#8a2f62', tall: 1.4 },
    wear: {
      top: { color: '#c98a2e', sleeves: 1.75, length: 0.3, flare: 2.4, collar: 'none', trim: '#8a2f62', cuff: '#8a2f62', hem: '#8a2f62', buttons: 3 },
      ruff: '#a03a70', bowtie: '#e8b04a',
      legs: { type: 'skirt', color: '#7a2a56', length: 1.6, wide: 0.9, waist: true, pleats: true },
      hold: { type: 'umbrella', color: '#4a2a50' },
    },
    shoes: { style: 'boot', color: '#3a2438' },
  };
});

/* skins/witch.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A young witch with wavy orange hair, a plum dress, striped socks, a pointed hat and a broom.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'witch', look: 'v2',
    body: { height: 1.65, weight: 0.1, bust: 0.3, legs: 1.05 },
    motion: { weight: 0.25, energy: 0.75, age: 'adult' },
    skin: '#f4c9ac',
    face: { eyes: { color: 'violet', w: 0.225, h: 0.27 }, lashes: true, nose: 13, jaw: 0.48, smile: 0.8, freckles: true, lips: '#a93a62', brow: { t: 6, c: '#b4501c' } },
    hair: { style: 'wavy', color: '#f07b25', length: 1.6, fringe: 'side' },
    hat: { type: 'wizard', color: '#4a2450', band: '#ff7a2e', trim: '#ffd166' },
    wear: {
      top: { color: '#5a2b62', sleeves: 1.8, length: 0.95, flare: 2, bell: 0.8, ragged: true, trim: '#ff9a3c', collar: 'round' },
      legs: { color: '#5a2b62', length: 0.4 },
      socks: { color: '#ff8c2e', length: 0.9 }, belt: '#ff7a2e',
      hold: { type: 'broom', color: '#9a6436', gem: '#e8ae3c' },
    },
    shoes: { style: 'curl', color: '#2e2038' },
  };
});

/* skins/wizard.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A very old wizard with a long white beard, a starry midnight robe, a tall hat and a staff.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'wizard', look: 'v2',
    body: { height: 1.75, weight: 0.12, hunch: 0.35 },
    motion: { weight: 0.45, energy: 0.3, age: 'elder' },
    skin: '#e6b093',
    face: { eyes: { color: 'blue', w: 0.18, h: 0.21 }, nose: 26, cheek: 0.9, wrinkles: true, smile: 0.4, beard: 'long', moustache: 'big', beardColor: '#f4f2ec', brow: { t: 13, c: '#f4f2ec' } },
    hair: { style: 'long', color: '#e9e6de', fringe: 'none', length: 1.3 },
    hat: { type: 'wizard', color: '#2c3478', band: '#f2c14e', trim: '#fff0b0', stars: '#f2c14e' },
    wear: {
      top: { color: '#3a4596', sleeves: 1.8, length: 1.7, flare: 1.4, bell: 1.6, emblem: { type: 'star', color: '#f2c14e' }, trim: '#f2c14e', hem: '#f2c14e', cuff: '#f2c14e', collar: 'none' },
      legs: { color: '#2c3478', length: 0.4 },
      belt: '#f2c14e',
      hold: { type: 'staff', color: '#9a6436', gem: '#5fe0e8' },
    },
    shoes: { style: 'curl', color: '#7a4a9c' },
  };
});

/* skins/zeus.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A mighty old sky god with a long white beard, gold laurel, white toga and a lightning bolt.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'zeus', look: 'v2',
    body: { height: 1.98, weight: 0.3, belly: 0, muscle: 1, shoulders: 1.15 },
    motion: { weight: 0.95, energy: 0.5, age: 'adult' },
    skin: '#d8976c',
    face: { eyes: { color: 'blue', w: 0.19, h: 0.23 }, nose: 24, jaw: 0.68, smile: 0.3, brow: { t: 13, c: '#f2f4f8' }, beard: 'long', moustache: 'big', beardColor: '#f2f4f8', wrinkles: true },
    hair: { style: 'wavy', color: '#f2f4f8', fringe: 'none', length: 1.3 },
    hat: { type: 'laurel', color: '#f2bb2e', gem: '#ffe38a' },
    wear: {
      top: { color: '#f6f3ea', sleeves: 0, length: 1.05, flare: 1, collar: 'none', hem: '#f2bb2e', trim: '#f2bb2e' },
      legs: { color: '#f6f3ea', type: 'skirt', length: 1.1 },
      toga: '#f6f3ea',
      cape: { color: '#5b3fa8', length: 1.05 },
      belt: '#f2bb2e',
      armor: { color: '#f2bb2e', trim: '#fff0b0', style: 'gold', parts: ['bracers'] },
      hold: { type: 'bolt', color: '#ffd21f', gem: '#fff6b0' },
    },
    shoes: { style: 'sandal', color: '#c98a2c' },
  };
});

/* skins/zombie.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
// A goofy green zombie office worker with stitches, tired eyes, a torn shirt and a crooked tie.
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'zombie', look: 'v2',
    body: { height: 1.74, weight: 0.25, hunch: 0.45, arms: 1.06, shoulders: 0.95 },
    motion: { weight: 0.6, energy: 0.1, age: 'adult' },
    skin: '#9dbc8c',
    face: { eyes: { color: 'grey', white: '#f4f7d0', w: 0.24, h: 0.27 }, nose: 18, jaw: 0.6, chin: 0.92, stitches: true, bags: true, blush: 0, smile: -0.1, brow: { t: 9, c: '#2e3a30' } },
    hair: { style: 'short', color: '#39463c', cowlick: true },
    wear: {
      top: { color: '#dfe3ea', sleeves: 1.35, length: 0.3, ragged: true, collar: 'flat' },
      tie: '#d24a3a', patches: '#b9a377',
      legs: { color: '#6c6a72', length: 1.7, wide: 0.4 },
      belt: '#3a2c28',
    },
    shoes: { style: 'shoe', color: '#6a3f2c' },
  };
});

/* skins/zuri.js */
/*! CharAI character by riponcm | https://github.com/riponcm/CharAI | CC BY 4.0: credit required, see NOTICE */
(function (root, factory) {
  const skin = factory();
  if (typeof module === 'object' && module.exports) module.exports = skin;
  else { root.CharSkins = root.CharSkins || {}; root.CharSkins[skin.name] = skin; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  return {
    name: 'zuri', look: 'v2',
    body: { height: 1.75, weight: 0.06 },
    motion: { weight: 0.25, energy: 0.6, age: 'adult' },
    skin: '#8a4f38',
    face: { eyes: { color: 'brown', w: 0.225, h: 0.265 }, nose: { bridge: true }, lips: '#b8433f', lashes: true, earrings: true, jaw: 0.52, cheek: 0.90, brow: { t: 7.5, c: '#24121c', w: 14 } },
    hair: { style: 'afro', color: '#3a2230' }, hat: { type: 'headband', color: '#f2b63c' },
    wear: {
      top: { color: '#f6ead2', sleeves: 0.62, collar: 'round' },
      legs: { color: '#1f8a86', length: 1.72, wide: 0.8, cuff: '#5fc7b4' },
      bib: { color: '#1f8a86' },
      strap: { color: '#e8623f', bag: '#c98a4b' },
    },
    shoes: { style: 'sneaker', color: '#e8623f' },
  }
;
});
