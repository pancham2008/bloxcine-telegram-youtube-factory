// BloxCine Pro Studio v4 — Face system: beveled glossy eyes, glowing eyes, 31 named expressions.
// Backward-compatible with all 22 classic expressions + 9 new US drama/horror expressions.
import * as THREE from 'three';
import { canvasTex } from './util.js';

export const FW = 512, FH = 320;

export const EXPRESSIONS = {
  // Classic 22 (upgraded with dual-catchlight glossy eyes)
  smile: { eyes: 'dot', brows: 'none', mouth: 'smile' },
  grin: { eyes: 'dot', brows: 'none', mouth: 'grin' },
  happy: { eyes: 'closed', brows: 'none', mouth: 'grin' },
  laugh: { eyes: 'closed', brows: 'up', mouth: 'laugh' },
  smirk: { eyes: 'half', brows: 'one', mouth: 'smirk' },
  surprised: { eyes: 'dot', brows: 'up', mouth: 'o' },
  shock: { eyes: 'wide', brows: 'up', mouth: 'bigO' },
  scared: { eyes: 'wide', brows: 'sad', mouth: 'wavy', extras: ['sweat'] },
  sad: { eyes: 'dot', brows: 'sad', mouth: 'frown' },
  cry: { eyes: 'cry', brows: 'sad', mouth: 'sadOpen', extras: ['tears'] },
  angry: { eyes: 'dot', brows: 'angry', mouth: 'frown' },
  furious: { eyes: 'squeeze', brows: 'angry', mouth: 'teeth', extras: ['vein'], tint: '#e8432f' },
  sleepy: { eyes: 'half', brows: 'none', mouth: 'flat' },
  asleep: { eyes: 'shut', brows: 'none', mouth: 'o' },
  yawn: { eyes: 'shut', brows: 'up', mouth: 'yawn' },
  strain: { eyes: 'squeeze', brows: 'angry', mouth: 'teeth', extras: ['sweat'], tint: '#e8432f' },
  sus: { eyes: 'side', brows: 'flat', mouth: 'flat' },
  love: { eyes: 'heart', brows: 'up', mouth: 'smile', extras: ['blush'] },
  dead: { eyes: 'x', brows: 'none', mouth: 'wavy' },
  wink: { eyes: 'wink', brows: 'one', mouth: 'grin' },
  nervous: { eyes: 'dot', brows: 'sad', mouth: 'wavy', extras: ['sweat'] },
  blank: { eyes: 'tiny', brows: 'none', mouth: 'flat' },
  dizzy: { eyes: 'spiral', brows: 'none', mouth: 'wavy' },
  cheeky: { eyes: 'dot', brows: 'one', mouth: 'tongue' },
  tired: { eyes: 'half', brows: 'sad', mouth: 'flat', extras: ['bags'] },
  determined: { eyes: 'dot', brows: 'angry', mouth: 'flat' },
  proud: { eyes: 'closed', brows: 'up', mouth: 'smirk' },
  // BloxCine Pro v4 — 9 New US Storytelling / Thriller / Drama Expressions
  menacing: { eyes: 'glow_red', brows: 'angry', mouth: 'evilGrin', extras: ['shadow'] },
  terrified: { eyes: 'terrified', brows: 'sad', mouth: 'scream', extras: ['sweat', 'pale'] },
  plotting: { eyes: 'glare', brows: 'scheming', mouth: 'smirk', extras: ['shadow'] },
  heartbreak: { eyes: 'glossy_sad', brows: 'sad', mouth: 'tremble', extras: ['tears'] },
  suspicious: { eyes: 'side', brows: 'one', mouth: 'flat', extras: ['shadow'] },
  cold: { eyes: 'glare', brows: 'flat', mouth: 'flat' },
  smug: { eyes: 'half', brows: 'scheming', mouth: 'grin' },
  desperate: { eyes: 'wide', brows: 'sad', mouth: 'scream', extras: ['sweat', 'tears'] },
  possessed: { eyes: 'glow_cyan', brows: 'angry', mouth: 'bigO', extras: ['shadow'] },
};
export const EXPRESSION_NAMES = Object.keys(EXPRESSIONS);

const BLK = '#121216';
function eyes(g, type, side) {
  const x = FW / 2 + side * 88, y = 136;
  g.fillStyle = BLK; g.strokeStyle = BLK; g.lineCap = 'round'; g.lineJoin = 'round';
  const glossyDot = (rx = 16, ry = 23) => {
    g.fillStyle = '#0d0d12';
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill();
    // Dual-catchlight glossy specular highlights (signature BloxCine v4 look)
    g.fillStyle = '#ffffff';
    g.beginPath(); g.arc(x - rx * .34, y - ry * .34, Math.max(3.5, rx * .32), 0, 7); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.72)';
    g.beginPath(); g.arc(x + rx * .26, y + ry * .32, Math.max(2, rx * .16), 0, 7); g.fill();
  };
  switch (type) {
    case 'dot': glossyDot(); break;
    case 'glossy_sad':
      glossyDot(18, 24);
      g.fillStyle = '#7cc6ff';
      g.beginPath(); g.ellipse(x, y + 18, 17, 7, 0, 0, Math.PI); g.fill();
      break;
    case 'tiny': g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); break;
    case 'closed': g.lineWidth = 11; g.beginPath(); g.arc(x, y + 10, 19, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); break;
    case 'shut': g.lineWidth = 10; g.beginPath(); g.moveTo(x - 20, y + 4); g.quadraticCurveTo(x, y + 14, x + 20, y + 4); g.stroke(); break;
    case 'half': glossyDot(15, 19); g.lineWidth = 9; g.beginPath(); g.moveTo(x - 22, y - 9); g.lineTo(x + 22, y - 9); g.stroke(); break;
    case 'glare':
      g.fillStyle = '#ffffff'; g.lineWidth = 7;
      g.beginPath(); g.ellipse(x, y + 2, 24, 14, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = BLK; g.beginPath(); g.arc(x, y + 2, 8.5, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 3, y - 1, 2.5, 0, 7); g.fill();
      break;
    case 'wide':
      g.fillStyle = '#fff'; g.lineWidth = 8; g.beginPath(); g.ellipse(x, y, 30, 34, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = BLK; g.beginPath(); g.arc(x, y + 4, 10, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 3, y + 1, 3, 0, 7); g.fill();
      break;
    case 'terrified':
      g.fillStyle = '#fff'; g.lineWidth = 8; g.beginPath(); g.ellipse(x, y, 32, 37, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = BLK; g.beginPath(); g.arc(x, y + 3, 5.5, 0, 7); g.fill();
      g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 4;
      g.beginPath(); g.arc(x, y + 3, 12, 0, 7); g.stroke();
      break;
    case 'glow_red':
      g.save();
      g.shadowColor = '#ff1a2a'; g.shadowBlur = 22;
      g.fillStyle = '#ff2233'; g.beginPath(); g.ellipse(x, y, 22, 14, side * -0.18, 0, 7); g.fill();
      g.fillStyle = '#fff0f0'; g.beginPath(); g.ellipse(x, y, 10, 6, side * -0.18, 0, 7); g.fill();
      g.restore();
      break;
    case 'glow_cyan':
      g.save();
      g.shadowColor = '#00f0ff'; g.shadowBlur = 24;
      g.fillStyle = '#00f0ff'; g.beginPath(); g.ellipse(x, y, 22, 17, 0, 0, 7); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(x, y, 10, 8, 0, 0, 7); g.fill();
      g.restore();
      break;
    case 'side':
      g.fillStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.ellipse(x, y, 26, 20, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = BLK; g.beginPath(); g.arc(x + 13, y + 2, 10, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(x + 10, y - 1, 3, 0, 7); g.fill();
      break;
    case 'squeeze': g.lineWidth = 11; g.beginPath(); g.moveTo(x - side * 22, y - 16); g.lineTo(x + side * 18, y); g.lineTo(x - side * 22, y + 16); g.stroke(); break;
    case 'x': g.lineWidth = 10; g.beginPath(); g.moveTo(x - 17, y - 17); g.lineTo(x + 17, y + 17); g.moveTo(x + 17, y - 17); g.lineTo(x - 17, y + 17); g.stroke(); break;
    case 'heart': g.fillStyle = '#ff3b6b'; g.beginPath(); g.moveTo(x, y + 22); g.bezierCurveTo(x - 40, y - 4, x - 18, y - 34, x, y - 12); g.bezierCurveTo(x + 18, y - 34, x + 40, y - 4, x, y + 22); g.fill(); break;
    case 'cry': glossyDot(14, 20); g.fillStyle = '#7cc6ff'; g.beginPath(); g.ellipse(x, y + 18, 18, 9, 0, 0, Math.PI); g.fill(); break;
    case 'wink': if (side < 0) glossyDot(); else { g.lineWidth = 11; g.beginPath(); g.arc(x, y + 10, 19, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); } break;
    case 'spiral': g.lineWidth = 6; g.beginPath(); for (let a = 0; a < Math.PI * 6; a += .2) { const r = 2 + a * 2.2; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } g.stroke(); break;
    default: glossyDot();
  }
}

function brows(g, type) {
  if (!type || type === 'none') return;
  g.strokeStyle = BLK; g.lineWidth = 11; g.lineCap = 'round';
  for (const s of [-1, 1]) {
    const x = FW / 2 + s * 88, y = 84; g.beginPath();
    if (type === 'up') g.arc(x, y + 22, 26, Math.PI * 1.2, Math.PI * 1.8);
    else if (type === 'angry') { g.moveTo(x - s * 28, y - 8); g.lineTo(x + s * 24, y + 18); }
    else if (type === 'sad') { g.moveTo(x - s * 26, y + 16); g.lineTo(x + s * 24, y - 6); }
    else if (type === 'flat') { g.moveTo(x - 24, y + 6); g.lineTo(x + 24, y + 6); }
    else if (type === 'one') { if (s < 0) { g.moveTo(x - 22, y + 8); g.lineTo(x + 22, y + 4); } else g.arc(x, y + 22, 24, Math.PI * 1.2, Math.PI * 1.8); }
    else if (type === 'scheming') { g.moveTo(x - s * 28, y - 2); g.quadraticCurveTo(x, y + 14, x + s * 24, y + 10); }
    g.stroke();
  }
}

function mouth(g, type) {
  const x = FW / 2, y = 228;
  g.strokeStyle = BLK; g.fillStyle = BLK; g.lineWidth = 11; g.lineCap = 'round'; g.lineJoin = 'round';
  const openShape = (w, topY, botY) => {
    g.beginPath(); g.moveTo(x - w, y + topY); g.quadraticCurveTo(x, y + topY + 6, x + w, y + topY);
    g.quadraticCurveTo(x + w, y + botY, x, y + botY); g.quadraticCurveTo(x - w, y + botY, x - w, y + topY); g.closePath();
    g.fillStyle = '#3c1015'; g.fill(); g.stroke();
    g.save(); g.clip();
    g.fillStyle = '#fff'; g.fillRect(x - w, y + topY - 2, w * 2, 16);
    g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(x, y + botY + 2, w * .65, 22, 0, 0, 7); g.fill();
    g.restore(); g.stroke();
  };
  switch (type) {
    case 'smile': g.beginPath(); g.arc(x, y - 52, 62, .23 * Math.PI, .77 * Math.PI); g.stroke(); break;
    case 'grin': openShape(56, -22, 34); break;
    case 'evilGrin':
      g.beginPath(); g.moveTo(x - 62, y - 16); g.quadraticCurveTo(x, y + 42, x + 62, y - 16);
      g.quadraticCurveTo(x, y + 12, x - 62, y - 16); g.closePath();
      g.fillStyle = '#ffffff'; g.fill(); g.stroke();
      g.lineWidth = 5;
      for (const tx of [-34, -12, 12, 34]) { g.beginPath(); g.moveTo(x + tx, y - 2); g.lineTo(x + tx, y + 18); g.stroke(); }
      break;
    case 'laugh': openShape(62, -26, 46); break;
    case 'open': g.beginPath(); g.ellipse(x, y, 26, 22, 0, 0, 7); g.fill(); break;
    case 'o': g.beginPath(); g.ellipse(x, y + 2, 15, 19, 0, 0, 7); g.fill(); break;
    case 'bigO': g.beginPath(); g.ellipse(x, y + 4, 26, 36, 0, 0, 7); g.fill(); break;
    case 'scream':
      g.fillStyle = '#2a080d'; g.beginPath(); g.roundRect(x - 36, y - 22, 72, 62, 24); g.fill(); g.stroke();
      g.fillStyle = '#fff'; g.fillRect(x - 24, y - 18, 48, 12);
      g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(x, y + 28, 22, 11, 0, 0, 7); g.fill();
      break;
    case 'yawn': g.beginPath(); g.ellipse(x, y + 2, 30, 46, 0, 0, 7); g.fill(); g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(x, y + 30, 18, 12, 0, 0, 7); g.fill(); break;
    case 'flat': g.beginPath(); g.moveTo(x - 30, y); g.lineTo(x + 30, y); g.stroke(); break;
    case 'frown': g.beginPath(); g.arc(x, y + 50, 50, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke(); break;
    case 'tremble':
      g.beginPath(); g.moveTo(x - 42, y + 16);
      for (let i = 1; i <= 6; i++) g.lineTo(x - 42 + i * 14, y + (i % 2 ? 4 : 16));
      g.stroke(); break;
    case 'sadOpen': g.beginPath(); g.moveTo(x - 40, y + 26); g.quadraticCurveTo(x, y - 26, x + 40, y + 26); g.closePath(); g.fill(); break;
    case 'wavy': g.beginPath(); g.moveTo(x - 46, y + 4); for (let i = 1; i <= 8; i++) g.lineTo(x - 46 + i * 11.5, y + (i % 2 ? -8 : 6)); g.stroke(); break;
    case 'teeth': g.fillStyle = '#fff'; g.lineWidth = 8; g.beginPath(); g.roundRect(x - 54, y - 18, 108, 38, 10); g.fill(); g.stroke(); g.beginPath(); for (let xx = x - 32; xx < x + 50; xx += 22) { g.moveTo(xx, y - 18); g.lineTo(xx, y + 20); } g.moveTo(x - 54, y + 1); g.lineTo(x + 54, y + 1); g.stroke(); break;
    case 'smirk': g.beginPath(); g.moveTo(x - 46, y + 2); g.quadraticCurveTo(x + 10, y + 22, x + 48, y - 18); g.stroke(); break;
    case 'tongue': g.beginPath(); g.moveTo(x - 40, y); g.lineTo(x + 40, y); g.stroke(); g.fillStyle = '#e8566a'; g.beginPath(); g.ellipse(x + 8, y + 16, 16, 18, 0, 0, Math.PI); g.fill(); break;
  }
}

function extras(g, list) {
  for (const e of list || []) {
    if (e === 'shadow') {
      const gr = g.createLinearGradient(0, 0, 0, 175);
      gr.addColorStop(0, 'rgba(8,8,16,0.72)'); gr.addColorStop(1, 'rgba(8,8,16,0)');
      g.fillStyle = gr; g.fillRect(0, 0, FW, 175);
    }
    if (e === 'pale') {
      const gr = g.createLinearGradient(0, 0, 0, 140);
      gr.addColorStop(0, 'rgba(130,170,220,0.45)'); gr.addColorStop(1, 'rgba(130,170,220,0)');
      g.fillStyle = gr; g.fillRect(0, 0, FW, 140);
    }
    if (e === 'blush') { g.fillStyle = 'rgba(255,95,120,.38)'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(FW / 2 + s * 126, 186, 30, 16, 0, 0, 7); g.fill(); } }
    if (e === 'sweat') { const x = FW / 2 + 148, y = 78; g.fillStyle = '#70c8ff'; g.strokeStyle = '#2570b8'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y - 24); g.quadraticCurveTo(x + 22, y + 10, x, y + 22); g.quadraticCurveTo(x - 22, y + 10, x, y - 24); g.fill(); g.stroke(); }
    if (e === 'tears') { g.fillStyle = '#7cc6ff'; for (const s of [-1, 1]) { g.beginPath(); g.roundRect(FW / 2 + s * 88 - 10, 156, 20, 78, 10); g.fill(); } }
    if (e === 'vein') { const x = FW / 2 + 135, y = 62; g.strokeStyle = '#cc2222'; g.lineWidth = 7; g.lineCap = 'round'; for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { g.beginPath(); g.moveTo(x + dx * 18, y + dy * 4); g.quadraticCurveTo(x + dx * 6, y + dy * 6, x + dx * 4, y + dy * 18); g.stroke(); } }
    if (e === 'bags') { g.strokeStyle = 'rgba(70,40,60,.45)'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.arc(FW / 2 + s * 88, 152, 24, .18 * Math.PI, .82 * Math.PI); g.stroke(); } }
    if (e === 'glasses') { g.strokeStyle = '#181818'; g.lineWidth = 8; g.fillStyle = 'rgba(210,235,255,.35)'; for (const s of [-1, 1]) { g.beginPath(); g.roundRect(FW / 2 + s * 88 - 44, 100, 88, 66, 12); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(FW / 2 - 44, 130); g.lineTo(FW / 2 + 44, 130); g.stroke(); }
    if (e === 'shades') { g.fillStyle = '#141418'; g.strokeStyle = '#111'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.roundRect(FW / 2 + s * 88 - 48, 100, 96, 56, 10); g.fill(); } g.fillRect(FW / 2 - 48, 114, 96, 10); g.strokeStyle = 'rgba(255,255,255,.45)'; g.lineWidth = 5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(FW / 2 + s * 88 - 30, 112); g.lineTo(FW / 2 + s * 88 - 10, 142); g.stroke(); } }
    if (e === 'stache') { g.fillStyle = '#2b1b0e'; const x = FW / 2, y = 202; g.beginPath(); g.moveTo(x, y - 6); g.bezierCurveTo(x - 28, y - 22, x - 62, y + 6, x - 48, y + 18); g.bezierCurveTo(x - 26, y + 18, x - 8, y + 6, x, y + 6); g.bezierCurveTo(x + 8, y + 6, x + 26, y + 18, x + 48, y + 18); g.bezierCurveTo(x + 62, y + 6, x + 28, y - 22, x, y - 6); g.fill(); }
    if (e === 'scar') { g.strokeStyle = '#992233'; g.lineWidth = 5; g.beginPath(); g.moveTo(FW / 2 + 64, 92); g.lineTo(FW / 2 + 114, 178); g.stroke(); }
  }
}

const cache = new Map();
export function faceMaterial(parts) {
  const key = JSON.stringify(parts);
  if (cache.has(key)) return cache.get(key);
  const t = canvasTex(FW, FH, (g) => {
    g.clearRect(0, 0, FW, FH);
    const ex = parts.extras || [];
    // draw shadow/pale behind eyes if present
    if (ex.includes('shadow')) extras(g, ['shadow']);
    if (ex.includes('pale')) extras(g, ['pale']);
    eyes(g, parts.eyes, -1); eyes(g, parts.eyes, 1);
    brows(g, parts.brows);
    mouth(g, parts.mouth);
    extras(g, ex.filter(k => k !== 'shadow' && k !== 'pale'));
  });
  const isGlow = parts.eyes === 'glow_red' || parts.eyes === 'glow_cyan';
  const mat = new THREE.MeshStandardMaterial({
    map: t, transparent: true, alphaTest: .05, roughness: .42,
    emissive: isGlow ? (parts.eyes === 'glow_red' ? '#ff2030' : '#00e8ff') : '#000000',
    emissiveMap: isGlow ? t : null,
    emissiveIntensity: isGlow ? 1.4 : 0,
    polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false
  });
  cache.set(key, mat);
  return mat;
}

export function faceParts(expr, actorExtras = [], { blink = false, mouthOpen = false } = {}) {
  const base = EXPRESSIONS[expr] || EXPRESSIONS.smile;
  const p = { eyes: base.eyes, brows: base.brows, mouth: base.mouth, extras: [...(base.extras || []), ...actorExtras] };
  if (blink && !['closed', 'shut', 'squeeze', 'x', 'glow_red', 'glow_cyan'].includes(p.eyes)) p.eyes = 'shut';
  if (mouthOpen && !['laugh', 'bigO', 'yawn', 'teeth', 'scream', 'evilGrin'].includes(p.mouth)) p.mouth = p.mouth === 'frown' ? 'sadOpen' : 'open';
  return p;
}
