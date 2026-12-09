import json, urllib.request, urllib.parse, sys, time
from collections import Counter
UA={'User-Agent':'trip-map-labels/1.0 (https://github.com/herzshoham/trip-map)'}
SERVERS=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter']
def post(url,data,timeout=300):
    req=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode(),headers=UA)
    return urllib.request.urlopen(req,timeout=timeout).read().decode('utf-8')
def overpass(query):
    for attempt in range(4):
        for s in SERVERS:
            try:
                t=post(s,{'data':query})
                if len(t.strip().split('\n'))>50: return t
                print('empty from',s,file=sys.stderr)
            except Exception as e: print('fail',s,e,file=sys.stderr)
            time.sleep(15)
    return ''
def sparql(q):
    for attempt in range(3):
        try:
            req=urllib.request.Request('https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':q,'format':'json'}),headers={**UA,'Accept':'application/sparql-results+json'})
            return json.loads(urllib.request.urlopen(req,timeout=120).read())['results']['bindings']
        except Exception as e: print('sparql fail',e,file=sys.stderr); time.sleep(20)
    return []
out=[]; seen=set()
def add(lat,lng,name,typ,pop):
    k=(round(lat,1),round(lng,1),name)
    if k in seen: return
    seen.add(k); out.append([round(lat,3),round(lng,3),name,typ,pop])
H='[out:csv(::lat,::lon,"name:he",place,population;false;"|")][timeout:280];'
TYP={'country':0,'city':1,'town':2,'village':3}
for sel in ['node["place"="country"]["name:he"];out;','node["place"="city"]["name:he"];out;','node["place"="town"]["name:he"];out;','node["place"="village"]["name:he"];out;']:
    txt=overpass(H+sel); print(sel,len(txt.strip().split('\n')) if txt else 0)
    for line in txt.strip().split('\n'):
        a=line.split('|')
        if len(a)<4 or not a[2]: continue
        try: lat=float(a[0]); lng=float(a[1])
        except: continue
        pop=''.join(ch for ch in (a[4] if len(a)>4 else '') if ch.isdigit())
        add(lat,lng,a[2],TYP.get(a[3],2),int(pop[:10]) if pop else 0)
# Wikidata: settlements with Hebrew labels that OSM lacks
WD={'Q515':1,'Q1549591':1,'Q3957':2,'Q15284':2,'Q532':3,'Q486972':3,'Q1637706':1,'Q200250':1,'Q5119':1}
for qid,typ in WD.items():
    rows=sparql(f'''SELECT ?l ?coord (MAX(?p) AS ?pop) WHERE {{ ?c wdt:P31 wd:{qid}; wdt:P625 ?coord; rdfs:label ?l. FILTER(LANG(?l)="he") OPTIONAL {{ ?c wdt:P1082 ?p }} }} GROUP BY ?l ?coord''')
    print('wikidata',qid,len(rows))
    for r in rows:
        try:
            lng,lat=map(float,r['coord']['value'].replace('Point(','').replace(')','').split())
            pop=int(float(r.get('pop',{}).get('value',0) or 0))
        except: continue
        t=typ
        if t==1 and pop and pop<100000: t=2
        if t==3 and pop>20000: t=2
        add(lat,lng,r['l']['value'],t,pop)
c=Counter(x[3] for x in out); print(len(out),c)
if c[0]<100 or c[1]<1000 or c[2]<1000: raise SystemExit('too few labels')
json.dump(out,open('labels.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
