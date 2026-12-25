# Pictures in Summit Day

| File in `render/` | What | From |
|---|---|---|
| `height.png` | the heights around Everest | Terrain Tiles on AWS (Mapzen, Tilezen Joerd), zoom 13; there from SRTM (NASA, courtesy of the U.S. Geological Survey) and other open sources |
| `ground.jpg` | the ground in colour, 26 April 2024 | Copernicus Sentinel-2, tiles 45RVL and 45RVM, from the `sentinel-cogs` open data on AWS. Contains modified Copernicus Sentinel data 2024 |

`everest.py` puts the photo on the heights, takes out the sunlight of the day it was taken and lights it again with the sun of the
hour. The climbing route and the camps are approximate, the camp heights rounded from common accounts: not for climbing.

The weather pictures and the Moon are those in `tools/week/CREDITS.md`. The digits are Saira Extra Condensed and the words Saira
Condensed (SIL Open Font License, texts in `tools/fonts`). The icons were drawn for this face in `signs.py`.
