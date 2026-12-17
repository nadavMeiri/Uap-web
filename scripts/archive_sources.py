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
        groups=collections.defaultdict(list)
        for r in rows:
            groups[r.get('source_key',name)].append(r)
        out=[]
        for k,data in groups.items():
            sample=data[len(data)//2]
            cut=lambda r:{a:(str(b)[:220] if a not in {'geometry','properties'} else b) for a,b in r.items() if a not in ['summary','did','found']}
            if 'properties' in sample: sample={**sample['properties'],'point':sample['geometry']['coordinates']}
            out.append([k,len(data),cut(sample)])
            if k in ['hatch','fr_cnes_geipan','uk_national_archives','us_nara_bluebook']:
                out.append([[r["external_id"],r["location_name"],r["country_code"],r["latitude"],r["longitude"],r["observed_at"],r["source_url"][:112]] for r in (data[:2]+data[-1:]+data[750:751]+[v for v in data if 'israel' in v['country_code'].lower()][:1])])
                out.append(collections.Counter(r['country_code'] for r in data).most_common())
            if name=='2020s': out.append([max(o['properties']['datetime'] or '' for o in rows),collections.Counter(o['properties'].get("country") or "--" for o in rows).most_common(210)])
            if name=='geipan': out.append(collections.Counter(o['properties'].get("class") for o in rows).most_common())
        return out
    except Exception as ex: return (name,str(ex)[:200])
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for res in pool.map(inspect,["bluebook","public","geipan","2020s","programmes","releases"]):
            print("FEED",json.dumps(res,ensure_ascii=False),flush=True)
