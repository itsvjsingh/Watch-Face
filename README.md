# Watch faces for the Amazfit T-Rex 3 Pro 44mm

![Faces 1 to 4, normal and dim](previews/all-faces.png)

![Akash](previews/akash-watch.png)

![Deep Sea](previews/deep-sea-watch.png)

![Seven Days](previews/seven-days-watch.png)

![Live Sky](previews/live-sky-watch.png)

![Tide](previews/tide-watch.png)

![Summit Day](previews/summit-day-watch.png)

![One Turn](previews/one-turn-watch.png)

| Folder | Face | Shows |
|---|---|---|
| `faces/1-trail-block` | Trail Block | time, AM / PM, date, battery, steps, kcal, heart rate, weather, sunrise, sunset |
| `faces/2-red-slash` | Red Slash | time, date, battery, steps (with a goal arc), heart rate, altitude, weather, sunrise, sunset |
| `faces/3-neon-line` | Neon Line | time, date, battery, steps, kcal, heart rate, weather, sunrise, sunset |
| `faces/4-field-log` | Field Log | time, date, battery, distance, heart rate, steps, kcal, weather, sunrise, sunset, sun curve |
| `faces/5-akash` | Akash | time, date, weather with high and low, steps, heart rate, battery, kcal, SpO2, UV, sun, moon and its phase |
| `faces/6-deep-sea` | Deep Sea | a container ship by dawn, day, sunset and night; time, date, week, steps, kcal, heart rate and zone, SpO2, weather with high and low, UV, battery, sunrise, sunset |
| `faces/7-seven-days` | Seven Days | a moving landscape for each day of the week, moonlit after dark, with rain falling on it when it rains; from 22:00 to 06:00 the dim screen keeps only the time, heart rate and battery over the dimmed photo; time with seconds, date, weather with high and low and the real phase of the Moon, UV, SpO2, heart rate in the colour of its zone, steps, distance, kcal, next sunrise or sunset, battery |
| `faces/8-live-sky` | Live Sky | the sky outside, moving: sun, cloud, rain, thunder, fog, snow, sunrise, sunset, stars; time, date, weather with high and low and the real phase of the Moon, UV, humidity, how far the day or the night has gone, steps, heart rate in the colour of its zone, kcal, SpO2, battery; from 22:00 to 06:00 the dim screen shows less |
| `faces/9-one-turn` | One Turn | the Earth over India lit by the real sun, city lights after dark; the day's heart rate as a ring of 24 hours; time with seconds, date, weather and the real phase of the Moon, heart rate, SpO2, steps, next sunrise or sunset, battery; dim: outlined hours, minutes that run into lines, the evening look of the Earth, and only date, weather, heart rate, sun and battery |
| `faces/10-summit-day` | Summit Day | your steps climb Everest: from Camp 1 to the top at 10,000 steps, with the height reached on the mountain (not your real altitude); the mountain in the light of the real sun and Moon; time with seconds, date, weather and the real phase of the Moon, heart rate, steps, battery, next sunrise or sunset, SpO2; dim: the ridge, the route and the time in outline |
| `faces/11-tide` | Tide | the time stands in the sea and the water rises and falls over it with the calculated tide at Mumbai (to look at, not for navigation); next high or low water with its height, the sky in the light of the real sun and Moon, seconds on a float; when the wrist comes up the sea moves and the time sways under water, and in one minute of four an orca, a turtle or fish swims past, or flamingos (egrets in the rains) fly past when the tide is out; date, weather and the real phase of the Moon, heart rate, steps, battery, next sunrise or sunset, SpO2; dim: the waterline and the time in outline |

Every face has a dim always-on screen. The sun marks sunrise and the moon marks sunset. The weather icon turns into a
moon on a clear night. If the watch does not give a face altitude, calories take that place.

Akash follows the sky over the Mumbai region: the sun and moon move along their real paths, the moon has its real phase, and the
scene follows the date (Christmas 18-25 Dec, New Year 26 Dec - 1 Jan, winter otherwise; more festivals and seasons to come).

## Put a face on the watch (no computer)

Works while this repository is public and `install/` is on the `main` branch.

1. Zepp app > Profile > Settings > About: tap the Zepp icon 7 times (Developer Mode).
2. Show `install/all-qr-codes.png` on another screen, one code at a time.
3. Zepp app > your watch > Developer Mode > Scan, scan the code, Install.

The files in `install/` are built with `zeus build` in each face's folder: rebuild them after a change to a face.

## From a computer

Once, on the phone: Zepp app > Profile > Settings > About, tap the Zepp icon 7 times (Developer Mode).

Once, on the PC: install Node.js from nodejs.org, then

    npm install -g @zeppos/zeus-cli
    zeus login

For each face, open a terminal in its folder:

    cd faces/1-trail-block
    zeus preview

Choose the T-Rex 3 Pro 44mm if it asks. In the Zepp app open the watch's page, Developer Mode, Scan, and scan the code.

## Change a face

The layout is in `tools/make_faces.py`. It rewrites faces 1 to 4 and their `previews/`, so do not edit those by hand.

    pip install pillow
    python tools/make_faces.py
    node tools/check_faces.mjs

Deep Sea: `python tools/ship/build.py` makes it, `python tools/ship/show_ship.py` checks it. Its pictures come from a 3D model,
`tools/ship/sea.py`, and `tools/ship/dim.py` for the dim screen (needs Blender's `bpy`).

Seven Days: `python tools/week/build.py` makes it, `python tools/week/show_week.py` checks it. The photographers and the licences of
their photos are in `tools/week/CREDITS.md`.

Live Sky: `python tools/sky/build.py` makes it, `python tools/sky/show_sky.py` checks it. The photographers and the licences of their
photos are in `tools/sky/CREDITS.md`.

One Turn: `python tools/turn/build.py` makes it (needs `pip install scipy` too), `python tools/turn/show_turn.py` checks it. Where its pictures of the Earth come from is in
`tools/turn/CREDITS.md`.

Summit Day: `python tools/climb/build.py` makes it (needs `pip install scipy` too), `python tools/climb/show_climb.py` checks it. Its heights and
satellite picture are credited in `tools/climb/CREDITS.md`.

Tide: `python tools/tide/build.py` makes it (needs `pip install scipy` too), `python tools/tide/show_tide.py` checks it. Where the tide
comes from and how far it can be trusted is in `tools/tide/CREDITS.md`.

Akash is made on its own: `python tools/akash/build.py` draws it, `python tools/akash/show.py` runs it in a stand-in watch,
checks it over a year of dates and draws `previews/akash-watch.png` (needs `pip install numpy imagequant`).

`previews/widest-values.png` shows each face with the longest values it can get, to spot overlaps.

The fonts (Anton, Jost, Courier Prime, Inter, Barlow Condensed and others) are under the SIL Open Font License, in `tools/fonts`.
`tools/shared` comes from Zepp's own watch face template.
