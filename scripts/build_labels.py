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
from collections import Counter
for sel in ['node["place"="country"]["name:he"];out;','node["place"="city"]["name:he"];out;','node["place"="town"]["name:he"];out;']:
    for tries in range(4):
        txt=q(H+sel)
        if len(txt.strip().split(chr(10)))>50: break
        print('empty result, retrying', file=sys.stderr); time.sleep(60)
    print(sel, len(txt.strip().split(chr(10))), 'rows')
    for line in txt.strip().split('\n'):
        a=line.split('|')
        if len(a)<4 or not a[2]: continue
        try: lat=round(float(a[0]),3); lng=round(float(a[1]),3)
        except: continue
        pop=''.join(ch for ch in (a[4] if len(a)>4 else '') if ch.isdigit())
        out.append([lat,lng,a[2],{'country':0,'city':1,'town':2}.get(a[3],2),int(pop) if pop else 0])
print(len(out),'labels')
c=Counter(x[3] for x in out); print(c)
if c[0]<100 or c[1]<500 or c[2]<1000: raise SystemExit('too few labels')
json.dump(out,open('labels.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
