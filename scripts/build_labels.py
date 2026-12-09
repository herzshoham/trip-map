import json, urllib.request, urllib.parse, sys, time
SERVERS=['https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter']
def q(query):
    for attempt in range(3):
        for s in SERVERS:
            try:
                data=urllib.parse.urlencode({'data':query}).encode()
                req=urllib.request.Request(s,data=data,headers={'User-Agent':'trip-map-labels/1.0 (github.com/herzshoham/trip-map)'})
                return urllib.request.urlopen(req,timeout=300).read().decode('utf-8')
            except Exception as e:
                print('fail',s,e,file=sys.stderr); time.sleep(10)
    raise SystemExit('overpass failed')
H='[out:csv(::lat,::lon,"name:he",place,population;false;"|")][timeout:280];'
out=[]
for sel in ['node["place"~"^(country|city)$"]["name:he"];out;','node["place"="town"]["name:he"];out;']:
    txt=q(H+sel)
    for line in txt.strip().split('\n'):
        a=line.split('|')
        if len(a)<4 or not a[2]: continue
        try: lat=round(float(a[0]),3); lng=round(float(a[1]),3)
        except: continue
        pop=''.join(ch for ch in (a[4] if len(a)>4 else '') if ch.isdigit())
        out.append([lat,lng,a[2],{'country':0,'city':1,'town':2}.get(a[3],2),int(pop) if pop else 0])
print(len(out),'labels')
if len(out)<500: raise SystemExit('too few labels')
json.dump(out,open('labels.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
