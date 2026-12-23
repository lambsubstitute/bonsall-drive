# Bonsall Drive

Browser driving game set in a 2 km × 2 km square of real Bonsall, Derbyshire (British National Grid E 426900–428900, N 357300–359300): the Market Cross and King's Head, High Street, Yeoman Street, St James's church, The Dale and Uppertown, and the Via Gellia (A5012) down in the gorge.

Live: https://lambsubstitute.github.io/bonsall-drive/

## Play

```bash
python3 -m http.server 8765 -d game
```

Open http://localhost:8765. WASD/arrows drive, Space handbrake, C camera (chase / bonnet / high / drone), M big map, R back on road, V engine sound (off by default), 1–7 teleport (Market Cross, St James's Church, Barley Mow, The Fountain, Via Gellia Mills, Pig of Lead, Uppertown).

## Data

| Source | Used for | Licence |
|---|---|---|
| OpenStreetMap | roads and names, building outlines, water, land use, street furniture, walls, fences, hedges | ODbL |
| Environment Agency LIDAR Composite 1 m DTM, first- and last-return DSM | ground, building heights, roof facets, trees, hedgerows, building positions | OGL |
| Historic England NHLE | which buildings are listed (12 entries), grades, names | OGL |
| Wikidata + Wikimedia Commons | wall materials of 3 listed buildings and the look of the Market Cross, read by eye | per photo; not redistributed |
| Mapillary | 3 street lights, 2 bins; wall materials of 10 unlisted buildings on and near Ember Lane, read by eye | CC BY-SA |

OpenStreetMap was read through its own API because Overpass was down (`tools/osm_api.py`). OS OpenMap Local isn't used: 150 of the 164 roof-like shapes in the LIDAR already have an OSM outline (`tools/coverage_check.py`), and the other 14 are small and at the south-east and south-west edges.

## How it is made, and what is real

- **Buildings**: OSM outlines. Many were traced a metre or two off, so 201 of 452 blocks are slid (median 1.1 m, at most 3 m each way) to where the LIDAR shows their roofs, and one is shifted by hand. Roofs are fitted from the LIDAR as planar facets: area-weighted median error 0.22 m, with 7% of roof area more than 1 m off.
- **Lanes**: OSM centre lines, nudged at 42 points to run clear of house walls. No painted lines except on the A5012.
- **Walls**: by eye from photos for the King's Head, 8 and 10 High Street, the church and 10 buildings around Ember Lane. **Every other building's wall is a guess** drawn from a local mix (mostly limestone rubble with gritstone dressings, some render), as are all roof colours.
- **Market Cross**: positioned and sized from the LIDAR, shape from a photo. The number of steps (13) is from general knowledge, not counted.
- **Church steeple**: position and height from the LIDAR; battlements, bands and openings are simplified from photos.
- **Village rules** (`"rural": true`): no generated street lamps, pavements only where OSM maps them.
- **Garden and field walls**: mapped in OSM; assumed limestone. **Hedgerows**: traced from the LIDAR where OSM maps no boundary, so some are really scrub or unmapped drystone walls.
- **Trees**: positions and heights from the LIDAR canopy, generic shapes.

### Known gaps

- Five small unnamed buildings have roofs 3–6 m too high or low.
- Via Gellia Mills has a lumpy roof and one corner over the road edge.
- Two wall ends touch a lane.

## Rebuild

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/place.py fetch        # data/place.json is in the repo; or tools/osm_api.py for the map
.venv/bin/python tools/process.py
.venv/bin/python tools/check.py
.venv/bin/python tools/roof_check.py
```

Local choices (materials, tarmac, landmarks, start point, outline alignment) are in `data/place.json`; by-eye materials in `data/materials_by_photo.txt` and `data/materials_by_point.txt`.

## Publishing

`git push`, then `git subtree push --prefix game origin gh-pages`

Attribution: © OpenStreetMap contributors (ODbL); © Environment Agency (OGL); © Historic England (OGL); street objects © Mapillary contributors (CC BY-SA).
