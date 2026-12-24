/*
 * The hero's scene: one ticket, from the words to the yes, in one continuous
 * space — the board lying flat, its three columns, and Ponos standing on the
 * middle one.
 *
 * Everything on screen is a function of one number, `t`, from 0 to 3: the
 * whole part is the beat (you write, Ponos works, you say yes), the rest how
 * far into it. The film plays `t`, a label moves it, a pause leaves it where it
 * is, and scripts/shoot_hero.py asks for the three values the still pictures
 * are — so the picture the page opens on is this very scene, and the canvas
 * takes over from it without a jump.
 *
 * The cards are in the volume rather than CSS 3D laid over it: the ticket goes
 * into Ponos and the pull request comes out of him, behind his shell, and both
 * throw their shadow on the board — which a DOM element over a canvas cannot.
 * Their words are drawn on a canvas at twice the size they are read at, from
 * the JSON the page carries in its language.
 *
 * No colour is written here. The page's come from its tokens, read again when
 * the theme turns; the robot's, his proportions and his faces come from his
 * own source, mascot/ponos-robot.js: the volume is his drawing given a depth.
 */
import {
  CanvasTexture, CircleGeometry, Color, DirectionalLight, ExtrudeGeometry, Group, HemisphereLight, Mesh,
  MeshBasicMaterial, MeshLambertMaterial, MeshStandardMaterial, PCFShadowMap, PerspectiveCamera, PlaneGeometry, Scene, Shape,
  SRGBColorSpace, WebGLRenderer,
} from './three.js';
import { PALETTES, STATES, standalone } from '../mascot/ponos-robot.js?v=lcd';

export const BEATS = ['write', 'work', 'approve'];
const SECONDS = 5; // a beat
const STILLS = [0.55, 1.86, 2.44]; // what the still pictures show
const ENTRY = [0.13, 1.01, 2.2]; // where a label lands, before the beat plays
const HOLD = [0.55, 1.86, 2.9]; // where a beat waits when nothing advances it
const PHONE = '(max-width: 640px)';

/* -- numbers -------------------------------------------------------------- */

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x) => { const k = clamp(x); return k * k * (3 - 2 * k); };
const during = (t, from, to) => smooth((t - from) / (to - from));
const wrap = (t) => ((t % 3) + 3) % 3;

/* Through keys `[t, a, b, …]`, a monotone cubic: it slows at a pose held by two
   equal keys, crosses the others without stopping, and never overshoots. */
function along(keys, t) {
  const last = keys.length - 1;
  if (t <= keys[0][0]) return keys[0].slice(1);
  if (t >= keys[last][0]) return keys[last].slice(1);
  let i = 0;
  while (t > keys[i + 1][0]) i += 1;
  const slope = (n, c) => (n < 0 || n >= last ? 0 : (keys[n + 1][c] - keys[n][c]) / (keys[n + 1][0] - keys[n][0]));
  const tangent = (n, c) => {
    const a = slope(n - 1, c), b = slope(n, c);
    return a * b <= 0 ? 0 : (2 * a * b) / (a + b);
  };
  const h = keys[i + 1][0] - keys[i][0];
  const x = (t - keys[i][0]) / h;
  return keys[i].slice(1).map((from, n) => {
    const c = n + 1;
    const to = keys[i + 1][c];
    return from + (to - from) * x * x * (3 - 2 * x)
      + h * x * (1 - x) * ((1 - x) * tangent(i, c) - x * tangent(i + 1, c));
  });
}

/* -- the film ------------------------------------------------------------- */

const LANE = 1.84; // from the middle of a column to the next
const SLOT = 0.35; // a card's scale when it goes through the slot

/* x, y, z, then the turns about x, y and z, then the scale. */
const film = (phone) => {
  const written = phone ? [-1.02, 1.06, 1.4, -0.04, 0.16, 0.02, 0.94] : [-1.2, 1.0, 1.4, -0.04, 0.24, 0.03, 1];
  const returned = phone ? [1.16, 0.98, 1.4, -0.04, -0.14, -0.01, 0.94] : [1.42, 1.04, 1.35, -0.04, -0.22, -0.02, 1];
  const flat = (x) => [x, 0.04, 0.12, -1.5708, 0, 0, 0.98];
  return {
    ticket: [
      [0, ...flat(-LANE)], [0.13, ...written], [0.64, ...written],
      [0.77, -0.42, 1.62, 0.95, 0.1, 0.1, 0, 0.62], [0.87, 0, 1.5, 0, 0, 0, 0, SLOT],
      [0.91, 0, 1.5, 0, 0, 0, 0, SLOT], [1.05, 0, 0.6, 0, 0, 0, 0, SLOT],
    ],
    request: [
      [2, 0, 0.6, 0, 0, 0, 0, SLOT], [2.09, 0, 1.52, 0, 0, 0, 0, SLOT],
      [2.15, 0.55, 1.5, 0.85, 0.05, -0.1, 0, 0.66], [2.25, ...returned], [2.62, ...returned],
      [2.72, phone ? 1.42 : 1.7, 0.95, 1.0, -0.75, -0.08, 0, 1], [2.84, ...flat(LANE)],
    ],
    // The camera: where it stands, then where it looks.
    camera: phone
      ? [
        [0.14, -0.92, 1.4, 5.25, -0.74, 0.7, 0], [0.64, -0.92, 1.4, 5.25, -0.74, 0.7, 0],
        [1.1, 0, 1.45, 5.7, 0, 0.84, 0], [1.88, 0, 1.45, 5.7, 0, 0.84, 0],
        [2.24, 1.05, 1.4, 5.3, 0.9, 0.7, 0], [2.62, 1.05, 1.4, 5.3, 0.9, 0.7, 0],
        [2.84, 1.35, 3.3, 5.2, 1.22, 0.4, 0.2], [2.93, 1.35, 3.3, 5.2, 1.22, 0.4, 0.2],
        [3.14, -0.92, 1.4, 5.25, -0.74, 0.7, 0],
      ]
      : [
        [0.14, -1.15, 1.45, 6.5, -0.72, 0.76, 0], [0.64, -1.15, 1.45, 6.5, -0.72, 0.76, 0],
        [1.1, 0.35, 1.55, 6.7, 0, 0.86, 0], [1.88, 0.1, 1.55, 6.6, 0, 0.86, 0],
        [2.24, 1.4, 1.45, 6.4, 1.0, 0.78, 0], [2.62, 1.4, 1.45, 6.4, 1.0, 0.78, 0],
        [2.84, 1.2, 3.3, 6.0, 0.98, 0.36, 0.2], [2.93, 1.2, 3.3, 6.0, 0.98, 0.36, 0.2],
        [3.14, -1.15, 1.45, 6.5, -0.72, 0.76, 0],
      ],
    // Ponos turns to what he is handed, and to what he hands back.
    turn: [[0.14, -0.38], [0.7, -0.38], [0.88, 0], [2.08, 0], [2.24, 0.34], [2.9, 0.34], [3.14, -0.38]],
  };
};

/* What the session does, each on its plane, one behind the other: when it
   comes out, and where it stands. */
const planes = (phone) => (phone
  ? { branch: [1.1, -0.5, 1.8, -0.4, 0.14, 1.3], files: [1.26, 0.7, 1.32, 0.6, -0.16, 1.1], tests: [1.44, -0.56, 0.38, 1.1, 0.14, 1.08] }
  : { branch: [1.1, -0.86, 1.6, -0.5, 0.24, 1.2], files: [1.26, 0.98, 1.22, 0.45, -0.26, 1.08], tests: [1.44, -0.8, 0.46, 1.1, 0.22, 1] });

const mood = (t) => (t < 0.12 || (t >= 0.12 && t < 0.68) ? 'idle' : t < 1.05 ? 'thinking' : t < 2.02 ? 'working' : 'success');

/* -- the page's colours and faces ----------------------------------------- */

const TOKENS = ['background', 'foreground', 'card', 'muted', 'muted-foreground', 'border', 'input', 'primary', 'primary-foreground', 'success'];

function readTokens() {
  const style = getComputedStyle(document.documentElement);
  const found = Object.fromEntries(TOKENS.map((name) => [name, style.getPropertyValue(`--${name}`).trim()]));
  for (const face of ['heading', 'body', 'mono']) found[face] = style.getPropertyValue(`--typeface-${face}`).trim();
  found.dark = document.documentElement.classList.contains('dark');
  found.robot = PALETTES[found.dark ? 'dark' : 'light'];
  return found;
}

/* -- shapes ---------------------------------------------------------------- */

/* A rounded slab, `w` × `h` over all, its edges softened by `bevel`, its front
   face at z = 0 and its drawing laid over that whole face. */
function slab(w, h, radius, depth, bevel, segments = 3) {
  const x = w / 2 - bevel, y = h / 2 - bevel, r = Math.max(0.001, radius - bevel);
  const shape = new Shape();
  shape.moveTo(-x + r, -y);
  shape.lineTo(x - r, -y); shape.absarc(x - r, -y + r, r, -Math.PI / 2, 0);
  shape.lineTo(x, y - r); shape.absarc(x - r, y - r, r, 0, Math.PI / 2);
  shape.lineTo(-x + r, y); shape.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI);
  shape.lineTo(-x, -y + r); shape.absarc(-x + r, -y + r, r, Math.PI, Math.PI * 1.5);
  const geometry = new ExtrudeGeometry(shape, {
    depth: Math.max(0.001, depth - 2 * bevel), bevelThickness: bevel, bevelSize: bevel, bevelSegments: segments, curveSegments: 14,
  });
  geometry.translate(0, 0, bevel - depth);
  const { position, uv } = geometry.attributes;
  for (let i = 0; i < position.count; i += 1) uv.setXY(i, position.getX(i) / w + 0.5, position.getY(i) / h + 0.5);
  return geometry;
}

// Paper and board give back their colour and nothing else, so a token is seen as it
// is; only Ponos's shell has a little sheen.
const matte = (options) => new MeshLambertMaterial(options);
const moulded = (roughness) => new MeshStandardMaterial({ roughness, metalness: 0 });

/* An extrusion is faceted: here the faces of a soft edge share their light, and
   the ones that meet at an angle keep theirs. */
function soften(geometry) {
  const { position, normal } = geometry.attributes;
  const corners = new Map();
  for (let i = 0; i < position.count; i += 1) {
    const [x, y, z] = [position.getX(i), position.getY(i), position.getZ(i)].map((n) => Math.round((n + 1) * 1e4));
    const key = (x * 3e4 + y) * 3e4 + z;
    if (!corners.has(key)) corners.set(key, []);
    corners.get(key).push([i, normal.getX(i), normal.getY(i), normal.getZ(i)]);
  }
  for (const met of corners.values()) {
    for (const [i, x, y, z] of met) {
      const sum = [0, 0, 0];
      for (const [, a, b, c] of met) if (x * a + y * b + z * c > 0.75) { sum[0] += a; sum[1] += b; sum[2] += c; }
      normal.setXYZ(i, ...sum.map((n) => n / Math.hypot(...sum)));
    }
  }
  return geometry;
}

/* -- a drawing on a face ---------------------------------------------------- */

const FINE = 2.6; // canvas pixels per unit of a drawing: twice what is shown, at the widest

/* A face drawn on a canvas, drawn again only when what it says has changed. */
class Face {
  constructor(width, height, draw, anisotropy) {
    this.width = width; this.height = height; this.draw = draw; this.said = null;
    this.canvas = document.createElement('canvas');
    this.canvas.width = Math.round(width * FINE); this.canvas.height = Math.round(height * FINE);
    this.pen = this.canvas.getContext('2d');
    this.texture = new CanvasTexture(this.canvas);
    this.texture.colorSpace = SRGBColorSpace;
    this.texture.anisotropy = anisotropy;
  }

  say(look, ...words) {
    const key = words.join('|');
    if (key === this.said) return;
    this.said = key;
    this.pen.setTransform(FINE, 0, 0, FINE, 0, 0);
    this.pen.textBaseline = 'alphabetic';
    this.draw(this.pen, look, ...words);
    this.texture.needsUpdate = true;
  }
}

function write(pen, text, x, y, font, colour) {
  pen.font = font; pen.fillStyle = colour;
  pen.fillText(text, x, y);
  return x + pen.measureText(text).width;
}

function lines(pen, text, width) {
  const out = [''];
  for (const word of text.split(' ')) {
    const longer = out[out.length - 1] ? `${out[out.length - 1]} ${word}` : word;
    if (out[out.length - 1] && pen.measureText(longer).width > width) out.push(word);
    else out[out.length - 1] = longer;
  }
  return out;
}

function short(pen, text, width) {
  let out = text;
  while (out && pen.measureText(out === text ? out : `${out}…`).width > width) out = out.slice(0, -1);
  return out === text ? out : `${out}…`;
}

function dot(pen, x, y, r, colour) {
  pen.fillStyle = colour; pen.beginPath(); pen.arc(x, y, r, 0, 7); pen.fill();
}

function stroke(pen, path, x, y, scale, colour, width = 2) {
  pen.save(); pen.translate(x, y); pen.scale(scale, scale);
  pen.strokeStyle = colour; pen.lineWidth = width; pen.lineCap = 'round'; pen.lineJoin = 'round';
  pen.stroke(new Path2D(path)); pen.restore();
}

const TICK = 'M20 6 9 17l-5-5';
const BRANCH = 'M6 3v12M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM18 9a9 9 0 0 1-9 9';
const PULL = 'M18 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM6 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM13 6h3a2 2 0 0 1 2 2v7M6 9v12';

function paper(pen, look, width, height, radius) {
  pen.fillStyle = look.card; pen.fillRect(0, 0, width, height);
  pen.strokeStyle = look.input; pen.lineWidth = 1.5;
  pen.beginPath(); pen.roundRect(1.5, 1.5, width - 3, height - 3, radius); pen.stroke();
}

/* The line above a card's title, as on the console: the project, then the type. */
function heading(pen, look, words) {
  pen.fillStyle = look.muted; pen.beginPath(); pen.arc(33, 35, 11, 0, 7); pen.fill();
  pen.textAlign = 'center';
  write(pen, words.project[0], 33, 39.5, `700 12px ${look.body}`, look.foreground);
  pen.textAlign = 'left';
  const end = write(pen, words.project, 52, 40.5, `400 16px ${look.body}`, look['muted-foreground']);
  dot(pen, end + 19, 35, 5, look.success);
  write(pen, 'Feature', end + 30, 40.5, `400 16px ${look.body}`, look['muted-foreground']);
}

/* The title, then the number after its last word, as the console sets it. */
function title(pen, look, words, y, size, typed = words.title.length, caret = false) {
  const font = `600 ${size}px ${look.heading}`;
  pen.font = font;
  let left = typed, at = y, end = 22;
  for (const line of lines(pen, words.title, 352)) {
    const said = line.slice(0, Math.max(0, left));
    if (left > 0 || at === y) end = write(pen, said, 22, at, font, look.foreground);
    if (left > 0 && left <= line.length && typed < words.title.length) break;
    left -= line.length + 1; at += size * 1.24;
  }
  if (typed < words.title.length) at = y + (Math.round((at - y) / (size * 1.24)) + 1) * size * 1.24;
  const base = at - size * 1.24;
  if (caret) { pen.fillStyle = look.primary; pen.fillRect(end + 2, base - size * 0.82, 2.5, size * 1.02); }
  if (typed >= words.title.length) {
    const mono = `400 16px ${look.mono}`;
    pen.font = mono;
    if (end + 10 + pen.measureText(words.id).width > 380) { at += 22; end = 12; }
    write(pen, words.id, end + 10, at - size * 1.24, mono, look['muted-foreground']);
  }
  return at;
}

const TICKET = [400, 248], REQUEST = [400, 322], BUTTON = [356, 52], COLUMN = [380, 620];
const SIDE = { branch: [300, 88], files: [300, 134], tests: [300, 134] };

const draw = {
  ticket: (words) => (pen, look, typed, brief, caret) => {
    paper(pen, look, ...TICKET, 13);
    heading(pen, look, words);
    title(pen, look, words, 84, 26, typed, caret === 1);
    pen.font = `400 17px ${look.body}`;
    let left = brief, end = 22, y = 158;
    for (const line of lines(pen, words.brief, 356)) {
      if (left <= 0) break;
      end = write(pen, line.slice(0, left), 22, y, `400 17px ${look.body}`, look.foreground);
      left -= line.length + 1; y += 24;
    }
    if (caret === 2) { pen.fillStyle = look.primary; pen.fillRect(end + 2, y - 24 - 14, 2, 18); }
    write(pen, words.priority, 22, 226, `400 15px ${look.body}`, look['muted-foreground']);
  },
  request: (words) => (pen, look) => {
    paper(pen, look, ...REQUEST, 13);
    stroke(pen, PULL, 21, 22, 0.98, look.success, 2.2);
    const end = write(pen, words.request, 52, 41, `600 17px ${look.body}`, look.foreground);
    pen.font = `400 16px ${look.body}`;
    write(pen, short(pen, words.waiting, 370 - end), end + 10, 41, pen.font, look['muted-foreground']);
    let y = title(pen, look, words, 86, 26) + 1;
    pen.font = `400 16px ${look.body}`;
    pen.fillStyle = look.input; pen.fillRect(22, y - 17, 2, 45);
    for (const line of lines(pen, words.report, 330).slice(0, 2)) {
      write(pen, line, 34, y, `400 16px ${look.body}`, look['muted-foreground']); y += 22;
    }
    stroke(pen, TICK, 21, 214, 0.84, look.success, 3);
    write(pen, words.tests, 47, 231, `500 17px ${look.body}`, look.foreground);
    pen.textAlign = 'right';
    write(pen, `${words.cost} · ${words.time}`, 378, 231, `600 17px ${look.body}`, look.foreground);
    pen.textAlign = 'left';
  },
  button: (words) => (pen, look, done) => {
    pen.fillStyle = done ? look.success : look.primary; pen.fillRect(0, 0, ...BUTTON);
    const colour = done ? look.card : look['primary-foreground'];
    const font = `600 20px ${look.body}`, label = done ? words.validated : words.validate;
    pen.font = font;
    const x = (BUTTON[0] - pen.measureText(label).width) / 2 + (done ? 14 : 0);
    if (done) stroke(pen, TICK, x - 31, 14.5, 0.95, colour, 3);
    write(pen, label, x, 33, font, colour);
  },
  branch: (words) => (pen, look) => {
    paper(pen, look, ...SIDE.branch, 12);
    stroke(pen, BRANCH, 17, 14, 0.85, look.primary, 2.3);
    write(pen, words.branch, 46, 31, `500 16px ${look.body}`, look['muted-foreground']);
    const slug = words.title.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
    const font = `400 17px ${look.mono}`;
    pen.font = font;
    write(pen, short(pen, `ticket/${slug}`, 264), 18, 65, font, look.foreground);
  },
  files: (words) => (pen, look, shown) => {
    paper(pen, look, ...SIDE.files, 12);
    write(pen, words.files, 18, 33, `600 17px ${look.body}`, look.foreground);
    [['Edit', 'pricing.tsx'], ['Write', 'faq.tsx']].slice(0, shown).forEach(([tool, file], i) => {
      write(pen, tool, 18, 72 + i * 32, `400 16px ${look.body}`, look['muted-foreground']);
      write(pen, file, 74, 72 + i * 32, `400 17px ${look.mono}`, look.foreground);
    });
  },
  tests: (words) => (pen, look, shown) => {
    paper(pen, look, ...SIDE.tests, 12);
    write(pen, '$ npm test', 18, 34, `400 17px ${look.mono}`, look.foreground);
    ['faq.test.tsx', 'pricing.test.tsx'].forEach((file, i) => {
      if (shown > i) stroke(pen, TICK, 16, 55 + i * 32, 0.84, look.success, 3.2);
      else dot(pen, 26, 66 + i * 32, 4, look.input);
      write(pen, file, 44, 72 + i * 32, `400 17px ${look.mono}`, shown > i ? look.foreground : look['muted-foreground']);
    });
  },
  column: (name, colour) => (pen, look, count) => {
    pen.fillStyle = look.muted; pen.fillRect(0, 0, ...COLUMN);
    pen.strokeStyle = look.input; pen.lineWidth = 2;
    pen.beginPath(); pen.roundRect(3, 3, COLUMN[0] - 6, COLUMN[1] - 6, 20); pen.stroke();
    // Its name at the near edge, where the camera reads it, and in the middle, so
    // that the frame never cuts it.
    const named = `600 38px ${look.heading}`, counted = `500 34px ${look.body}`;
    pen.font = named;
    const long = pen.measureText(name).width;
    pen.font = counted;
    const x = (COLUMN[0] - long - 60 - pen.measureText(String(count)).width) / 2;
    dot(pen, x + 10, 567, 10, look[colour]);
    write(pen, name, x + 34, 580, named, look.foreground);
    write(pen, String(count), x + 60 + long, 580, counted, look['muted-foreground']);
  },
};

/* -- Ponos ------------------------------------------------------------------ */

const DEPTH = 0.8;

/* His drawing, read from his own source: 120 × 120, y down, taken here at a
   hundredth, y up, standing on the board. */
function sketch() {
  const parse = (state) => new DOMParser().parseFromString(standalone({ state }), 'image/svg+xml');
  const svg = parse('idle').querySelector('.full');
  const number = (node, name) => parseFloat(node.getAttribute(name));
  const box = (node) => {
    const [x, y, w, h, r] = ['x', 'y', 'width', 'height', 'rx'].map((name) => number(node, name));
    return { x: (x + w / 2 - 60) / 100, y: (116 - y - h / 2) / 100, w: w / 100, h: h / 100, r: r / 100, left: x, top: y };
  };
  const round = (node) => ({ x: (number(node, 'cx') - 60) / 100, y: (116 - number(node, 'cy')) / 100, r: number(node, 'r') / 100 });
  const [under, lip] = [...svg.querySelectorAll('rect.edge')].map(box);
  const path = (node) => new Path2D(node.getAttribute('d'));
  const faces = {};
  for (const state of Object.keys(STATES)) {
    const face = svg.querySelector(`.face[data-face="${state}"]`);
    const winking = face.querySelector('.wink .ink');
    faces[state] = {
      frames: [...face.querySelectorAll('.f .ink')].map(path), wink: winking && path(winking), step: STATES[state].step,
    };
  }
  return {
    under, lip, faces,
    shell: box(svg.querySelector('.shell')), bezel: box(svg.querySelector('.bezel')), screen: box(svg.querySelector('.screen')),
    ghost: path(svg.querySelector('.ghost')), dim: path(svg.querySelector('.dim')), glare: path(svg.querySelector('.glare')),
    lamp: round(svg.querySelector('.led')), ring: round([...svg.querySelectorAll('circle.edge')].pop()),
    grille: [...svg.querySelectorAll('circle.edge')].slice(0, -1).map(round),
  };
}

async function ponos(anisotropy) {
  const art = sketch();
  await breath();
  const body = new Group();
  const paints = {
    body: moulded(0.6), shade: moulded(0.8), bezel: moulded(0.5), lamp: new MeshBasicMaterial(),
  };
  const front = DEPTH / 2;
  const add = (geometry, material, x, y, z, shadows = true) => {
    const mesh = new Mesh(geometry, material);
    mesh.position.set(x, y, z); mesh.castShadow = shadows; mesh.receiveShadow = true;
    body.add(mesh);
    return mesh;
  };
  const plate = (box, material, z, thick, bevel) => add(slab(box.w, box.h, box.r, thick, bevel), material, box.x, box.y, z, false);
  add(soften(slab(art.shell.w, art.shell.h, art.shell.r, DEPTH, 0.09, 8)), paints.body, art.shell.x, art.shell.y, front);
  await breath();
  add(soften(slab(art.under.w, art.under.h, art.under.r, DEPTH - 0.05, 0.08, 5)), paints.shade, art.under.x, art.under.y, front - 0.025);
  await breath();
  plate(art.lip, paints.shade, front + 0.012, 0.03, 0.01);
  plate(art.bezel, paints.bezel, front + 0.035, 0.05, 0.015);
  for (const hole of [...art.grille, art.ring]) add(new CircleGeometry(hole.r, 20), paints.shade, hole.x, hole.y, front + 0.002, false);
  add(new CircleGeometry(art.lamp.r, 24), paints.lamp, art.lamp.x, art.lamp.y, front + 0.005, false);

  // The one thing his drawing cannot show, seen from the front: the slot on
  // top of him, by which a ticket goes in and its pull request comes out.
  const top = art.shell.y + art.shell.h / 2;
  for (const [w, h, material, lift] of [[0.66, 0.13, paints.shade, 0.002], [0.58, 0.06, paints.bezel, 0.004]]) {
    const slot = add(slab(w, h, h / 2, 0.004, 0.001, 1), material, 0, top + lift, 0, false);
    slot.rotation.x = -Math.PI / 2;
  }

  const { screen } = art;
  const face = new Face(screen.w * 100, screen.h * 100, (pen, look, state, frame) => {
    const robot = look.robot;
    pen.fillStyle = robot['--robot-screen']; pen.fillRect(0, 0, screen.w * 100, screen.h * 100);
    pen.translate(-screen.left, -screen.top);
    const { frames, wink } = art.faces[state];
    const lit = frame === 'wink' ? wink : frames[frame];
    const ink = (path, colour, alpha) => { pen.globalAlpha = Number(alpha); pen.fillStyle = colour; pen.fill(path); pen.globalAlpha = 1; };
    ink(art.ghost, robot['--robot-pixel'], robot['--robot-ghost']);
    pen.save(); pen.translate(1.3, 1.6); ink(lit, robot['--robot-pixel'], robot['--robot-cast']); pen.restore();
    ink(lit, robot['--robot-pixel'], 1);
    ink(art.dim, 'black', robot['--robot-dim']);
    ink(art.glare, 'white', robot['--robot-glare']);
  }, anisotropy);
  const glass = new Mesh(slab(screen.w, screen.h, screen.r, 0.004, 0.001, 1), new MeshBasicMaterial({ map: face.texture }));
  glass.position.set(screen.x, screen.y, front + 0.04);
  body.add(glass);

  return {
    body, face,
    dress(look) {
      const robot = look.robot;
      paints.body.color.set(robot['--robot-body']); paints.shade.color.set(robot['--robot-body-shade']);
      paints.bezel.color.set(robot['--robot-bezel']);
    },
    feel(look, state, clock) {
      const { frames, wink, step } = art.faces[state];
      const blinks = wink && clock > 1 && clock % 3.7 < 0.16;
      face.say(look, state, blinks ? 'wink' : Math.floor(clock / step) % frames.length, look.dark);
      paints.lamp.color.set(look.robot[state === 'success' ? '--robot-led-ok' : '--robot-led']);
    },
  };
}

/* -- the scene ---------------------------------------------------------------- */

/* Between two pieces of the building, the page has its turn: on a phone the whole
   of it is a second, and nobody should tap in vain meanwhile. */
const breath = () => new Promise((go) => { setTimeout(go); });

async function build(canvas, words, strict) {
  // `strict`: a machine with no graphics card would draw this on its processor,
  // slowly, so it is refused and keeps the still pictures.
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, failIfMajorPerformanceCaveat: strict });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  const anisotropy = renderer.capabilities.getMaxAnisotropy();
  const scene = new Scene();
  const root = new Group();
  scene.add(root);
  const camera = new PerspectiveCamera(28, 1, 1, 30);

  const sky = new HemisphereLight();
  const sun = new DirectionalLight();
  sun.position.set(-2.6, 6.2, 4.6);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -4, right: 4, top: 3.6, bottom: -3.2, near: 1, far: 16 });
  sun.shadow.radius = 4;
  sun.shadow.normalBias = 0.02;
  root.add(sky, sun, sun.target);

  const edges = [];
  function card([w, h], drawing, size, thick = 0.035) {
    const unit = size / w;
    const face = new Face(w, h, drawing, anisotropy);
    const edge = matte();
    edges.push(edge);
    const mesh = new Mesh(slab(size, h * unit, 13 * unit, thick, 0.006), [matte({ map: face.texture }), edge]);
    mesh.castShadow = true; mesh.receiveShadow = true;
    const holder = new Group();
    holder.add(mesh);
    root.add(holder);
    return { holder, mesh, face, edge, unit };
  }

  await breath();
  const columns = [[words.ready, 'success'], [words.progress, 'primary'], [words.done, 'muted-foreground']].map(([name, colour], i) => {
    const column = card(COLUMN, draw.column(name, colour), 1.72, 0.07);
    column.holder.rotation.x = -Math.PI / 2;
    column.holder.position.set((i - 1) * LANE, 0, 0.1);
    column.mesh.castShadow = false;
    column.mesh.material[0].color.setScalar(0.86); // it faces the light, and is no brighter than the page
    return column;
  });

  await breath();
  const ticket = card(TICKET, draw.ticket(words), 1.5);
  const request = card(REQUEST, draw.request(words), 1.5);
  // The button is a button: it stands off the card, and goes in.
  const button = card(BUTTON, draw.button(words), BUTTON[0] * request.unit, 0.05);
  request.holder.add(button.holder);
  const buttonY = (REQUEST[1] / 2 - 258 - BUTTON[1] / 2) * request.unit;
  const side = Object.fromEntries(Object.entries(SIDE).map(([name, size]) => [name, card(size, draw[name](words), 1.12)]));

  await breath();
  const robot = await ponos(anisotropy);
  root.add(robot.body);

  const faces = () => [ticket, request, button, ...columns, ...Object.values(side), { face: robot.face }];
  let look, moves, places;
  function dress() {
    look = readTokens();
    edges.forEach((edge) => edge.color.set(look.input));
    columns.forEach((column) => column.edge.color.set(look.input));
    button.edge.color.set(look.primary);
    // By day the board takes the light and shows the shadows; by night there is
    // less of it from all around, so that they still read on a dark board.
    sky.color = new Color(); sky.groundColor.set(look.muted);
    sky.intensity = look.dark ? 2.2 : 2.3; sun.intensity = look.dark ? 2.4 : 1.7;
    robot.dress(look);
    faces().forEach(({ face }) => { face.said = null; });
  }
  function frame(phone) {
    moves = film(phone); places = planes(phone);
  }
  const place = (holder, [x, y, z, rx, ry, rz, scale]) => {
    holder.position.set(x, y, z); holder.rotation.set(rx, ry, rz); holder.scale.setScalar(scale);
  };

  function pose(t, clock, tilt = [0, 0]) {
    const bob = Math.sin(clock * 1.5) * 0.012;
    const [px, py, pz, lx, ly, lz] = along(moves.camera, t < 0.14 ? t + 3 : t);
    camera.position.set(px, py, pz); camera.lookAt(lx, ly, lz);
    root.rotation.set(tilt[1], tilt[0], 0);

    // You write: the title, then the line under it, a letter at a time.
    const n = words.title.length, m = words.brief.length;
    const typed = Math.round(clamp((t - 0.14) / 0.17) * n), brief = Math.round(clamp((t - 0.33) / 0.14) * m);
    ticket.holder.visible = t < 1.06;
    ticket.face.say(look, t < 1.06 ? typed : n, brief, t > 0.1 && t < 0.32 ? 1 : t >= 0.32 && t < 0.5 ? 2 : 0);
    place(ticket.holder, along(moves.ticket, t));
    if (t > 0.13 && t < 0.64) ticket.holder.position.y += bob;

    // Ponos works: what he does comes out from behind him, and goes back in.
    Object.entries(places).forEach(([name, [from, x, y, z, turn, scale]]) => {
      const out = during(t, from, from + 0.15) * (1 - during(t, 1.89, 1.99));
      const { holder } = side[name];
      holder.visible = out > 0.001;
      place(holder, [x * out, 0.75 + (y - 0.75) * out + bob * (name === 'files' ? -1 : 1), -0.3 + (z + 0.3) * out, 0, turn * out, 0, 0.2 + (scale - 0.2) * out]);
    });
    side.branch.face.say(look);
    side.files.face.say(look, (t > 1.38) + (t > 1.48));
    side.tests.face.say(look, (t > 1.62) + (t > 1.74));

    // You say yes: the pull request comes out, the button goes in, and the
    // card lies down in Done — where it stays until the camera has left it.
    const kept = t < 0.12;
    request.holder.visible = t >= 2 || kept;
    request.face.say(look);
    place(request.holder, along(moves.request, kept ? 3 : t));
    if (t > 2.25 && t < 2.62) request.holder.position.y += bob;
    const validated = kept || t >= 2.53;
    button.face.say(look, validated ? 1 : '');
    button.edge.color.set(validated ? look.success : look.primary);
    const pressed = during(t, 2.48, 2.52) * (1 - 0.35 * during(t, 2.54, 2.58));
    button.holder.position.set(0, buttonY, 0.036 - 0.03 * (kept ? 0.65 : pressed));

    columns[0].face.say(look, t < 0.7 ? 1 : 0);
    columns[1].face.say(look, t >= 0.95 && t < 2.6 ? 1 : 0);
    columns[2].face.say(look, t >= 2.76 || kept ? 1 : 0);

    // Ponos turns, and gives a little as the card goes through him.
    const gulp = during(t, 0.97, 1.03) * (1 - during(t, 1.05, 1.14)) + during(t, 2, 2.03) * (1 - during(t, 2.06, 2.12));
    robot.body.rotation.y = along(moves.turn, t < 0.14 ? t + 3 : t)[0];
    robot.body.scale.set(1 + gulp * 0.025, 1 - gulp * 0.05, 1 + gulp * 0.025);
    robot.feel(look, mood(t), clock);
  }
  function render(t, clock, tilt) {
    pose(t, clock, tilt);
    renderer.render(scene, camera);
  }
  /* The graphics card has done what it was given: to draw before that is to hold
     the page while it finishes. */
  async function settled() {
    const gl = renderer.getContext();
    const fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    for (let i = 0; i < 200 && gl.getSyncParameter(fence, gl.SYNC_STATUS) !== gl.SIGNALED; i += 1) {
      await new Promise((go) => { setTimeout(go, 10); });
    }
    gl.deleteSync(fence);
  }
  /* The first image, made ready a piece at a time: the shaders compiled aside, then
     each face drawn and handed to the graphics card on its own. */
  async function ready(t) {
    pose(t, 0);
    await breath();
    await renderer.compileAsync(scene, camera);
    for (const { face } of faces()) {
      renderer.initTexture(face.texture);
      await breath();
    }
    await settled();
    renderer.render(scene, camera);
    await settled();
  }

  let had = '';
  function size(width, height, ratio) {
    // Asked again for the size it has, a canvas is still emptied and built anew.
    if (had === [width, height, ratio].join()) return;
    had = [width, height, ratio].join();
    renderer.setPixelRatio(ratio);
    renderer.setSize(width, height, false);
    camera.aspect = width / height; camera.updateProjectionMatrix();
  }
  return { renderer, render, ready, dress, frame, size };
}

/* Fonts first: a canvas does not redraw when one arrives. */
async function fonts(words) {
  const look = readTokens();
  await Promise.race([
    Promise.all([document.fonts.load(`600 26px ${look.heading}`, words.title), document.fonts.load(`600 36px ${look.heading}`, words.done)]).catch(() => {}),
    new Promise((done) => { setTimeout(done, 1500); }),
  ]);
}

const wordsOf = (figure) => JSON.parse(figure.querySelector('script[type="application/json"]').textContent);

/* The still pictures, for scripts/shoot_hero.py: WebP, as data URLs. */
export async function stills(figure, { width, height, phone, quality = 0.86, at = STILLS }) {
  const words = wordsOf(figure);
  await fonts(words);
  const canvas = document.createElement('canvas');
  const scene = await build(canvas, words, false);
  scene.dress(); scene.frame(phone); scene.size(width, height, 1);
  const out = at.map((t) => { scene.render(t, 0); return canvas.toDataURL('image/webp', quality); });
  scene.renderer.dispose(); scene.renderer.forceContextLoss();
  return out;
}

/* The scene in the hero's figure. It throws where WebGL is missing, and the page
   keeps its pictures. */
export async function mount(figure) {
  const words = wordsOf(figure);
  const stage = figure.querySelector('.stage');
  const still = figure.querySelector('.still');
  const radios = [...figure.querySelectorAll('input[type="radio"]')];
  const toggle = figure.querySelector('[data-toggle]');
  const phone = window.matchMedia(PHONE);
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  await fonts(words);

  const canvas = document.createElement('canvas');
  const scene = await build(canvas, words, true);
  let ratio = Math.min(2, window.devicePixelRatio || 1);
  scene.dress(); scene.frame(phone.matches); scene.size(stage.clientWidth, stage.clientHeight, ratio);
  const dark = () => document.documentElement.classList.contains('dark');
  const dressed = dark();
  await scene.ready(STILLS[0]);
  if (dark() !== dressed) scene.dress(); // turned while the scene was being made
  stage.appendChild(canvas);

  let beat = Math.max(0, radios.findIndex((radio) => radio.checked));
  let t = STILLS[beat], clock = 0;
  // `auto`: the beats follow one another. A label, an arrow or a finger ends it,
  // the button starts it again. `paused`: nothing moves at all.
  let auto = beat === 0, paused = false;
  let hovered = false, focused = false;
  let jump = null; // from where to where, when a label was pressed
  let seen = true, last = 0, request = 0, over = false;
  let slow = 0, frames = 0;
  const tilt = [0, 0], aim = [0, 0];

  const waiting = () => !auto || hovered || focused;
  function show() {
    const now = Math.floor(t) % 3;
    // Led by hand, the beat is the one asked for, however close `t` is to the edge of it.
    if (auto && now !== beat && !jump) { beat = now; radios[beat].checked = true; }
    figure.style.setProperty('--at', (auto ? clamp(t - Math.floor(t)) : 1).toFixed(3));
  }
  function label() {
    const playing = auto && !paused;
    figure.classList.toggle('playing', playing);
    toggle.setAttribute('aria-label', toggle.getAttribute(playing ? 'data-pause' : 'data-play'));
  }

  function advance(dt) {
    if (jump) {
      jump.at = Math.min(1, jump.at + dt / jump.takes);
      t = wrap(jump.from + jump.by * smooth(jump.at));
      if (jump.at === 1) jump = null;
      return;
    }
    const step = dt / SECONDS;
    if (!waiting()) { t = wrap(t + step); return; }
    // Held, a beat goes on to its pose and waits there; past it, it comes back.
    const hold = HOLD[beat];
    t = t < hold ? Math.min(hold, t + step) : Math.max(hold, t - step * 2);
  }

  function tick(now) {
    request = 0;
    const gap = last ? (now - last) / 1000 : 0;
    last = now;
    const dt = Math.min(0.05, gap);
    if (!paused) { clock += dt; advance(dt); }
    const ease = 1 - Math.exp(-dt * 5);
    tilt[0] += (aim[0] - tilt[0]) * ease; tilt[1] += (aim[1] - tilt[1]) * ease;
    show();
    scene.render(t, clock, tilt);
    // A machine that does not follow gets one pixel per pixel, then the pictures.
    if (gap > 0 && gap < 0.5) {
      frames += 1; slow += gap > 0.03 ? 1 : 0;
      if (frames === 60) {
        if (slow > 40 && ratio === 1) { end(); return; }
        if (slow > 30 && ratio > 1) { ratio = 1; resize(); }
        frames = 0; slow = 0;
      }
    }
    const settled = paused && Math.abs(aim[0] - tilt[0]) + Math.abs(aim[1] - tilt[1]) < 0.0005;
    if (!settled) wake(); else last = 0;
  }
  function wake() {
    if (!request && seen && !document.hidden && !over) request = requestAnimationFrame(tick);
  }
  function rest() { cancelAnimationFrame(request); request = 0; last = 0; }

  function resize() {
    if (!stage.clientWidth) return;
    scene.frame(phone.matches);
    scene.size(stage.clientWidth, stage.clientHeight, ratio);
    scene.render(t, clock, tilt);
    wake();
  }

  function take() {
    beat = Math.max(0, radios.findIndex((radio) => radio.checked));
    auto = false; paused = false;
    const by = ((ENTRY[beat] - t + 4.5) % 3) - 1.5; // the short way round
    jump = { from: t, by, at: 0, takes: 0.35 + Math.abs(by) * 0.75 };
    label(); wake();
  }
  function press() {
    if (auto && !paused) { paused = true; } else {
      auto = true; paused = false; jump = null;
      // Asked to play, it plays, though the finger is still on the button.
      hovered = false; focused = false;
    }
    label(); wake();
  }
  function lean(event) {
    if (event.pointerType !== 'mouse') return;
    const box = stage.getBoundingClientRect();
    aim[0] = clamp((event.clientX - box.left) / box.width - 0.5, -0.8, 0.8) * 0.1;
    aim[1] = clamp((event.clientY - box.top) / box.height - 0.5, -0.8, 0.8) * 0.05;
    wake();
  }

  const hero = figure.closest('section');
  const cleanup = new AbortController();
  const on = (target, name, act) => target.addEventListener(name, act, { signal: cleanup.signal });
  on(figure, 'change', take);
  on(toggle, 'click', press);
  on(hero, 'pointermove', lean);
  on(hero, 'pointerleave', () => { aim[0] = 0; aim[1] = 0; wake(); });
  on(stage, 'pointerenter', (event) => { hovered = event.pointerType === 'mouse'; });
  on(stage, 'pointerleave', () => { hovered = false; });
  on(figure, 'focusin', (event) => { focused = event.target.matches(':focus-visible'); });
  on(figure, 'focusout', () => { focused = false; });
  on(document, 'visibilitychange', () => { if (document.hidden) rest(); else wake(); });
  on(calm, 'change', () => { if (calm.matches) end(); });
  on(canvas, 'webglcontextlost', (event) => { event.preventDefault(); end(); });
  const theme = new MutationObserver(() => { scene.dress(); scene.render(t, clock, tilt); });
  theme.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  const sizes = new ResizeObserver(resize);
  const sight = new IntersectionObserver(([entry]) => { seen = entry.isIntersecting; if (seen) wake(); else rest(); });

  /* Back to the pictures: motion no longer welcome, or a machine that cannot. */
  function end() {
    if (over) return;
    over = true;
    rest(); cleanup.abort(); theme.disconnect(); sizes.disconnect(); sight.disconnect();
    still.hidden = false; figure.classList.remove('live', 'playing');
    canvas.remove(); scene.renderer.dispose();
  }

  resize(); label(); show();
  sizes.observe(stage); sight.observe(stage);
  figure.classList.add('live');
  // The picture goes once covered: under the scene, it would be fetched again at each beat.
  still.hidden = true;
}
