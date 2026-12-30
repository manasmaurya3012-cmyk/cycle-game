// The people one can play: a head, arms and legs, eyes, lashes, hair and every piece of clothing are parts of their own on the same bones (made by tools/cast).
// Only what somebody wears is fetched. Cloth comes in light grey and is dyed here; skin that nobody can see under the clothes is left out.
import * as THREE from 'three';
import { bake } from './materials.js';
import { quality } from './quality.js';
import { ITEMS, HAIRS, TINT, PALE } from './wardrobe.js';
const lin = (c) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, M = lin(.62), DEEP = { glasses: 4, wrist: -2, cap: 3, shoes: 3, low: 2, top: 1, dress: 1 };
const half = (h) => { const e = h >> 10 & 31, m = (h & 1023) / 1024; return (h >> 15 ? -1 : 1) * (e ? 2 ** (e - 15) * (1 + m) : 2 ** -14 * m); };
const PUSH = `#include <project_vertex>
  { float dp = mix(uLow, uDeep, smoothstep(uNeck - .06, uNeck, position.y)); vec4 q = projectionMatrix*vec4(mvPosition.xyz*(1. + dp*.0055/max(.3, length(mvPosition.xyz))), 1.); gl_Position.z = q.z/q.w*gl_Position.w; if (uArm > .5) gl_Position.z = gl_Position.z*.03 - .97*gl_Position.w; }`;      // what is worn below lies a little deeper, so nothing pokes through
const CUT = 'if (dot(vViewPosition, vViewPosition) < uCut*uCut) discard;', AMB = 'bakedAmb = bakedAmb*2.0 + .02 + uNight*.015;';
// weave of the cloth, seen only from near: 0 fleece, 1 thin knit, 2 wool, 3 smooth shell, 4 denim
const WEAVE = `diffuseColor.rgb *= mix(vec3(1.), uDye, wMask);
  { vec2 q = vMapUv*uDm; float e = max(fwidth(q.x), fwidth(q.y)), w = 0.;
    if (uFab == 4.) { float f = clamp(1.3 - e*26., 0., 1.); w = (sin((q.x + q.y)*150.)*.6 + (texture2D(uNoise, q*vec2(1.9, .13)).r - .5)*1.8)*f*.16; }
    else if (uFab == 1.) w = sin(q.x*170.)*sin(q.y*170. + 1.57*step(0., sin(q.x*85.)))*clamp(1.3 - e*30., 0., 1.)*.045;
    else if (uFab != 3.) w = (texture2D(uNoise, q*.55).r - .5 + (texture2D(uNoise, q*1.7).r - .5)*.8)*clamp(1.3 - e*6., 0., 1.)*(uFab == 2. ? .16 : .09);
    diffuseColor.rgb *= 1. + w; }`;
export class Cast {
  // tex, bytes: the loaders of main.js
  constructor(J, tex, bytes) { this.J = J; this.tex = tex; this.bytes = bytes; this.got = new Map(); this.mats = new Map(); this.t = 0; this.n = 0; this.bodies = {}; this.cut = { value: 0 }; this.arm = { value: 0 }; }
  // every file only once; what has not been worn for long is let go
  file(f, get, free) { const o = this.got.get(f); if (o) { o.t = ++this.n; return o.p; } const q = { t: ++this.n, free }; q.p = get().then((v) => (q.v = v), (e) => { this.got.delete(f); throw e; }); this.got.set(f, q); return q.p; }
  pic(f, srgb) { return this.file(f, () => this.tex('cast/' + f + '.webp', { srgb, flip: false, repeat: f === 'hair' || f === 'ink', aniso: 4 }), (t) => t.dispose()); }
  geo(f, [n, ni, two]) {
    return this.file(f + '.bin', () => this.bytes('cast/' + f + '.bin').then((b) => {
      const at = (o) => { const p = new Int16Array(b, o, n * 4), P = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) P[i * 3 + c] = p[i * 4 + c] / 16000; s[i] = p[i * 4 + 3] / 32767; } return [new THREE.BufferAttribute(P, 3), new THREE.BufferAttribute(s, 1)]; };
      const [P, s] = at(0), thin = two ? at(n * 8)[0] : null, o = n * 8 * (two ? 2 : 1), I = new Uint16Array(b, o + n * 16, ni), A = { position: P, _s: s, normal: new THREE.BufferAttribute(new Int8Array(b, o, n * 4), 4, true), uv: new THREE.BufferAttribute(Float32Array.from(new Uint16Array(b, o + n * 4, n * 2), half), 2), skinIndex: new THREE.BufferAttribute(new Uint8Array(b, o + n * 8, n * 4), 4), skinWeight: new THREE.BufferAttribute(new Uint8Array(b, o + n * 12, n * 4), 4, true) };
      const make = (p) => { const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, k === 'position' ? p : A[k]); g.setIndex(new THREE.BufferAttribute(I, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 2); return g; }; return { g: make(P), thin: thin && make(thin), I };
    }), (o) => { o.g.dispose(); o.thin?.dispose(); });
  }
  // how the points of the hands lie in a fist
  fist(who, g) {
    return this.file(who + '_fist.bin', () => this.bytes('cast/' + who + '_fist.bin').then((b) => { const n = new Uint16Array(b, 0, 1)[0], ix = new Uint16Array(b, 4, n), e = new DataView(b), d = new Float32Array(n * 3), nn = new Int8Array(b, 4 + n * 8, n * 3), p = new Float32Array(n * 3), n0 = new Int8Array(n * 3), P = g.attributes.position.array, N = g.attributes.normal.array; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { d[i * 3 + c] = e.getInt16(4 + n * 2 + (i * 3 + c) * 2, true) / 16000; p[i * 3 + c] = P[ix[i] * 3 + c]; n0[i * 3 + c] = N[ix[i] * 4 + c]; } return { ix, d, n: nn, p, n0 }; }), () => {});
  }
  material(key, make) { return this.mats.get(key) || (this.mats.set(key, make()), this.mats.get(key)); }
  std(kind, o, x, u, side = THREE.FrontSide) {
    const m = bake(new THREE.MeshStandardMaterial({ side, ...o }), 'dyn', { sky: false, tint: false, key: 'cast' + kind, ...x, pars: 'uniform float uCut, uDeep, uFab, uDm, uRim; uniform vec3 uDye; uniform vec2 uHat; varying float vS; varying vec3 vB;' + (x.pars || ''), vpars: 'attribute float _s; varying float vS; varying vec3 vB; uniform float uDeep, uNeck, uLow, uArm;', vmain: 'vS = _s; vB = position;', uniforms: u }), f = m.onBeforeCompile;
    m.onBeforeCompile = (s) => { f(s); s.vertexShader = s.vertexShader.replace('#include <project_vertex>', PUSH); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', `#ifdef USE_NORMALMAP_TANGENTSPACE\ntbn[0] *= inversesqrt(max(dot(tbn[0], tbn[0]), 1e-6)); tbn[1] *= inversesqrt(max(dot(tbn[1], tbn[1]), 1e-6)); /* folds stay as deep where the cloth's picture is squeezed */\n#endif\n#include <normal_fragment_maps>`); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\nmaterial.specularColor *= ${x.shine}; material.specularColorBlended *= ${x.shine}; material.specularF90 *= min(.5, ${x.shine});`); }; m.userData.u = u; return m;
  }
  uni(cut, deep = 0) { return { uCut: cut, uArm: this.arm, uDeep: { value: deep }, uNeck: { value: -9 }, uLow: { value: -1.5 }, uDye: { value: new THREE.Color(1, 1, 1) }, uFab: { value: 0 }, uDm: { value: 12 }, uRim: { value: 0 }, uHat: { value: new THREE.Vector2(99, 0) } }; }
  // the tattoo is laid round the left arm, from the shoulder to the wrist
  skin(cut, key, map, normalMap, ink, J) {
    const u = this.uni(cut, 4), arm = ink ? ` { vec3 d = uInkB - uInkA, q = vB - uInkA; float t = dot(q, d)/dot(d, d); if (vB.x > .05 && t > -.12 && t < 1.) { vec3 m = uInkM - uInkA; float tm = dot(m, d)/dot(d, d); vec3 b = m - d*tm; q -= d*t + b*(t < tm ? max(t, 0.)/tm : (1. - t)/(1. - tm)); vec3 x = normalize(cross(d, vec3(0., 0., 1.))), z = normalize(cross(x, d)); vec2 iu = vec2(atan(dot(q, x), dot(q, z))/6.2832 + .5, .12 + t*.86); float l = log2(max(1., 1024.*max(abs(dFdx(iu.y)), abs(dFdy(iu.y))))); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.018, .024, .032) + diffuseColor.rgb*.10, .86*textureLod(uInk, iu, l).r*smoothstep(-.12, -.04, t)); } }` : '';
    if (ink) { const V = (a) => ({ value: new THREE.Vector3(...a) }); u.uInk = { value: ink }; u.uInkA = V(J.uarmL); u.uInkB = V(J.handL); u.uInkM = V(J.farmL); }
    return this.material(key, () => this.std('skin' + !!normalMap + !!ink, { map, ...(normalMap ? { normalMap, normalScale: new THREE.Vector2(.9, .9) } : {}), roughness: .50, defines: { STANDARD: '', USE_PACKED_NORMALMAP: '' } }, { shine: '.62', normal: AMB, albedo: CUT + ' diffuseColor.rgb *= vec3(.80, .75, .73);' + arm, pars: ink ? 'uniform sampler2D uInk; uniform vec3 uInkA, uInkB, uInkM;' : '',
      post: `{ float a = dot(normal, directionalLights[0].direction), w = smoothstep(-.35, .15, a)*(1. - smoothstep(.0, .55, a)); reflectedLight.directDiffuse += directionalLights[0].color*sunMask*sunTint*diffuseColor.rgb*vec3(.060, .016, .008)*w; }` }, u));        // light that wanders under the skin
  }
  cloth(cut, key, map, normalMap, deep) {
    return this.material(key, () => this.std('cloth', { map, normalMap, normalScale: new THREE.Vector2(1.1, 1.1), roughness: .9, defines: { STANDARD: '', USE_PACKED_NORMALMAP: '' } }, { shine: 'mix(.35, .8, step(roughnessFactor, .6))', normal: `if (!gl_FrontFacing) bakedAmb *= .6; ${AMB}`, albedo: `${CUT} if (vB.y > uHat.x) discard; float wMask = texture2D(normalMap, vMapUv).b; ${WEAVE}`,
      post: 'reflectedLight.indirectDiffuse += bakedAmb*diffuseColor.rgb*uRim*pow(1. - saturate(dot(normal, geometryViewDir)), 3.);' }, this.uni(cut, deep), THREE.DoubleSide));
  }
  // lies along its strands, so it shines in two bands across them (Kajiya-Kay); a cap cuts off what is above its edge
  hair(cut, map, soft) {
    return this.material('hair' + (soft || ''), () => this.std('hair' + (soft || ''), { map, roughness: .62, ...(soft ? { transparent: true, depthWrite: false, alphaTest: .03 } : { alphaTest: .36, alphaToCoverage: true }) }, { shine: '.16', normal: 'normal *= faceDirection; bakedAmb = bakedAmb*2.2 + .02;', albedo: `${CUT} if (vB.y > uHat.x + uHat.y*vB.z) discard; float hN = texture2D(uNoise, vec2(vMapUv.x*7., vMapUv.y*.10)).r + texture2D(uNoise, vec2(vMapUv.x*19., vMapUv.y*.17 + .3)).r - 1.; float hG = clamp(.5 + (diffuseColor.g - .5)*.55 + hN*.5, 0., 1.); diffuseColor.rgb = uDye*pow(.42 + 1.2*hG, 2.2)*(.22 + .78*vS*vS);${soft ? ` diffuseColor.a *= ${soft}; diffuseColor.rgb += .012;` : ''}`,
      post: `{ vec3 e1 = dFdx(vViewPosition), e2 = dFdy(vViewPosition); vec2 u1 = dFdx(vMapUv), u2 = dFdy(vMapUv); vec3 hT = (e2*u1.x - e1*u2.x)*sign(u1.x*u2.y - u1.y*u2.x); hT = normalize(hT - normal*dot(hT, normal) + 1e-6); float hS = hG*1.4;
        vec3 hL = directionalLights[0].direction, hV = geometryViewDir, hH = normalize(hL + hV), hTa = normalize(hT + normal*(.10 + .25*(hS - .5))), hTb = normalize(hT - normal*(.16 - .3*(hS - .5))); float a = dot(hTa, hH), b = dot(hTb, hH), up = clamp(inverseTransformDirection(normal, viewMatrix).y*.5 + .55, 0., 1.), nl = smoothstep(-.25, .7, dot(normal, hL))*vS;
        vec3 hK = uDye*.5 + .004; reflectedLight.directSpecular += directionalLights[0].color*sunMask*sunTint*nl*(vec3(.0075)*pow(max(0., 1. - a*a), 60.) + hK*.45*pow(max(0., 1. - b*b), 14.))*(.4 + 1.2*hS)${soft ? '*.3' : ''}; float c = dot(hT, normalize(hV + mat3(viewMatrix)*vec3(0., 1., 0.))); reflectedLight.indirectSpecular += bakedAmb*(vec3(.018) + uDye*.35)*up*vS*pow(max(0., 1. - c*c), 8.)*(.4 + 1.2*hS)${soft ? '*.25' : ''}; }` }, this.uni(cut, 4), THREE.DoubleSide));
  }
  // which triangles of a skin part stay, for these clothes
  open(geo, hides, key) {
    const k = hides.map((h) => h.id).join() + key; if (geo.cut === k) return; geo.cut = k; const I = geo.I, H = hides.map((h) => h.bits).filter(Boolean), out = new Uint16Array(I.length); let n = 0; for (let t = 0; t < I.length / 3; t++) { if (H.some((b) => b[t >> 3] >> (t & 7) & 1)) continue; out[n++] = I[t * 3]; out[n++] = I[t * 3 + 1]; out[n++] = I[t * 3 + 2]; } geo.g.dispose(); geo.g.setIndex(new THREE.BufferAttribute(out.slice(0, n), 1));
  }
  bits(o, k) { return o[k] && (o['_' + k] ||= Uint8Array.from(atob(o[k]), (c) => c.charCodeAt(0))); }
  // what a look needs, as a list of parts, each a promise
  parts(cut, who, look) {
    const J = this.J, P = J.people[who], k = P.k, L = [], add = (part, f) => L.push(f().then((o) => ({ part, ...o }))), has = (n) => n && J.items[k + '_' + n];
    const sk = (q, pic) => add(q, () => Promise.all([this.geo(`${who}_${q}`, P.g[q]), this.pic(`${who}_${pic}`, true), q === 'head' ? this.pic(who + '_n') : null, q === 'limbs' && look.ink ? this.pic('ink') : null]).then(async (r) => { if (q === 'limbs') r[0].fist ||= await this.fist(who, r[0].g); return r; }).then(([geo, map, n, ink]) => ({ geo, mat: this.skin(cut, who + q + (ink ? 'ink' : ''), map, n, ink, J.bodies[k].J), skin: q[0] })));
    sk('limbs', 'b'); sk('head', 'h'); add('eyes', () => Promise.all([this.geo(who + '_eyes', P.g.eyes), this.pic(who + '_e', true)]).then(([geo, map]) => ({ geo, mat: this.material(who + 'eyes', () => this.std('eyes', { map, roughness: .07, envMapIntensity: 1.6 }, { shine: '1.', normal: AMB + ' bakedAmb *= .8;', albedo: CUT, occ: '.8' }, this.uni(cut, 4))) })));
    add('lash', () => Promise.all([this.geo(who + '_lash', P.g.lash), this.pic(who + '_l', true)]).then(([geo, map]) => ({ geo, order: 2, mat: this.material(who + 'lash', () => this.std('lash', { map, roughness: .9, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, { shine: '.1', normal: 'normal *= faceDirection; ' + AMB, albedo: CUT }, this.uni(cut, 4), THREE.DoubleSide)) })));
    const cap = has(look.cap?.[0]), hc = TINT(HAIRS[look.hc] || HAIRS[0]); for (const [part, n] of [['hair', look.hair], ['beard', look.beard]]) if (has('h_' + n)) add(part, () => Promise.all([this.geo(`${k}_h_${n}`, J.items[k + '_h_' + n].g), this.pic('hair')]).then(([geo, map]) => { const mat = this.hair(cut, map, part === 'beard' ? (n === 'stubble' ? '.34' : '.82') : ''), u = mat.userData.u; u.uDye.value.setRGB(...hc.map(lin)); u.uHat.value.set(...(cap?.cut || [99, 0])); u.uNeck.value = J.bodies[k].J.neck[1] + .04; return { geo, mat, order: part === 'beard' ? 1 : 0 }; }));
    const dress = has(look.dress?.[0]), pick = (q) => look[q] && has(look[q][0].split('.')[0]), leg = pick('low')?.y[0], wide = !dress && leg < .35 && !/skinny/.test(look.low[0]), over = !dress && pick('top')?.y[0]; for (const s of ['top', 'jacket', 'low', 'dress', 'shoes', 'glasses', 'cap', 'wrist', 'bag']) {
      if (dress && (s === 'top' || s === 'low') || !look[s]) continue; const [full, c] = look[s], [n, v] = full.split('.'), it = has(n); if (!it || it.s !== s) continue; const f = k + '_' + n, big = it.px;
      add(s, () => Promise.all([this.geo(f, it.g), this.pic(f + (v ? '_c_' + v : '_c'), true), this.pic(f + (v ? '_n_' + v : '_n'))]).then(([geo, map, nm]) => {
        const low = (n === 'boots' || n === 'knee') && !wide, mat = this.cloth(cut, f + (v || ''), map, nm, low ? 1 : DEEP[s] || 0), u = mat.userData.u, col = TINT((ITEMS[full]?.c || PALE)[c] || (ITEMS[full]?.c || PALE)[0]), fab = it.f ?? 3; const coat = look.jacket?.[0] === 'coat', D = low ? 1 : DEEP[s] || 0; u.uNeck.value = -9; u.uDeep.value = D;
        if (s === 'top' && look.jacket) { u.uNeck.value = it.y[1] - .16; u.uLow.value = 9; u.uDeep.value = 3; } else if (s === 'top' && (n === 'wrap' || n === 'jersey')) { u.uNeck.value = it.y[1] - (k === 'f' ? .19 : .25); u.uLow.value = D; u.uDeep.value = -2; } else if (s === 'jacket') { u.uDeep.value = -1; if (coat) { u.uNeck.value = .95; u.uLow.value = -3; } } else if (s === 'bag' && coat) u.uDeep.value = -5; else if (s === 'bag' && look.jacket?.[0] === 'puffer') u.uDeep.value = -12; else if (s === 'shoes' && wide) { u.uNeck.value = leg + .05; u.uLow.value = D; u.uDeep.value = 6; }          // a jacket lies over the shirt, a sleeveless top over the side of the body, a long coat well over the legs, a wide trouser over the shoe
        u.uHat.value.set(s === 'low' && over ? over + .07 : s === 'shoes' && wide ? leg + .10 : 99, 0); const dy = col.map((x) => lin(x) / M), gy = dy[0] * .3 + dy[1] * .59 + dy[2] * .11; u.uDye.value.setRGB(...dy.map((x) => gy + (x - gy) * .92)); u.uFab.value = fab; u.uDm.value = big ? 1024 / big : 6; u.uRim.value = [.55, .25, .8, .1, .2][fab] * (big ? 1 : 0); mat.roughness = s === 'glasses' ? .14 : s === 'wrist' ? .34 : s === 'shoes' ? ITEMS[full]?.r ?? .62 : s === 'bag' ? .6 : n === 'helmet' ? .5 : ITEMS[full]?.r ?? (fab === 3 ? .55 : .92);
        return { geo: s === 'top' && look.jacket && geo.thin ? { ...geo, g: geo.thin } : geo, mat, it, id: f, held: /folder|case|handbag|tote/.test(n) };
      })); }
    return Promise.all(L);
  }
  // dresses the player. Until everything is here the old clothes stay on. Gives false when somebody else was asked for meanwhile
  async dress(hero, who, look) {
    const id = this.want = {}; let L; try { L = await this.parts(hero.cut, who, look); } catch { if (this.want === id) { this.want = null; return this.sad = { hero, who, look, t: 3 }, false; } return false; } if (this.want !== id) return false; this.want = null; this.sad = null; hero.lap = look.jacket?.[0] === 'coat' ? (this.J.people[who].k === 'm' ? .12 : .06) : look.dress || look.low?.[0] === 'skirt' ? .045 : 0;
    const hides = L.filter((p) => p.it?.hl).map((p) => p), k = this.J.people[who].k; for (const p of L) if (p.skin) this.open(p.geo, hides.map((h) => ({ id: h.id, bits: this.bits(h.it, 'h' + p.skin) })), '');
    const B = this.bodies[k] ||= { ...this.J.bodies[k], rig: this.J.rig }; hero.become(B); hero.wears(L); this.has = { who, look }; this.tidy(); return true;
  }
  tidy() { if (this.got.size < 70) return; const now = this.n, L = [...this.got].filter(([, o]) => o.v && now - o.t > 45).sort((a, b) => a[1].t - b[1].t).slice(0, 25), dead = new Set(L.map(([, o]) => o.v)); for (const [f, o] of L) { o.free(o.v); this.got.delete(f); } for (const [k, m] of this.mats) if (dead.has(m.map) || dead.has(m.normalMap)) { m.dispose(); this.mats.delete(k); } }
  // tries again when the network was away
  tick(dt) { const s = this.sad; if (s && (s.t -= dt) <= 0) { this.sad = null; this.dress(s.hero, s.who, s.look); } }
}
void quality;
