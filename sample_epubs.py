import os; os.makedirs("src", exist_ok=True); os.makedirs("zips", exist_ok=True)
import json,urllib.request,random,io,zipfile,re,collections,time
U={'User-Agent':'haibike-nova/1.0','content-type':'application/json'}
def g(q): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.thoth.pub/graphql',data=json.dumps({'query':q}).encode(),headers=U),timeout=90))['data']
A=[]
for o in range(0,2500,250):
  A+=g('{publications(limit:250,offset:%d,publicationTypes:[EPUB]){publicationId accessibilityStandard locations{fullTextUrl canonical} work{workType workStatus publicationDate imprint{publisher{publisherName}}}}}'%o)['publications'];time.sleep(1)
json.dump(A,open('src/thoth.json','w'))
A=[a for a in A if a['work']['workStatus']=='ACTIVE' and a['work']['workType'] in('MONOGRAPH','EDITED_BOOK','TEXTBOOK')]
pub=lambda a:a['work']['imprint']['publisher']['publisherName']
c=collections.Counter(map(pub,A));print('books with EPUB',len(A),'publishers',len(c),'accessibilityStandard set',sum(bool(a['accessibilityStandard']) for a in A),c.most_common(12))
by=collections.defaultdict(list)
for a in sorted(A,key=lambda a:a['publicationId']):
  u=[l['fullTextUrl'] for l in a['locations'] if l['fullTextUrl'] and 'oapen' not in l['fullTextUrl'] and 'doab' not in l['fullTextUrl']]
  if u: by[pub(a)].append((u[0],a['work']['publicationDate'],a['publicationId']))
print('publishers with direct link',len(by))
random.seed(2706);S=[]
for p in sorted(by): S+=[(p,)+x for x in random.sample(by[p],min(3,len(by[p])))]
R=[]
for p,u,d,i in S:
  r={'pub':p,'url':u,'date':d,'id':i}
  try:
    b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'haibike-nova/1.0'}),timeout=60).read(80_000_000)
    z=zipfile.ZipFile(io.BytesIO(b));n=z.namelist();opf=z.read([x for x in n if x.endswith('.opf')][0]).decode('utf8','ignore')
    r['meta']=sorted(set(re.findall(r'schema:(accessMode|accessibilityFeature|accessibilityHazard|accessibilitySummary|accessModeSufficient)',opf)));r['conf']=bool(re.search(r'conformsTo|epub-a11y',opf));r['ver']=(re.search(r'<package[^>]*version="([\d.]+)"',opf) or [0,'?'])[1]
    r['lang']=r['img']=r['noalt']=r['empty']=r['docs']=r['junk']=0
    for x in n:
      if re.search(r'\.x?html?$',x):
        t=z.read(x).decode('utf8','ignore');r['docs']+=1;r['lang']+=bool(re.search(r'<html[^>]*\blang=',t))
        for im in re.findall(r'<img\b[^>]*>',t):
          r['img']+=1;m=re.search(r'\balt\s*=\s*("([^"]*)"|\'([^\']*)\')',im)
          if not m: r['noalt']+=1
          else:
            v=(m[2] or m[3] or '').strip()
            if not v: r['empty']+=1
            elif re.fullmatch(r'(image|img|figure|picture|cover|\d+|[\w\-. ]+\.(jpe?g|png|gif|svg)|image\d*|figure ?\d*[\d.]*|.{0,3})',v,re.I): r['junk']+=1
  except Exception as e: r['err']=type(e).__name__+str(e)[:60]
  R.append(r);time.sleep(.5)
json.dump(R,open('src/epub.json','w'))
ok=[r for r in R if 'err' not in r];print('sample',len(S),'read',len(ok),'publishers read',len({r['pub'] for r in ok}),collections.Counter(r['err'][:40] for r in R if 'err' in r))
f=lambda k:sum(map(k,ok))
print('no a11y metadata',f(lambda r:not r['meta']),'no conformance claim',f(lambda r:not r['conf']),'epub2',f(lambda r:r['ver'].startswith('2')))
im=[r for r in ok if r['img']>=3];print('>=3 images',len(im),'some img without alt attr',sum(r['noalt']>0 for r in im),'>=half images missing/empty/junk alt',sum((r['noalt']+r['empty']+r['junk'])*2>=r['img'] for r in im),'images',sum(r['img'] for r in ok),'bad',sum(r['noalt']+r['empty']+r['junk'] for r in ok))
print('publishers whose sampled books all lack metadata',sum(all(not r['meta'] for r in ok if r['pub']==p) for p in {r['pub'] for r in ok}))
