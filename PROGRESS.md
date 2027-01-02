# Harbor City V: progress

Last update: 30 December 2026.

**Game ka ghar ab yahi repo hai:** `cycle-game`, branch `main`. `main` par push karte hi live link khud update hota hai (Cloudflare): https://harbor-city-v.manas-play.workers.dev/ . Cloudflare sirf `index.html`, `assets`, `src` aur `vendor` copy karta hai, isliye game ki koi file inke bahar mat rakhna. User ko yahi link dena hai, claude.ai ka nahi. Pehle game `diamond-beauty-parlour` repo ke `cycling-game/` folder me tha (commit `bf859c6` tak); neeche likhe purane commit, tag aur branch us repo ke hain. Parlour ki website ki files ko is kaam me nahi chheda gaya. Game chalane ka tareeka aur har file ka kaam `README.md` me likha hai.

## Helicopter ka jahaz par utarna, aur nayi boats (30 Dec 2026) - HO GAYA
- **"Land first" ki asli wajah**: chalte jahaz ka game ke liye koi deck tha hi nahi, sirf ek "bumper", isliye heli neeche paani tak dhans jaata tha. Khade jahaz ki chhat sirf chhoone ke pal "zameen" ginti thi, agle frame me game ko phir neeche paani dikhta tha. To `ground` kabhi pakka nahi hota tha.
- **`src/vessel.js`** (naya, sab jahaz ke liye ek): `Hull` = deck, diwar, seat jahaz ke apne space me. `physics.js` `world.hulls` se padhta hai. Jo deck par hai (`on`: player ya heli) use jahaz apne saath le jaata hai (`carry`). `harbour.move()` har step me sabse pehle chalta hai, warna deck ek frame peeche rehta hai. `d.tight` = heli ke liye chhota.
- **Kahan utar sakte ho**: superyacht ka helipad (khada aur chalta), ferry ki chhat, barge ka agla hissa, teeno container ship ka helideck (pehli container line ki jagah). Kahan nahi: tug, chhoti boat, crane, container, mast, bridge -> "No room to land here" (`noroom`, craft.js). Chhat, pier, dock, heliport pehle jaise, sab par test kiya.
- **Boats**: `src/boatkit.js` (racer: 5 engine laal-kaali, arrow: 3 engine kaali-narangi, marlin: halki neeli fishing boat), `src/superyacht.js` (4 manzil, pool, helipad, neeli lights), `src/boats.js` (raftaar, rang, kahan khadi hain, near/mid/far). Purani chhoti boat sab hat gayi. Har chhoti boat ke 4 rang, yacht ke 3.
- Main.js `.K` wali har cheez ko bike samajhta hai, isliye boat ka data `b.Q` me hai.
- **Fishing** (`src/fishing.js`): marlin ke pichhle hisse me Fish -> bite par Hook -> Reel (machhli bhaage to chhod do, warna dori toot-ti hai) -> coins.
- **Traffic**: halki boat bhaari ko raasta deti hai (`rank`, harbour.js), peechhe se aane wala bhi. Raaste `tools/boats.mjs` se; superyacht sirf oonche bridge (Jyoti) ke neeche se jaati hai, neeche bridge par player ko "Too tall for this bridge".
- Saath me theek hua: metro ka camera samundar ke dock/deck ko zameen ke neeche samajhta tha, isliye wahan player dikhta nahi tha.
- **Nahi hota**: container ship par quay se seedhi nahi hai, sirf heli se. Ferry ke andar (cabin) nahi ja sakte. Traffic ki boat bahut kabhi-kabhi (15 minute me ek-do baar) kinare ya doosri boat ko chhoo leti hai.
- Test: `node tools/decks.cjs [land,ships,drive,fish]`.
- **Sadak ka gulabi tukda** (`src/ends.js`): sheher ki zameen me purani patthar wali gali ke liye chhed y -26 se 361 tak hai, par patthar 358 par khatam the; 3 meter me kuch tha hi nahi, neeche ka samundar shaam ka rang dikhata tha. Ab patthar aage badhte hain, granite ki patti, phir asphalt ki dhalaan (physics `level.js` se 4 mm ke andar). South sire par bhi. Door jahan kerb chhupta hai wahan peeche patthar ki patti.
- Test: `node tools/ground.cjs 2` (upar se poora sheher) aur `node tools/ground.cjs 2 -1450,1450,-2350,1850 eye` (aankh ki oonchai se har chauraaha, parking, metro, bridge). Doosra reti ke kinare aur abhi-abhi khule metro mukh par jhootha alarm de sakta hai: photo se dekho.

## Text aur icon: koi outline ya chhaya nahi (30 Dec 2026) - HO GAYA
- User ne text aur icon ke charon taraf ki kaali line/chhaya hatwayi. **`text-shadow`, `drop-shadow`, stroke ya text ke peeche dabba dobara mat lagana.** `--ts`, `--edge`, `--sh` hat gaye (neeche purane section me inka zikr purana hai).
- Safed text ujli tasveer par padha jaaye, iske liye tasveer khud bahut halki gehri hoti hai: `--dim` (`style.css`), `#hud::before` (upar aur neeche ke kinare), `#hud::after` (khabar aate waqt, baat karte waqt, photo camera).

## Ladai har jagah: ek hi hit system (30 Dec 2026) - HO GAYA
- **Asli wajah**: mukka sirf un logon ko dekhta tha jin par `on` ya `mesh` nishan tha. Shuru wali sadak ke log (`src/peds.js`) par dono nahi the, isliye 8 me se 0 ko lagta tha. Stadium, metro aur train ke log is list me the hi nahi (`role: 'npc'`).
- **`src/reach.js`** (naya, sab jagah ke liye ek): jo bhi draw hota hai woh khud register hota hai (`folk.meet`, `squad.put`, `stands.arm`), isliye koi chhoot nahi sakta, door se paas aane wala bhi. `aim` = kis par, `blow` = mutthi/pair sach me kahan tak pahuncha (`BLOW`), `open` = beech me diwar, band darwaza ya gaadi to nahi, `beside` = paas ki seat, `witness` = kisne dekha.
- **`fight.js` `connect()`**: har chot ka ek hi raasta: jaagna (`own.take`), nuksaan, awaaz, mann (`rouse`: himmati ladte hain, baaki bhaagte hain, budhe kabhi nahi ladte), police.
- Nayi jagah jodni ho: log `folk.put` se draw karo, bas. Apna `take(p, b)` ho to `p.own = jagah`, warna `LOOSE` kaam karta hai.
- **Metro/train** (`metro.js`): `lose` (yatri aam aadmi ban jaata hai), `between` (dabbe ki diwar aur band darwaza), `aboard`/`nav`/`away` (dabbe ke andar chalna), `fright`, `spots` (police kahan se aati hai). Koi platform ke kinare se patri par nahi koodta (`actors.step`).
- **Stadium**: maar khane wale darshak ki seat khaali ho jaati hai (`stands.take`, `refill`). **Airport**: check-in, info desk aur food court ke counter patle kiye, pehle poora counter ek band diwar tha.
- **Police**: gawah na ho to jise maara woh khud 9 s baad bulata hai. Metro aur stadium ke andar bhi police aati hai (`law.inside`).
- **Nahi hota**: chalti ya khadi gaadi ke andar baithe log (gaadi ki body mukka rokti hai); stadium me maidan par khel rahe khiladi tak player nahi jaata.
- **Bhaagta aadmi**: vaar ke waqt player uske peechhe kadam leta hai (`A.d0`, `A.v0` in `fight.js`), warna darr kar bhaagte log har baar bach jaate the. **Metro police** seedhi se neeche aati hai (`metro.nav`).
- Test (`WHO=riya` se doosra player): `node tools/hits.cjs [spawn,walk,talk,bench,shop,stadium,dress,stands,metro,train,beach,police,guard,hall,desk,plane,band,far,block,mood]`.

## Punch button: paidal aur sawari par, gaadi chalate waqt nahi (29 Dec 2026) - HO GAYA
- `#punch` hamesha dikhta hai jab player kuch chala nahi raha: paidal, building, bench, paani, train aur jahaz (khade ya baithe). Tap par kick, block, duck bhi aate hain (`brawl` class), 4 second istemaal na ho to chale jaate hain (`moreT`, main.js).
- Car, bus, bike, cycle, boat, heli chalate waqt charon chhupe hain aur J/K/L/I bhi kuch nahi karte (`mode !== 'walk'`).
- `Fight.press()`: pairon par khade ho to purani ladai; seat, paani aur jump me `src/seatmoves.js` (sirf haath, pair, kamar; seat aur sawari ko nahi chhuta). Jahaz/stadium ki seat: chhota vaar.
- Edit screen me charon button "On foot" layout me hain (sawari bhi yahi layout hai).
- Test: `node tools/punch.cjs out%.jpg land|port [foot,cycle,moto,car,bus,boat,heli,bench,swim,train,plane]`.
- Pehle se: tairte waqt player bahar ke camera me nahi dikhta (camera uski aankh par aa jaata hai). Theek karna baaki.

## Button edit screen (29 Dec 2026) - HO GAYA
- `src/controls.js`: tabs hat gaye. Edit screen sirf usi cheez ke button dikhata hai jo player abhi kar raha hai. Alag-alag layout: `walk, cycle, ride` (bike, scooter), `drive` (car), `big` (6 ton se bhaari: bus, truck), `boat, heli`. Cycle jab tak badli nahi, bike ka layout leti hai; bus, car ka (`FROM`). Purani saanjhi list `all` (upar ki line) har layout me copy ho jaati hai.
- FPS (`#fps`) aur speed (`#speed`) ab class `meter` hain: hilana, 70-200 % size, reset, save sab button jaisa.
- Likhai, slider, Reset, Done: `settle()` unhe khaali jagah par rakhta hai, drag ke waqt wo gayab ho jaate hain. Do cheezein paas hon to `nearest()` sahi wali chunta hai.
- Test: `node tools/controls.cjs out%.jpg land|port [foot,cycle,moto,car,bus,boat,heli]`.

## Airport, jahaz aur flights poore naye (29 Dec 2026) - HO GAYA
- **Naksha (`src/airfield.js`):** runway, taxiway, terminal, gate, tower, hangar, baad aur barrier ke saare number yahin. `FLIGHTS` = roz ki 6 flight (raat wali bhi), `journey(gate, way)` = gate se gate tak ka poora raasta aur samay (pushback, taxi, runway par rukna, udna, utarna, parking). Raat ka raasta (`sea`) samundar ke upar lamba hai.
- **Bahar (`src/airport.js`):** ghoomti chhat wala kaanch ka terminal, jet bridge, apron, peeli line, trucks, tower, baad, 2 barrier, light. Sirf rang alag-alag mesh me jude hue hain (kam draw call).
- **Jahaz (`src/airliner.js` bahar, `src/aircabin.js` andar):** apna "Harbor Air" naam aur nishaan. Flap, spoiler, fold hone wale pahiye, ghoomte fan, blinking light, raat ko khidkiyan jalti hain. Cabin me seat, overhead bin, crew, cockpit; seat ki screen par flight ki jaankari.
- **Terminal ke andar (`src/airhall.js`):** check-in, security, lounge, dukaan, food court, gate, baggage belt, departure board. Paas aane par banta hai, door jaane par hat jaata hai.
- **Flights (`src/flights.js`):** sab kuch chalata hai: boarding ki line, darwaza, udaan, khidki wala camera, awaaz, board, guards (`watch`: chetavni, phir police star; runway par `escort` bahar le jaata hai), "Skip to landing" button. Agli flight tak samay aage badhane ke liye gate par "Wait".
- **Drift show** (`dr`) ab jheel wale park ke gol concrete pad par hai (`PAD` in `airfield.js`), kyunki purani jagah baad ke andar aa gayi.
- **Raasta badle to:** `tools/isles.py` (naksha), `tools/boats.mjs` (naav ke raaste), `tools/lots.cjs` (car park; ye poore sheher ke park dobara chunta hai, isliye sirf airport wale naye rakhe gaye).
- **Dhyan:** guards ke liye player ka paidal ya gaadi me hona dono dekha jaata hai; `onField(x, y)` batata hai ki jagah baad ke andar hai ya nahi. Udta hua saamaan `userData.sea = 'air'` hai, warna `water.cjs` shikayat karega.

## Metro station aur train ka andar naya roop (28 Dec 2026) - HO GAYA
- **Do hi haath:** user ko sirf lakdi ka ribbon (Midtown West) aur safed ribs (Arch Park) pasand hain. Ye dono `src/halls.js` me **jaise the waise hi** hain, inhe mat badalna. Baaki 8 ke purane theme (patang/plane, bageecha, lantern, rangeen kaanch, bulbule, sona, container, stadium block) hata diye.
- **Naye hall (`src/halls.js`):** Beach "White Shell", Lantern Square "The Weave" (buni lakdi), Airport "The Feather", North End "The Blossom" (lakdi ka phool), Wedge Corner "The Ridge", Old Street "The Whirl" (ghoomti lakdi), Stadium "The Wave", Business Bay "The Crown", Port "The Hull" (ulti naav). Madad: `slat, ribbon, blade, flutes, foot`.
- **Sadak ke raaste (`src/mouths.js`, `WAYS`):** har station ka raasta apne hall jaisa. 1 aur 7 waise hi. Naya kaam `fin` (takhta ya rib) aur `wood`.
- **Chhupa station (`src/moon.js`):** crystal gufa ki jagah safed ribs ka gumbad; sandook, darwaza, seedhi, takkar wahi.
- **Train ke andar (`src/mtrain.js`):** lambi neeli bench, chamakte safed ring (`lamp`), khambe, saamaan ki rail, tube light ki do line, kaale frame wali badi khidki, beech ka banner, khidki ke upar poster, dibbon ke beech khula raasta. Poster aur banner: `src/mads.js` (ek hi canvas, sab naam apne: Monsoon Radio, Pier 9 Noodles, Lantern Tea, Moonwell Books, Sunset Beach, City Museum, Kite & Co, Wedge Bakery). Farsh ki chamak shader me hai, alag se kuch draw nahi hota.
- **Tez kaise:** `depthOf` (`src/mkit.js`): hall aur dibbe pehle sirf gehraai likhte hain (renderOrder -5), phir rang, taaki pattiyon ke peeche chhupi pattiyan na rangein. Vertex shader dono me ek hi aur `invariant` rehna chahiye. Test machine par platform + train (Low): Business Bay 129 -> 107 ms, Lantern Square 131 -> 115, Port 127 -> 116, Stadium 97 -> 117 (bhaari), train me safar lagbhag barabar.
- **Khel:** player ek dibbe se doosre me chal sakta hai (`Metro.inside`, |l1| > 9.02 par dibba badalta hai). Beech ke khambe hat gaye. Chhat band hai, isliye whale ab khidki se dikhti hai.

## Stadium poora naya: bheed, football, cricket, concert (28 Dec 2026) - HO GAYA
- **Imarat:** `src/arena.js` (`Bowl` = oval bowl banane wala; 3 tier, jaali wali chhat, floodlight, LED patti, 4 screen, gate, hall, kamre, lift, commentary box). Bahar ka maidan `Stadium.yard` (jhande, stall, timetable board, badi ball). Sab naam, team aur ad apne banaye hue.
- **Bheed:** `src/stands.js`. Door ke log ek hi draw call wali chhoti tasveerein (28 hazaar jagah), camera ke paas 3-5 m me asli `Folk` sharir. Mexican wave, torch, jhande, goal/chakka par khade hona. Awaaz `stands()` in `audio.js`.
- **Match:** `src/fixtures.js` (8 team, timetable: jod wale din football, baaki din cricket, 11:00 aur 18:30; har teesre din 19:00 concert), `src/soccer.js` aur `src/cricket.js` = sirf niyam aur chaal (bina THREE, `node` me chal sakte hain), `src/match.js` = commentary, scoreboard, replay, `src/squad.js` = khiladi ke sharir aur jersey, `src/sportmoves.js` = chaalein.
- **Dikhawa:** `src/show.js` (goal, stump, rassi, stage, LED likhai, screen, beam, `burst` = atishbaazi poori GPU par, ek draw call). `src/stadium.js` sabko chalata hai: opening, line-up, match, jeet, concert, kamre, lift, dukaan.
- **Mini games:** `src/sportplay.js`: penalty (5-5) aur batting (2 over), ungli se swipe, coins.
- **Tez kaise:** andar hote hi camera sirf layer 1 dekhta hai, sheher draw nahi hota (`bowl_` in `main.js`). Match tabhi chalta hai jab khiladi 330 m ke andar ho; bahar se khiladi draw nahi hote. Wapas aane par `skip` beech ka khel jaldi nikaal deta hai.
- **Dekhna:** seat par baitho, phir camera wala button = TV jaisa camera (`tv`). Seat ka camera `view`.
- **Test:** `node tools/stadium.cjs football|cricket|play|walk`.
- **Metro:** log har station par train se utarte hain, seedhi ki taraf jaate hain, aur platform wale chadhte hain (`src/riders.js` / `metro.js`).

## Metro poori nayi (28 Dec 2026) - HO GAYI
- **11 station, har ek alag** (`src/halls.js` = andar, `src/mouths.js` = sadak wala darwaza): Beach (shell), Midtown West (lakdi ki lehar), Lantern Square (laal, lantern), Airport (safed pankh, aasman), North End (bageecha, jharna), Wedge Corner (neon), Old Street (peetal, rangeen kaanch), Arch Park (safed pasliyan), Stadium (screen), Business Bay (sona), Port (container). Sab design apne; user ki 2 photo sirf star ke liye thi, repo me nahi.
- **Kaun sa kaam kahan:** `src/metro.js` = class `Metro` (hall banana aur chhodna, takkar, train, darwaze, escalator `carry`, map, `skip`, `save`); `src/hallkit.js` = har hall ka saanjha dhaancha (seedhi, gate, bench, ghadi, dukaan, board); `src/mkit.js` = material (roshni baked, chamak nakli); `src/mtrain.js` train; `src/mtube.js` surang; `src/reef.js` samundar, machhli, whale; `src/moon.js` chhupa station.
- **Gehrai:** hall ka farsh -4.2, platform -13.2, patri -14.35, samundar wali surang Arch Park aur Stadium ke beech, chhupa station -24.
- **Phone ke liye:** hall tabhi banta hai jab paas ho (`* make`, tukdon me, sabse lamba tukda lagbhag 20 ms), ek saath 3 (Low par 2). Farsh ki chamak = 128 px ki cube tasveer, har frame me ek hi side (`capture`). Sirf glow wali cheezein, koi asli light nahi. Metro ke shader loading me hi ban jaate hain (`warm`); naya material aaye to use `warmG` me bhi daalna.
- **Map aur skip:** zameen ke neeche minimap par tap, deewar ka map, ya phone ka Metro button -> `ui.metro()`. Station par tap = seedha wahan; train me ho to train hi wahan pahunch jaati hai.
- **Chhupa station "Moonwell":** Old Street ke platform ke ant me staff wala darwaza (u +), box 2,500 coins ek hi baar (`game.s.moonbox`, mila to `game.s.moon`). User ko jagah mat batana jab tak na poochhe. Chhota surprise: Wedge Corner ki balcony ka farsh piano hai (`piano`).
- **Phansna:** `save()` khiladi ko wapas platform par rakhta hai agar woh kabhi hall ke bahar pahunche; train aur platform ki daraar me pair pade to upar aata hai; chalti train se takkar = aspatal.
- **Naap (yahan, software graphics, Medium, ek tasveer ka samay, pehle -> ab):** sadak barabar (Lantern Square 279 -> 291 ms, Arch Park 349 -> 333), hall 325 -> 127, platform + train 105 -> 220, safar 139 -> 120. Yaani platform pehle se bhaari hai par sadak se halka. Asli phone ka FPS yahan naapa nahi ja sakta.
- **Test:** `tools/ride.cjs [station,...]` (sadak se platform, train, seat, agla station, wapas sadak; 22 safar), `tools/metro.cjs [sec] [seed] [station]` (apne aap bhatakta musafir).

## Sheher ke log: sahi chaal aur zindagi (27 Dec 2026) - HO GAYA
- **Kaanpne ki wajah (naapi hui):** buzurgon ki purani `old` chaal ke kadam bahut chhote aur tez the (pair 429 % phisalte the), mod par log ek jagah se doosri jagah kood jaate the, aur bheed me raasta baar baar palat-ta tha. **Ab:** buzurg lagbhag 5 %, baaki 32 % se 10 %, kood aur kaanpna 0.
- **Chaal ka data:** `tools/gaits.mjs` (`clips.py` ke BAAD ek hi baar): har walk me zameen wala pair ruka rehta hai, `old` aur `cane` (chhadi) `casual` se bante hain, baithne ke `sit*` clip. Dobara banana ho: `git checkout <clips.py wale> assets/clips.*`, phir `node tools/gaits.mjs`, phir `assets/world.json` me dono file ka size.
- **Chalna** (`src/people.js`): `go` sirf wahi chalata hai jidhar insaan dekh raha hai (mudne aur tez hone ki had), `bend` gol mod, `lane` khambe / logon se pehle hi side chunta hai, `flee` disha ek baar chunta hai. Raftaar aur kadam: `gaitOf` (`folk.js`).
- **Zindagi** (`src/lives.js`, `Lives`): safai wale, police, dukaandaar, driver, thele wale, mazdoor; bench par baithna aur uthna; zebra crossing par sirf tab jab gaadiyon ka signal laal ho; dost saath chalna / baat karna; jhagda (80 se 170 s me ek, 60 % me haathapai, khoon ya hathiyar nahi), log dekhte ya hat-te hain, police aa kar rokti hai; horn, gaadi, dhakka, aag par reaction. Player ke peeche police ho to jhagda nahi hota.
- **Bol** (`src/talk.js`, `#words`): sir ke upar sirf safed text (dabba nahi), awaaz `Audio.babble` (banayi hui, asli shabd nahi).
- **Phone ke liye:** poora vyavhaar sirf 26 / 34 / 42 m tak (Low / Medium / High), ek saath 2 se 4 bol. Deewar ki jaanch sirf chalne walon ki, har teesre frame me, warna `people.update` dugna ho jaata hai (bheed me Low par 0.5 ms tha, ab 0.7).
- **Test:** `tools/steps.cjs [jagah] [sec]` (`OLD=1` sab buzurg), `tools/alive.cjs jobs|cross|row|react`.

## Toota vehicle: dhuan, aag, dhamaka (27 Dec 2026) - HO GAYA
- **Kahan:** `src/blaze.js` (poori kahani ek jagah), `main.js` ka `burning()` (health, bahar phenkna, aas paas ke log). Har engine wali gaadi: car, truck, bus, bike, scooter, boat, helicopter, traffic aur police ki car. Police ka helicopter shamil nahi.
- **Samay:** hp khatam -> 5 s sirf dhuan (`SMOKE`) -> 8 se 10 s aag (`BURN`) -> dhamaka -> jali gaadi 38 s, dikh rahi ho to zyada se zyada 60 s (`STAY`). Boat aur helicopter apni jagah par naye khade ho jaate hain jab player 130 m se door ho. Aag lagne se pehle ya jalte waqt garage me theek ho jaaye to sab ruk jaata hai.
- **Chot:** andar 72, 3 m par lagbhag 45, 7 m par 20, 14 m par 0. Jalti gaadi se utarna 1.6 guna tez.
- **Kharidi hui gaadi:** `game.burnt(v)` sirf `ref` hatata hai, gaadi My vehicles me rehti hai (bulane ke wahi 20 coins).
- **Phone ke liye:** ek saath jalne wali Low 1, Medium 2, High 3 (`LIMIT`; player ki apni hamesha), particle wahi purane 800 ke andar, aag ki roshni ek hi (`uFire`). Naya shader program koi nahi: jala rang instance data se (`carlook` w ka .2-.45, `motolook` x = 2+), isliye dhamake par atakta nahi. w ka hissa ginne me `+ .02` zaroori hai, warna theek gaadi par bhi kabhi kabhi jala rang aata hai.
- **Boat ko ab takkar se nuksaan hota hai; helicopter ka engine hawa me band ho to dheere neeche aata hai.**
- **Test:** `tools/fire.cjs kinds|inside|rest` (GFX=low|med|high), photo `tools/burn.cjs`. `phone.cjs` aur `water.cjs life` purane UI / logon ki wajah se rukte the, theek kiye.

## UI: patli chhaya, FPS map ke neeche (27 Dec 2026) - HO GAYA
- **Chhaya ab ek hi, bahut patli aur beech me** (`--ts` text, `--edge` icon, `--sh` line / tasveer; sab `:root` me). `--tg` aur `--tb` hata diye. Khisaki hui (offset) ya kai parat wali chhaya wapas mat lagana, user ko gandi lagti hai. Health bar aur stars ke peeche ka kaala bhi hata.
- **FPS** (`#fps`) ab `#hud` me alag hai, map ke theek neeche, map ke left kinare par. `tools/hud.cjs` ab ise bhi jaanchta hai.
- `tools/light.cjs` ki hadd isi wajah se kam ki (text 1.5, icon 1.8): safed badal par patli chhaya ka contrast lagbhag 2 hi hota hai.

## UI: bina dabbe, sirf safed text aur icon (27 Dec 2026) - HO GAYA
(Neeche ke dono UI section ka agla kadam: kaanch, `--glass`, blur aur `flat` ab hain hi nahi.)
- **Kahin koi panel / dabba / button background nahi.** Text aur icon poore safed. Chhaya `src/style.css` ke `:root` me: `--ts` har text par, `--edge` icon par (naya hisaab upar wale section me). Button chhaya apne aap nahi lete: `text-shadow:inherit` zaroori hai.
- **Chuna hua:** naam ke neeche patli safed line; card, kapda, race table me patla safed ghera (`--sel`). List ke beech halki line (`--rule`).
- **Menu khula ho to** `#over` game ko 34 % gehra karta hai aur chalte game ke button / map chhup jaate hain (`:has` wala rule). Showroom, kapdon ki dukaan, map ke kinare aur menu card ke neeche halki gehri dhalaan hai, dabba nahi.
- **Test:** `tools/light.cjs out%.jpg noon|night w h game|menu` har text ko uske aas paas se naapta hai (hadd file ke upar likhi hai). Ek saath 3 se zyada browser mat chalana, memory bhar jaati hai.

## UI: asli kaanch, aur game ke button sirf icon (27 Dec 2026) - HO GAYA
(Neeche "UI ka style" ka agla kadam; wahan `--panel` aur button ke glass wali baat ab purani hai.)
- **Kaanch (`src/style.css` ke upar `:root`):** `--glass` 42 % safed + `--deepfrost` / `--frost` blur, chuni hui cheez `--on` 72 %, panel ke andar `--soft` 26 %. `--lift` peeche ke kaale hisse ko thoda uthata hai, isi se raat me kaala text padha jaata hai: opacity badhane se pehle ise dekho.
- **Game ke button (`.key`):** sirf safed icon, patla gehra kinara (`--edge`), koi gol / dabba nahi. Chhune ki jagah `.key::before` se 4 px badi. Dabane par icon sikudta aur chamakta hai. Chaalu (light, radio, indicator) = thoda bada + chamak. Nitro kitna bacha: aag ka icon neeche se bhara (`--n`). Gol ghera sirf Edit controls me.
- **Blur na chale to** (`flat`, ya browser me hai hi nahi) glass apne aap gaadha.
- **Test:** `tools/light.cjs` ab paidal, bike, car me icon bhi naapta hai (text kam se kam 5.1:1, icon 5.6:1).

## UI ka style: safed frosted glass, natural tasveerein (27 Dec 2026) - HO GAYA
- **User ki maang:** sirf style badle; layout, features aur Bebas Neue wahi. UI me purple, pink aur rangeen gradient kahin nahi. (Neeche "UI dobara" me likhe rang ab purane hain, baaki baatein sahi hain.)
- **Style (`src/style.css` ke upar `:root`):** `--glass` (HUD), `--panel` (menu), `--soft` (panel ke andar ka tukda), text `--ink` `#15171a`. Safed text (`--ts` chhaya) sirf tasveer ya game ke upar. Chuna hua button = pakka safed + `--sel` chhaya. Saara glass do line me hai ("the glass").
- **Blur aur fps:** chalte game ke upar ka blur (`--frost`) phone dheema ho to sabse pehle hatta hai (`Keeper` -> `frost()` in `src/main.js`, class `flat`), Low me hota hi nahi; tab glass thoda gaadha. Pause menu me blur hamesha.
- **Map (`src/map.js`):** halke natural rang, raasta neela.
- **Menu ke peeche ab din hai** (`HOUR` in `src/start.js`), kyunki shaam ka aasman baingani dikhta tha.
- **Tasveerein (`tools/poster`, server 8123, repo se chalao):** `python3 shots.py DIR` -> `node photo.cjs DIR DIR/j0.json` (0 se 3) -> `python3 lay.py DIR preview.jpg` (cv2 chahiye) -> `sh tools/sizes.sh`. Game ke asli rang, koi filter nahi. Loading me chehre kinaare par (13 % aur 87 %), logo beech me.
- **Test:** `tools/light.cjs out%.jpg noon|night [w h]` (FLAT=1 bina blur): text ka contrast, sabse kam 7.4:1.

## Saare kirdaar naye: player, almaari, sheher ke log (26 Dec 2026)
> Is hisse ke log, kapde aur unke tool hata diye gaye (30 Dec 2026): ab "Sab log Microsoft Rocketbox ke" dekho.
- **User ki maang:** asli insaan jaise player aur log, asli chehre / baal / haath / kapde ki silvat; bahut saare top, jacket, pant, joote, chashme, cap, baal, daadhi, ghadi, bag kai rangon me, ghoomte model par dekh kar, save ho; sheher me alag alag log; phone par halka. Photo ke chehre, brand aur paid model istemaal NAHI kiye; chehre aur design apne hain.
- **6 player (`tools/cast/`, `assets/cast/`):** Arjun, Riya, Veer, Maya, Sunny, Tina. Sharir k = m / f do hi hain, isliye har kapda sabko aata hai. Sirf pehni hui cheezein download hoti hain (`src/cast.js`).
- **Banane ka tareeka:** `export SCRATCH=dir`; `items.py m:tee f:tee` (kapda, ~25 s) > `heads.py arjun` (chehra) > `pack.py [-f]` (sab game me) > `node tools/cast/thumbs.cjs` (chhoti tasveerein) > `folks.py [number]` + `tools/crowdpack.py` (sheher ke 46 log) > `sh tools/sizes.sh` > `node tools/people.cjs` (0 broken).
- **Zaroori:** `heads.py` ka `limbs` niyam badla to `pack.py -f` AUR saare `folks.py` dobara chalao (chhupi chamdi ke nishaan triangle number se hain). `heads.py` me hissa hamesha `plain()` sharir se chunta hai. Bina aasteen wale top me armhole oonchi rakho (`holesat`), sharir ke dhake hisse assets me nahi hain.
- **`pack.py`:** `tidy` kandhe ki mudi triangle seedhi karta hai (collar chhod kar), `calm` silai ke paas silvat ki tasveer halki karta hai.
- **Almaari (`src/wardrobe.js`, `src/closet.js`):** cheezein, rang, daam, taiyaar set. Purane save ke kharide kapdon ke coin wapas milte hain.
- **Sheher (`src/folk.js`):** 46 log x 4 rang, 3 level (paas ~6-8,000, beech ~2,300, door ~450 triangle). 8-14 mazdoor, 15-16 police, 38 guard, 39-40 soldier.
- **Tests (26 Dec):** people 0 broken; flow, pages, hud, controls, touch, phone, keep, weak, news, life, feet, clip, doors (sedan, van), soak walk / ride / sedan theek (ride me (-489, 1187) par 0.3 m overlap purane game me bhi hai).
- **Naap (software):** triangle +3 %, draw call +3 se +8 %, menu tak download 71.4 > 73.5 MB. Asli phone par fps abhi naapna baaki. Player ~50,000 triangle ka hai (baal sabse bhaari).
- **Theek hua (27 Dec):** skirt, dress, lamba coat aur blazer ab taang ke saath mudte hain (`cloth.py` `skirted`: jaangh se kam kabhi nahi, ghutne ke neeche pindli ke saath), dress 8 cm lambi; armhole gol aur silai wala (`evenrim`); baithte waqt haath kapde ke upar (`hero.lap`); sheher ke logon ke kapdon par kaale tikone band (`src/folk.js` LOOKS `normal`).
- **`tools/mocap.py` ab `assets/bones.json` padhta hai** (`man.gltf.json` hata diya).

## UI dobara: card menu, Bebas Neue, purple aur pink (26 Dec 2026) - HO GAYA
- **User ki maang:** poora UI naya; GTA ka logo, art, naam kuch nahi. Yeh neeche likhe purane rang/font/layout ki jagah hai.
- **Style (`src/style.css` ke upar `:root`):** gehra purple `#24104f`, pink `#ff4f8b`, violet `#8b5cf6`, safed. Chuni hui cheez par patla safed border (`--sel`). UI me orange/brown mat lana. Font `Bebas` = `assets/fonts/bebasneue.woff2` (sirf bade akshar).
- **Calistoga ab sirf sheher ke andar** ke board, gaadi ke dial aur metro ke liye hai; file mat hatana.
- **Menu (`Start.show` in `src/start.js`):** bada card Continue (save na ho to New Game), do character card (pehla = jo abhi khel raha hai), Free Roam / Races / Jobs (`play(fresh, to)`), kone me New Game aur Settings.
- **Tasveerein:** upar wala naya tareeka dekho; purana (drawing jaisa) hata diya.
- **Lambi list:** `more()` in `src/flat.js` neeche/upar halka fade deta hai jab aur cheezein baaki hon.
- **Tests:** `flow.cjs` me naya hissa `cards`. 915x412 aur 667x375 dono par `pages.cjs`, `hud.cjs`, `flow.cjs`; khadi aur leti screen par `touch.cjs`, `phone.cjs`, `controls.cjs`.

## Poora naya UI: "Harbor City V" (26 Dec 2026) - HO GAYA
(Rang, font, menu aur loading ab upar wale hisse jaise hain; baaki baatein sahi hain.)
- **User ki maang:** ek hi style (gehra bhoora kaanch, sunset orange, cream), sab jagah Calistoga font, loading, main menu, character, HUD, coins, garage, pause menu, alerts. Sheher ka naam Harbor City.
- **Shuruaat (`src/start.js`):** loading (`assets/cover.jpg` = game ki apni raat wali tasveer) -> menu (4 camera view `SHOTS`, 30 fps par, kyunki door ka view gali se dugna bhaari hai) -> Continue / New Game (poochh kar) / Character / Settings. `G.menu` jab tak bhara hai tab tak game ruka hai. `?dev` seedha game me jaata hai.
- **Character (`src/who.js`):** Arjun, Riya, Veer, Maya, Sunny, Tina; har ek ke 6 kapde (3 free, baaki 150 coin). Arjun ke kapde dukaan me alag-alag bhi milte hain, baaki logon ke poore set me.
- **Coins:** text me `¤` likho, `src/flat.js` icon bana deta hai. `$` kahin nahi.
- **Garage:** rang / wheels, aur Speed, Brakes, Strength ke 3-3 step (`UP` in `src/showroom.js`, asar `c.up` se `src/cars.js`, `src/moto.js` me).
- **Alerts:** `ui.alert(text, {kind})`: bad, cop, good, get, head, place. Jagah ka naam: `ui.where()`, doori `NEAR` me. Wahi naam 60 s tak dobara nahi.
- **Mat badalna:** save ki chaabi `kesar-bay-1`, `golden-hour-controls`, `kesar-bay-photos` (purana naam hai, par badla to sabka save chala jaayega).
- **Hataya:** purana Tweakpane panel (`src/panel.js`); kaam ki cheezein Settings > Picture aur Travel me hain.
- **Kamzor internet:** `index.html` ka chhota script: file na aaye to dobara maangta hai, code ki file na aaye to page 3 baar tak khud reload, phir "Try again". Test: `weak.cjs`.
- **Tests:** `flow.cjs` (menu, who, play), `hud.cjs`, `pages.cjs`, `news.cjs`, `phone.cjs` (talk, save), `touch.cjs`, `life.cjs`.
- **Pata hai, theek nahi kiya:** `parked.cjs place` me airport parking ki 1 gaadi khambe se lagti hai (is kaam se pehle bhi thi). Asli phone par fps abhi naapna baaki.

## Screen ke button: icon, ek jaise, hilane layak (26 Dec 2026) - HO GAYA
- **User ki maang:** text ki jagah icon; steering bade, indicator chhote aur blink; music / headlight upar ki line me; kuch bhi overlap nahi, player / gaadi dhake nahi; ek size, ek style, dabane par animation; sirf zaroori button, ladai wale tabhi jab koi paas ho; Settings me "Edit controls" (hilana, chhota bada, reset). Gameplay wahi.
- **`src/icons.js`:** saare icon SVG (48x48), khud banaye. `face(id, naam)` (`src/controls.js`) button par icon lagata hai; naya kaam = ICONS + LABEL me ek line.
- **`src/style.css` (ant me `.key`):** sirf do size (`--k`): anguthe wale screen ki oonchai se, chhote 44 px. Jagah `--c` (kinare se kitna), `--w` (kaun si line). Kaun sa kab dikhe: `#hud` ki class (`walk ride drive boat heli boost slide brawl`). Nitro ka tank = button ke chaaro taraf neeli ring. Fullscreen me fullscreen button chhup jaata hai (`whole`).
- **Ladai ke button:** `foe()` (main.js): 2.4 m me koi ho, ya ladai chal rahi ho.
- **Edit controls:** jagah screen ki oonchai ke hisse me `localStorage` ke `golden-hour-controls` me, har tareeke (paidal, bike, car, naav, heli) ki alag, upar wali line sabme ek. CSS `clamp` button ko screen se bahar nahi jaane deta.
- Yaad rahe: tez drag ke turant baad browser agla tap (click) kha jaata hai, isliye us panel ke button `pointerup` par chalte hain.
- Test: `tools/controls.cjs` (land, port), touch, phone, life theek; 915x412 aur 667x375 par 0 overlap.

## Saari gaadiyan nayi (26 Dec 2026) - HO GAYA
- **User ki maang (poori):** backup pehle; sab design apne, koi asli brand naam/logo nahi. 1 purani gaadiyan behtar (body, chamakta paint, pahiye, light, interior, saaf sheesha; premium sports car rehne do, sirf polish). 2 cars: sports, supercar, racing, muscle, rally, drift, sedan, hatchback, SUV, off-road, pickup, convertible. 3 bikes: sport, superbike, cruiser, scrambler, dirt, touring. 4 scooter: classic, modern, electric, delivery. 5 cycle: city, mountain, road racing, BMX, share bike. 6 bus aur baaki: city bus, double-decker, coach, school bus, truck, taxi, police, ambulance, fire engine. 7 handling: har type ki apni speed, brake, mudna, engine awaaz; darwaze, horn, light, takkar ka nuksan. 8 ideas: nitro, race + lap timer + leaderboard, garage (paint, pahiye), showroom, drift dhuan aur tyre ke nishaan. 45+ fps, LOD, instancing, saanjhe material, sirf paas spawn. Category by category: test, publish, PROGRESS, Hinglish report.
- **Backup:** branch `backup-before-new-vehicles` (= `43a61f5`).
- [x] **1 aur 2: cars.** 23 nayi body + taxi, police, ambulance = 26 kind, 7 premium waise hi. `tools/fleet.py` ek gaadi 5 s me banata hai: `python fleet.py sedan` (bpy chahiye), design `fleet_cars.py` me. Phir `tools/sizes.sh`.
  - Paint: model safed banta hai, rang `_i.x` me (dye in `src/fleet.js`), finish `_i.y` me (metallic, gloss, matt, chrome). Pahiye sab gaadiyon ke saanjhe (`WheelBank`, 12 design), isliye draw call purane jitne.
  - LOD: paas 33k tris (max 2 gaadi + apni), 10 m ke baad ~4.7k, door ~1k. Shuru me sirf sedan, hatch, suv, van load; baaki khelte waqt ek-ek, jo paas khadi hain woh pehle (`fetchCars`). Mohalle ke hisaab se 5-10 kind (`mix`).
  - Gali me chamak: pehle door ki gaadiyan safed dikhti thin (khula aasman reflect). Ab `HEMMED` (glass.js) unchi imaraton ke beech side ki reflection kam karta hai.
  - Galti jo mili: triangle kam karte waqt rang ki seema toot jaati thi; ab `parts_` har rang ko alag tukda bana kar kam karta hai.
  - Silwatein: triangle kam karne ke baad normal purani surface se, kone se 16 mm andar se padhe jaate hain (`smooth_`), warna panel ke gap ka jhuka hua normal poore bonnet par phailta tha. `SHOW` (carlook.js): kitne paas aur kitni gaadiyan poori detail me, graphics level se.
  - Test: `tools/fleet.cjs` 36/36 (0-100, top speed, brake, dono taraf mudna, light, takkar, theek hona), `doors.cjs` sab theek, pul 26 gaadi x 2 pul x dono taraf x dheere/tez = 416 daud, 413 theek; 3 me 230 km/h par railing se ragadne se hp 81-82 (limit 85 thi, tez gaadi ke liye 78 ki). `traffic.cjs` 0 takkar, soak hawa/jungli 0; dhoom me 13 frame 3.7 cm khadi bike me (purani jaani hui baat).
- [x] **3 bikes aur 4 scooter.** Bike: scrambler `moto`, sport, superbike `hyper`, cruiser DABANG 900 `cruiser`, dirt DHADAK 250 `dirt`, touring MUSAFIR 1000 `tourer`. Scooter: `classic` Gulab, `modern` TITLI, `electric` CHAMAK, `delivery` TITLI + TIFFIN EXPRESS dabba. Design `tools/moto_more.py`, banane ka: `python tools/moto.py <naam>`, phir `node tools/bikefar.cjs` (door wale model, `MESHOPT` = meshoptimizer ka folder) aur `sh tools/sizes.sh`.
  - `src/moto.js` `KINDS` = har ek ki speed, brake, mod, jhukav, awaaz, horn, rider kaise baithe. `AS` purane save ka `scooter` > `classic`. Shuru me sirf `FIRST` load, baaki `fetchMotos` khelte waqt. `motolook.js`: rang `_i.w` me (dye), ek kind ki sab bikes ek draw call.
  - Dukaan me sab bikte hain (`src/tasks.js`).
- [x] **5 cycles.** City (purani), `mountain` TREKKA, `road` VAYU, `bmx` UCHHAL, `share` SAATHI. Design `tools/moto_cycle.py` (wahi `moto.py` banata hai) > `assets/cycle/`. `src/cycles.js`: `KINDS` (top speed, brake, mod, baithna), `CycleLook`; ek hi `Bike` object kind badalta hai (`bike.skin`), haath har handle par apne aap khisakte hain (`handsFor`). Kaun si cycle kahan: `MIX`. Save me kind bhi jaata hai.
- **Test (3, 4, 5):** pul 6 x 14 kind x dono taraf x dheere/tez: 0 galat; mudna (`uturn.cjs`) sab alag; `parked.cjs use` 28/28 chadhe-utre; `later.cjs` (der se load) theek; soak ride 0. Khadi jagah: 1 car (`chandni`, 813/1374) ek pole ko chhoo rahi hai.
- [x] **6. Bus aur doosri badi gaadiyan (8).** `bus`, `decker` (do manzil), `coach`, `school`, `truck` (SITARA dabba), `tipper`, `tanker` (KESAR BAY DAIRY, lambi naak), `firetruck`. Taxi, police, ambulance category 2 me ban chuke. Design `tools/heavy_all.py`, banane wala `tools/heavy.py <naam>` (5-28 s), phir `sh tools/sizes.sh`. Pahiye 12, 13 (do tyre saath) `fleet_wheels.py` me.
  - Akshar aur seedhe dabbe `_ink` / `boxes` me: triangle ghataane se bahar, warna akshar toot-te hain aur dabba door se tirchha dikhta hai. `inward()`: badi seedhi sateh ki chhaya kone par nahi, thoda andar naapi jaati hai.
  - Raat me bus ke andar light (`uIn`, carlook.js), route board, siren. Traffic me ilaake ke hisaab se kaun si bus / lorry: `large()` (cars.js); khadi bus: `sort()` (parking.js). Ek waqt me kam, isliye halka.
  - Purani gaadi ka poora code hata diya (`vehicles.js` me sirf `join`, `inside.js` me sirf `sitter`).
- [x] **7. Chalane ka tareeka.** Har gaadi ka apna engine: 4, 6, 8, 10, 12 cylinder, diesel, electric (`engine` audio.js, kaun si kis me: `voice()` fleet.js), gear badalne par chhota gap, badi gaadi ka hawa wala brake, 11 horn.
  - Drift (`c.sl` = fisalne ka kona, `drive()` cars.js): Drift button (ya Gas + Brake + mod), Drift aur Muscle gaadi sirf Gas se bhi. Bus / lorry nahi fisalti. Nishaan `Marks` (fx.js), dhuan `tyres()`, cheekh `squeal`.
  - Nitro (`nitro()` main.js, `c.jet`, `c.tank`): 3.2 s ka tank, apne aap aur drift se bharta hai; 6 tonne se halki gaadi aur bike par. Computer: N nitro, B drift.
  - Ret par aam gaadi dheemi, off-road / rally nahi (`mud`, `c.sand`).
  - Test: `node tools/drift.cjs` 41/41, `node tools/fleet.cjs` 41/41, `node tools/voices.cjs` 41 awaaz (na chup, na phat-ti). Traffic 10 jagah 0 takraav. FPS pehle jaisa.
  - Galti theek: `people.js` me jis raahgir ki koi galli tay nahi thi, uske paas jaane par game ruk sakta tha.
- [x] **8. Naye ideas.** Nitro, drift dhuan aur tyre ke nishaan number 7 me ban chuke.
  - **Race (`src/tasks.js` JOBS, `src/game.js`):** 4 nayi: Kesar City Circuit (3 lap, 4 cars), Udaan Speed Ring (2 lap, supercar), Motia Moto Cup (bike, 2 lap), Rangoli Rally; aur Airfield Drift Show (60 s, point). Lap timer, har lap ka time, sabse achha lap, medal. Phone > Races: Start seedha line par le jaata hai, Table = leaderboard (aur 8 naam banawati hain, `RACERS`; online nahi, sirf isi phone par). Gold ke time rival gaadiyon ke asli naap se: `tools/races.cjs rivals`.
  - **Showroom (`src/showroom.js`):** Lantern Pier par ghoomta 3D stage, 47 gaadiyan, tab se chhantna, ungli se ghumana, speed / power / brake / grip ki patti (speed wahi jo gaadi sach me chalti hai). Dukaan ya Phone > My vehicles se. Model maangne par hi load (`need()` main.js).
  - **Garage:** Phone > My vehicles > Paint and wheels: 14 rang, 4 finish, 12 tarah ke pahiye, 8 pahiye ke rang; save me rehta hai. Bike aur scooter par sirf rang.
  - Test: `tools/races.cjs follow` 5/5, `tools/garage.cjs` 13/13 (47 gaadiyan stage par, khareedna, rang, save, wapas bulana), pul: agni, dhoom, bus, decker, hyper, delivery, raftar, bhim x 6 pul theek, `fleet.cjs` 41/41, phone, touch, life, keep, parked, solid, walls, voices theek; traffic 4 jagah 0 takraav; race me 270 draw call / 855k triangle (Medium). Asli phone ka fps nahi naapa.
  - Galti jo mili: gaadi par `c.rim` naam railing ke function (`s.rim`, physics.js) se takraata tha, ab `c.rims`.

## Naye pul: 5 design, bina jhatke ki sadak (26 Dec 2026)
- **User ki maang:** saare purane pul hatao, 5 photo jaise naye banao (photo sirf style ke liye, repo me nahi), gaadi na hile, na dhanse, na ude, na gire; ramp sadak se bina gap / step jude; ek hi lagataar sadak aur thos railing; paani me aur kuch nahi; 45+ fps; car, bike, cycle, scooter, bus se dono taraf, dheere aur poori speed par test.
- **Kaun sa pul kaun sa design:** Motia = narangi-laal cantilever truss (raat me neeche se garam floodlight). Jyoti = 871 m lamba, halka mud-ta viaduct, 7 safed khambe, safed cable, neeche dhundh. Rangoli = 3 tirchhi safed mehraab, sadak do hisso me bant-ti hai aur beech me rangoli bani hai. Udaan = ek muda hua safed khamba, 40 peeli cable. Sunehri = laal suspension, do oonche tower. Map me 6 pul hain, isliye Nilam par bhi suspension hai (chhota, neeli-safed batti).
- **Gaadi kyon hilti thi (asli wajah):** `settle` gaadi ko dhalaan se peeche rakhta tha (dheere 5, tez 30 cm sadak ke andar ya hawa me), aur isi fark ko gaddha samajh kar camera hilata tha; tez gaadi dhalaan par ud jaati thi; tirchhe pul par auto-seedha gaadi ko 90 degree ki taraf kheenchta tha. Ab `src/physics.js` `follow()`: gaadi seedhe sadak par, sirf asli step naram hota hai.
- **`src/span.js` (naya, dil yahi hai):** har pul sirf numbers me. `FORM` = oonchai, dhalaan, mod. `h(s)` oonchai, `c(s)` mod, `edge(s)` railing, `inner(s)` beech ki patti, `lane(s)`, `at(s,t)`, `along(x,y)`. `lay()` physics me ek lagataar sadak + railing (ek hi curve, tukdon ke jod nahi) + ramp daalta hai. Pahiye, tasveer, traffic, police, naksha, boat sab isi se poochhte hain, isliye jo dikhta hai wahi thos hai.
- **`src/spans.js` (naya):** dikhne wala hissa: `road`, `sides`, `lamps`, phir `truss` / `viaduct` / `arches` / `pylon` / `suspension`. `src/coast.js` `aim()` = haath chhodne par gaadi pul ke mod ke saath chalti hai aur railing se door rehti hai; `guide()` = police aur racer.
- Purane pul ka code `bayview.js` aur `places.js` se poora hata diya. Ramp ke paas ke ped, lamp, saaman `land.js` `gatePlan` hataata hai. Naav ke raaste `tools/boats.mjs` (`GAPS` = har pul me khula hissa) se dobara bane. "Bridge dash" aur "Harbour sprint" race ke point theek.
- `src/build.js` `bar()` ki sateh andar ki taraf dekhti hai (poore game me, purani baat); pul `out = 1` se sahi banate hain.
- **Test:** `node tools/bridges.cjs [pul] [gaadi] [lane,edge,zig,free]` = 6 pul x 6 gaadi (sedan, shola, moto, scooter, cycle, bus) x dono taraf x dheere / poori speed x 4 tareeke (apni lane, railing se ragad kar, lehraate hue, bina steering) = **576 drives: sab paar pahunchi; 0 dhansi, 0 udi, 0 giri, 0 railing ke paar.** Sirf 133-181 km/h par railing se ragadne par ek jhatka aur 0-11 % kharoch (5 drives me), jo sahi hai.
- Traffic: 6 pulon par sab chalta raha, sab bilkul sadak par. `water.cjs`: paani me 0 cheez. Aur theek: traffic (0 takraav), soak (walk, ride, sedan, bus, shola, van), uturn, turning, touch, phone, life, metro, keep, doors, feet, world, lots, people.
- **Police pul par (`src/law.js`):** pehle pul ke bagal ki railing se atakti thi, aur pul 3 m se oonchi hote hi laut jaati thi. Ab ghoom kar pul ke sire se aati hai, lane me peecha karti hai, ek doosre ke peeche (`o.d < d`), bagal me ragadti nahi. `up()` = kaun sach me pul ke upar hai, neeche naav me nahi.
- **Speed (software renderer, purana/naya, medium, raat):** Jyoti ke beech 282 > 164 ms; baaki pul dekhte waqt 9-19 % zyada; pul se door barabar. CPU ka kaam barabar. Asli phone par fps abhi naapna baaki.
- `src/pets.js`: kutte ki rassi ab door bheje gaye maalik tak lambi lakeer nahi banati (6 m se zyada par nahi dikhti).
- **Pehle se, nahi chheda:** Sunehri beach par (-650, 855) sadak ka chhota trikon ret par; car se khadi bike dhakelne par 1-3 frame halka overlap (purani game me bhi utna hi).
- `tools/lots.cjs` mat chalana jab tak parking badalni na ho: wo `src/lots.js` dobara likh deta hai.
- **Wapas jaane ke liye:** commit `d84a44a` (pul badalne se pehle ka poora game). Alag backup tag GitHub ne lene se mana kiya, isliye commit hi backup hai.

## Sab insaan naye (25 Dec 2026)
> Is hisse ke log, kapde aur unke tool hata diye gaye (30 Dec 2026): ab "Sab log Microsoft Rocketbox ke" dekho.
- **User ki maang:** player: jawan ladka, wavy brown hair, beige sweatshirt, navy jogger, safed sneakers (apna chehra, photo wale ki copy nahi); industrial area me mazdoor (peela helmet, orange vest, navy suit, kaale boots); baaki jagah aam log; alag umar, rang, baal, body, kapde; toota sharir (gardan gayab) theek; asli chalna, khada hona, baat, kaam; 45+ fps.
- **Player:** `tools/hero2.py` > `assets/man.bin/.json/.webp`. `src/hero.js`, `src/moves.js` (khade haath dheele). Pehle nazar (first person) me nange haath aur beige aasteen: `src/bike.js`; dukaan ke kapde ka rang aasteen par bhi (`src/game.js` `dress`).
- **Baaki 33 log:** kaun kaun hai `tools/crowdcfg.py`; kapde `tools/wardrobe.py`; sharir `tools/folk.py`. Banane ka tareeka: `SCRATCH=dir python tools/crowd.py [number]` > `tools/crowdpack.py` > `sh tools/sizes.sh` > `node tools/people.cjs` (0 broken aana chahiye). Movement: `tools/clips.py` (CMU mocap). MakeHuman packs git me nahi hain (README > Credits me naam).
- **`src/folk.js`:** 3 level (paas ~5,500, beech 2,300, door 460 triangle), sab instancing se. Kind 8-14 mazdoor (`WORK`), 15-16 police (`COPS`). `src/people.js` jagah aur kaam baant-ta hai (industrial me 90 % mazdoor, baaki jagah 3.5 %), auzaar haath me. `idleOf`: kind 29 kamar par haath nahi rakhta (jacket ka kandha khulta hai).
- **Kapde aar-paar na dikhe:** har point ke saath "neeche hai" nishaan, shader use thoda peeche rakhta hai; aur `settle()` andar wali parat sikodta hai. `crowdpack.py`: `reread` halke model ka rang asli jagah se leta hai, `spread` tasveer ke khaali hisse bharta hai (seam par safed na dikhe), `legs` taang ka rang haath jaisa.
- **Kamar aur pair ke chhed band:** `folk.py` `longer` chhoti tuck shirt ko neeche badhata hai, belt (`strap`) ab kapda nahi kaat-ti; khule jooton (ballet flats) wali kind me `open=('feet',)` zaroori hai, warna joota khaali dikhta hai; `crowdpack.py` zameen ke paas chamdi ko peeche nahi rakhta (warna ghaas joote me se dikhti thi); `src/folk.js` `soles` joote ke kinare zameen me nahi jaane deta. `tools/people.cjs` gardan, sir, haath, pair aur kamar sab dekhta hai.
- **Aankhein:** helmet / cap ka kinara palak ko "chhupa hua" mat gine (`folk.py` `assemble`, `crowdpack.py` `eyt`), warna aankh ke neeche laal-kaale dhabbe aate hain. `crowd.py` `lids` palak ke peeche ka gaddha hataata hai aur kinara bachata hai; `sockets` bacha hua laal rang chamdi jaisa karta hai.
- Purane `ped0-7.webp`, `peds.gltf.json` hata diye. (26 Dec: yeh hissa purana hai, upar "Saare kirdaar naye" dekho.)

## Gaadiyon ka sheesha, cracks, darwaze, interior (25 Dec 2026) – HO GAYA
- **User ki maang:** har gaadi (traffic bhi) ka sheesha saaf aur halka tinted, andar ka interior aur driver bahar se dikhe, din-raat; takkar par sheeshe me asli jaise cracks, zor ki takkar par faile, garage theek kare; "Drive"/"Exit" par darwaza khule, player baithe/utre; khaali khol kabhi na dikhe. Gaadiyon ki shape, rang aur premium interior nahi badle.
- **`src/glass.js` (naya):** `glassMaterial` (sab ka sheesha), `strike` / `stars` / `CRACK` (cracks: gaadi me zyada se zyada 4, `D.hits`), `ROOM` (door ki gaadi me shader se bana andar ka nazara), `DOORV` + `pack` (aam gaadi ka darwaza shader me ghoomta hai). `forceSinglePass` mat hatana: uske bina andar se sheesha safed dhundla hota hai.
- **`src/inside.js` (naya):** `furnish()` gaadi ke khol se darwaze kaat-ta hai, sheesha alag karta hai aur seat, steering, darwaze ka andar wala hissa jodta hai; `KITS` = darwaze ki lakeerein; `big()` = bus / truck / fire truck; `sitter()` = baitha hua driver. Sheeshe ke triangle `assets/cars.json` me `gl`/`gf`: **`tools/drive.py` ke baad `tools/carglass.py` chalana zaroori.**
- **`src/enter.js`:** ab sab gaadiyon ke liye (`c.cab` = naap). Bus, truck, fire truck me seedhi chadhna (`ascend`, `D.lift`, `D.steps`). Bus ka driver darwaza sirf baayin taraf. Dono taraf jagah na ho to "No room to open the door here"; utarte waqt aisa ho to player gaadi ke peeche khada milta hai.
- **Tests:** `tools/doors.cjs [gaadi] [open,wall,car]` 17 gaadiyan x 2 taraf x 3 haalat: jhatka 0, deewar / gaadi ke aar-paar 0. soak (sedan, bus, van, truck, shola), touch, phone, keep, parked, traffic, water, walls, solid theek.
- **Naap (software, naya/purana):** triangle +6 se +20 %, draw call +2 se +5, frame Low 0–4 %, Medium 4–9 %, High 5–13 % zyada. Asli phone par fps abhi naapna baaki.
- Pehle se: taxi ke baayin taraf "CITY CAB" ulta likha hai, ambulance ka naam khidki se kat-ta hai. Nahi chhua.
- Cycle bhi 13 m ki gali me mud jaati hai (grip 6.4, `src/bike.js`). **Wapas jaane ke liye:** commit `6867652`.

## Mudna (steering) tez, aur "Turning" slider (25 Dec 2026) – HO GAYA
- **User ki maang:** gaadiyan mudti hi nahi thi; sab ki steering tez, dheere me tang mod, tez speed par sthir; Settings me "Turning" slider (Low se Very high), turant asar, yaad rahe; default pehle se tez.
- **`src/turn.js` (naya):** `curve(speed, tight, grip)` = us speed par sabse tang mod, `steer()` = button ka asar kitni jaldi, `lock()` = pahiya kitna ghoomta hai (bus/truck .86, van .78, car .68 rad), `tilt()` = do-pahiya ka jhukna. Cycle, bike, scooter, car, van, bus sab isi se. `turning.k` = slider (`S.turn`, .4 se 2, default 1; purana ehsaas ~.45). Traffic, police, helicopter, boat par asar nahi.
- **Naap, aadhe chakkar ki chaudai pehle > ab:** car 30 km/h 18 > 8 m, 50 km/h 51 > 23 m, 120 km/h 293 > 195 m; cycle 20 km/h 17 > 6 m; scooter 50 km/h 50 > 22 m; van 50 km/h 69 > 31 m; bus 20 km/h 16.5 > 9.7 m.
- **Tests:** `tools/uturn.cjs circle|road`, `tools/turning.cjs slider|old`; soak, touch theek. Bus dono taraf khadi gaadiyon wali sadak par ek baar me U-turn nahi leti (10.4 m lambi), chauraha chahiye.
- **Wapas jaane ke liye:** commit `eadc308`.

## Khadi gaadiyan, cycle, din-raat, barf (25 Dec 2026) – HO GAYA
- **User ki maang (9 baatein):** cycle saath na aaye, wahi rahe jahan chhodi; spawn wala group (3 bike, scooter, car) hatao; gaadiyan poore map par parking lot aur sadak kinare, kabhi lane / footpath / deewar / paani me nahi; bahut zyada (normal car sabse zyada, bike, scooter, cycle, taxi, van, bus); 7 detail wali cars zyada tar airport par; oonchi imaraton ke paas zyada scooter; sab chalne layak, sirf paas wali load; ek din-raat = 30 asli minute; barf bilkul nahi.
- **`src/lots.js`** (123 parking lot, data) `tools/lots.cjs` se bana (map badle to dobara chalao). **`src/parking.js`**: `clearing(P)` ghaas/ped/lamp hataata hai, `settle(P)` gaadiyan rakhta hai > `P.cars`, `P.bikes`, `P.cycles`, `P.parks`. `CAR` / `W` = kis kism ki kitni, `quiet` = sadak kinara kitna bhara, `high()` = oonchi imarat (60 m+), `luxe()` = 7 detail wali cars (30 airport par, 8 baaki jagah). `city.js` lot ka asphalt aur lines banata hai (`M.lot`), `map.js` naksha par.
- **Ginti:** lagbhag 8,800 car/van/bus/truck, 3,600 bike aur scooter, 1,300 cycle (pehle 6,700 car, 20 ke aas-paas bike, 1 cycle).
- **Lag na ho:** `cars.hood`, `motos.near`, `cycles.near` = sirf paas wali gaadiyan har frame dekhi jaati hain (15-20 m chalne par list nayi). Bike, scooter, cycle ki door ki halki shape `assets/bikefar.json` (`tools/bikefar.cjs`). 25-30 m ke bahar takraav band.
- **`src/cycles.js`:** ek hi asli cycle (`bike.js`) hai, baaki tasveer (instances). Kisi par baitho to `take()` dono ki jagah badal deta hai, isliye har cycle wahi rehti hai jahan chhodi. `main.js go()` ab cycle ko nahi hilata. Jagah save hoti hai (`s.bike`). Nayi game me cycle shuru ki gali me 44 m aage baayein.
- **`walk.js squeeze()`:** kataar me khadi do-pahiya par peeche se jaakar baithta hai.
- **Shuru ki gali:** hatayi 2 cars ki pakki parchhai `lm_sun.webp` / `lm_amb.webp` se mitayi.
- **Din-raat `sky.js`:** `LONG = 1800` second (din ~13.5 min, sunset aur raat ~16.5 min). **Barf:** `WEATHER`, shader, `uSnow`, sab hata diya; purane save me barf ho to saaf mausam.
- **Naap (yahan, asli phone par NAHI):** CPU 4x dheema, sadak, median ms/frame pehle > ab: High 30.8 > 33.2, Medium 26.3 > 22.5, Low 27.2 > 23.5. Triangle (street, Low): 516k > 473k; draw call 296 > 269.
- **Tests:** naye `tools/parked.cjs place` (12,000+ gaadi, 0 galat jagah), `tools/parked.cjs use N seed` (102 gaadiyan chala kar dekhi, sab chali), `tools/keep.cjs` (cycle, 30 minute, barf). Purane: water 0 (things, life, alarm), traffic 0 takkar, heli2 59/59, soak 0, walls camera 0, touch, phone, bay, world theek.
- **Wapas jaane ke liye:** git tag `backup-before-parked-vehicles` (commit `47bdafd`), artifact version `1798190106-5eb8` (ab live: `1798193470-8d80`).

## Lag aur raat ki imaratein (25 Dec 2026) – HO GAYA
- **User ki maang:** (1) lag: asli wajah dhoondho, Low / Medium / High graphics auto-detect ke saath, phone par 45+ fps. (2) Raat me imaratein ek jaisi aur bindiyon wali thi: asli landmark jaise alag shape, crown, roshni; khidkiyan manzil aur kamron ke hisaab se. Asli logo nahi. Reference photo repo me nahi.
- **Lag ki wajah:** texture memory 620 MB, 400+ draw call, har frame khadi cheezon ka data dobara bhejna, imarat ka ek jhatke me banna, aasman sabke neeche poora draw hona.
- **`src/quality.js`:** `TIERS` low/med/high (picture size, msaa, shadow, bloom, log (people), gaadiyan, door-paas), shader me `QL` 0/1/2 (`rich(material)`), `guess()` = chip ka naam se level (phone par auto me High kabhi nahi, Low ya Medium), `Keeper` = 47 fps se kam par pehle chhoti picture, phir agla level, 56+ par wapas badi picture. Setting: Settings me sabse upar "Graphics" (save hoti hai).
- **`src/squeeze.js`:** phone par texture graphics chip par hi ETC2 me pack (`&pack=1` / `0` se zabardasti). 620 MB > Medium 195, Low 163.
- **Baaki:** `pools.js` sirf badla hua data bhejta hai; door ke log har 2-3 frame me hilte hain; `houses.js work()` imarat ko kai frame me banata hai; `arch.js geo2` door ki halki list (`g.keep = 1` = yeh tukda door se bhi rahe, mast/spire par zaroori); `glow.js` Low/Medium par door ki battiyan kam; aasman aur samundar aakhir me.
- **`src/towers.js`:** 20 kism ke tower (`t_sun`, `t_clock`, `t_braced` ...). `crowns()` 58 m se oonchi imaraton ko baant-ta hai, padosi alag. Khidki `arch.js lits()`. `solid()` / `slope()` = gol, tikone, tirchhe tower ka thos hissa pattiyon me.
- **Naap (yahan software renderer, asli phone par NAHI naapa):** CPU 4x dheema, sadak par, median ms/frame: pehle 36.1, ab High 36.5 / Medium 27.0 / Low 25.8. Frame ka drawing kaam (street): pehle 1318k triangle / 460 call; ab High 1176k / 409, Medium 963k / 388, Low 515k / 296. Poora frame avenue: 347 ms > 231 Medium > 145 Low.
- **Tests:** water 0 (things, life, alarm); heli2 chhat 59/59; walls camera 0, body 2 (pehle bhi 2); solid city dikhe-par-thos-nahi 0.07% (pehle 0.00), adrishya 0.88% (pehle 0.21, zyada tar chhat ke kinare); traffic 0 takkar; bay, world, phone, touch, soak theek. `walls.cjs` ab aasman chhupa kar dekhta hai.
- **Wapas jaane ke liye:** git tag `backup-before-lag-and-night-fix` (commit `8a3b2c5`), artifact version `1798172186-6f0e` (ab live: `1798190106-5eb8`).

## Port, dock aur factory, poora ilaka (25 Dec 2026) – HO GAYA
- **User ki maang:** sirf bay, port, factory sudhaaro (naksha wahi, 45+ fps, asli logo nahi). Pehle ek dock section dikhaya, OK mila, phir baaki sab banaya. Reference photo repo me kabhi nahi.
- **Files:** `yard.js` = kya kahan: `SHIPS` (2 quay par, 1 langar par), `HOME` (crane), `LOOPS` (truck ke 2 chakkar), `FENCE`, `PARK` (trailer), `LOTS` (10 factory plot: tank, pipe, lattice, chimney, gas ke gole, silo, flare, workshop), `DOCKING` (godaam ke darwaze). `portkit.js` = shapes; `portmat.js` = material; `port.js` = sab jodta aur chalata hai. Texture `assets/port/` (270 KB) `tools/port_tex.py` se. Naya plot = `LOTS` me ek line.
- **Chalta kya hai:** 5 crane ship se dabba utha kar truck par, aur bhare truck se ship par (6thi ki baanh upar); 12 truck, 2 stacker, 6 forklift; 3 ship, 4 tug, 3 yacht hilte hain, rassi saath me; flare ki aag, dhuan. Crane khisakne par collider `World.drop` se badalte hain. RTG (yard crane) khade rehte hain.
- **Purana hataya:** `bayview.js` ke purane dabbe, crane, ship, tank. Docks ki badi yacht paas se nayi `motorYacht`.
- **Bhaar kaise kam:** `Port.patches()` = jagah ke tukde, har tukda sirf paas aane par detail me; factory plot 220 m (plant 380 m) ke baad halke roop me.
- **Jaanch:** 20 minute ka crane/truck test 0 takkar; `water.cjs` things/life/alarm 0; `solid.cjs` port+factory: dikhe-par-thos-nahi 0; `traffic.cjs 15 port` 0 takkar; `walls.cjs 0 1 60 all` camera 0, body 1 (60 jagah me, pehle bhi 1); `bay.cjs`, `world.cjs` chale. `solid.cjs` ke `crane/RTG ki baanh` wale "invisible" theek hain (upar se patli jaali).
- **Bhaar** (port ke 10 nazaare, pehle > ab): 0.53-1.46 M > 0.62-1.71 M triangle, 128-441 > 175-508 call; raat me sabse zyada 1.84 M / 549. Business Bay (sabse bhaari jagah) 1.98 M / 503, wahi. Asli phone par fps nahi naapa.
- **Wapas jaane ke liye:** commit `3367fe6` (sirf ek section) ya `3de5580` (port se pehle), artifact version `1798141984-c4e2` (ab live: `1798172186-6f0e`).

## Asli American imaratein, poora sheher (24 Dec 2026) – HO GAYA
- User ki maang: lotus, dome aur ajeeb sajawat hatao; sheher New York / Miami / Chicago jaisa. Chhat par sirf paani ki tanki, AC, antenna, helipad, parapet. Naksha nahi badla. 8 sample par OK mila, phir poore map par lagaya.
- **Design:** `src/models.js` (glass, deco, grid, brown, flats, miami, resort, ware) aur `src/types.js` (`slab` ke 6 roop, `villa` ke 4 roop, sabke door wale halke roop `LITE`). Har design `fn(g, b, l)`: l 0 = door, 1 = paas; `.vol(b)` = dabbe `[x0, y0, x1, y1, neeche, munder ki choti, chalne wali chhat]`; `.signs(b)` = naam.
- **Kaunsi imarat kahan:** `src/dress.js` (`dress(P)` plan() ke baad): dweep ke hisaab se model, rang, khidki. Paas-door badalna `src/houses.js` (door wale 230 m ke tile me jude). Material `src/arch.js` (`K.SHOP` = dukaan ke andar ka nazara).
- **Hataya:** crown, skin, rangeen nokdaar chhatein, dome, lantern, Harbour Eye ki pattiyan aur ring, lighthouse ki flame. Harbour Eye ab seedha concrete observation tower, lighthouse safed-laal.
- **Purane dhaanche par (19):** naam wali khaas jagah, tirchi (flatiron) imarat, helipad wali. **Nahi chheda:** Rangoli Wheel, Jyoti Bridge, stadium, airport, Lantern Pier. `src/city.js` me dome / lantern ka purana code pada hai par koi imarat use nahi karti.
- **Tests:** water 0; heli2 chhat 59/59; solid: city me dikhe-par-thos-nahi 0.01%, port 0; walls camera 0; traffic 0 takkar; phone, bay, world theek.
- **Bhaar** (pehle > ab, triangles / draw calls): avenue 1.77 M / 581 > 1.81 M / 602; downtown 1.42 M / 276 > 1.54 M / 312; Business Bay 1.84 M / 457 > 1.97 M / 497; beach 1.03 M / 254 > 1.09 M / 275. Chalte waqt sabse lamba jhatka 109 ms > 29 ms. Asli phone par fps nahi naapa.
- **Wapas jaane ke liye:** commit `8f49797`, artifact version `1798133837-6284` (ab live: `1798141984-c4e2`). Reference photo repo me nahi hain.

## Paani par kuch nahi: ek zameen-naksha (24 Dec 2026) – HO GAYA
- **Asli wajah:** `src/bayview.js` ka `coast()` 2.5-3.5 km door 900 khaali dabbe aur 3400 battiyan seedha scene me daalta tha, plan ki list ke bahar. Purane tests sirf plan dekhte the, isliye har baar bach gaya. Doosri: 83 tairti battiyan (block ke chaukor kinare se).
- **Niyam `src/land.js`:** sab spawner isi se poochhte hain. `may(x, y, kind)`, `gatePlan` (plan() ka aakhri kaam), `gate` (list), `dry`/`dryAt` (put/stamp in places, bayview, metro), `solid` (World.guard), `ashore` (gaadi, bike, log, janwar). Paani ke upar wali cheez ko `userData.sea` = bridge, pier, boat, air, glow ya light likhna zaroori. Nayi plan list ko `LISTS`/`BAY` me naam do, warna test fail.
- **Test:** `node tools/water.cjs [things life alarm]` (port 8123 par server): poora scene paas-door, copies, deewarein, sadak, battiyan, minimap, chalta game. 0 hona chahiye, warna exit 1. `alarm` jaan-boojh kar paani me dabba daalta hai.
- **Badla:** buoys hataye; crane ki baanh upar mudi; pier ke 3 dukaan aur chhota jhoola beach par (-1149, 658); lighthouse 18 m andar (158, -1546); mission `s4` ke crate chhoti naav me; paani me imarat ki parchhai door par khidki ke dhabbe nahi banati.
- **Purani baat, ab bhi hai:** `life.cjs` ka aakhri step (kutta saath aata hai) 10.9 m par atakta hai; `e2e3c12` me bhi wahi.
- **Wapas jaane ke liye:** commit `e2e3c12`, artifact version `1798117235-f8eb`.

## ABHI KI HAALAT (sabse pehle yeh padho)

**Branch:** `claude/eager-ride-026df3` (sirf isi par push; pehle ka kaam `claude/keen-ptolemy-cjha1q` par tha, woh sab isme hai; pull request tabhi jab user kahe). Cars se pehle ka backup: commit `1980fc8`.

**Cars (ho gaya).** User ne 7 apni design ki, bahut detail wali gaadiyan maangi hain. Niyam: pehle EK gaadi poori, 3 photo dikhao (bahar, darwaza khula, andar), user ke OK ke baad hi baaki 6. **Shola ki OK mil gayi, baaki 6 bhi ban kar game me hain.** Ab user ki raay ka intezaar.

**Naya kaam (23 Dec 2026): khaadi aur sunset – HO GAYA, user ko 3 sunset me se ek chunna hai** (1 Violet harbour = abhi default, 2 Golden rose, 3 Ember blue). Isse pehle ka backup: commit `b149435` aur artifact version `1798042050-626b`.
- **Data `src/bay.js`** (jagah, sadkein, pul, dock, tower ki list), **shapes aur roshni `src/bayview.js`**: Nilam Container Port, Sindoor Point (~75 tower), Motia Marina, Rangoli Wheel, Diya Lighthouse, Harbour Eye (118 m, lift aur photo deck), Sanjh Terrace (chhat, lift). Sab hamare apne design. Pul ab `src/span.js` aur `src/spans.js` me hain.
- **Sunset ke rang `src/sky.js` > `DUSKS`** (5 rang neeche se upar, dhundh, badal). Setting `S.dusk` 0/1/2: phone > Settings > "Sunset sky". 18:20 se 20:00 tak ghadi 0.4 speed par chalti hai, isliye poora din lagbhag 1 minute lamba.
- **Roshni:** `dots` = hazaaron chhoti lights ek draw call me; `runs` = paani par lambi parchhaiyan ek draw call me; `litMat` = jo khud chamakta hai; `flood` = floodlight wali cheezein.
- Door ka nakli kinara (`coast()`) 24 Dec ko poora HATA diya. Hawa ke plane aur helicopter se takraav nahi hota.
- Boats `src/harbour.js`, raaste `src/routes.js` (f ferry, b barge, t tug, y yacht, m motor boat).
- **Tests:** `tools/bay.cjs [folder]` (sadak, pul, dock, lift, photo, boat), neeche naye map wale.
- Bhaar (triangles / draw calls): shuru ki gali 1.58 M / 462 (pehle 1.56 M / 450); khaadi ki taraf 0.64 M / 254 (pehle 0.35 M / 128); sheher upar se 1.39 M / 303 (pehle 1.37 M / 287). Asli phone par fps abhi nahi naapa.

**6 dweep wala naya map (24 Dec 2026) – HO GAYA.** User ki drawing aur unke OK kiye hue plan (`design/islands/map.jpg`) ke hisaab se. Isse pehle ka backup: commit `6a29882`, artifact version `1798046725-1eae`.
- **Dweep:** 1 Sunehri Beach (ret, ghar, palm, Lantern Pier), 2 Airport, 3 Kesar City (purana downtown apni jagah), 4 Nilam Port + business tower + stadium + market, 5 Rangoli Park (jhoola, jheel), 6 Motia Marina + Diya Lighthouse. **6 pul:** Sunehri, Udaan, Jyoti, Rangoli, Motia, Nilam. Metro: 11 station, Beach > City > Airport > City > Port.
- **Data kaise banta hai:** `design/islands/newmap.json` > `tools/isles.py` (shapely chahiye) > `src/isles.js` (kinare, sadak, block, plot, ghaas). `src/coast.js` = zameen/paani, kinare se doori, pul, dock, pier, `Frame` (tirchi cheez ko plan par rakhna). `src/bay.js` = kis dweep par kya khada hai. `src/bayview.js`, `src/places.js` = shapes. `src/ways.js` = traffic ki lane (modh wali sadak bhi). `tools/boats.mjs` > `src/routes.js` = naavon ke raaste.
- Purani saved game chalti hai: paisa, kahani, gaadiyan rehti hain; jagah shuru wali gali, aur race r2-r4 ke best time saaf (raaste badle) – `load()` in `src/game.js`, `map: 6`.
- **Tests (24 Dec, sab theek):** `bay.cjs` (6 pul dono taraf gaadi se, 9 dock, 2 lift, 6 speedboat, 16 naav 4 minute), `traffic.cjs` 15 jagah (0 takkar), `solid.cjs 3 x0,x1,y0,y1`, `walls.cjs 0 2 100 all`, `heli2.cjs`, `phone.cjs`, `life.cjs`, `soak.cjs`, `world.cjs`, metro ke 7 safar, 2 race rivals ke saath poori. Imarat paani me: 0.
- **Bhaar** (13 random chaurahe, triangles / draw calls): beech ka 0.66 M / 264 (pehle 0.58 M / 233), sabse bhaari 1.13 M / 412 (pehle 1.27 M / 428). Load utna hi. Asli phone par fps abhi nahi naapa.
- Jaan-boojh kar: port ke ghaat par railing nahi (crane). Dweepon ke bahar har taraf khaali samundar hai.
- Khula sawaal: 3 sunset me se default kaunsa (abhi 1).

### User ki pasand
- Har design apna (original): koi asli brand, naam, logo, number plate ya kisi game ki nakal nahi. User ki photos sirf style ke liye; repo me nahi daalni.
- Phone par 45+ fps. (User ka phone ~80 fps deta tha, cars se pehle.)
- Jawab chhoti, aasan Hinglish me.
- Jo maanga hai sirf wahi badlo, jo chal raha hai woh na toote. Kuch bhaari ho ya chhoot jaaye to saaf batao, chupchaap chhota mat karo.
- Badi cheez ka pehle ek namoona dikhao, OK ke baad baaki. Screenshot se test, phir link update.
- Free CC0 / CC-BY model theek hon to lo aur credit do, warna Blender me banao.
- Parlour ki website ki files ko mat chhedo.

### Ho gaya
- Poora open-world game (Part 1-8), mausam/din-raat, imaratein, paani, helicopter, 3 motorbikes, raat ki roshni: neeche ke hisson me.
- **Gaadi 1 "SHOLA RS"** (silver-grey wide-body retro coupe) game me chalti hai:
  - chal kar darwaze tak jaana, kholna, baithna, band karna, aur Exit par ulta; tang jagah par doosri taraf se ya "No room to open the door here";
  - 3D cabin: seats, dashboard, ghoomta steering, chalta speedometer, chhota map, 3 sheeshe, steering par haath;
  - C / camera button se andar-bahar, andar swipe se dekhna;
  - Gas, Brake/reverse, steering, headlights (H), indicators (Z / X), Horn; sheesha, paint ki chamak, pahiye, suspension, dents aur toota sheesha;
  - start wali gali me khadi hai, sheher me kuch parked, aur showroom me 3800 ki.

- **Gaadi 2-7** (sab apna design, har ek ka apna cabin, meter, map, sheeshe, khulta darwaza, raat ki lights):

| No. | Naam | Kaisi | Showroom | 0-27 m/s |
|---|---|---|---|---|
| 2 | TOOFAN C | grey-green sport coupe, do khadi grille | 4600 | 4.7 s |
| 3 | PARBAT 7 | badi safed family SUV, 3 row | 4400 | 7.2 s |
| 4 | LEHAR S | curvy safed sports car, laal cabin | 6200 | 3.8 s |
| 5 | GARJAN 7 | muscle car, 4 gol lamp, do scoop, kaali patti | 5400 | 4.0 s |
| 6 | CHATTAN X4 | boxy off-road SUV, matte grey-brown | 4900 | 8.2 s |
| 7 | CHANDNI GT | silver grand tourer, lamba bonnet, bhoora cabin | 6800 | 4.1 s |

  Har ek sheher me 14-16 jagah parked bhi hai.
- **Load:** shuruaat me sirf Shola aati hai; baaki 6 (~23 MB) khel shuru hone ke baad ek-ek karke peeche se aati hain (`fetchCars` in `src/main.js`), kharidi hui pehle. Tab tak unki jagah aam sedan khadi rehti hai aur player ke 90 m se door hone par badalti hai (`settleIn` in `src/cars.js`).
- **Purana bug theek:** chali hui gaadi me dobara baithne par game use naav samajh kar atak sakta tha (`act()` me `target.k`), Shola me bhi tha.

### Baaki hai (isi kram me)
1. User se 6 nayi gaadiyon par raay lena.
2. Asli phone par fps: bahar aur andar (C) dono. Andar 45 se kam ho to sheeshe halke karo.

### Pata hui kamiyan (known bugs)
- Ek parked Chattan (-188, -294) me ek taraf se chadhna nahi hota ("Something is in the way"); doosri taraf se hota hai.
- Pehle ~10 s (dheeme net par zyada) nayi gaadiyon ki jagah aam sedan dikhti hai.
- **Andar ka view bhaari hai:** software test me frame ~700 ms, purani car ke andar ~460 ms (bahar se dono barabar, ~585). Kharcha zyada tar sheeshon ka hai (har teesre frame par bante hain, Lite me band). Asli phone par fps **nahi** naapa, isliye 45+ abhi pakka nahi.
- Darwaza test me haath/ghutne ki haddi 1-4 cm darwaze ke tal ko chhooti hai (khulte aur bahar se band karte waqt); photos me aar-paar nahi dikha.
- Ek baar (seed 7, purana test) parked car me 2.8 cm ghusi.
- `tools/walls.cjs`: 4 jagah khiladi kisi cheez ko chhuta hai (`body: 4`), 1 jagah camera deewar ke paas; pichhle commit me bhi itna hi tha.
- Dhoop-chhaon ke kinare par paint par halke dots kabhi dikh sakte hain.
- Awaazein (engine, darwaza, horn) kaan se nahi suni gayin.
- Player ka chehra aur baal: saamne ki saaf photo chahiye.

### Gaadi ka code
- `tools/car.py` (saanjha) + `tools/car_shola.py` -> `assets/shola.gltf.json` (1.1 lakh tris sab hisse milakar, 3.6 MB). Banana: `cd tools; python -W ignore car.py shola` (Python jisme `bpy` ho, ~8 s), phir `tools/sizes.sh`.
- `src/carlook.js`: `LOOKS`, `DRIVES` (chalane ka ehsaas), `CarLook` (paint, sheesha, halke model, dents), `Cockpit` (meter, map, sheeshe). `src/enter.js`: chadhna-utarna. Baaki jod `src/cars.js`, `src/main.js` me.
- Gaadi 2-7 `tools/car_kit.py` (saanjha: shell, chhat, darwaze, seats, cabin, pahiye, lamp) par bani hain; `car.py <naam>` se hi banti hain. Lamp ki roshni ki gehrai kit khud body se naapta hai.
- Nayi gaadi: `tools/car_<naam>.py`, `LOOKS` me naam, `DRIVES` me entry, `src/main.js` me load, `src/tasks.js` CARS me.
- Test: `node tools/soak.cjs shola 60 1`, `tools/walls.cjs`, `tools/traffic.cjs`, `tools/phone.cjs`. `tools/cartest/` me `tools/see.cjs` ke liye JS tukde hain: `helpers.js` pehle, phir `clearance.js` (darwaza aur sharir ki doori) ya `sides.js` (har taraf se chadhna).
- **Theek hua (`src/enter.js`):** (1) darwaze ke paas sarakte waqt jhukaav 18° -> 11° (aam chaal ~15°): `walkTo` ab pairon ko sharir ki raftaar batata hai, shuruaat narm. (2) `board()` ab chalne se pehle raasta jaanchta hai (aage se, peeche se, phir doosra darwaza) aur atakne par ~1 s me chhod deta hai; pehle apni hi khadi cycle se takra kar 17 s atakta tha.
- Lamba raasta (ghoom kar doosra darwaza, phir seat badalna) ~10.4 s leta hai, isliye `soak.cjs` me chadhne ki had 10 se 15 s ki.
- Hue tests: 103 parked Shola par 320/321 baar chadhna-utarna (1 baar cycle + tang jagah, 2.8 s me mana); soak seed 1, 2, 107 saaf; garage repair (14 -> 100), baarish/barf ki phisalan, paani me doobna, chadhte-utarte 6 stage par teleport, showroom se kharidna aur phone se bulana ok; traffic takkar 0, phone land+port ok, har taraf se chadhna-utarna ok.
- Gaadi 2-7 ke tests (software browser): `cartest/board.cjs` har kism ki sab parked gaadiyan, dono taraf: 1 chhod kar sab ok; `soak.cjs` 45-60 s har gaadi: deewar me ghusna 0, atakna 0; `cartest/drive.cjs` raftaar/brake; `cartest/later.cjs` peeche se load; `traffic.cjs` takkar 0; `phone.cjs` land + port ok. Pehle ke soak ke "miss" test ki apni cycle se the, ab test cycle hata deta hai.
- Free models: cabin aur khulte darwaze wala theek CC0/CC-BY model bina login nahi mila, isliye Blender me khud banaya. Credit dene layak koi bahar ka car model nahi laga.

## Bada upgrade: open-world action game

**Backup:** upgrade se pehle ka poora game commit `6d4e3a8` me hai (GitHub par). Wapas jaana ho: `git checkout 6d4e3a8 -- cycling-game`. Artifact link par bhi purana version history me hai.

**Tareeka:** ek-ek hissa banta hai, screenshot se test hota hai, commit aur push hota hai, phir link update hota hai.

### Mere apne ideas (pehle yahan likhe, phir banenge)

1. **Raasta dikhane wali line (GPS):** phone ke map par jagah chuno, minimap par sadkon se hoke raasta dikhe.
2. **Railing tod kar paani me girna:** tez gaadi railing tod sakti hai, gaadi doobti hai, player tair kar nikalta hai.
3. **Imarat ki chhat par helicopter utaarna.**
4. **Khoye hue 20 sunehre lattu (golden tops)** poore sheher me chhupe, har ek par paisa.
5. **Mausam ka asar:** baarish aur barf me gaadi zyada phisalti hai.
6. **Roz ka mausam apne aap badle.** (Settings se mausam aur time ke button user ke kehne par hata diye gaye.)
7. **Bheed ka dar:** ladai ya tez gaadi dekh kar log bhaagte hain.
8. **Chadhna aur koodna (vault):** kam oonchi deewar, railing ya gaadi ke upar se Jump dabakar nikal sakte ho; paani se jetty par bhi chadh sakte ho.
9. **Gawah (witness):** koi dekhega tabhi police ko phone jaata hai. Sunsaan jagah par police nahi aati.
10. **4 star par police ka helicopter,** jo upar se peecha karta hai. Chhat ya pul ke neeche chhupo.
11. **Samundar me sheher ki parchhai** bina doosri baar poora sheher banaye (phone par halka).
12. **Metro police se chhupne ki jagah:** zameen ke neeche police ko pata nahi chalta tum kahan ho.
13. **Trains asli time-table par chalti hain:** poori line par ek saath lagbhag 26 train, har station par har 45 second me ek. Board par sahi second dikhte hain. Aakhri station par train ghoom kar wapas aati hai.
14. **Phone se apni gaadi mangwana:** khareedi hui gaadi "Bring it here" dabane par paas ki sadak par aa jaati hai.
15. **Kapde pehen kar dekhna:** dukaan me rang chunte hi player par dikhta hai, paisa baad me.
16. **Gaadi se hi kaam shuru:** taxi, ambulance ya fire truck me baitho to "Job" button aata hai.
17. **Baat karte waqt camera dono ko dikhata hai,** aur kahani ke aakhir me samundar par aatishbaazi.
18. **Khane se taakat:** stall par khana khareedo, player haath me lekar khata hai aur health badhti hai.
19. **Gaane wale ko paisa do** to log taali bajate hain; unka gaana paas jaane par tez sunai deta hai (asli stereo).
20. **Kutte ko pyaar karo** to woh thodi der tumhare peeche chalta hai. Billi paas aane par bhaag jaati hai. Kabootar udte hain.
21. **Radio ke 4 station,** saare gaane game khud banata hai (koi copyright gaana nahi). Gaadi me apne aap chalta hai, paidal phone se.
22. **Photo mode me asli camera jaisa:** game rukta hai, camera ghumao, zoom, roshni aur rang badlo, photo phone ki gallery (game ke andar) me rahe.
23. **Baarish ki awaaz aur bijli ke baad garaj,** jitni door bijli utni der baad.

### Checklist

Nishaan: `[ ]` baaki, `[~]` kuch hua, `[x]` ho gaya aur test hua.

| # | Kaam | Haal |
|---|---|---|
| 1 | Din-raat, taare, chaand, jalti khidkiyan, lamp, headlight; din-raat apne aap | [x] |
| 1 | Baarish, kohra, barf | [x] |
| 1 | Asli samundar: lehrein, parchhai, kshitij tak | [x] |
| 2 | Bada sheher: Times Square jaisa chauraha, nadi, lamba pul, highway, port, beach, pier, railing, naav, panchhi | [x] |
| 2 | Police station, hospital, fire station, petrol pump, garage, showroom, bank, school, stadium, airport, parking, bazaar | [x] |
| 2 | Tukdon me loading (chunk), door ki cheezein halki | [x] |
| 3 | Motorbike, scooter, bus, truck, police car, ambulance, fire truck, naav, helicopter | [x] |
| 3 | Dent, toota kaanch aur light, girta bumper, dhuan; cycle mudna aur rider girna; garage repair | [x] |
| 4 | Tairna, baithna, mukka, laat, block, dodge | [x] |
| 4 | Log wapas ladte hain, health bar, khoon nahi | [x] |
| 4 | 1-5 star, police paidal aur gaadi me, chhupna; hospital aur police station par wapas | [x] |
| 5 | Metro: seedhi, gate, platform, board, announcement, train me baithna aur utarna | [x] |
| 6 | Paisa, missions (delivery, taxi, ambulance, aag bujhana, race, kahani), gaadi aur kapde khareedna | [x] |
| 6 | Phone (map, missions), menu, pause, settings, auto-save | [x] |
| 7 | Khane ke stall, bench, radio, photo mode, gaane wale, paaltu jaanwar | [x] |
| 8 | Poora test aur phone ke liye halka karna (asli phone ki FPS abhi nahi napi) | [~] |

### Buildings, raat, samundar - poora sheher (23 Dec 2026)

- **"Checkerboard" ki wajah:** (1) door ki tasveer me khidki ka mask dhundhla hota tha aur shader us par haan/na lagata tha; (2) raat me shader door ki khidkiyon ko 2-4-8 ke jhund me jodta tha aur sheeshe wali imaraton me 3-3 khidkiyan ek rang ki thi. Dono hata diye.
- **Ab:** `src/windows.js` = har style ki khidki ke asli naap (`WIN`). Shader (`city.js`, `strip()`) hisaab se nikaalta hai ki pixel me kitna sheesha hai: na blocks, na jhilmilahat. Paas me kamre (`ROOM`, arch.js), sheeshe wale tower me aasman/sheher ki parchhai (`cityMirror`).
- **Asli ubhaar** (`Relief`): chaukhat, sill, lintel, patti, AC, camera ke 50 m me, instanced, har 4 m par naya (~0.4 ms). Door ki imarat par bhi chhajja, belt, parapet, chhat ka kamra, mast.
- **Raat:** daftar floor ke hisaab se, ghar 2-3 khidki ke flat; `NIGHT` = chaand + sadak ki halki roshni deewar par; `City.warn` = laal hawai batti.
- **Samundar:** `FARLAND`/`farCity` (nadi paar ke jhoothe dibbe) hata diye. Uttar me paani me chhed tha (beach ki gehrai ka hisaab, sea.js), band. Zameen = teen tapu `P.lands`.
- Naya wall style jodo to `windows.js` me `W` aur `KIT` dono me line daalo.

### Helicopter ki takkar (23 Dec 2026)

- **Wajah:** ~9,000 ped/lamp/khambe, ~1,000 deewarein aur glass tower ke collider me height thi hi nahi (= aasman tak). Upar se helicopter ka gola 4.6 m chauda tha, aur phansne par code use wapas rakh kar speed 0 kar deta tha. Limit 300 m thi, tower 494 m ka hai.
- **Ab:** har collider ki asli oonchai (`h`, `lo/hi`, ya `top`); paidal ke liye `top` 3 m tak hamesha thos. `World.air/tip/lid` (physics.js) sirf udne wali cheezon ke liye. `HULL` (craft.js) = body + poonch + pankha, alag oonchai par. `Craft.touch/clear/hover`: takkar par sirf deewar ki taraf wali speed jaati hai. `CEIL` 900 m.
- `city.js`: `gear()` (chhat ka saamaan, tasveer aur collider ek hi list se), `high()` (glass spire 28 tukdon me, mast). Naya collider lagao to height zaroor do.
- **Jaanch:** `tools/heli.cjs` (seedhi udaanein), `tools/heli2.cjs` (tower, sadkein, chhat, deewar), `tools/solid.cjs` (jo dikhta hai vs jo thos hai, poora sheher), `tools/colliders.js` (debug boxes, game me nahi hai).

### Nayi buildings (sample block, 22 Dec 2026)

**Halat:** sirf EK block naya hai (x -218..-121, y 310..534: Lantern Lane + pathar ka tower) aur glass spire. Baaki sheher purana hai. **User ki "OK" ke baad hi** poore sheher par lagana hai, LOD ke saath, 30+ fps.

- `src/arch.js`: naksha banane ka kit (`Arch`: `wall`, `win`, `escape`, `roof`, `top`) aur ek hi shader: dhansi khidki ke peeche kamra (`roomAt`), sheeshe me aasman aur saamne ki imaratein (`cityMirror`), raat ki roshni. `K` = satah ki kism.
- `src/houses.js`: `STYLE` (15 tarah ke ghar), `shop()` (andar ka kamra asli shape me), `house()`, `tower()`, `spire()`, `Houses` (door 1 saada, 70 m ke andar poora).
- `src/lane.js`: block ka data. `src/light.js`: is block par sirf apne ghar parchhai daalte hain, warna dhoop kabhi nahi pahunchti.
- `tools/signs.py` -> `assets/city/signs.webp` (sab naam banaye hue hain).
- Naap: poora block paas se 5.5 lakh, door se 2.1 lakh triangle; gali me kul 10.7 lakh (purani gali 11.2 lakh). Ek cell banane me 30-75 ms, tower 146 ms: poore sheher se pehle ise tukdon me banana hai.
- Wapas jaana ho to: git tag `backup-before-buildings` (sirf is container me), commit `git log` me "Automatic 8 minute day".

### Din-raat aur mausam (22 Dec 2026 ka badlav)

- Sab `src/sky.js` me. Poora din = 30 asli minute (25 Dec se, pehle 8): `pace()` 5:12 se 17:36 tak ~13.5 minute (sunrise ke saath), baaki sunset aur raat.
- Chaand ki apni disha hai (`uMoonD`): `RISE` 18:12 par poorab se, dakshin se hokar, `SET` 6:06 par pashchim me. Sirf ghane badal use chhupate hain (`cover` .80 se .95).
- Mausam: `Sky.next()` agla mausam aur kitni der chunta hai (saaf sabse zyada, phir badal, baarish, kohra; barf 25 Dec ko hata di). Pehle badal aate hain, phir baarish.
- Test ke liye `game.S.cycle = false` ghadi aur mausam rokta hai, `game.S.hour` aur `game.S.weather` set kar sakte ho. Yeh menu me nahi hain.

### Part 2 kahan hai (code)

- `src/far.js`: naye ilaakon ka data (East bank, airport, pul, beach, khaas imaratein). `src/places.js`: unki shakal (pul, pier, port, stadium, airport, boards). `src/harbour.js`: ferry, naav, gull, kabootar. `src/cells.js`: chunk loading. `src/build.js`: modelling ke chhote auzaar.
- `src/physics.js` ab oonchai samajhta hai: pul ke upar aur neeche alag, chhat par khade ho sakte ho. Metro bhi isi par banegi.
- Test: `node tools/world.cjs` (dono pul gaadi se, pier, jetty, beach paidal).

### Part 3 kahan hai (code)

- `src/vehicles.js`: bus, truck, fire truck, motorbike, scooter, helicopter ki shakal aur unki painting. `src/moto.js`: motorbike aur scooter chalana. `src/craft.js`: naav aur helicopter. `src/fx.js`: dhuan, chingari, chheente, girte tukde, dent.
- `src/cars.js`: takkar, damage, dhakka, railing todna, paani me doobna, siren. Gaadi garage ke peele ghere me 1.8 second rukne par theek hoti hai.
- `src/walk.js`: `fall` aur `tumble` (girna aur uthna). `src/bike.js`: `bend` (mudi hui wheel).
- Naav: marina ki jetty (-430,-472). Helicopter: heliport (-577,424), hospital ki chhat, airport.
- Test: `tools/soak.cjs` me `bus` bhi chalta hai; `tools/traffic.cjs` lambi gaadiyon ko bhi naapta hai.

### Part 4 kahan hai (code)

- `src/fight.js`: player ke mukke, laat, block, dodge, health. `src/actors.js`: jo log apni marzi se chalte hain (ladna, bhaagna, girna, uthna, police ki vardi). `src/law.js`: jurm, gawah, star, police ki gaadi ka raasta, giraftari, helicopter.
- `src/walk.js`: `stroke` (tairna), `ledge`/`climb` (chadhna), `sit`/`seated` (baithna; bench aur metro dono ke liye), `ground` (oonchai se girna). `src/hero.js`: `swimTargets`.
- `src/people.js` aur `src/peds.js`: `take(p)` bheed ke ek insaan ko poora actor banata hai, `scare()` sab ko bhagata hai.
- `src/main.js`: `out()` aur `wake()` (hospital ya police station par wapas), `hud()` (health, star, sar ke upar bar), `steal()` (gaadi chheenna).
- Keys: J mukka, K laat, L block, I dodge, Space jump.

### Part 5 kahan hai (code)

- Metro 28 Dec ko poori nayi bani, upar "Metro poori nayi" dekho.
- `src/line.js`: 11 station, patri ka raasta, time-table (`when`). `stations(P)` sadak me seedhi ki jagah banata hai.
- Player train me ho to `me.cabin` bhara hota hai; tab physics ki jagah `Metro.inside()` chalta hai. Bahar `Metro.outside()` train ko thos rakhta hai.
- `src/main.js`: `under()` neeche jaate hi sheher ko draw karna band karta hai (layer 1).

### Part 6 kahan hai (code)

- `src/tasks.js`: sab kuch data me: kahani ke 6 adhyay (Mira, Mr. Bell, Dev, Asha, Rook aur khoya hua sunehra lamp), 10 kaam, gaadiyon aur kapdon ke daam, dukaanein, 20 sunehre lattu. Naya kaam jodna ho to yahin jodo.
- `src/game.js`: class `Game`: paisa, `start(task)`, har step ka `on_<naam>` aur `do_<naam>` (go, talk, have, fight, lose, crates, metro, race, fare, patient, fire, end), save/load (`localStorage`, key `kesar-bay-1`), roshni ke gol nishaan, lattu, gaadi mangwana (`bring`, `call`).
- `src/route.js`: sadkon par sabse chhota rasta (GPS), kinaare rukne ki jagah (`curb`), koi bhi jagah (`some`).
- `src/ui.js`: upar ki line aur timer, baatcheet, phone (Map, Jobs, My vehicles, Settings), gaadi aur kapdon ki dukaan. Phone khulne par game rukta hai.
- `src/law.js` `steer()`: police aur race ki gaadiyan ek hi tarah chalti hain. `src/hero.js` `wear`: hoodie, jeans, T-shirt, joote ka rang shader me badalta hai.
- Test: `node tools/phone.cjs OUTDIR land|port` (baat, map, slider, save, Continue asli touch se).

### Part 7 kahan hai (code)

- `src/life.js`: khane ke stall (`FOOD`, `ITEM`), gaane wale (`BANDS`), aur khiladi ke haathon ke kaam (`gesture`, `over`: khana, kutte ko sehlana, photo ke pose). `settle()` bheed banne se pehle chalta hai.
- `src/music.js`: poora sangeet yahin banta hai, koi gaana file nahi hai. `STATIONS` = 4 radio station, `STREET` = sadak wale gaane. `src/audio.js` me baarish, bijli, hawa, lehrein, panchhi, jhingur, kutta, billi.
- `src/pets.js`: kutte (6 tarah) aur billi (3 tarah), asli baalon jaisi parat, 4 pair ka chalna, patta (leash). Sehlane par kutta saath chalta hai.
- `src/photo.js`: camera, look, pose, zoom, gallery (IndexedDB, 30 photo). "Save to phone" sirf wahan dikhta hai jahan page `downloads` de.
- Test: `node tools/life.cjs OUTDIR land|port` (asli touch), `node tools/music.cjs` (gaane ka level).

### Jo bhaari hai (saaf baat)

- **Save sirf isi phone aur isi browser me rehta hai.** Browser ka data mitane par save bhi mit jayega. Kahani ka adhyay beech me chhoda to woh adhyay shuru se hoga.
- **Taxi ka sawaari ya mareez gaadi ke andar baitha nahi dikhta,** paas aakar gaadi me chala jata hai. Police aur race me ek saath 3 se zyada race gaadiyan nahi hain.

- **Metro:** log ab har station par sach me chadhte aur utarte hain (28 Dec). Awaaz wali announcement phone ki apni awaaz se hoti hai; jis phone me woh nahi hai wahan sirf likha dikhega.

- **Bandook nahi hai.** Ladai sirf haath-pair se hai; police 4 star par taser chalati hai.
- **Ek waqt me zyada se zyada 7 police wale aur 5 police gaadiyan.** Isse zyada phone par bhaari padega. Paani par police ki naav nahi hai, wahan sirf helicopter peecha karta hai.

- **Ek waqt me 10 gaadiyon par hi dent rehte hain.** Usse zyada hone par sabse purani wali phir seedhi ho jaati hai.
- **Sheher ka naksha 3.1 km x 1.8 km hai:** beech ka island, East bank, airport. Uttar, aur sabse door ke kinare sirf dikhte hain; wahan ja nahi sakte. Poora asli New York phone par nahi chalega.
- **Imaraton ke andar abhi nahi ja sakte** (hospital, bank, school; stadium me ab poora ja sakte hain).
- **Jaanwar ek waqt me thode hi hote hain** (khiladi ke aas-paas), aur baal sirf 9 metre ke andar dikhte hain. Isse zyada phone par bhaari hai.
- **Haath ki chaaron ungliyan ek saath mudti hain**, isliye V (peace) nishaan nahi ban sakta; uski jagah thumbs up hai.
- **Suraj ki disha poore din ek hi rehti hai.** Roshni ka rang, tezi aur aasman badalta hai, par parchhai ghoomti nahi. Purani gali ki roshni Blender me pehle se bani hai aur hilti dhoop phone ke liye bahut bhaari hai.
- **Player ki nayi photo nahi mili.** Is message ki chaaron photo sheher ki thin. Player pehle wali photo se bana hua hi hai.

## Upgrade se pehle ka kaam

| Kaam | Commit |
|---|---|
| Pehla game: ek gali, cycle, golden hour light | `9f2d845` |
| Pakki takkar (deewar, gaadi, khambe), reverse, cycle ka balance | `4ca20cc` |
| Paidal shuruaat, har car chala sakte ho, bada sheher, 3 badi imaratein, minimap, traffic lights | `a0d23d7` |
| Asli jaisa player, Jump button, cycle par chadhna-utarna, behtar light | `2c9f949` |
| Motion-capture walk, run aur jump; camera deewar me nahi jaata; deewaron ke asli texture | `9e94a4b` |
| Player ka chehra, baal, daadhi aur kapde photo jaise | `d96224f` |
| Purane gharon ki pichhli deewarein, narm eyebrows, muh ke paas ka nishaan theek | `5bea934` |
| Credits aur notes | `fe5fb34` |
| Footpath ke kaale dhabbe gaye, parked gaadiyan ab kaali nahi dikhtin, traffic aapas me nahi takraata | `aa3ea97` |
| Door ki gaadiyan halki, kamzor phone par game khud halka hota hai, baalon ki chamak aur side fade | `6d4e3a8` |

## Aakhri test ke nateeje (Part 8, 22 Dec 2026)

Yeh sab computer ke browser par hue, asli phone par nahi. Asli phone ki FPS abhi tak nahi napi.

| Test | Nateeja |
|---|---|
| Traffic, 11 jagah, 25-40 second (`tools/traffic.cjs`) | 0 takkar, sabse paas 0.55 m |
| Camera deewar ke andar (`tools/walls.cjs`), 600 jagah | 0 baar. 2 jagah khiladi car ke sheeshe (mirror) se halka chhua |
| Cycle par chadhna, chalana, utarna (`tools/clip.cjs`) | sabse gehra 1 mm |
| Apne aap walk, cycle, sedan, SUV, hatch, van, taxi (`tools/soak.cjs`) | kahin nahi phansa, 0 galat |
| Touch buttons (`tools/touch.cjs`), teda aur seedha phone | 21 me se 21 |
| Phone, kahani, save (`tools/phone.cjs`), dono taraf | 12 me se 12 |
| Khana, radio, camera, gallery, kutta (`tools/life.cjs`), dono taraf | 20 me se 20 |
| Metro 60 second (`tools/metro.cjs`) | 0 galat |
| Races r1, r3, Rook ki race, kahani 2 ka metro | shuru se ant tak chale (khiladi ko script ne chalaya) |
| Dono pul, pier, beach (`tools/world.cjs`) | theek |
| Ek frame ka code / draw calls, 8 jagah | 0.8-1.6 ms / 111-370 |

Helicopter aur naav ka apne aap wala lamba test nahi hai (soak me yeh mode nahi hain); woh Part 3 me haath se test hue the.

## Kya galat tha (yaad rakhne layak)

- **Khadi cycle aur motorbike ke aar-paar chal sakte the**, aur unke paas upar dekhne par camera toot (NaN) jaata tha: `World.gap()` ko `shape` wali cheezon ka hisaab nahi aata tha. Ab aata hai, aur car lagne par cycle girti hai.
- **`me.put(x, z)`** z leta hai, `game.go(x, y)` naksha wala y. Khiladi ke haath ke target seene ki asli jagah se napne hain (`off` in `life.js`), kyunki khade hone ka animation sharir ko 17 cm aage rakhta hai.
- **Kaale dhabbe** `lm_sun.webp` se nahi, `lm_amb.webp` se the: light = "sab" minus "dhoop", aur patti ke neeche dono bake me noise tha. `tools/despeck.py` saaf karta hai. Light dobara bake ho to ise bhi dobara chalana hai.
- **`grid.png`** me parked gaadiyon ki jagah kaali thi, isliye gaadiyan kaali dikhti thin. Wahi script theek karta hai.
- **Purana traffic test** sirf gaadiyon ke beech ki doori dekhta tha, isliye takkar pakad nahi paata tha. Ab poora sharir napta hai.

## Baaki hai

- **Phone par FPS napna.** Lakshya 45+ hai. Kam FPS par game ab khud resolution, door ki cheezein, edge smoothing aur aakhir me "Lighter city" ghataata hai, par asli phone par dekhna zaroori hai.
- **Chehra aur kareeb lana.** Photo chhoti aur dhundhli thi. Saamne se saaf photo mile to sudhar ho sakta hai.
- **Baal:** maathe ke paas ki lakeer abhi bhi thodi banawati lagti hai. Isme player dobara banana padega (Blender).

## Repo me kya nahi hai

- Player ki photo aur jagahon ki photos. Unhe jaan-boojh kar nahi daala.
- Game banane ka kachcha maal (Poly Haven textures, MakeHuman data, motion-capture file, Blender ki files, lagbhag 3.5 GB). Game **chalane** ke liye inki zaroorat nahi. Player, deewar ya sheher **dobara banane** ke liye chahiye.

## Dobara kaam shuru karne ke liye (developer notes)

1. In `cycling-game/`: `npm install`, then `python3 -m http.server 8123 --bind 127.0.0.1`. All test tools open that address and need Playwright with Chromium.
2. `SCRATCH` is the folder for raw material and in-between files; its default in the scripts is an old temporary path, so always set it. Blender runs as a Python module (`pip install bpy`).
3. Raw material: `tools/fetch.py` gets the Poly Haven files. The MakeHuman data is expected in `$SCRATCH/npm/ara3d-data/package/assets/` (npm package `ara3d-data`) and `base.obj` from the `makehumancommunity/makehuman` repository (path at the top of `tools/human.py`). The motion file goes to `$SCRATCH/mocap/cmu.h5` (address at the top of `tools/mocap.py`).
4. People: see README (`tools/cast/`). If the skeleton changes, run `tools/mocap.py` again.
5. After any change in `assets/`: `tools/sizes.sh`.
6. Pictures: `tools/see.cjs` anywhere, `tools/face.cjs` face, `tools/wallsheet.cjs` every kind of wall, `tools/record.cjs` walk, run and jump film.
7. After baking light again: `node tools/groundmask.mjs ground.f32 && python3 tools/despeck.py ground.f32` (run it once on the fresh files, not on already cleaned ones). Then `tools/sizes.sh`.

## Naya helicopter (23 Dec 2026)
- Sirf helicopter badla. Free models dekhe: milta-julta model 4.6 lakh faces ka tha aur download ke liye login chahiye tha, isliye Blender me khud banaya: `tools/heli.py` -> `assets/heli.gltf.json` (31k tris), `heli.webp` (peela/kaala), `heli_p.webp` (police), `heli_m.webp` (chamak). Dobara banane par `assets/world.json` ke `sizes` bhi badlo.
- `src/heli.js`: `HeliKit` (sheesha, cockpit, blur wale blade, screens, searchlight) aur `Heli` (wheels, jhukaav, lights, 75 m ke baad halka model). `src/craft.js` udaan chalata hai; HULL, touch, clear aur controls wahi hain.
- Rotor dheere shuru hota hai: Up dabane ke ~3.3 s baad uthta hai ("Engine starting…"). Pahiye 15 m se neeche utarte waqt khulte hain.
- Searchlight sach me zameen/imaratein roshan karti hai (`uHp`, `uHd` in materials.js). Awaaz: `rotor()` in audio.js.
- Purana bug: airport wala helicopter band terminal ke andar tha; ab bahar apron par (-1200, 510).
- Marking "KESAR BAY AIR / KB 07" apni hai. Test: `tools/heli2.cjs tower,streets,roofs,walls` – 60/60 chhat landing, 24 udaan me tower ke aar-paar 0.
- Frame time (software) naya/purana: paas 389/417, udaan 418/414, cockpit 595/527, raat 531/494 ms. Asli phone par fps abhi naapna baaki.

## Nayi motorbikes (23 Dec 2026) – HO GAYA
- Teeno bikes game me: scrambler "DHOOL 350" (`moto`), sport racer "JHONKA 750" (`sport`), hyperbike "AANDHI X" (`hyper`). Naam, rang aur nishaan apne. Start wali gali me teeno ek saath khadi hain; sheher me baari-baari (~49 har ek); showroom me 1100 / 2600 / 5200.
- Dono superbike ka saanjha hissa `tools/moto_super.py` (engine, pahiye, fork, swing arm, `skin` = fairing ki chadar, `Livery` = paint, `wing`). Meta `fixed`: sheesha, mirror aur light body par, handle par nahi. Hyper ke bade wings `mirL/mirR` hain, isliye takkar me toot jaate hain. Shader kind 9 = carbon.
- Tyre ke neeche halki parchhai (`blob` in Motos.draw). Hyper ke paas frame time scrambler jaisa (554/566 peeche se, 596/600 first person, 520/532 raat; paanch bikes paas 650/531 ms, software).
- Test: 100 s ki tez sawari sport/hyper: phansna 0, NaN 0; walls 0, traffic 0, phone land+port ok, kharidna ok. Awaaz kaan se nahi suni, asli phone ka fps nahi naapa.
- Free models: Poly Haven me motorbike nahi; Sketchfab CC-BY wale asli brand ki nakal hain aur login maangte hain. Isliye Blender me khud: `tools/moto.py <naam>` + `tools/moto_<naam>.py` (saanjha hissa `tools/shapes.py`), ~10 s. Phir `tools/sizes.sh`.
- `src/motolook.js`: paint, dents, scratches, lamps, chain ki kadiyan, 12 m ke baad 7k tris ka halka model (paas 2 bikes poori). `src/moto.js`: KINDS (look, sound), suspension (`pose3`), stand, `beam` (headlight sadak par), `headless` (first person me apne haath). Nayi bike = nayi `tools/moto_x.py`, MOTOS me naam, KINDS me entry, tasks.js CARS.
- Awaaz: `motor()` in audio.js, teen engine taiyaar: single (scrambler), four (racer), blown (hyperbike).
- Frame time (software) naya/purana: peeche se 548–565/533, first person 621–641/514, raat 533–576/548, paanch bikes ke paas 590/492 ms. Asli phone par fps naapna baaki.

## Raat ki roshni imaraton par (23 Dec 2026)
- Sirf raat badli. Sab nayi roshni `uNight` se guna hoti hai; din ki photo purani jaisi hi (pixel farak 0.00–0.007 / 255, 9, 13 aur 16 baje).
- Crown: `night(b)` in `src/city.js` har oonchi imarat (56 m se upar sab, 40–56 m me ~45%) ko crown deta hai: patthar/eent = floodlight (kind 1), sheesha = upar ke roshan floor (kind 2), chhat ke kinare ki line (kind 3). Rang warm white, gold, cool blue, safed. Har vertex par 4 byte `_f` (Geo.crown), shader `CROWN`. Door aur paas ka version ek hi code hai. `windows.js` khidki ke frame par bhi wahi roshni daalta hai.
- Glass spire: `src/arch.js` CURTAIN `sp8` (roshan floor, har 20 floor par patti, chamakte kinare), `g.flood = [z, taakat, 1]` = thandi floodlight, lobby roshan, choti par safed + laal beacon (`warn`).
- Khidkiyan: poore floor ya lambi line me, alag chamak; door ka average zyada. `uLit` raat me .42 tak hi girta hai (pehle .30), subah 3 baje .24.
- Purani galti theek: `aT.a` interpolate hokar spire ki khidkiyon me chhote dots banata tha; ab `aSd` gol kiya hua.
- Frame time (software) nayi/purani: 519–602/543–593, 368–414/435–447, gali 560–661/536–580 ms = naap ke shor ke andar. Triangle aur draw call same.

## Saaf rang, neela aasman, naye palm (26 Dec 2026)
- Din: `K` in `src/sky.js` me suraj safed, chhaon thandi, door ki dhund halki neeli-grey. Naya uniform `uDay` (din 1, raat 0): isi se orange/beige grading (`post.js`), purani gali ki baked sunehri roshni (`whiteAmb`) aur gaadi/sheeshe ke mirror ki garmi (`whiteEnv`) din me hat jaati hai. Raat me `uDay` 0 = sab purana.
- Sunset: teeno `DUSKS` ab sirf aasman (aur paani me uska pratibimb) rangte hain; suraj, chhaon aur dhund neutral. Aasman ~17:54 se ~19:54. Ghadi ab sunset me dheemi nahi hoti (`SLOW` 1), poora din 30 minute hi hai. Street lamp ab 19:12 tak sirf 34%.
- Raat ke saare number (20:18–04:48 me 8 waqt, teeno sky) purane se milaye: 21:00 ke baad koi farak nahi; 20:18 par pehle sunset ka bacha hua rang tha, ab seedha raat.
- Palm: `src/palms.js`. 4 kism, 3 roop (paas ~3.5k tris, beech, door), sirf jo dikhe wahi draw. Hawa vertex shader me. Jagah aur takkar (`W.circle` in bayview.js) wahi. Orange pedon ko nahi chhua.
- Din me baarish ke waqt geeli sadak par lamp ka naarangi pratibimb bhi din me 85% kam (raat me wahi).
- Triangle (Medium) naya/purana: beach 417k/392k, doosri taraf 622k/599k, shehar ke kinare 822k/814k; draw call zyadatar jagah kam. Asli phone par fps nahi naapa.

## Airport ka khel: ticket, samay, rok, ladai, cockpit (29 Dec 2026)
- **Ticket** (`src/ticket.js`, `Desk`): check-in par "Buy ticket" -> list (kitne coin hain, har flight ka samay, gate, daam 60-90). Kam coin = mana. `game.s.ticket = { n, seat }`, save me jaata hai. Gate aur jahaz ka darwaza sirf usi flight ke ticket par khulta hai (`ok`, `gate`). Screen par "HA 205 · 10:36 · Gate A3 / leaves in m:ss".
- **Samay**: jahaz kisi ka intezaar nahi karta (`held` hataya). Chhoot gayi, ya ghadi samay ke aage kudi (hospital, police) = "Flight missed", ticket khatam. Bridge me khada khiladi piche le jaya jaata hai (`Flights.bridge`). Landing ke 62 s baad crew bahar kar deti hai (`leave`).
- **Rok** (`src/airguard.js`, `Guard`): `where()` = field / sky (85 m tak) / hall / air. Pehle chetavni, 4-6 s baad wanted. Barrier ke danda alag mesh hain aur sirf police ki car ke liye uthte hain (`gates`). `site()` police car ko raasta deta hai: sadak se gate tak, phir `src/nav.js` ke khane (5 m) par field me.
- **Ladai** (`src/airfight.js`, `AirFight`): terminal ke log, jahaz ke yatri aur crew sab maar khaate, girte, bhaagte, chheekhte ya jhuk jaate hain; security pakadti hai. Jahaz me `actor.deck` = jahaz ki apni jagah me chalna, jahaz ke saath udna. Hawa me police ki car nahi aati; landing par darwaze par khadi hoti hai.
- **Cockpit**: `flightDeck` in `aircabin.js`: band darwaza, laal batti, "CREW ONLY". Andar ka cockpit aur pilot hataye (dikhte hi nahi).
- Test: `node tools/airport.cjs out%.jpg [case]` - 13 case, khiladi ki tarah khelta hai. Hall me step ka samay shaant 1.5-2 ms, bhagdad me 2-3 ms (computer par); phone ka fps nahi naapa.

## Haath, mutthi aur FPS counter ki jagah (30 Dec 2026)
- **Asli wajah**: (1) apni aankhon wale view me maarte waqt poora sharir banaya jaata tha aur aankh se 30 cm ke andar ka hissa kaat diya jaata tha; ladai ke pose me sharir aankh se 20-30 cm aage jhukta hai, isliye camera collar ke andar hota tha. (2) Charon ungliyan ek hi jod par hain aur zyada mudti thi = panja. (3) Guard me haath ki jagah zameen se gini jaati thi, kandhon se nahi.
- `src/arms.js` (`Arms`): apni aankhon se sirf do baanh (kick me taang bhi), sharir ke hi kapde aur chamdi se kaat kar, camera se latki hui. Layer 3, chhaya nahi, sirf ladai ke waqt. `uArm` depth ko dabata hai, isliye deewar ya seat haath ko nahi kaatti. Sharir us waqt `ghost` (sirf chhaya).
- `assets/cast/<naam>_fist.bin` (39 KB, `tools/cast/fist.py`): asli band mutthi. `hero.fist` = kitni band, `hero.close()` haath ke point hilata hai. Sheher ke doosre logon ke haath me ungliyon ke jod nahi, unki mutthi aadhi khuli hi rehti hai.
- `Walk.near()`: peeche deewar ho aur camera sharir se lagne lage (0.62 m se kam) to view aankhon se.
- `tools/cast/palms.py`: Veer aur Maya ki ungliyon ke side par hatheli ka halka rang nahi. Naya `_b.webp` bane to ek baar chalao. Jacket ke neeche ki t-shirt aur puffer par bag ab bahar/andar nahi dhanste (`uDeep` in `cast.js`).
- Tairte waqt peeche wale view me sharir gayab tha (`metro.camera` paani ko underground samajhta tha): theek.
- **FPS counter**: ghar = minimap ke beech ke theek neeche. `controls.js` me `own.v = 2`: purane ghar se gini hui jagah ek baar hata di, size rehta hai.
- Test: `node tools/fists.cjs out%.jpg`.

## Sab log Microsoft Rocketbox ke (30 Dec 2026)
- Purane sab log (MakeHuman wale 6 khiladi + 46 sheher wale) hat gaye. Purana version: branch `backup-before-rocketbox-people`. Licence MIT: `assets/people/LICENSE.txt`. Koi bachcha nahi, koi hathiyar, naam ya nishan nahi.
- **Sheher**: 124 log × 8 rang. Kaun kya hai `tools/cast/rockcfg.py` me (sheher, mazdoor, police, guard, pilot, cabin, dukaan, doctor, football, cricket); banata hai `rocketfolk.py`. Har purush ke jod ek jaise hain aur har mahila ke bhi, isliye koi bhi sir kisi bhi sharir par lag jaata hai (gale ke ghere par judta hai). Library me bujurg kam the: safed baal, jhurriyan (`rockpaint.wrinkles`), sadgi wale kapde.
- **Download/yaad**: door ki shakal sabki ek file me (`assets/folk.bin/.webp`), paas wali `assets/folk/<number>.bin/.webp` tabhi jab us tarah ka koi paas aaye. Ek saath kam/madhyam/zyada graphics me 14/20/30 hi rehte hain, purane nikal jaate hain.
- **Bujurg**: `OLD` in `src/kinds.js`; dheere chalte hain, daudte nahi, zyada baithte hain, peeth halki jhuki. Khiladi bujurg ho to `me.old` (raftaar .78) aur `hero.aged`.
- **Khiladi**: 42 log (`src/who.js`), 54 kapde (`src/wardrobe.js`), banata hai `rockplayer.py`. Sir aur kapde alag file. Kapde do hisson me range jaate hain (Top / Below): `_g` in points, alpha in picture. Normal picture ka neela = chamdi/baal + chamak.
- **Kya kahan nahi**: topi Marcus, Bruno, Imran, Zoya, Ruby, Amara, Lena, Nora, Mei, Sushma, Helen par nahi (baal/joode/dupatta beech me aate hain); salwar suit (`f06`) sirf Zoya, kyunki kandhe dupatte se dhakte hain. Bag, ghadi, tattoo, alag joote ab nahi: kapde sharir me hi bane hain.
- **Purana save**: `renew()` in `wardrobe.js`: purane kapdon ke paise coins me wapas, chashme rehte hain, gaadiyan/coins/chapter waise hi. `closet: 2` = ho chuka.
- Menu ke card: `tools/poster/shots.py`, `photo.cjs`, `lay.py` -> `assets/people/card_*.webp`. Closet ki chhoti tasveerein: `tools/cast/wearpics.cjs`.
- `f08` ki peeth me chhed aur kaala nishaan tha (baalon ke neeche): `close()` aur `SPOTS` in `rockplayer.py`.
- **Seedhi**: pair ab har seedhi par alag tikta hai (`foot` in `W.deck`, `tread`/`treadUp` in `hallkit.js`, `G` in `Moves.plant`), sab logon ke liye; pehle 17-28 cm dhansta tha. Dheere hote waqt peeche chhoota pair ab uthkar aata hai, uchhalta nahi.
- **Naap** (computer, software drawing, Medium; phone ka fps nahi naapa): shuru me logon ki file 6.67 -> 3.43 MB; sheher ghoomne par 8.05 -> 4.5-6.9 MB. Khaali pier 234 -> 204 ms, bheed wala chauraha 356 -> 317 ms, sadak 402 -> 358 ms; triangle 223k -> 185k, 654k -> 606k, 790k -> 730k. Ek khiladi 41,244 -> kareeb 5-8 hazaar triangle. Naya khiladi chunne par kareeb 0.65 MB.
- Khade/chalne/daudne ki harkat `assets/people/moves_*.json`: `rocketmoves.py` se bani thi (backup branch me).
- Test: `node tools/people.cjs`, `feet`, `steps`, `fists`, `alive`, `ride`.

## Kamzor phone aur laptop: Auto quality (31 Dec 2026)
- Purana version: branch `backup-before-auto-quality`.
- **Asli rukawat**: 40-60% triangle aur aadhe ke kareeb draw call aise the jo imaraton ke peeche the, dikhte hi nahi the. Purane phone par yahi processor ko rokta hai (woh pehle se Low par tha). Laptop par pixel, MSAA aur chhaya, ya graphics acceleration band hona (yeh andaza hai, asli laptop par nahi naapa). Rocketbox log aur naav bhaari nahi hain.
- **`src/unseen.js`**: jo ghar ke peeche hai woh draw nahi hota (`Unseen`), jo hila nahi uski jagah dobara nahi gini jaati (`still`), paas ki cheez pehle (`nearFirst`). Jaanch: `node tools/unseen.cjs [seed] [low|med|high] [ghanta]` tasveer dono tarah se milata hai.
- **`src/quality.js`**: `PIX` (15 kadam: resolution, MSAA, chhaya, bloom) aur `THINGS` (7 kadam: door ki detail, log, gaadi, relief). `guess()` phone/laptop pehchaan kar shuruaat chunta hai, `Keeper` fps naapta rehta hai: 45 se kam = dheere neeche, upar sirf lambe samay ki khaali taakat par, jo kadam kaam na aaye woh wapas. `localStorage hc-fit` me yaad. Jaanch: `node tools/fit.mjs` (9 banaye hue machine).
- Paas ke log, chehre aur khiladi kabhi halke nahi hote (`Math.max(.5, lod)`). Log aur gaadi kam hon to sirf wahan se jaate hain jahan dikhte nahi.
- **`src/post.js`**: kam resolution par sharpening aur kinare chikne (MSAA band ho tab). High me tasveer purani se 0 pixel alag.
- **`src/squeeze.js`**: kamzor laptop par texture BC1/BC3 me (~360 MB kam), phone par pehle se ETC2.
- Shader pehle side me banta hai (`Swap`), isliye level badalne par game nahi atakta. Phone par MSAA khelte waqt nahi badalta.
- Low me door ki kuch imaraton ka saamna gayab ho jaata tha (deewar thodi door ke baad hat jaati thi): theek (`wall` in main.js).
- Laptop browser me acceleration band ho to chhota message (`slow()`, din me ek baar). Settings me Graphics: Auto / Low / Medium / High.
- Dev: `?dev&gfx=auto`, `&soft` (message), `&pack=0|1|bc`.
- **Naap** (purana Low / naya sabse halka kadam; computer par processor 4 guna dheema, 2-3 baar ka beech; asli phone/laptop ka fps nahi): draw call city 252/134, chauraha 200/93, airport 144/94, stadium 193/120, metro 93/92, samundar 73/56. Triangle city 620k/312k, stadium 436k/292k. Processor ka samay city 28.4/22.1 ms, stadium 30.4/23.7, airport 27.9/26.2, metro 19.9/19.1, samundar 16.5/15.2.
- Bina graphics chip wala laptop (sirf processor) 30 fps nahi pahunch sakta: usko acceleration chalu karna hi hoga.

## Asli takkar: halki, beech ki aur bhaari cheezein (31 Dec 2026)
- Ek hi system poore naksho ke liye: `src/loose.js` (`game.loose`). `World.solve` (physics.js) dhakka dene se pehle `give(hit, mover, circle)` se poochta hai: cheez hat gayi (true) ya khadi rahi (false).
- Cheez collider se milti hai: `Furniture`/palm ka instance (matrix badalti hai, koi extra draw call nahi), ya bade mesh ke andar ke triangle (`cut`: kursi, board, railing; takkar par mesh se kaat kar alag, reset par wapas).
- `KIND`: `kg` wazan, `E` ukhaadne ki taqat kJ (0 = bas rakhi hai), `s` awaaz. Gaadi ka wazan aur speed: 1/2 m v^2 < E to hilti/jhukti hai, warna ukhadti hai. Bade ped (9 m+ ya mota tana), deewar, pul: nahi hilte.
- Udti cheez: 8 kone wala dabba, ghoomna, ghisna, deewar se takrana; ruk kar so jaati hai (`awake` khali). Ek saath 26 tak. 220 m door jaane par (ghar aur abhi ki jagah dono) sab wapas.
- Lamp bujhta hai (Glow + zameen ki roshni ka chhota tukda `patch`), hydrant ka paani, stall ke phal, bin ka kachra, patte (`Bits`), awaaz `clang`. Paidal: chalne se dhakka, laat/mukka `kick`. Police: `law.crime('damage')`.
- Gaadi: halki cheez par `scuff` (kharonch); ek takkar akeli engine khatam nahi karti jab tak 27 m/s se upar na ho (`smash`).
- Test: `node tools/knock.cjs [cycle,moto,sedan,truck,foot]`, `KIND=can,lamp,...`. Backup branch: `backup-before-physics`.
- Naap: shaant sheher me ek kadam 1.1-2.7 ms (pehle 1.1-2.5), 12 cheezein ek saath udti hui 2.8 ms (computer; phone par nahi naapa).

## Job KK: the small things of the street, looks and behaviour
- `src/wares.js` holds their models (kit material, `l` 0 near, 1 far): bins with lids, litter, debris, market stall and its parts, bollard, hydrant, food cart, lifeguard chair; `snap(geo, {h})` breaks any model in two (torn, bent, hollow end or split wood).
- `src/water.js`: broken hydrant. Jet, drops with splash rings, puddle that spreads over the ground; `Loose.tick` lets it push people and light things. At most three at once.
- `src/loose.js`: a stall `shatter`s into 13 loose parts, posts, lamps, signals, signs, bollards and trees `snap` and leave a stump, `hold` keeps every loose thing out of the body of a car, `lean`/`drape` lay cloth and carts down so that nothing hovers. A second after things came to rest they are checked again.
- `Build.bar`/`tube` skins look outwards now (`out = 1` by default). Before, thin pipes all over the city looked like hollow black tubes.
- Ground: the dark squares were painted in `assets/city/road.webp` (removed), the dark blobs at night came from the wet shine being cut by noise (`WETMIRROR`).
- Airport hall: walking away while it was being built for the first time left it without seats, and coming back crashed. The first build now always runs to its end.
- Tests: `tools/knock.cjs` (`KIND=stall,bollard,...`) also looks at every part (floating, inside the car); `tools/wares.cjs` takes pictures (what: 0 stands, 1 struck, 2 in motion, 3 much later, 4 at the broken end).

## People with a brain, no more crowds
- **Crowds**: the number of walkers and groups follows the room there is on the pavements near the player (`people.js`: `around`, `capW`, `capG`). Nobody appears in view, on top of others, or where people already stand; extras out of sight go. A pavement loop that ran through the walls of the terminal and the loops through the arch were redrawn.
- **Ways**: `way.js` is a small A* on .4 m squares round the person, two searches a picture at most. recast-navigation was looked at and left out: a navmesh of the whole map (2.4 x 3.7 km, things that move and break) is too much to load and to bake on a phone. Who has not moved for 2 s takes another way.
- **Purposes** (`lives.js`: `plan`, `aim`, `arrive`): every walker is on the way to a stall, a bench or an address, over up to three crossings; he waits for red, looks both ways and lets the player's vehicle pass.
- **Terminal** (`trip.js`): door, line for a counter, line for security, shop, food, seat, line at the gate, aboard; others from the baggage belts to the street.
- **Reactions**: `racer` (a vehicle on the pavement or far too fast at the kerb), `brawls` (a fight that goes on), a step aside for the player on foot, then back to what they were doing.
- Tests: `tools/minds.cjs seconds "x;y,..."` (streets), `tools/trip.cjs out seconds` (terminal).

## Camera: pictures go to the phone too
- `photo.js`: the shutter is the save button. `take()` draws the world alone (1920 to 2560 wide), refuses an empty picture, and makes the JPEG at once, so that `download()` still counts as part of the tap. Then the picture goes into the gallery of the game.
- A page is never told whether a download ended; `download()` only says true when the browser took the tap. Browsers inside other apps (`inApp`) are asked to use Chrome.
- Gallery: open a picture for Download and Share (Web Share with the file). Goal beams are hidden while the camera is open.
- Test: `node tools/camera.cjs outdir` (`BASE=https://.../` for the live game).

## Metro: nobody stands in a seat
- `metro.js`: `settle` gives a passenger a seat or a free place on the floor, `taken` and `stand` know who has which, also who is still on the way. Having a seat and sitting are one thing now. Sitting down and getting up happen at the edge of the seat.
- `riders.js`: one after the other through a door, round those who stand; who is not out when the train leaves stays on board.
- Test: `node tools/seats.cjs [seconds] [seed]`.
