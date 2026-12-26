# Harbor City V

A phone-browser game in Harbor City, an invented New York style city of six islands: walk, ride, drive, fly, race and earn coins. Plain Three.js page, no build step.

What is done and what is left: `PROGRESS.md`.

Run locally: `python3 -m http.server 8123` in this folder, then open `http://localhost:8123/`.

- `index.html`, `src/` – the game. `vendor/` – three.js. `assets/` – everything the page loads.
- `tools/` – how the assets were made, in order: `fetch.py`, `alpha.py`, `tex.py`, `shops.py`, `atlas.py`, `street.py`, `trees.py`, `cars.py`, `props.py`, `bake.py`, `export_world.py`, `pedlod.py`, `pack.sh` (which also turns the models into `*.gltf.json`, because the page host does not serve `.glb`). They need Blender as a Python module (`pip install bpy`) and a scratch folder in `SCRATCH`.
- `tools/collide.py` turns the real street geometry into `assets/collide.json` (walls, poles, furniture, walking lines). `src/physics.js` is the collision code, `src/level.js` sets up the whole map with it.
- City: `src/plan.js` lays out blocks, landmarks, roads and street things; `src/city.js` builds it in 380 m tiles; `src/light.js` works out its shade; `src/pools.js` draws repeated things. Its assets come from `tools/arch.py`, `kit.py`, `sky2.py`, `ground.py`, `facades.py`, `drive.py`.
- Map: six islands. `design/islands/newmap.json` is the plan, `tools/isles.py` (needs shapely) turns it into `src/isles.js` (shores, streets, blocks, lots). `src/coast.js` answers what is land or water and holds docks and pier; the bridges are numbers in `src/span.js` (road surface, railings, lanes) and shapes in `src/spans.js`, tested by `tools/bridges.cjs`; `src/bay.js` says what stands where; `src/bayview.js` and `src/places.js` build it; `src/palms.js` has the palm trees (four kinds, three shapes each, wind in the shader); `src/ways.js` has the traffic lanes; `tools/boats.mjs` finds the boats' ways (`src/routes.js`). Tests: `tools/bay.cjs`, `world.cjs`, `solid.cjs`.
- Cars seen from outside: `src/glass.js` is the glass of every car, its cracks and the view through the windows of cars further away; `src/inside.js` seats a driver; `src/enter.js` moves the player in and out. `tools/carglass.py` marks the glass (run it after `drive.py`), `tools/doors.cjs` checks every car.
- The fleet: `tools/fleet.py <name>` builds a car out of a few numbers (`tools/fleet_cars.py` holds the designs, `tools/fleet_wheels.py` the wheels, light bars and taxi sign) and writes `assets/fleet/<name>.gltf.json`. `src/fleet.js` says how each one drives, in what colours it comes and where one meets it; `src/livery.js` paints lettering on sides and roof and draws the shared wheels; `src/carlook.js` draws every car. `tools/fleet.cjs` drives them all and measures them.
- Buses, lorries and the fire engine: the same, with `tools/heavy.py <name>` and the designs in `tools/heavy_all.py`.
- Buttons on the screen: `src/icons.js` has the signs, `src/controls.js` puts them on and holds the page "Edit controls" (Settings), `src/style.css` says which button shows when and where. Test: `tools/controls.cjs`.
- Races, showroom and garage: the courses, medals, paints and prices are data in `src/tasks.js`; `src/game.js` counts laps, keeps times and works out the leaderboard; `src/showroom.js` is the stage on Lantern Pier where every vehicle can be looked at, bought and repainted. Nitro (N or the Nitro button) and drifting (B or the Drift button) are in `src/main.js` and `src/cars.js`, tyre marks and smoke in `src/fx.js`. Tests: `tools/races.cjs`, `garage.cjs`, `drift.cjs`, `voices.cjs` (engine sounds and horns).
- Steering: `src/turn.js` says how sharply everything turns at each speed; the Turning slider in the settings scales it. `tools/uturn.cjs` measures it, `tools/turning.cjs` checks the slider.
- Two wheels: `tools/moto.py <name>` builds a motorbike, scooter or bicycle from its design file (`moto_*.py`; bicycles in `moto_cycle.py`) into `assets/moto` or `assets/cycle`, `tools/bikefar.cjs` thins them for the distance. `src/moto.js` and `src/cycles.js` say how each one rides, `src/motolook.js` draws them.
- Parked vehicles: `tools/lots.cjs` finds room for the car parks (`src/lots.js`), `src/parking.js` puts cars, motorbikes and cycles into them and along the kerbs, `src/cycles.js` keeps the cycles. `tools/parked.cjs` checks that none stands in a lane, on a footpath, in a wall or in the water and that they can be driven; `tools/keep.cjs` checks the cycle, the length of the day and that it never snows.
- Nothing stands in the sea. `src/land.js` is the one rule that everything placed in the world asks; `node tools/water.cjs` looks at the finished world and must find 0. A new list in the plan has to be named there.
- `tools/groundmask.mjs` and `tools/despeck.py` clean noise out of the baked light.
- The player: `tools/hero2.py` makes him from MakeHuman data (body, painted skin, cut and sewn sweatshirt, hair lock by lock) -> `assets/man.bin`, `man*.webp`. `src/hero.js` moves him: hands and feet tied to the bike, getting on and off. The earlier player's tools (`hero_man.py`, `hero_cloth.py`, `hero.py`, `hero_tex.py`) stay because parts are shared; `tools/mocap.py` still reads its joints from `assets/man.gltf.json`.
- Everybody else: 33 people. `tools/crowdcfg.py` says who they are, `folk.py` and `wardrobe.py` hold the body and the clothes, `crowd.py [numbers]` builds them, `crowdpack.py` packs three levels of detail, `clips.py` turns motion capture into their movements. Then `tools/sizes.sh` and `node tools/people.cjs`: it reads the finished files and checks that neck, head, arms, hands, legs and feet of all of them are there and joined, in every level of detail. `src/folk.js` draws them (many people in one draw call), `src/people.js` places and moves them.
- Walking, running and jumping: `tools/mocap.py` moves CMU motion capture onto the player's skeleton (`assets/moves.json`), `src/moves.js` blends it and locks the feet to the ground. `tools/feet.cjs` measures foot slip.
- `tools/walls.cjs` stands next to walls all over the map and checks that neither the camera nor the player gets into one. `tools/walltex.py` makes the wall materials.
- Metro: `src/line.js` has the stations, the track and the timetable; `src/metro.js` builds stations, tunnels and trains and carries the player. Test: `tools/metro.cjs`.
- Game: `src/tasks.js` holds the story, jobs, prices and shops as data; `src/game.js` plays them, keeps the money and saves to localStorage; `src/route.js` finds the way; `src/ui.js` is the HUD text, the alerts, the pause menu, shops and conversations. Test: `tools/phone.cjs`.
- Screens: `index.html` holds the loading screen, the main menu and the HUD, `src/start.js` runs them (tips, the moving view, Continue / New Game / Character / Settings), `src/who.js` lists the six characters and their outfits, `src/flat.js` makes every small part (buttons, coin icon, question box) and `src/style.css` has all colours and sizes at its top. In texts the sign `¤` becomes the coin icon. Tests: `tools/flow.cjs` (start), `tools/hud.cjs` (nothing overlaps), `tools/pages.cjs` (every page), `tools/news.cjs` (alerts, coins, upgrades).
- `src/walk.js`, `src/bike.js`, `src/cars.js` are the three ways to move (`cars.js` also has traffic and lights), `src/people.js` the crowd.
- `tools/soak.cjs` walks, rides or drives a careless robot and reports every overlap, `tools/traffic.cjs` watches the traffic, `tools/compare.sh` puts the landmark photos next to the game, `tools/see.cjs` takes pictures from anywhere.
- `tools/hero.sh` rebuilds the player, `tools/sizes.sh` refreshes the loading bar's file sizes, `tools/face.cjs`, `tools/wallsheet.cjs` and `tools/record.cjs` take pictures of the face, every kind of wall, and a walk, run and jump film.
- `tools/clip.cjs` gets on, rides and gets off from every side and measures whether the player ever cuts into the bike.
- City life: `src/life.js` (food stalls, street musicians, eating, poses), `src/music.js` (all music is generated in the browser, no recordings), `src/pets.js` (dogs and cats), `src/photo.js` (camera and gallery). Tests: `tools/life.cjs`, `tools/music.cjs`.
- `tools/play.cjs` takes phone-sized screenshots, `tools/touch.cjs` plays the page with real touch events (Playwright).

Light: sky, bounce and sun shadows are baked in Blender Cycles (textures for walls and ground, per vertex for small parts). The sun's highlight and shadows close to the player are live. The rest of the city is lit in the shader from a shadow-height map.

Dev address: `index.html?dev` stops the clock; `window.game` moves it (see `tools/see.cjs`).

## Credits

- Typeface of every screen: Bebas Neue by Ryoichi Tsunekawa (Dharma Type). Signs and dials inside the city: Calistoga by Yvonne Schüttler, Sorkin Type and Eben Sorkin. Both SIL Open Font License (`assets/fonts/OFL.txt`).
- Posters on the loading screen and the menu (`assets/ui`): drawn by this project's own scripts (`tools/poster`) from its own characters, vehicles and city.
- Textures, sky and street furniture: [Poly Haven](https://polyhaven.com), CC0.
- Ribbed metal wall and concrete wall of the new buildings: [Box Profile Metal Sheet](https://polyhaven.com/a/box_profile_metal_sheet) (Amal Kumar) and [Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009) (Charlotte Baglioni), Poly Haven, CC0.
- People: MakeHuman base mesh, skins, eyes, some hair and clothes, CC0. Further clothes and hair from the [MakeHuman community asset packs](http://www.makehumancommunity.org), recoloured, cut and simplified for this game:
  - [CC BY](https://creativecommons.org/licenses/by/4.0/): Elvaerwyn, Mindfront, punkduck, grinsegold, culturalibre, DressUpDoc, sonicteam998
  - CC0: Margaret Toigo, Cortu, frankyaye, jujube, kwnet_at, namuhekam, Rehman Polanski, scailman
- How the townspeople walk, stand, talk and work: Carnegie Mellon University motion capture, free for all use (mocap.cs.cmu.edu; created with funding from NSF EIA-0196217).
- Walking, running and jumping: motion data from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu) (created with funding from NSF EIA-0196217), in the version converted for Google DeepMind's dm_control (Apache-2.0).
- Cars, motorbikes, scooters, bicycles, hands' pose, buildings, trees, signs: made for this project. All shop and street names are invented.
- Quay concrete: "Concrete Floor Worn 001" by Dimitrios Savva (photography) and Rico Cilliers (processing), [Poly Haven](https://polyhaven.com), CC0. Container lettering, ships, cranes and shipping lines: made and named for this project.
- Sign fonts: Playfair Display, Abril Fatface, Josefin Sans, Cormorant Garamond, Oswald, Lobster, Bebas Neue, Alfa Slab One, Cinzel, Pacifico, Barlow Condensed (SIL Open Font License), used as drawn letters only.
- [three.js](https://threejs.org), MIT.
