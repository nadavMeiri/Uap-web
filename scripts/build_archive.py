"""Build the UFO Global metadata archive. No NUFORC narratives, media or observer details."""
from archive_sources import FEEDS, PARTS, download
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import csv,io,zipfile,json,urllib.request as net, math, re, hashlib, gzip,sys,datetime
from urllib.parse import urlparse
now=datetime.date.today().isoformat()
out=Path("data");out.mkdir(exist_ok=True)
skip=Counter();locations={};records={};refs={};features={};groups=Counter();meta={}
def clean(s,n=115):
    return ' '.join(re.sub(r'[\x00-\x1f\x7f|<>]',' ',str(s or '')).split())[:n]
def url(s):
    s=(s or '').strip()
    try:
        p=urlparse(s)
        if p.scheme in ('https','http') and p.hostname and not p.username and not re.search(r'[\s<>"\\]',s):return s
    except ValueError:pass
    return ''
def num(v):
    try:return float(v)
    except (TypeError,ValueError):return None
def point(lat,lon):
    a,b=num(lat),num(lon)
    if a is None or b is None or not (-90<=a<=90 and -180<=b<=180) or abs(a)+abs(b)<.00001:return None,None
    return round(a,2),round(b,2)
def when(s):
    x=str(s or '')[:10]
    if not re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?',x) or x>now:return ''
    try:datetime.date.fromisoformat((x+'-01-01')[:10]);return x
    except ValueError:return ''
def geonames(name):
    req=net.Request('https://download.geonames.org/export/dump/'+name,headers={'User-Agent':'UFOGlobal/1.0 (+https://github.com/nadavMeiri/Uap-web)'})
    with net.urlopen(req,timeout=75) as stream:return stream.read(70000000)
isos={};names={};continents={};towns=defaultdict(list)
for line in geonames('countryInfo.txt').decode().splitlines():
    if not line or line.startswith('#'):continue
    row=line.split('\t')
    if len(row)<9:continue
    iso,iso3=row[:2];isos[iso]=iso;isos[iso3]=iso;names[row[4]]=iso;continents[iso]=row[8]
names.update({'USA':'US','Republic of South Africa':'ZA','Belorus':'BY','Taiwan China':'TW','Kazakh Republic':'KZ','Uzbek Republic':'UZ','Turkmen Republic':'TM','Tadzhik Republic':'TJ','Antarctic below 70 degrees South':'AQ','Turkey':'TR','Russia':'RU','Ivory Coast':'CI','Iran':'IR','Bolivia':'BO','Venezuela':'VE'})
def cell(lat,lon):return math.floor(lat*5),math.floor(lon*5)
with zipfile.ZipFile(io.BytesIO(geonames("cities5000.zip"))) as z:
    for line in z.open('cities5000.txt'):
        row=line.decode().strip().split('\t')
        if len(row)<15:continue
        la,lo=float(row[4]),float(row[5])
        towns[cell(la,lo)].append((la,lo,row[8],row[1],row[10],int(row[14] or 0)))
@lru_cache(None)
def near(la,lo,cc):
    if la is None:return ''
    y,x=cell(la,lo);m=math.cos(la*math.pi/180);best=None;score=7.
    for i in range(y-1,y+2):
        for j in range(x-2,x+3):
            for lat,lon,c,t,st,p in towns.get((i,j),()):
                if c!=cc:continue
                dist=111.2*math.hypot(la-lat,(lo-lon)*m)
                if dist<score:
                    score=dist;best=t+(', '+st if c=='US' and st.isalpha() else '')
    return clean(best,70)
def geo(la,lo,cc,place,quality):
    la,lo=point(la,lo);cc=isos.get(cc,'')
    if quality in ('country','none','unlocated') or la is None:la=lo=None;quality='none'
    if quality=='near':
        place=near(la,lo,cc)
        if not place:quality='city'
    key=(la,lo,cc,clean(place,94),quality)
    return locations.setdefault(key,len(locations))
def add(key,dt,g,*fields):
    if key in records:skip['duplicate id']+=1;return
    if not re.fullmatch('[nbhfk][0-9]+',key):skip['invalid id']+=1;return
    arr=[key,when(dt),g,*fields]
    while len(arr)>3 and (arr[-1]=='' or arr[-1] is None):arr.pop()
    records[key]=arr;groups[key[0]]+=1
def feed(k):
    rows=download(k);meta[k]={'count':len(rows),'url':FEEDS[k]};return rows
for part in PARTS:
    for rec in feed(part):
        p=rec['properties'];u=p.get('sourceUrl','')
        mid=re.search(r'^https?://(?:www\.)?nuforc\.org/sighting/\?id=(\d+)',u)
        if not mid:skip['NUFORC missing id']+=1;continue
        dt=str(p.get('datetime') or '')
        if not when(dt):skip['NUFORC undated']+=1;continue
        coord=(rec.get('geometry') or {}).get('coordinates') or [None,None]
        lon,lat=coord[:2];cc=isos.get(p.get('country'),'')
        g=geo(lat,lon,cc,'','near')
        d=num(p.get('durationSec'));d=round(d,3) if d is not None and 0<d<31536000 else None
        if d and int(d)==d:d=int(d)
        shape=clean(p.get('shape'),30).lower()
        tm=dt[11:16] if re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d',dt) else ''
        add('n'+mid[1],dt,g,shape,d,{'explained':'e','hoax':'h'}.get(p.get('status'),''),tm)
for r in feed('bluebook'):
    id=r['nara_id']
    if not id.isdigit() or not r['nara_url'].endswith('/'+id):skip['invalid NAID']+=1;continue
    pl=clean(r.get('place'));code=r.get('country_code','')
    if re.match(r'^(\[?blank\]?|unknown|no location)$',pl,re.I):pl=''
    st=clean(r.get('admin1'),12)
    if pl and st and code=='US' and st not in pl.split(', '):pl+=', '+st
    dt=r.get('year','')
    if r.get('month','').isdigit() and 1<=int(r['month'])<=12:dt+='-'+r['month'].zfill(2)
    g=geo(r.get('lat'),r.get('lon'),code,pl,r.get('location_precision','none'))
    add('b'+id,dt,g,int(num(r.get('pages')) or 0),clean(r.get('title'),105))
fr={str(i['properties']['id']).split('-')[-1]:i for i in feed('geipan')}
for r in feed('public'):
    origin=r.get('source_key')
    if origin=='us_nara_bluebook':
        if 'b'+r['external_id'].split('-')[-1] in records:skip['Blue Book same NAID']+=1
        else:skip['alternative Blue Book index omitted']+=1
        continue
    pl=clean(r.get('location_name'));cc=r.get('country_code','')
    la,lo=r.get('latitude'),r.get('longitude');d=when(r.get('observed_at'));ref=r.get('source_url') or ''
    if origin=='hatch':
        if cc in ('The Moon','Pluto','Neptune','Mars','Earth Orbit or seen from space stations/capsules'):skip['not terrestrial']+=1;continue
        code=names.get(cc,'')
        if not code and cc=='Great Britain and Ireland':
            if re.search(r'\b(ENG|ENGLAND|UK|SCOTLAND|WALES|SCOT|U.K.)\b',pl):code='GB'
            elif 'IRELAND' in pl and 'NORTH' not in pl:code='IE'
        if not code and cc not in ('','?'):pl+=' · '+cc
        qual='area' if not re.search('LOCATION UNKNOWN|UNKNOWN LOCATION|UNSPECIFIED',pl,re.I) else 'none'
        g=geo(la,lo,code,pl,qual)
        # Keep publication names only. Drop contacts, URLs, street addresses and prose.
        citation=re.split(r'[:;<@/]|\s\(|\.{2,}|\d{4,}',ref.strip())[0].strip()
        if re.search(r'\.com|www\.|\bat\b|\bvia\b|[0-9]{3}|e-mail|\bP\.?O\.?( Box)?\b',citation,re.I):citation=''
        citation=clean(citation,52) if len(citation)>2 else ''
        ix=refs.setdefault(citation,len(refs)) if citation else None
        add('h'+r['external_id'].split('_')[-1],d,g,ix)
    elif origin=='fr_cnes_geipan':
        id=r['external_id'].split('-')[-1]
        other=fr.pop(id,{}).get('properties',{})
        clas=other.get('class','') if other.get('datetime','')[:4]==d[:4] else ''
        if clas:skip['GEIPAN matched for classification']+=1
        if other.get('datetime') and d.startswith(other['datetime']):d=other['datetime']
        path=re.search(r'/cas/([0-9-]+)',ref)
        g=geo(la,lo,cc,pl,'place')
        add('f'+id,d,g,clas,path[1] if path else '',clean(other.get('region')))
    elif origin=='uk_national_archives':
        id=re.sub('[^0-9]','',r['observed_at'][:10])
        g=geo(la,lo,'GB',pl,'none' if 'multiple' in pl.lower() else 'area')
        add('k'+id,d,g,clean(r['title']),clean(r['external_id']))
for id,entry in fr.items():
    p=entry['properties'];lo,la=entry['geometry']['coordinates'][:2];region=clean(p.get('region'))
    add('f'+id,p.get('datetime'),geo(la,lo,'FR',region,'region'),p.get('class',''),'',region)
def links(ls):
    return [[clean(x,110),url(v)] for x,v in ls if url(v)][:10]
programs=[];releases=[]
for p in feed('programmes'):
    ll=links(re.findall(r'([^|<>]+)\s*<([^>]+)>',p['sources']))
    programs.append([p['country'].upper(),clean(p['name']),p['start'],p['end'],clean(p['agency'],180),clean(p['did'],600),clean(p['found'],600),ll])
for p in feed('releases'):
    ll=links([('Source',p['url'])]+[(a['name'],a['url']) for a in (p['links'] or []) if isinstance(a,dict) and 'url' in a and 'name' in a])
    releases.append([p['country'].upper(),clean(p['title'],160),p['date'],clean(p['period']),clean(p['agency'],180),clean(p['summary'],530),'',ll])
places=list(locations.keys());rows=sorted(records.values(),key=lambda a:a[1],reverse=True)
country=Counter(places[v[2]][2] for v in rows);country.pop('',None)
points={(a,b) for a,b,*_ in places if a is not None}
mapped=sum(places[v[2]][0] is not None for v in rows)
assert len(rows)>150000 and len(country)>90 and len(points)>10000 and all(0<=r[2]<len(places) for r in rows)
assert groups['n']>120000 and groups['b']>9500 and groups['h']>15000 and groups['f']>2000
assert len(programs)>25 and len(releases)>30
def encode(obj):return json.dumps(obj,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
manifest=dict(schema=1,updated=now,total=len(rows),mapped=mapped,points=len(points),countries=len(country),sources=meta,counts=groups,skipped=skip,
              coverage={k:sum(1 for r in rows if places[r[2]][2]==k) for k in ['IL','AU','AR','JP','BR','ZA','FR','IN','CN','NZ','US','GB','AQ']},
              dates={k:[min(v),max(v)] for k in groups if (v:=[r[1] for r in rows if r[0][0]==k and r[1]])},
              programCount=len(programs),releaseCount=len(releases),files=[])
for kind,items,step in [('info',[dict(publications=list(refs),programs=programs,releases=releases,continents=continents)],1),('places',places,11500),('records',rows,7200)]:
    for i in range(0,len(items),step):
        part=items[i:i+step]
        payload=encode(part)
        name=f'{kind}-{i//step:02}.json'
        manifest['files'].append([name,len(part),len(payload),hashlib.sha256(payload).hexdigest()])
        (out/name).write_bytes(payload)
(out/'manifest.json').write_bytes(encode(manifest))
print('RESULT:',{k:v for k,v in manifest.items() if k not in ('files','sources')})
print('RESULT: size, compressed estimate',sum(x[2] for x in manifest['files']),sum(len(gzip.compress(p.read_bytes())) for p in out.glob('*.json')))
print('RESULT: shapes',Counter(v[3] for v in rows if v[0][0]=='n' and len(v)>3).most_common(50))
