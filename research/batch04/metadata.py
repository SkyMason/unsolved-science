"""Read the scientific tables and wave headers needed to define the analysis."""
import io, json, os, re, tempfile, zipfile, hashlib, pathlib
from urllib.parse import urljoin
import requests
import netCDF4
from collections import Counter
from html.parser import HTMLParser
class Links(HTMLParser):
    def __init__(self):super().__init__();self.href=[]
    def handle_starttag(self,t,a):
        if t=='a':self.href.append(dict(a).get('href',''))
def listing(u):
    r=requests.get(u,timeout=40);r.raise_for_status();p=Links();p.feed(r.text);return p.href
def solar():
    root='https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/data/'
    for p in ['xrsf-l2-flx1s_science','xrsf-l2-flsum_science','xrsf-l2-fldet_science']:
        url=root+p+'/2024/05/';ns=[x for x in listing(url) if '20240508' in x and x.endswith('.nc')];print('SOLAR',p,ns)
        for n in ns[-1:]:
            r=requests.get(url+n,timeout=100);r.raise_for_status()
            ds=netCDF4.Dataset('inmemory',memory=r.content)
            print('VAR',[(k,v.shape,str(getattr(v,'units','')),str(getattr(v,'long_name',''))[:75]) for k,v in ds.variables.items()])
            for k,v in ds.variables.items():
                if v.ndim==1 and len(v)<600: print('EXAMPLE',k,str(v[:4])[:220])
            ds.close()
def stars():
    for host in ['vizier.cds.unistra.fr','vizier.cfa.harvard.edu','vizier.u-strasbg.fr','vizier.nao.ac.jp']:
        try:
            url='https://'+host+'/viz-bin/asu-tsv'
            r=requests.get(url,params={'-source':'J/ApJS/276/69/table4','-out.all':'1','-out.max':'3'},timeout=30);r.raise_for_status()
            if 'KIC' in r.text and '\t' in r.text:
                print('STAR',r.url,r.text[:23000]);return
        except Exception as e:print('stellar mirror',str(e))
    for u in ['https://content.cld.iop.org/journals/0067-0049/276/2/69/revision1/apjsad9feft4_mrt.txt','https://content.cld.iop.org/journals/0067-0049/276/2/69/apjsad9feft4_mrt.txt','https://cdsarc.cds.unistra.fr/ftp/J/ApJS/276/69/ReadMe','https://cdsarc.u-strasbg.fr/ftp/cats/J/ApJS/276/69/ReadMe','https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/ApJS/276/69','https://cdsarc.u-strasbg.fr/viz-bin/ReadMe/J/ApJS/276/69']:
        try:
            r=requests.get(u,timeout=40);print('STARALT',r.status_code,r.url,r.text[:15000] if r.ok else '')
            if r.ok and 'Byte-by-byte' in r.text:break
        except Exception as e:print(str(e))
def audio():
    url='https://crowdsourcedatapub.blob.core.windows.net/crowdsource-data/plc_challenge_data_downloads/plc2024/plcchallenge24_val_v2.zip'
    h=requests.head(url,timeout=30);print('AUDIO HEAD',h.status_code,h.headers.get('Content-Length'))
    if int(h.headers.get('Content-Length',0))>2500000000:raise ValueError('archive too large for full download')
    with tempfile.TemporaryFile() as f:
        r=requests.get(url,stream=True,timeout=180);r.raise_for_status()
        for b in r.iter_content(1048576):
            f.write(b)
            if f.tell()>2500000000:raise ValueError('large archive')
        z=zipfile.ZipFile(f); names=[n for n in z.namelist() if not n.endswith('/')]
        print('AUDIO FILES',len(names),Counter('/'.join(n.split('/')[:-1]) for n in names).most_common(20))
        for id in [0,len(names)//4,len(names)//2,3*len(names)//4]:print('AUDIO EXAMPLE',names[id:id+8])
        for n in names:
            if n.lower().endswith(('.md','.txt')) and z.getinfo(n).file_size<10000:
                print('AUDIO DOC',n,z.read(n)[:2000]);break
def ice():
    for yr in (2006,2012,2015,2018,2019):
        url='https://www2.whoi.edu/site/beaufortgyre/wp-content/uploads/sites/108/2020/'+('05' if yr==2019 else '04')+'/LSSL_ctd'+str(yr)+'.zip'
        r=requests.get(url,timeout=100);r.raise_for_status()
        z=zipfile.ZipFile(io.BytesIO(r.content));n=next(n for n in z.namelist() if n.lower().endswith('.cnv') and '__MACOSX' not in n)
        raw=z.read(n).decode('latin-1');head,tail=raw.split('*END*',1)
        print('ICE',yr,[(line[:150]) for line in head.splitlines() if '# name ' in line or 'Latitude' in line or 'Longitude' in line],tail.strip().splitlines()[0][:220])
if __name__=='__main__':
    for name,fn in [('stars',stars),('solar',solar),('audio',audio),('ice',ice)]:
        try:fn()
        except Exception as e:print('INPUT_ERROR',name,repr(e))
    print(json.dumps({'metadataInspection':'see workflow log'}))
