import os; os.makedirs("src", exist_ok=True); os.makedirs("zips", exist_ok=True)
import json,urllib.request,time,re,collections
P={}
def q(p):
  u='https://api.wordpress.org/plugins/info/1.2/?action=query_plugins&request[browse]=popular&request[per_page]=250&request[page]=%d'%p+''.join('&request[fields][%s]=%d'%(f,v) for f,v in dict(active_installs=1,business_model=1,short_description=1,icons=0,sections=1,last_updated=1,ratings=0).items())
  return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'haibike-nova/1.0'}),timeout=90))
rx=re.compile(r'\b(pro|premium) (version|features|plugin|add-?ons?|edition|plan|license)|upgrade to (pro|premium)|(go|get) (pro|premium)\b',re.I)
bad=0
for p in range(1,31):
  try: j=q(p)
  except Exception as e: print(p,e); bad+=1; continue
  for x in j['plugins']:
    d=(x.get('short_description') or '')+str((x.get('sections') or {}).get('description',''))+str(x.get('description') or '')
    P[x['slug']]=(int(x['active_installs']),x['business_model'],x['author_profile'],x['last_updated'][:4],bool(rx.search(d)),len(d))
  time.sleep(1)
print(len(P),'failed pages',bad,'with text',sum(v[5]>300 for v in P.values()))
json.dump(P,open('src/wp2.json','w'))
for lo,hi in((1000,10**9),(1000,100000),(5000,100000)):
  s=[v for v in P.values() if lo<=v[0]<hi and v[3]=='2026' and (v[4] or v[1]=='commercial')]
  print(lo,hi,'plugins',len(s),'authors',len({v[2] for v in s}))
