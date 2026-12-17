"""Check the public structured exports used by UFO Global. No witness narratives."""
import collections, concurrent.futures, csv, io, json, urllib.request as http
from pathlib import Path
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
def inspect(name):
    try:
        rows=download(name)
        first=rows[0]
        info=first.get("properties",first)
        clean={key:str(val)[:115] for key,val in info.items() if key.lower() in ("id","date","datetime","source","source_key","shape","external_id","title","nara_id","location_precision","locationprecision","status","url","sourceurl","country","country_code","source_url","location_name","class","classification","year","durationsec","city","region","month","admin1","nara_url","place","first_page_image","lat","lon","lng","duration")}
        bins={k:collections.Counter(str(r.get("properties",r).get(k)) for r in rows).most_common(12) for k in info.keys() if k.lower() in ("country_code","country","shape","status","source_key","location_precision","locationprecision","coordinate_precision","classification")}
        return (name,len(rows),list(info.keys()),clean,bins)
    except Exception as ex: return (name,str(ex)[:200])
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for res in pool.map(inspect,FEEDS):
            print("FEED",json.dumps(res,ensure_ascii=False),flush=True)
