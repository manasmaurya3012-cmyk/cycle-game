// Somebody at the wheel: people of the town, sat down once and then drawn like any other thing. Hips at zero, looking to -z
import * as THREE from 'three';
import { makeSkinned } from './peds.js';
export function sitter(node) {
  const { mesh, bones: b } = makeSkinned(node, new THREE.MeshBasicMaterial()), j = node.userData.joints, V = (a) => new THREE.Vector3(...a), g = mesh.geometry, P = g.attributes.position;
  const qa = new THREE.Quaternion(), inv = new THREE.Quaternion();
  const aim = (name, rest, dir) => { mesh.updateMatrixWorld(true); const o = b[name]; o.parent.getWorldQuaternion(inv).invert(); qa.setFromUnitVectors(rest.normalize(), V(dir).normalize()); o.quaternion.copy(inv.multiply(qa)); };
  b.hips.rotation.x = -.16; b.head.rotation.x = .12; for (const s of ['L', 'R']) { const m = s === 'L' ? 1 : -1, sub = (a, c) => V(j[a]).sub(V(j[c])); aim('thigh' + s, sub('shin' + s, 'thigh' + s), [m * .16, .10, 1]); aim('shin' + s, sub('foot' + s, 'shin' + s), [0, -.80, .60]); aim('uarm' + s, sub('farm' + s, 'uarm' + s), [m * .22, -.80, .56]); aim('farm' + s, sub('hand' + s, 'farm' + s), [-m * .16, .20, 1]); }
  mesh.updateMatrixWorld(true); const h = b.hips.position, n = g.attributes.normal, p = new Float32Array(P.count * 3), nn = new Float32Array(P.count * 3), a = new THREE.Vector3(), c = new THREE.Vector3(); for (let i = 0; i < P.count; i++) { a.fromBufferAttribute(P, i); c.fromBufferAttribute(n, i).multiplyScalar(.01).add(a); mesh.applyBoneTransform(i, a); mesh.applyBoneTransform(i, c); c.sub(a).normalize(); p.set([-(a.x - h.x), a.y - h.y, -(a.z - h.z)], i * 3); nn.set([-c.x, c.y, -c.z], i * 3); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(p, 3)); o.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); o.setAttribute('uv', g.attributes.uv); o.setAttribute('_a', g.attributes._a); o.setIndex(g.index); return o;
}
