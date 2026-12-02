import os; os.makedirs("src", exist_ok=True); os.makedirs("zips", exist_ok=True)
# needs Python 3.9+; run count_plugins.py first, it writes src/wp2.json
# reads plugin zips as data (zipfile only), lists bundled PHP/JS libs, asks OSV for known vulnerabilities
import json,random,io,zipfile,re,urllib.request,collections,sys,time
P=json.load(open('src/wp2.json'))
pop=sorted(s for s,v in P.items() if 1000<=v[0]<100000 and v[3]=='2026' and (v[4] or v[1]=='commercial'))
random.seed(2706);S=random.sample(pop,int(sys.argv[1]))
U={'User-Agent':'haibike-nova/1.0','content-type':'application/json'}
B=[('dompurify',rb'DOMPurify (\d+\.\d+\.\d+)'),('select2',rb'Select2 (4\.\d+\.\d+)'),('chart.js',rb'Chart\.js v?(\d+\.\d+\.\d+)'),('moment',rb'//! moment\.js\s*(?://! version : (\d+\.\d+\.\d+))'),('lodash',rb'@license\s+\* (?:Lodash|lodash) (\d+\.\d+\.\d+)'),('bootstrap',rb'Bootstrap v(\d\.\d+\.\d+)'),('swiper',rb'Swiper (\d+\.\d+\.\d+)'),('jquery-ui',rb'jQuery UI - v(1\.\d+\.\d+)'),('jquery-validation',rb'jQuery Validation Plugin v?(1\.\d+\.\d+)'),('datatables.net',rb'DataTables (1\.\d+\.\d+)'),('jquery',rb'jQuery (?:JavaScript Library )?v(\d\.\d+\.\d+)'),('sweetalert2',rb'sweetalert2 v(\d+\.\d+\.\d+)'),('axios',rb'[Aa]xios v(\d+\.\d+\.\d+)'),('vue',rb'Vue\.js v(\d\.\d+\.\d+)'),('handlebars',rb'handlebars v(\d\.\d+\.\d+)'),('tinymce',rb'TinyMCE version (\d\.\d+\.\d+)'),('jspdf',rb'jsPDF[^\n]{0,60}?Version (\d\.\d+\.\d+)')]
R={}
for s in S:
  try: z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f'https://downloads.wordpress.org/plugin/{s}.zip',headers=U),timeout=120).read()))
  except Exception as e: R[s]={'err':str(e)}; continue
  L=set()
  for i in z.infolist():
    n=i.filename
    if n.endswith('vendor/composer/installed.json') and i.file_size<5e6:
      try:
        j=json.loads(z.read(i))
        for p in (j.get('packages') if isinstance(j,dict) else j): L.add(('Packagist',p['name'],p['version'].lstrip('v')))
      except Exception: pass
    elif n.endswith('.js') and i.file_size<4e6:
      b=z.read(i)
      for k,rx in B:
        m=re.search(rx,b[:4000] if k in('jquery','swiper','vue','select2','chart.js') else b)
        if m: L.add(('npm',k,m.group(1).decode()))
  R[s]={'libs':sorted(L)}; time.sleep(.3)
allp=sorted({tuple(l) for r in R.values() for l in r.get('libs',[])})
V={}
for i in range(0,len(allp),500):
  q={'queries':[{'package':{'ecosystem':e,'name':n},'version':v} for e,n,v in allp[i:i+500]]}
  j=json.load(urllib.request.urlopen(urllib.request.Request('https://api.osv.dev/v1/querybatch',data=json.dumps(q).encode(),headers=U),timeout=60))
  for p,r in zip(allp[i:i+500],j['results']): V[p]=[x['id'] for x in r.get('vulns',[])]
ok={s:r for s,r in R.items() if 'libs' in r}
h=[s for s,r in ok.items() if any(V[tuple(l)] for l in r['libs'])]
print('population',len(pop),'sample',len(S),'read',len(ok),'with detected libs',sum(bool(r['libs']) for r in ok.values()),'with composer manifest',sum(any(l[0]=='Packagist' for l in r['libs']) for r in ok.values()),'with >=1 lib version listed in OSV',len(h))
c=collections.Counter(l[1]+'@'+l[2] for s in h for l in ok[s]['libs'] if V[tuple(l)]);print(c.most_common(25))
json.dump({'R':R,'V':{'|'.join(k):v for k,v in V.items()}},open('src/scan.json','w'))
