"""Download the public structured exports used by UFO Global. No witness narratives."""
import csv, io, json, urllib.request as http
BASE = "https://encounteratlas.com/datasets/files/"
ATLAS = "https://theuapatlas.com/data/"
PARTS = ["pre-1990", "1990s", "2000s", "2010s", "2020s"]
FEEDS = {
    "bluebook": BASE + "project-blue-book-case-files.csv",
    "programmes": BASE + "government-ufo-programmes.csv",
    "releases": BASE + "official-ufo-releases.json",
    "geipan": ATLAS + "geipan.geojson",
    "public": "https://www.uapdrop.com/rest/v1/public/sightings.csv",
    **{p: ATLAS+"sightings/"+p+".geojson" for p in PARTS},
}
def download(name):
    url=FEEDS[name]
    req=http.Request(url,headers={"User-Agent":"UFOGlobal/1.0 (+https://github.com/nadavMeiri/Uap-web)"})
    with http.urlopen(req, timeout=65) as response:
        raw=response.read(160_000_000)
    if len(raw)>=160_000_000: raise ValueError("oversize feed")
    text=raw.decode("utf-8-sig")
    if url.endswith(".csv"):
        csv.field_size_limit(2000000)
        return list(csv.DictReader(io.StringIO(text)))
    js=json.loads(text)
    return js.get("features",[]) if isinstance(js,dict) else js
