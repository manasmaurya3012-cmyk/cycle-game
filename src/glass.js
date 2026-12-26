// Car windows, the same for every car: clear, a little tinted, with the sky in them. Cracks that start where the car was struck. And for cars further away, where
// the inside is not worth modelling: a view through the window worked out in the shader (seats, the driver, the light of the far window).
import * as THREE from 'three';
import { bake, COAT } from './materials.js';
export const HITS = 4;      // at most so many stars in one car's windows; more knocks make the nearest one larger
const four = (f) => [0, 1, 2, 3].map(f).join('');
// _c0.._c3: where a stone's throw went, in the space of the part, and how far its cracks reach (metres)
export const CRACKV = { pars: four((i) => ` attribute vec4 _c${i}; varying vec4 vC${i};`), main: four((i) => ` vC${i} = _c${i};`) };
export const CRACK = four((i) => ` varying vec4 vC${i};`) + `
  float h1(float x){ return fract(sin(x*127.1)*43758.5453); }
  float cell(vec2 p){ vec2 i = floor(p), f = p - i; float a = 9., b = 9.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 g = vec2(float(x), float(y)), q = g + fract(sin(vec2(dot(i + g, vec2(127.1, 311.7)), dot(i + g, vec2(269.5, 183.3))))*43758.5) - f; float d = dot(q, q); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return sqrt(b) - sqrt(a); }
  // one star: long cracks outwards, each with its own length, short ones between them that go round, crushed glass in the middle. p: on the pane, in metres. px: size of a picture point there
  float star(vec4 c, vec3 p, vec3 n, float px){
    vec3 d = p - c.xyz; float r = length(d), w = c.w; if (w <= 0. || r > w) return 0.; float own = smoothstep(.26, .12, abs(dot(d, n))); if (own <= 0.) return 0.;      // only its own pane, not the one round the corner
    vec3 t = normalize(cross(n, abs(n.y) > .92 ? vec3(1., 0., 0.) : vec3(0., 1., 0.))), b = cross(n, t); float s = fract(dot(c.xyz, vec3(3.17, 7.31, 5.73))), a = atan(dot(d, b), dot(d, t))/6.2831853 + .5, N = 9. + floor(s*5.), wob = (texture2D(uNoise, p.zy*.9 + p.x*.7 + s).r - .5), k = r/w, o = 0.;
    float lw = .0008 + .0012*(1. - k);
    for (int j = 0; j < 2; j++) { float M = j == 0 ? N : N*2. + 3., q = a*M + wob*(j == 0 ? 1.5 : 2.6)*smoothstep(0., .6, k), id = mod(floor(q), M), off = .25 + .5*h1(id + s*61. + float(j)*17.), l = j == 0 ? .45 + .55*h1(id*1.7 + s*29.) : .2 + .5*h1(id*2.3 + s*11.); float e = abs(fract(q) - off)*6.2831853*r/M; o = max(o, smoothstep(lw + px, lw*.3, e)*smoothstep(l, l*.75, k)*(j == 0 ? 1. : .75)*min(1., (lw*2.)/px + .35)); }
    { float q = a*N + wob*1.5*smoothstep(0., .6, k), id = mod(floor(q), N), g = pow(k, .7)*(5. + 3.*w) + h1(id + s*13.)*.7 + (fract(q) - .5)*.25*(h1(id*3.1 + s) - .5), v = abs(fract(g) - .5)*w/((5. + 3.*w)*.7)*pow(max(k, .02), .3); if (h1(id*5.3 + floor(g)*3.7 + s*7.) > .34 + .5*k) o = max(o, smoothstep(lw + px, lw*.3, v)*.85*min(1., (lw*2.)/px + .35)*smoothstep(.95, .7, k)); }
    float z = .016 + .045*w; if (r < z*2.4) { float v = cell(vec2(dot(d, t), dot(d, b))*(150. - 60.*w)); o = max(o, max(smoothstep(z, z*.25, r)*.75, smoothstep(.16, .02, v)*smoothstep(z*2.4, z, r)*.9)); }
    if (w > .62) { float v = cell(vec2(dot(d, t), dot(d, b))*34.); o = max(o, smoothstep(.05 + px*30., .0, v)*.7*smoothstep(w*.8, w*.35, r)*smoothstep(.62, .85, w)); }
    return o*own; }
  float cracks(vec3 p, vec3 n){ if (vC0.w <= 0.) return 0.; n = normalize(n); vec3 f = fwidth(p); float px = max(f.x, max(f.y, f.z))*.7; return max(max(star(vC0, p, n, px), star(vC1, p, n, px)), max(star(vC2, p, n, px), star(vC3, p, n, px))); }`;
// the numbers of the stars go to the pools of one struck car. at: where the part's own zero lies in the car
export function stars(pool, hits, at = [0, 0, 0]) { const g = pool.mesh.geometry; for (let i = 0; i < HITS; i++) { let a = g.attributes['_c' + i]; if (!a) g.setAttribute('_c' + i, a = new THREE.InstancedBufferAttribute(new Float32Array(4), 4)); const h = hits[i]; a.setXYZW(0, h ? h[0] - at[0] : 0, h ? h[1] - at[1] : 0, h ? h[2] - at[2] : 0, h ? h[3] : 0); a.needsUpdate = true; } }
// adds a blow to the list. p: the place on the glass, k: speed of the blow in m/s. True if something is new
export function strike(hits, p, k) {
  const w = Math.min(1.15, .13 + (k - 3) * .052); let near = null, m = 1e9; for (const h of hits) { const d = Math.hypot(h[0] - p[0], h[1] - p[1], h[2] - p[2]); if (d < m) { m = d; near = h; } }
  if (near && (m < near[3] * .4 + .08 || hits.length >= HITS)) { near[3] = Math.min(1.5, Math.max(near[3], w) + w * .30); return true; } hits.push([p[0], p[1], p[2], w]); return true;
}
// what is seen through a window of a car that is further off. o: on the pane, d: from the eye, both in the car's space. rgb: colour of what is met, a: 1 where the look goes out by the other side
export const ROOM = `uniform vec4 uRa, uRb, uRc; varying vec3 vCam;
  float slab(vec3 o, vec3 iv, vec3 a, vec3 b, out float ax){ vec3 p = (a - o)*iv, q = (b - o)*iv, u = min(p, q), v = max(p, q); float t = max(u.x, max(u.y, u.z)); ax = u.z >= max(u.x, u.y) ? 1. : 0.; return t < min(v.x, min(v.y, v.z)) && t > 0. ? t : 1e3; }
  float egg(vec3 o, vec3 d, vec3 c, vec3 r){ o = (o - c)/r; d /= r; float a = dot(d, d), b = dot(o, d), k = b*b - a*(dot(o, o) - 1.); return k > 0. && b < 0. ? (-b - sqrt(k))/a : 1e3; }
  // uRa: half width, height of the sill, roof, floor. uRb: front, back, back of the first seat, from one row to the next. uRc: rows, eye height, middle of the seat, side pillar
  vec4 room(vec3 o, vec3 d, float man, vec3 cloth){
    d = normalize(d); d += vec3(1e-4)*step(abs(d), vec3(1e-4)); vec3 iv = 1./d; float tx = ((d.x > 0. ? uRa.x : -uRa.x) - o.x)*iv.x, ty = ((d.y > 0. ? uRa.z : uRa.w) - o.y)*iv.y, tz = ((d.z > 0. ? uRb.y : uRb.x) - o.z)*iv.z, t = min(tx, min(ty, tz)); vec3 h = o + d*t; float ax;
    float out_ = t < ty && h.y > uRa.y + .03 && h.y < uRa.z - .10 ? 1. : 0.; if (t == tx && abs(h.z - uRc.w) < .06) out_ = 0.; vec3 c = d.y > 0. && t == ty ? vec3(.16, .155, .15) : vec3(.05, .049, .048)*(h.y > uRa.y ? 1.6 : 1.); if (uRb.w < .01 && t == tz && d.z > 0.) out_ = 0.;
    float first = (o.z - uRb.z)/max(uRb.w, .5), R = uRc.x - 1.; for (int j = 0; j < 2; j++) { float i = d.z > 0. ? max(0., ceil(first - .2)) + float(j) : min(R, floor(first + .2)) - float(j); if (i < 0. || i > R) continue; float z = uRb.z + i*uRb.w, E = uRc.y - (i > 0. ? .10 : 0.); float s = slab(o, iv, vec3(-uRc.z - .24, uRa.w, z), vec3(uRc.z + .24, E - .20, z + .13), ax); if (s < t && (i > 0. || abs(abs((o + d*s).x) - uRc.z) < .245)) { t = s; out_ = 0.; vec3 p = o + d*s; c = vec3(.066, .062, .060)*(.7 + .5*smoothstep(.24, .10, abs(abs(p.x) - uRc.z))); }
      s = slab(o, iv, vec3(-uRc.z - .13, E - .20, z + .02), vec3(uRc.z + .13, E + .01, z + .11), ax); if (s < t && abs(abs((o + d*s).x) - uRc.z) < .135) { t = s; out_ = 0.; c = vec3(.07, .066, .063); } }
    if (man > .5) { vec3 q = vec3(-uRc.z, uRc.y - .01, uRb.z - .13); float s = egg(o, d, q, vec3(.078, .118, .095)); if (s < t) { t = s; out_ = 0.; vec3 n = (o + d*s - q)/vec3(.078, .118, .095); c = mix(vec3(.38, .22, .15), vec3(.035, .024, .018), smoothstep(-.1, .15, n.z*.8 + n.y*.75 - .35)); } s = min(egg(o, d, q - vec3(0., .40, .03), vec3(.215, .285, .13)), egg(o, d, q - vec3(0., .36, .20), vec3(.23, .075, .26))); if (s < t) { t = s; out_ = 0.; c = cloth*(.65 + .5*d.y + .3); } }
    return vec4(c, out_); }`;
export const ROOMV = { pars: ' varying vec3 vCam;', main: ' vCam = transpose(mat3(instanceMatrix))*(cameraPosition - instanceMatrix[3].xyz);' };
// how a window is lit when the room behind it is worked out: the light of the far window, a faint glow of the instruments at night
// between tall houses a car has house walls round it, not the horizon: what it mirrors sideways gets darker the less sky there is. y: how steeply the ray goes up
export const HEMMED = (y) => `(1. - .86*(1. - smoothstep(.10, .34, dot(bakedAmb, vec3(.33))/(max(uAmbK.g, .05)*(1. + 1.8*max(gWn.y, 0.)))))*(1. - smoothstep(.15, .75, ${y})))`;
export const ROOMLIT = (r) => `if (${r}.a > -.5) { reflectedLight.directDiffuse *= .35; reflectedLight.directSpecular *= .4; reflectedLight.indirectDiffuse += ${r}.rgb*(1. - ${r}.a)*uNight*vec3(.30, .27, .24); if (${r}.a > .5) { vec3 cd = normalize(vWp - cameraPosition); vec2 cu = vec2(atan(cd.x, -cd.z)/6.2831853 + .5, asin(clamp(cd.y, -1., 1.))/3.14159265 + .5); reflectedLight.indirectDiffuse += whiteEnv(textureLod(uProbe, cu, 2.).rgb)*uEnvK*.55*(.3 + .7*clamp(dot(bakedAmb, vec3(.33))*3., 0., 1.))*${HEMMED('cd.y')}; } }`;
// the pane itself. o: map, mask: the car's pictures say where its windows are; hinge: doors that turn in the shader (see inside.js); hurt: may be cracked
export function glassMaterial(env, probe, o = {}) {
  const { hurt, plain, mask, hinge } = o;
  return bake(new THREE.MeshStandardMaterial({ color: 0x0a0e10, map: mask ? o.map : null, roughness: .05, envMap: env, envMapIntensity: .75, transparent: true, depthWrite: false, side: hurt ? THREE.DoubleSide : THREE.FrontSide, forceSinglePass: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }), 'dyn', { key: 'cglass' + (hurt ? 'h' : '') + (plain ? 'p' : '') + (mask ? 'm' : ''), tint: false, sky: false,
    uniforms: { uProbe: { value: probe }, ...(mask ? { uMk: { value: mask } } : {}), ...(hinge || {}) }, vpars: ' varying vec2 vS; varying vec3 vO, vN0;' + (plain ? ' attribute vec4 _i;' + DOORV.pars : '') + (hurt ? CRACKV.pars : ''), vmain: ' vS = uv; vO = position; vN0 = normal;' + (plain ? DOORV.main('_i.a') : '') + (hurt ? CRACKV.main : ''),
    pars: 'uniform sampler2D uProbe; varying vec2 vS; varying vec3 vO, vN0;' + (mask ? ' uniform sampler2D uMk;' : '') + (hurt ? CRACK : ''),
    albedo: mask ? `{ vec3 mk = texture2D(uMk, vMapUv).rgb; if (mk.r > .3 || mk.g > .17 || max(sampledDiffuseColor.r, sampledDiffuseColor.b) > .03) discard; } diffuseColor.rgb = diffuse;` : '',
    post: `float gl = ${plain ? '.35' : 'smoothstep(.1, .4, vS.y)'}, fr = pow(1. - clamp(abs(dot(normalize(vViewPosition), normal)), 0., 1.), 4.);` + COAT('1.05*(.40 + .60*clamp(dot(bakedAmb, vec3(.33))*4., 0., 1.))', '.075') + ' diffuseColor.a = mix(.05, .15, gl) + .40*fr;' + (hurt ? ` { bool back = !gl_FrontFacing; if (back) { reflectedLight.directDiffuse = reflectedLight.directSpecular = reflectedLight.indirectDiffuse = reflectedLight.indirectSpecular = vec3(0.); diffuseColor.a = 0.; } float c = cracks(vO, vN0); if (back && c < .03) discard; if (c > .001) { reflectedLight.indirectDiffuse += vec3(.80, .86, .88)*c*(back ? .55 : .75)*(bakedAmb*1.15 + sunMask*sunTint*.35 + uNight*.012); diffuseColor.a = max(diffuseColor.a, c*.88); } }` : '') });
}
// doors that swing in the shader. _p: 0 body, 1 left door, 2 right door, +4 a part of the inside. How far they stand open comes packed in _i.a (see pack)
export const DOORV = { pars: ' attribute float _p; uniform vec2 uHinge;', main: (a) => ` { float B = floor(${a}/8.), pt = mod(_p, 4.); if (pt > .5) { float s = pt < 1.5 ? -1. : 1., th = s*(pt < 1.5 ? mod(B, 1024.) : floor(B/1024.))/800., C = cos(th), S = sin(th); vec2 q = transformed.xz - vec2(s*uHinge.x, uHinge.y); transformed.xz = vec2(s*uHinge.x, uHinge.y) + vec2(q.x*C + q.y*S, q.y*C - q.x*S); vNormal = normalize(normalMatrix*(mat3(instanceMatrix)*vec3(normal.x*C + normal.z*S, normal.y, normal.z*C - normal.x*S))); } }` };
// br: 0 to 3 (brake, siren), flag: somebody at the wheel, or seen from inside
export const pack = (br, flag, dL = 0, dR = 0) => br + (flag ? 4 : 0) + 8 * (Math.round(dL * 800) + 1024 * Math.round(dR * 800));
