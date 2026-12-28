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
