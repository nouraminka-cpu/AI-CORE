import json,urllib.request,zipfile,tarfile,io,os,shutil,glob,zstandard
u='https://conda.anaconda.org/conda-forge/win-64/'
d=json.load(open('repo.json')); a={**d.get('packages',{}),**d.get('packages.conda',{})}
want={'python':'3.8.20','bzip2':'1.0','libffi':'3.4','libsqlite':'3.46','libzlib':'1.3','openssl':'3.3','tk':'8.6.13','vc14_runtime':'14.4','ucrt':'10.0','xz':'5.2','vcomp14':'14.4','liblzma':'5.6'}
out='/tmp/pk/app/python'; os.makedirs(out,exist_ok=True)
for n,v in want.items():
    c=[(x.get('timestamp',0),k) for k,x in a.items() if x['name']==n and x['version'].startswith(v) and k.endswith('.conda') and (n!='python' or k.endswith('cpython.conda'))]
    if not c: print('skip',n); continue
    k=max(c)[1]; z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u+k,timeout=200).read()))
    for m in z.namelist():
        if m.startswith('pkg-'):
            tarfile.open(fileobj=zstandard.ZstdDecompressor().stream_reader(z.read(m)),mode='r|').extractall(out)
    print(k)
for dll in glob.glob(out+'/Library/bin/*.dll'):
    shutil.copy(dll,out+'/DLLs'); shutil.copy(dll,out)
for p in ('Lib/test','Lib/idlelib','Lib/ensurepip','Lib/site-packages','include','libs','Tools','conda-meta','info','Library/include','Library/share'):
    shutil.rmtree(f'{out}/{p}',ignore_errors=True)
