"""Fallback when Overpass is down: read the tile from the OpenStreetMap API (one small request) and
write the same osm.json / osm_street.json that the Overpass queries in sources.py would give.

  osm_api.py            -> data/osm.json, data/osm_street.json   (tiles up to ~2.5 km; API limit 50,000 nodes)
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sources as S

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def rx(p, v):
    return bool(v) and re.search(p, v) is not None


def in_map(t, g):
    way, rel = t == "way", t == "relation"
    return ((way and any(k in g for k in ("highway", "building", "waterway", "water", "landuse", "leisure", "railway")))
            or (rel and ("building" in g or "landuse" in g))
            or ((way or rel) and g.get("natural") == "water")
            or (way and (rx("wood|scrub|grassland|wetland", g.get("natural")) or g.get("amenity") == "parking"))
            or (t == "node" and g.get("natural") == "tree"))


def in_street(t, g):
    if t == "node":
        return (any(k in g for k in ("shop", "amenity", "tourism", "office", "craft", "man_made", "historic"))
                or rx("street_lamp|crossing|traffic_signals|bus_stop|give_way|stop", g.get("highway"))
                or rx("bollard|gate", g.get("barrier")))
    return t == "way" and ("shop" in g or rx("wall|fence|hedge|retaining_wall|city_wall", g.get("barrier")))


def main():
    s, w, n, e = json.load(open(os.path.join(D, "place.json")))["bbox_ll"].split(",")
    raw = S.get(f"https://api.openstreetmap.org/api/0.6/map.json?bbox={w},{s},{e},{n}", timeout=60, tries=3)
    els = json.loads(raw)["elements"]
    node = {x["id"]: {"lat": x["lat"], "lon": x["lon"]} for x in els if x["type"] == "node"}
    south, west, north, east = map(float, (s, w, n, e))
    inside = lambda p: south <= p["lat"] <= north and west <= p["lon"] <= east
    geom = {}
    for x in els:
        if x["type"] == "way":
            geom[x["id"]] = [node[i] for i in x["nodes"] if i in node]
    out = {"osm.json": [], "osm_street.json": []}
    lost = 0
    for x in els:
        t, g = x["type"], x.get("tags", {})
        if t == "node" and not inside(node[x["id"]]):
            continue
        o = {k: x[k] for k in ("type", "id", "lat", "lon", "nodes") if k in x}
        o["tags"] = g
        if t == "way":
            o["geometry"] = geom[x["id"]]
        if t == "relation":
            o["members"] = []
            for m in x["members"]:
                m = dict(m)
                if m["type"] == "way" and m["ref"] in geom:
                    m["geometry"] = geom[m["ref"]]
                elif m["type"] == "way" and in_map(t, g):
                    lost += 1        # member way lies wholly outside the tile
                    continue
                o["members"].append(m)
        for f, keep in (("osm.json", in_map), ("osm_street.json", in_street)):
            if keep(t, g):
                out[f].append(o)
    for f, v in out.items():
        json.dump({"elements": v}, open(os.path.join(D, f), "w"))
        print(f, len(v), "elements")
    print("relation member ways outside the tile, dropped:", lost)


if __name__ == "__main__":
    main()
