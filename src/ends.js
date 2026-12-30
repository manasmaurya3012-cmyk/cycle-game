// The two ends of the old cobbled street: the setts run on to a row of granite blocks, behind it the asphalt falls from the crown of the street to the level of the city's roads.
// The ground of the city leaves a hole for the old street (city.js, groundMeshes); these pieces close what the baked setts do not cover. Heights follow the floor of level.js to the centimetre: crown up to y 360.5 and -26, level with the road one metre further
import * as THREE from 'three';
import { bake, extras } from './materials.js';

const X = [-4.8, -3.2, -1.6, 0, 1.6, 3.2, 4.8], H = [0, .039, .062, .070, .062, .039, 0], EDGE = .42, FALL = 1, G = .012;
// ys: rows across the street, the share of the crown that is left there and how far the row is sunk (the first one lies below the baked setts, so no pinholes show along the joint); uv: metres of one picture
function strip(ys, uv, lm) {
  const p = [], n = [], t = [], l = [], c = [], ix = [], up = ys[ys.length - 1][0] > ys[0][0];
  // six flat strips lengthwise like the baked street, every one with its own corners, so the wet shine runs on without a step
  ys.forEach(([y, k, d = 0], j) => { for (let i = 0; i < 6; i++) { const s = (H[i + 1] - H[i]) * k / 1.6, w = Math.hypot(s, 1); for (const q of [i, i + 1]) { p.push(X[q], H[q] * k + (k < 1 ? .002 : 0) - d, -y); n.push(-s / w, 1 / w, 0); t.push(X[q] / uv, y / uv); if (lm) { l.push(...lm(q, y)); c.push(1, 1, 1, 1); } }
    if (j) { const C = j * 12 + i * 2 + 1, D = C - 1, B = C - 12, A = D - 12; ix.push(...(up ? [A, B, C, A, C, D] : [A, C, B, A, D, C])); } } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)); if (lm) { g.setAttribute('uv1', new THREE.Float32BufferAttribute(l, 2)); g.setAttribute('_tint', new THREE.Float32BufferAttribute(c, 4)); } g.setIndex(ix); return g;
}
// world: the old street, std(name): what a material of the old street is made of, road: the asphalt of the city laid over something, T: pictures
export function streetEnds(world, std, env, road, T) {
  const add = (g, m) => { const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.matrixAutoUpdate = false; world.add(o); return o; };
  // the setts from where the baked ones stop to the edge; their baked light is folded back at the joint and goes over into the light of the city within that length (M: one metre in the light map)
  let last; world.traverse((o) => { if (o.name === 'lm_cobble_7') last = o; });
  const P = last.geometry.attributes.position, L = last.geometry.attributes.uv1, at = X.map(() => null), v = new THREE.Vector3(), M = .0049; last.updateWorldMatrix(true, false);
  for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(last.matrixWorld); if (v.z < -357.9) at[X.findIndex((x) => Math.abs(x - v.x) < .1)] = [L.getX(i), L.getY(i)]; }
  const cob = bake(new THREE.MeshStandardMaterial(std('cobble')), 'lm', { ...extras.cobble, key: 'cobend', normal: extras.cobble.normal + ' { float k = smoothstep(358., 360.3, -vWp.z); vec3 q; float s; cityLight(vWp, gWn, q, s); bakedAmb += k*(q*uAmbK - whiteAmb(a0*a0*uAmbR)*uAmbK); sunMask = mix(sunMask, s, k); sunTint = mix(vec3(1.), uSunT, k); }' }); cob.envMap = env;
  add(strip([[357.8, 1, .008], [358, 1], [359.2, 1], [360.5, 1]], 2.6, (i, y) => [at[i][0] - Math.abs(y - 358) * M, at[i][1]]), cob);
  // granite blocks, end to end
  const edge = bake(new THREE.MeshStandardMaterial({ map: T.curb, normalMap: T.curb_n || null, roughness: .8, metalness: 0 }), 'city', { key: 'endstone', tint: false, albedo: `float jx = abs(fract(vWp.x/.8) - .5)*.8, je = -vWp.z > 0. ? -vWp.z - 360.5 : vWp.z - 26.; float jd = abs(vWp.x) > 4.81 ? 1. : min(.4 - jx, min(je, ${EDGE} - je)); float jn = texture2D(uNoise, vec2(floor(vWp.x/.8)*.137, .3)).r; diffuseColor.rgb *= (.80 + .40*jn)*mix(.34, 1., smoothstep(${(G * .4).toFixed(4)}, ${(G * 1.5).toFixed(4)}, jd));` }); edge.envMap = env;
  const k = (d) => 1 - d / FALL; for (const [y, s] of [[360.5, 1], [-26, -1]]) { add(strip([[y - s * .2, 1, .008], [y, 1], [y + s * EDGE, k(EDGE)]], 1.2), edge); add(strip([[y + s * EDGE, k(EDGE)], [y + s * .72, k(.72)], [y + s * FALL, 0]], 3), road); }
  // under the gutters and behind the kerbs, in the same stone, for where the kerbs are left out far away; and the lip of a finger between the two pavements at the south end
  const g = new THREE.BufferGeometry(), p = [], ix = []; for (const x of [-5.1, 5.1]) { const b = p.length / 3; p.push(x - .5, -.012, 26, x + .5, -.012, 26, x + .5, -.012, -361, x - .5, -.012, -361); ix.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  for (const s of [-1, 1]) { const b = p.length / 3; p.push(s * 4.8, 0, 25.99, s * 9.3, 0, 25.99, s * 9.3, .166, 25.99, s * 4.8, .150, 25.99); ix.push(...(s > 0 ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2])); }
  // up to the pavement, not where the side streets go across
  for (const s of [-1, 1]) for (const [y0, y1] of [[-26, 144.5], [159.8, 298.5], [313.8, 361]]) { const b = p.length / 3, x = s * 4.97; p.push(x, -.012, -y0, x, -.012, -y1, x, .1495, -y1, x, .1495, -y0); ix.push(...(s < 0 ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2])); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => +(i % 3 === 1)), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(p.map((a, i) => i % 3 === 0 ? (a + p[i + 1]) / 3 : a / 3).filter((_, i) => i % 3 !== 1), 2)); g.setIndex(ix); add(g, edge);
}
