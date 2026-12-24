# Watch faces for the Amazfit T-Rex 3 Pro 44mm

![All four faces, normal and dim](previews/all-faces.png)

| Folder | Face | Shows |
|---|---|---|
| `faces/1-trail-block` | Trail Block | time, AM / PM, date, battery, steps, kcal, heart rate, weather, sunrise, sunset |
| `faces/2-red-slash` | Red Slash | time, date, battery, steps (with a goal arc), heart rate, altitude, weather, sunrise, sunset |
| `faces/3-neon-line` | Neon Line | time, date, battery, steps, kcal, heart rate, weather, sunrise, sunset |
| `faces/4-field-log` | Field Log | time, date, battery, distance, heart rate, readiness, kcal, weather, sunrise, sunset, sun curve |

Every face has a dim always-on screen. The sun marks sunrise and the moon marks sunset. The weather icon turns into a
moon on a clear night. If the watch does not give a face altitude or readiness, calories or steps take that place.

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

The layout is in `tools/make_faces.py`. It rewrites everything in `faces/` and `previews/`, so do not edit those by hand.

    pip install pillow
    python tools/make_faces.py
    node tools/check_faces.mjs

`previews/widest-values.png` shows each face with the longest values it can get, to spot overlaps.

The fonts (Anton, Jost, Courier Prime, Inter) are under the SIL Open Font License, in `tools/fonts`.
`tools/shared` comes from Zepp's own watch face template.
