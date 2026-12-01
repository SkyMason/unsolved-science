"""Inspect field names, units, and formats needed by the four public observational replays."""
import sys, re, json, zipfile, io
from urllib.request import Request, urlopen
from html.parser import HTMLParser

def read(url, limit=None):
    req = Request(url, headers={'User-Agent':'SkyMason public science replay (catalog Batch 04)'})
    with urlopen(req, timeout=45) as r:
        return r.read() if limit is None else r.read(limit)

class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            link = dict(attrs).get('href', '')
            if link:
                self.links.append(link)
    def __init__(self):
        super().__init__()
        self.links = []

def links(url):
    parser = Links()
    parser.feed(read(url).decode(errors='replace'))
    return parser.links

def main(dataset):
    if dataset == 'stars':
        for root in ['https://cdsarc.cds.unistra.fr/ftp/J/ApJS/276/69/', 'https://cdsarc.u-strasbg.fr/ftp/J/ApJS/276/69/']:
            try:
                print(read(root+'ReadMe').decode()[:28000])
                print('FILES', links(root))
                return
            except Exception as e: print(type(e).__name__,e)
        raise RuntimeError('ReadMe unavailable')
    if dataset == 'solar':
        base='https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/goes16/l2/data/'
        for u in [base,base+'xrsf-l2-flx1s/2024/05/',base+'xrsf-l2-flsum/2024/05/',base+'xrsf-l2-flloc/2024/05/', 'https://www.ncei.noaa.gov/data/goes-space-environment-monitor/access/science/xrs/goes16/l2/data/xrsf-l2-flx1s/2024/05/']:
            try: print(u,links(u)[:74])
            except Exception as e: print(type(e).__name__,e)
    if dataset == 'ice':
        home='https://www2.whoi.edu/site/beaufortgyre/data/ctd-and-geochemistry/'
        import hashlib
        archive=[u for u in links(home) if re.search(r'ctd.*(2003|2006|2012|2015|2018|2019).*zip',u,re.I)]
        print('SOURCES',archive)
        for url in archive:
            try:
                data=read(url); z=zipfile.ZipFile(io.BytesIO(data))
                names=[k for k in z.namelist() if not k.endswith('/') and '__MACOSX' not in k and not k.rsplit('/',1)[-1].startswith('.')]
                print(url,len(data),hashlib.sha256(data).hexdigest(),names[:10],len(names))
                for n in names[:2]:
                    print(n,repr(z.read(n)[:3000].decode('ascii','replace')))
            except Exception as e: print(type(e).__name__,e)
    if dataset == 'audio':
        from remotezip import RemoteZip
        from collections import Counter
        url='https://crowdsourcedatapub.blob.core.windows.net/crowdsource-data/plc_challenge_data_downloads/plc2024/plcchallenge24_val_v2.zip'
        with RemoteZip(url) as z:
            names=[n for n in z.namelist() if not n.endswith('/')]
            print('MEMBERS',len(names),Counter('/'.join(n.split('/')[:-1]) for n in names).most_common(12))
            print('EXAMPLES',names[:24], names[len(names)//2:len(names)//2+10])
            for n in names[:5]: print(n,z.getinfo(n).file_size)
    if dataset == 'models':
        for name in ['Qwen/Qwen2.5-Coder-0.5B-Instruct','Qwen/Qwen2.5-0.5B-Instruct']:
            obj=json.loads(read('https://huggingface.co/api/models/'+name))
            print(name,obj['sha'],[x['rfilename'] for x in obj['siblings'] if x['rfilename'].endswith('.safetensors')])

if __name__=='__main__': main(sys.argv[1])
