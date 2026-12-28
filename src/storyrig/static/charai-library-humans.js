/* CharAI human and humanoid creature skins, pinned upstream c9d07f2164db328e68bba929c2d8cb22748a74f3. Original license headers retained. */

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
