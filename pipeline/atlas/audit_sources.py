# atlas-1: verify downloaded bytes against sidecars and record local dependencies.
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bootstrap
import json,hashlib,importlib.metadata
def audit():
    records=[]
    for p in sorted((bootstrap.ROOT/'dl').rglob('*.meta.json')):
        d=json.loads(p.read_text(encoding='utf8'));source=Path(str(p)[:-len('.meta.json')])
        with source.open('rb') as fp:sha=hashlib.file_digest(fp,'sha256').hexdigest()
        assert sha==d['sha256'] and source.stat().st_size==d['bytes'],f'Cached source changed: {source.name}'
        records.append({'path':str(source.relative_to(bootstrap.ROOT)),**d})
    packages={p:importlib.metadata.version(p) for p in ['numpy','scipy','matplotlib','pillow','pyproj','osmium','shapely']}
    result={'generator':'atlas-1','files':records,'source_hashes_pass':True,'packages':packages}
    (bootstrap.OUT/'source_manifest.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    (bootstrap.ROOT/'requirements-lock.txt').write_text('# atlas-1: observed dependency versions\n'+'\n'.join(f'{p}=={v}' for p,v in packages.items())+'\n',encoding='utf8')
    print('atlas-1 source audit',len(records),'files: PASS')
if __name__=='__main__':audit()
