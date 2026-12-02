import os; os.makedirs("src", exist_ok=True); os.makedirs("zips", exist_ok=True)
# needs Python 3.9+; run count_plugins.py first, it writes src/wp2.json
import json,random,io,zipfile,os,subprocess,urllib.request,time,shutil,re,collections
P=json.load(open('src/wp2.json'))
pop=sorted(s for s,v in P.items() if v[0]>=1000 and v[3]<='2020')
random.seed(2706);S=random.sample(pop,100);W=os.path.abspath('oldphp');shutil.rmtree(W,ignore_errors=True);os.makedirs(W)
open('tok.php','w').write(r'''<?php
// reads file names from stdin, prints calls of removed global functions; never includes the files
$rm=array_flip(['each','create_function','get_magic_quotes_gpc','get_magic_quotes_runtime','set_magic_quotes_runtime','money_format','ereg','eregi','ereg_replace','eregi_replace','split','spliti','mysql_connect','mysql_query','mysql_fetch_array','mysql_fetch_assoc','mysql_real_escape_string','mysql_error','mcrypt_encrypt','mcrypt_decrypt','convert_cyr_string','hebrevc','restore_include_path','ezmlm_hash','gmp_random','jpeg2wbmp','png2wbmp','image2wbmp','ldap_sort','fgetss','gzgetss']);
while(($f=fgets(STDIN))!==false){$f=rtrim($f,"\n");$t=array_values(array_filter(@token_get_all(file_get_contents($f)),fn($x)=>!is_array($x)||!in_array($x[0],[T_WHITESPACE,T_COMMENT,T_DOC_COMMENT])));
foreach($t as $i=>$x){if(!is_array($x)||!in_array($x[0],[T_STRING,T_NAME_FULLY_QUALIFIED]))continue;$n=strtolower(ltrim($x[1],'\\'));if(!isset($rm[$n])||($t[$i+1]??'')!=='(')continue;$p=$t[$i-1]??'';if(is_array($p)&&in_array($p[0],[T_OBJECT_OPERATOR,T_NULLSAFE_OBJECT_OPERATOR,T_DOUBLE_COLON,T_FUNCTION,T_NEW]))continue;echo $f,"\t",$n,"\n";}}
''')
R={}
for s in S:
  try: z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f'https://downloads.wordpress.org/plugin/{s}.zip',headers={'User-Agent':'haibike-nova/1.0'}),timeout=120).read()))
  except Exception as e: R[s]={'err':str(e)}; continue
  d=f'{W}/{s}';os.makedirs(d);fs=[]
  for k,i in enumerate(i for i in z.infolist() if i.filename.lower().endswith('.php') and i.file_size<3e6):
    p=f'{d}/{k}.php';open(p,'wb').write(z.read(i));fs.append(p)
  bad=[];
  for k in range(0,len(fs),200):
    o=subprocess.run(['php','-n','-d','display_errors=1','-d','error_reporting=E_ALL','-l',*fs[k:k+200]],capture_output=True,text=True,errors='replace').stdout
    bad+=re.findall(r'(?:Parse|Fatal) error: +(.*?) in ',o)
  t=subprocess.run(['php','-n','tok.php'],input='\n'.join(fs),capture_output=True,text=True,errors='replace').stdout
  R[s]={'files':len(fs),'fatal':bad,'removed':sorted({l.split('\t')[1] for l in t.splitlines() if '\t' in l}),'year':P[s][3],'inst':P[s][0]};time.sleep(.3)
shutil.rmtree(W);json.dump(R,open('src/oldphp.json','w'))
ok=[r for r in R.values() if 'err' not in r and r['files']]
print('pop',len(pop),'read',len(ok),'compile fatal',sum(bool(r['fatal']) for r in ok),'removed fn',sum(bool(r['removed']) for r in ok),'either',sum(bool(r['fatal'] or r['removed']) for r in ok))
print(collections.Counter(x[:70] for r in ok for x in set(r['fatal'])).most_common(8));print(collections.Counter(x for r in ok for x in r['removed']).most_common(10))
