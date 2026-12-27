// What people in the street say: short white words over their heads and a murmur of a voice that belongs to them. No recorded speech: the voices are made of tones (audio.js).
import * as THREE from 'three';
import { babble } from './audio.js';
import { WOMEN, OLD } from './folk.js';
const V = new THREE.Vector3(), PICK = (a) => a[Math.random() * a.length | 0];
// small talk: lines go to and fro between the two
export const CHAT = [
  ['Arre, kaise ho?', 'Sab badhiya! Tum sunao', 'Bas, kaam chal raha hai'], ['Chai peene chalein?', 'Haan, kyun nahi!', 'Aaj meri taraf se'], ['Kal match dekha?', 'Kya last over tha!', 'Main toh so gaya tha…'], ['Did you see that sunset?', 'Best one this week', 'I took ten photos'],
  ['Aaj garmi bahut hai', 'Beach chalte hain', 'Shaam ko pakka'], ['New shoes?', 'Yes! On sale', 'They look great'], ['Ghar pe sab kaise hain?', 'Sab theek hain', 'Namaste bolna'], ['The ferry was late again', 'It always is', 'I will take the metro'],
  ['Bhai, naya gaana suna?', 'Radio pe? Mast hai', 'Loop pe chal raha hai'], ['So I told him no', 'You did not!', 'I did! His face…'], ['Kab se wait kar raha hoon', 'Traffic tha yaar', 'Har roz traffic!'], ['Where do we eat tonight?', 'That place near the bay', 'Again? …okay'],
  ['Exam kaisa gaya?', 'Mat poocho', 'Ha ha, mera bhi'], ['He bought a red sports car', 'With what money?', 'Good question'], ['Samosa garam hai kya?', 'Ekdum garam', 'Do dena'], ['My dog runs faster than me', 'Everybody does', 'Very funny'] ];
export const CHAT_OLD = [['In our days…', 'Yes, yes, I know', 'It was all quieter'], ['Ghutne kaise hain?', 'Barish aayegi, pakka', 'Mera bhi yahi kehta hai'], ['Subah ki sair?', 'Roz, dheere dheere', 'Bahut achha'], ['My grandson called', 'How nice! What did he say?', 'He needs money']];
export const CHAT_COP = [['Quiet day today', 'Do not say that!', 'Too late'], ['Kal ki duty kiski hai?', 'Meri, phir se', 'Chai main laaunga'], ['Checked the corner shop?', 'All fine there', 'Good, one more round']];
export const CHAT_WORK = [['Pass me the list', 'Here, all counted', 'Good, next one'], ['Yeh kab tak hoga?', 'Bas aadha ghanta', 'Phir chai break'], ['Careful with that', 'Always am', 'You said that yesterday'], ['Ship aa gaya?', 'Dock do pe hai', 'Chalo, unload karte hain'], ['Helmet kahan hai?', 'Sir pe hai', 'Oh… haan']];
export const ROW = [['Dekh ke nahi chal sakte?!', 'Tum beech mein aaye!', 'Aankhein kholo!', 'Zyada mat bolo!', 'Warna kya kar loge?!'], ['That was my spot!', 'Says who?!', 'Says me!', 'Calm down!', 'YOU calm down!'], ['Mere paise kab doge?', 'Bola na, kal!', 'Har baar kal!', 'Chillao mat!', 'Chillaunga!'], ['You spilled my chai!', 'It was an accident!', 'You laughed!', 'It WAS funny!', 'Say that again!']];
export const SAY = {
  hi: ['Hi!', 'Namaste!', 'Hello there', 'Good to see you', 'Kaise ho?', 'Nice day, na?'], hiold: ['Namaste, beta', 'God bless you', 'Slowly, slowly…', 'Khush raho'], bump: ['Hey!', 'Dekh ke chalo!', 'Easy there!', 'Arre, dhakka mat do!', 'Excuse me!'], miss: ['Pagal hai kya?!', 'Whoa!', 'Slow down!', 'Arre bachao!', 'Are you crazy?!'],
  horn: ['Itna horn kyun?', 'Okay, okay!', 'My ears!', 'Haan haan, ja raha hoon!', 'Bas karo!'], fire: ['Aag! Bhago!', 'Fire! Run!', 'Oh no!', 'Door raho!'], gawk: ['Kya hua wahan?', 'Someone call for help!', 'Itna dhuan…', 'Stay back, everyone!'], fight: ['Arre, chhodo unko!', 'Stop it!', 'Koi roko inhe!', 'Not again…', 'Video bana lo!'], run: ['Bhago!', 'Help!', 'Let me through!'],
  cop: ['Move along, please', 'All quiet here', 'Drive safely', 'Sab theek hai?'], stop: ['Police! Break it up!', 'Bas! Alag ho jao!', 'Enough, both of you!'], keeper: ['Come in, come in!', 'Aaiye, aaiye!', 'New arrivals today!', 'Best price in town!', 'Sale! Sale!'], sweep: ['Kachra dustbin mein!', 'Clean street, happy street', 'Mind the wet floor'], car: ['Hey! That is my car!', 'Arre, meri gaadi!', 'Stop! Come back!'], driver: ['Nice engine, na?', 'Waiting for a passenger', 'Do minute mein nikalta hoon'],
  wait: ['Yeh signal kab badlega?', 'Chalo, chalo…', 'Come on, turn green', 'Late ho gaya aaj', 'Pehle gaadiyan jaane do'],
  meet: ['Arre! Tum yahan?', 'Hey, long time!', 'Oye! Kaise ho?', 'Look who is here!'],
  phone: ['Haan, bas pahunch gaya', 'I am five minutes away', 'Can you hear me?', 'No, turn LEFT', 'Baad mein call karta hoon', 'Bolo, sun raha hoon', 'Do minute, bas', 'No no, the blue one'], fruit: ['Mango! Meethe mango!', 'Fresh coconut!', 'Kele, seb, sab taaza!'], hot: ['Garam samosa!', 'Chai, garam chai!', 'Hot and fresh!'], cart: ['Hot dogs! Lemonade!', 'Pretzels, fresh pretzels!'], over: ['Forget it. Not worth it', 'Chhodo, jaane do', 'Next time, look!'], won: ['Aur kuch?', 'Leave me alone now'], work: ['Left a bit… stop!', 'Good, keep going', 'Dheere, dheere!', 'One more to go'], thanks: ['Sorry, sir', 'He started it!', 'Theek hai, sir'],
};
export class Talk {
  constructor(box) { this.box = box; this.on = []; this.pool = []; this.max = 3; this.t = 0; this.last = new Map(); }
  // o: { T seconds, loud, mood 1 angry, force }. False when nobody would hear it, or too many talk already
  say(p, text, o = {}) {
    if (o.after) for (const q of this.on) if (q.p === o.after) q.T = Math.min(q.T, q.t + .12);
    if (Array.isArray(text)) { let t = PICK(text); if (t === this.last.get(text)) t = PICK(text); this.last.set(text, t); text = t; } if (!this.cam) return false; const d = Math.hypot(p.x - this.cam.position.x, p.z - this.cam.position.z); if (d > (o.loud ? 30 : 17)) return false; let b = this.on.find((q) => q.p === p); if (!b && this.on.length >= this.max) { if (!o.force) return false; b = this.on.reduce((a, q) => q.hot < a.hot || q.hot === a.hot && q.t > a.t ? q : a); if (b.hot > 1 && b.t < 1) return false; }
    if (!b) { const e = this.pool.pop() || (() => { const e = document.createElement('div'); e.className = 'word'; this.box.append(e); return e; })(); b = { e }; this.on.push(b); } Object.assign(b, { p, t: 0, T: o.T || 1.3 + text.length * .055, hot: o.force ? 2 : 1 }); b.e.textContent = text; b.e.classList.toggle('hot', !!o.mood); b.e.hidden = false; b.e.style.opacity = 0; p.spoke = this.t + b.T;
    const f = (OLD.has(p.k) ? 1.06 : 1) * (WOMEN.has(p.k) ? 205 : 118) * (.86 + p.hue * .3), e = this.cam.matrixWorld.elements, l = d || 1; babble(f, Math.min(9, 2 + text.length / 3.4 | 0), (o.mood ? .13 : .075) / (1 + (d / 5) ** 2) * (o.loud ? 2 : 1), o.mood || 0, Math.max(-.8, Math.min(.8, ((p.x - this.cam.position.x) * e[0] + (p.z - this.cam.position.z) * e[2]) / l))); return true;
  }
  update(dt, cam, w, h) {
    this.cam = cam; this.t += dt; for (const b of this.on.slice()) { b.t += dt; const p = b.p, d = Math.hypot(p.x - cam.position.x, p.z - cam.position.z); if (b.t > b.T || p.x > 9e4 || p.gone || d > 34) { b.e.hidden = true; this.on.splice(this.on.indexOf(b), 1); this.pool.push(b.e); continue; }
      V.set(p.x, (p.y ?? 0) + (/^sit/.test(p.act || '') ? 1.42 : 1.98) * (p.sc || 1), p.z).project(cam); const off = V.z > 1 || Math.abs(V.x) > .98 || Math.abs(V.y) > .98; b.e.style.opacity = off ? 0 : Math.min(1, b.t * 6, (b.T - b.t) * 4).toFixed(2); if (!off) b.e.style.transform = `translate(${((V.x + 1) / 2 * w).toFixed(1)}px,${((1 - V.y) / 2 * h).toFixed(1)}px) translate(-50%,-100%) scale(${Math.max(.62, Math.min(1, 1.15 - d * .026)).toFixed(3)})`; }
  }
}
