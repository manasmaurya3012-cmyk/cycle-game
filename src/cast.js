// The people one can play, out of the Microsoft Rocketbox library (MIT, assets/people/LICENSE.txt): a head and an outfit, each a few files of its own (tools/cast/rockplayer.py). All men share one set of joints and all women another, so any head goes on any outfit:
// the edge of its neck is moved to the edge of the collar, and the skin of the hands takes the shade of the face. Only what is worn is fetched; cloth is dyed here.
import * as THREE from 'three';
import { bake } from './materials.js';
import { quality } from './quality.js';
import { ITEMS, TINT } from './wardrobe.js';
const lin = (c) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, M = lin(.62), DEEP = { glasses: 4, cap: 3 }, clamp = (x, a, b) => Math.max(a, Math.min(b, x));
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
  // J: people.json. tex, bytes: the loaders of main.js
  constructor(J, tex, bytes) { this.J = J; this.tex = tex; this.bytes = bytes; this.got = new Map(); this.mats = new Map(); this.t = 0; this.n = 0; this.bodies = {}; this.moves = {}; this.cut = { value: 0 }; this.arm = { value: 0 }; }
  // every file only once; what has not been worn for long is let go
  file(f, get, free) { const o = this.got.get(f); if (o) { o.t = ++this.n; return o.p; } const q = { t: ++this.n, free }; q.p = get().then((v) => (q.v = v), (e) => { this.got.delete(f); throw e; }); this.got.set(f, q); return q.p; }
  pic(f, srgb) { return this.file(f, () => this.tex('people/' + f + '.webp', { srgb, flip: false, repeat: false, aniso: 4 }), (t) => t.dispose()); }
  geo(f, [n, ni]) {
    return this.file(f + '.bin', () => this.bytes('people/' + f + '.bin').then((b) => {
      const at = (o) => { const p = new Int16Array(b, o, n * 4), P = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++) { for (let c = 0; c < 3; c++) P[i * 3 + c] = p[i * 4 + c] / 16000; s[i] = p[i * 4 + 3] / 32767; } return [new THREE.BufferAttribute(P, 3), new THREE.BufferAttribute(s, 1)]; };
      const [P, s] = at(0), o = n * 8, I = new Uint16Array(b, o + n * 16, ni), A = { position: P, _s: s, normal: new THREE.BufferAttribute(new Int8Array(b, o, n * 4), 4, true), uv: new THREE.BufferAttribute(Float32Array.from(new Uint16Array(b, o + n * 4, n * 2), half), 2), skinIndex: new THREE.BufferAttribute(new Uint8Array(b, o + n * 8, n * 4), 4), skinWeight: new THREE.BufferAttribute(new Uint8Array(b, o + n * 12, n * 4), 4, true) };
      const G = new Int8Array(b, o, n * 4), dyed = new Float32Array(n), make = (p) => { const g = new THREE.BufferGeometry(); for (const k in A) g.setAttribute(k, k === 'position' ? p : A[k]); g.setIndex(new THREE.BufferAttribute(I, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 2); return g; }; for (let i = 0; i < n; i++) dyed[i] = G[i * 4 + 3]; A._g = new THREE.BufferAttribute(dyed, 1); return { g: make(P), I };
    }), (o) => { o.g.dispose(); });
  }
  // how the points of the hands lie in a fist
  fist(who, g) {
    return this.file(who + '_fist.bin', () => this.bytes('people/' + who + '_fist.bin').then((b) => { const n = new Uint16Array(b, 0, 1)[0], ix = new Uint16Array(b, 4, n), e = new DataView(b), d = new Float32Array(n * 3), nn = new Int8Array(b, 4 + n * 8, n * 3), p = new Float32Array(n * 3), n0 = new Int8Array(n * 3), P = g.attributes.position.array, N = g.attributes.normal.array; for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { d[i * 3 + c] = e.getInt16(4 + n * 2 + (i * 3 + c) * 2, true) / 16000; p[i * 3 + c] = P[ix[i] * 3 + c]; n0[i * 3 + c] = N[ix[i] * 4 + c]; } return { ix, d, n: nn, p, n0 }; }), () => {});
  }
  material(key, make) { return this.mats.get(key) || (this.mats.set(key, make()), this.mats.get(key)); }
  std(kind, o, x, u, side = THREE.FrontSide) {
    const m = bake(new THREE.MeshStandardMaterial({ side, ...o }), 'dyn', { sky: false, tint: false, key: 'cast' + kind, ...x, pars: 'uniform float uCut, uDeep, uFab, uDm, uRim; uniform vec3 uDye, uDye2, uSkin; uniform vec2 uHat; varying float vS, vG; varying vec3 vB;' + (x.pars || ''), vpars: 'attribute float _s, _g; varying float vS, vG; varying vec3 vB; uniform float uDeep, uNeck, uLow, uArm;', vmain: 'vS = _s; vG = _g; vB = position;', uniforms: u }), f = m.onBeforeCompile;
    m.onBeforeCompile = (s) => { f(s); s.vertexShader = s.vertexShader.replace('#include <project_vertex>', PUSH); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', `#ifdef USE_NORMALMAP_TANGENTSPACE\ntbn[0] *= inversesqrt(max(dot(tbn[0], tbn[0]), 1e-6)); tbn[1] *= inversesqrt(max(dot(tbn[1], tbn[1]), 1e-6)); /* folds stay as deep where the cloth's picture is squeezed */\n#endif\n#include <normal_fragment_maps>`); s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\nmaterial.specularColor *= ${x.shine}; material.specularColorBlended *= ${x.shine}; material.specularF90 *= min(.5, ${x.shine});`); }; m.userData.u = u; return m;
  }
  uni(cut, deep = 0) { return { uCut: cut, uArm: this.arm, uDeep: { value: deep }, uNeck: { value: -9 }, uLow: { value: -1.5 }, uDye: { value: new THREE.Color(1, 1, 1) }, uDye2: { value: new THREE.Color(1, 1, 1) }, uSkin: { value: new THREE.Color(1, 1, 1) }, uFab: { value: 0 }, uDm: { value: 12 }, uRim: { value: 0 }, uHat: { value: new THREE.Vector2(99, 0) } }; }
  cloth(cut, key, map, normalMap, deep) {
    return this.material(key, () => this.std('cloth', { map, normalMap, normalScale: new THREE.Vector2(1.1, 1.1), roughness: .9, defines: { STANDARD: '', USE_PACKED_NORMALMAP: '' } }, { shine: 'mix(.35, .8, step(roughnessFactor, .6))', normal: `if (!gl_FrontFacing) bakedAmb *= .6; ${AMB}`, albedo: `${CUT} if (vB.y > uHat.x) discard; float wMask = texture2D(normalMap, vMapUv).b; ${WEAVE}`,
      post: 'reflectedLight.indirectDiffuse += bakedAmb*diffuseColor.rgb*uRim*pow(1. - saturate(dot(normal, geometryViewDir)), 3.);' }, this.uni(cut, deep), THREE.DoubleSide));
  }
  // skin, cloth and hair painted on the head in one: blue of the folds tells skin (from half up) and shine, the picture's alpha what is dyed, uFab that this is a head
  body(cut, key, map, normalMap, isHead) {
    return this.material(key, () => this.std('person', { map, normalMap, normalScale: new THREE.Vector2(.9, .9), roughness: .9, defines: { STANDARD: '', USE_PACKED_NORMALMAP: '' } }, { pars: 'float gS, gK;', shine: 'mix(mix(.30 - .18*uFab, .9, gS), .35 + .5*gS, gK)', albedo: `${CUT} { float b = texture2D(normalMap, vMapUv).b; gK = smoothstep(.47, .54, b); if (gK < .5 && vB.y > uHat.x + uHat.y*vB.z) discard; gS = gK > .5 ? clamp((b - .56)*2.38, 0., 1.) : clamp(b*2.27, 0., 1.)*(1. - smoothstep(.40, .46, b))*(1. - uFab); }
      { float k = clamp((1. - diffuseColor.a)*2.5, 0., 1.)*step(.5, vG); diffuseColor.a = 1.; diffuseColor.rgb *= mix(vec3(1.), vG > 1.5 ? uDye2 : uDye, k)*mix(mix(vec3(1. - .42*uFab), vec3(.83, .77, .75)*uSkin, gK), vec3(1.), k); }`, rough: 'roughnessFactor = mix(mix(.92, .42, gS), mix(.60, .42, gS), gK);',
      normal: `${AMB} bakedAmb *= .35 + .65*vS;`, post: `{ float a = dot(normal, directionalLights[0].direction), w = smoothstep(-.35, .15, a)*(1. - smoothstep(.0, .55, a)); reflectedLight.directDiffuse += directionalLights[0].color*sunMask*sunTint*diffuseColor.rgb*vec3(.060, .016, .008)*w*gK; }` }, { ...this.uni(cut, 4), uFab: { value: isHead ? 1 : 0 } }));
  }
  // the edge of a head's neck goes to the edge of this collar, a little below it. rings: [height, distance from the middle of the neck] for 72 directions
  ring(o) { return o.R ||= Float32Array.from(new Int16Array(Uint8Array.from(atob(o.ring), (c) => c.charCodeAt(0)).buffer), (v) => v / 16000); }
  neck(geo, S, O, B, key) {
    if (geo.on === key) return; geo.on = key; const P = geo.g.attributes.position, p0 = geo.p0 ||= P.array.slice(), p = P.array, A = this.ring(S), C = this.ring(O), o = B.J.neck, top = B.J.head[1] + .012; p.set(p0); if (key[0] !== '=') for (let i = 0; i < p.length; i += 3) {
      const x = p0[i] - o[0], y = p0[i + 1], z = p0[i + 2] - o[2], f = (Math.atan2(x, z) + Math.PI) / (Math.PI / 36), j = Math.floor(f), t = f - j, a = (j % 72) * 2, b = ((j + 1) % 72) * 2, at = (R, c) => R[a + c] * (1 - t) + R[b + c] * t, w = clamp((top - y) / Math.max(top - at(A, 0), .02), 0, 1.4); if (!w) continue; const s = clamp((w - .25) / .75, 0, 1), q = s * s * (3 - 2 * s), r = Math.hypot(x, z), k = r > 1e-4 ? (r + q * (at(C, 1) - .0015 - at(A, 1))) / r : 1; p[i] = o[0] + x * k; p[i + 1] = y + w * (at(C, 0) - .014 - at(A, 0)); p[i + 2] = o[2] + z * k;
    } P.needsUpdate = true;
  }
  // what a look needs, as a list of parts, each a promise
  parts(cut, who, look) {
    const J = this.J, W = J.who[who], k = W.k, S = J.shape[W.h], id = look.o[0], O = J.wear[id], it = ITEMS[id], B = J.body[k], L = [], h = 'h_' + W.h + '_', u = (m) => m.userData.u, own = W.h === O.h, add = (part, f) => L.push(f().then((o) => ({ part, ...o })));
    // the clothes
    add('limbs', () => Promise.all([this.geo(`b_${id}_limbs`, O.g.limbs), this.pic(`b_${id}_c`, true), this.pic(`b_${id}_n`)]).then(async ([geo, map, nm]) => { geo.fist ||= await this.fist('b_' + id, geo.g); const mat = this.body(cut, 'b_' + id, map, nm, false), c = O.cols, dye = (q, L, i, own) => { const v = i ? TINT(L[i]) : own; q.setRGB(...(v || [.62, .62, .62]).map((x) => lin(x) / M)); };
      const both = !it.l && it.u; dye(u(mat).uDye.value, it.u, it.u ? look.o[1] : 0, c[0]); if (both && look.o[1]) dye(u(mat).uDye2.value, it.u, look.o[1]); else dye(u(mat).uDye2.value, it.l, it.l ? look.o[2] : 0, c[1]); u(mat).uSkin.value.setRGB(...W.neck.map((v, i) => clamp(v / O.skin[i], .15, 4))); return { geo, mat }; }));
    if (O.g.tool) add('tool', () => Promise.all([this.geo(`b_${id}_tool`, O.g.tool), this.pic(`b_${id}_tool`, true)]).then(([geo, map]) => ({ geo, mat: this.plain(cut, 'b_' + id + 'tool', map) })));
    // shades and caps, moved to where this head has its eyes. What a cap covers of the hair is left out
    const F = (s) => J.fit[k][s], place = (s) => { const [c, y, z] = F(s), [Y, Z] = S.eye; return [c * (s === 'glasses' ? clamp(S.wide / J.fit[k].wide, .95, 1.08) : clamp(S.wide / J.fit[k].wide, .97, 1.08)), y, z, Y, Z]; }, H = look.cap && J.acc[k + '_' + look.cap[0]], hat = [99, 0]; if (H?.cut) { const [s, y, z, Y, Z] = place('cap'), [a, b] = H.cut; hat[0] = (a - y + b * z) * s + Y - b * Z - .007; hat[1] = b - .07; }
    const cap = (m) => (u(m).uHat.value.set(...hat), m);
    for (const part of ['neck', 'head']) if (S.g[part]) add(part, () => Promise.all([this.geo(h + part, S.g[part]), this.pic(who + '_h', true), this.pic(who + '_n')]).then(([geo, map, nm]) => { this.neck(geo, S, O, B, (own ? '=' : '') + id); return { geo, mat: cap(this.body(cut, who + 'h', map, nm, true)) }; }));
    add('eyes', () => Promise.all([this.geo(h + 'eyes', S.g.eyes), this.pic(who + '_h', true)]).then(([geo, map]) => ({ geo, mat: this.material(who + 'eyes', () => this.std('eyes', { map, roughness: .07, envMapIntensity: 1.6 }, { shine: '1.', normal: AMB + ' bakedAmb *= .8;', albedo: CUT + ' diffuseColor.a = 1.;', occ: '.8' }, this.uni(cut, 4))) })));
    if (S.g.hair) add('hair', () => Promise.all([this.geo(h + 'hair', S.g.hair), this.pic(who + '_hair', true)]).then(([geo, map]) => ({ geo, soft: true /* thin locks would throw hard black stripes on each other */, mat: cap(this.material(who + 'hair', () => this.std('hair', { map, roughness: .66, alphaTest: .38, alphaToCoverage: true }, { shine: '.06', occ: 'clamp(dot(bakedAmb, vec3(.33))*.4, 0., .2)', normal: `normal *= faceDirection; ${AMB} bakedAmb = bakedAmb*(.9 + .8*vS) + .012;`, albedo: `${CUT} diffuseColor.rgb *= .52 + .14*vS; diffuseColor.a = min(1., diffuseColor.a*1.7); if (vB.y > uHat.x + uHat.y*vB.z) discard;` }, this.uni(cut, 4), THREE.DoubleSide))) })));
    if (S.g.lash) add('lash', () => Promise.all([this.geo(h + 'lash', S.g.lash), this.pic(who + '_hair', true)]).then(([geo, map]) => ({ geo, order: 2, mat: this.material(who + 'lash', () => this.std('lash', { map, roughness: .9, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, { shine: '.1', normal: 'normal *= faceDirection; ' + AMB, albedo: CUT + ' diffuseColor.rgb *= .25;' }, this.uni(cut, 4), THREE.DoubleSide)) })));
    if (S.g.gear) add('gear', () => Promise.all([this.geo(h + 'gear', S.g.gear), this.pic(who + '_gear', true)]).then(([geo, map]) => ({ geo, mat: this.plain(cut, who + 'gear', map) })));
    for (const s of ['glasses', 'cap']) { const [n, c] = look[s] || [], q = n && J.acc[k + '_' + n]; if (!q || ITEMS[n]?.s !== s) continue; const f = 'a_' + k + '_' + n; add(s, () => Promise.all([this.geo(f, q.g), this.pic(f + '_c', true), this.pic(f + '_n')]).then(([geo, map, nm]) => {
      const key = W.h, C = ITEMS[n].c, dy = TINT(C[c] || C[0]).map((x) => lin(x) / M), gy = dy[0] * .3 + dy[1] * .59 + dy[2] * .11, fab = q.f ?? 3; if (geo.on !== key) { geo.on = key; const P = geo.g.attributes.position, p0 = geo.p0 ||= P.array.slice(), [S_, y, z, Y, Z] = place(s); for (let i = 0; i < P.count; i++) P.setXYZ(i, p0[i * 3] * S_, (p0[i * 3 + 1] - y) * S_ + Y, (p0[i * 3 + 2] - z) * S_ + Z); P.needsUpdate = true; }
      const mat = this.cloth(cut, f, map, nm, DEEP[s]), U = u(mat); U.uDeep.value = DEEP[s]; U.uHat.value.set(99, 0); U.uDye.value.setRGB(...dy.map((x) => gy + (x - gy) * .92)); U.uFab.value = fab; U.uDm.value = 6; mat.roughness = s === 'glasses' ? .14 : fab === 3 ? .55 : .92; return { geo, mat }; })); }
    return Promise.all(L);
  }
  // a stethoscope, a radio, a hood or a cap that somebody always has on
  plain(cut, key, map) { return this.material(key, () => this.std('plain', { map, roughness: .8, alphaTest: .4 }, { shine: '.4', normal: `if (!gl_FrontFacing) bakedAmb *= .6; ${AMB} bakedAmb *= .35 + .65*vS;`, albedo: CUT }, this.uni(cut, 4), THREE.DoubleSide)); }
  // how all men, and all women, of the library stand, walk and run
  gait(hero, k) { return this.moves[k] ||= this.bytes(`people/moves_${k}.json`).then((b) => hero.m.learn(JSON.parse(new TextDecoder().decode(b))), (e) => { this.moves[k] = null; throw e; }); }
  // dresses the player. Until everything is here the old clothes stay on. Gives false when somebody else was asked for meanwhile
  async dress(hero, who, look) {
    const id = this.want = {}, k = this.J.who[who].k; let L, G; try { [L, G] = await Promise.all([this.parts(hero.cut, who, look), this.gait(hero, k)]); } catch { if (this.want === id) { this.want = null; return this.sad = { hero, who, look, t: 3 }, false; } return false; } if (this.want !== id) return false; this.want = null; this.sad = null;
    hero.lap = this.J.wear[look.o[0]].lap; hero.become(this.bodies[k] ||= { ...this.J.body[k], rig: this.J.rig }); hero.m.use(G); hero.wears(L); this.has = { who, look }; this.tidy(); return true;
  }
  tidy() { if (this.got.size < 60) return; const now = this.n, L = [...this.got].filter(([, o]) => o.v && now - o.t > 30).sort((a, b) => a[1].t - b[1].t).slice(0, 25), dead = new Set(L.map(([, o]) => o.v)); for (const [f, o] of L) { o.free(o.v); this.got.delete(f); } for (const [k, m] of this.mats) if (dead.has(m.map) || dead.has(m.normalMap)) { m.dispose(); this.mats.delete(k); } }
  // tries again when the network was away
  tick(dt) { const s = this.sad; if (s && (s.t -= dt) <= 0) { this.sad = null; this.dress(s.hero, s.who, s.look); } }
}
void quality;
