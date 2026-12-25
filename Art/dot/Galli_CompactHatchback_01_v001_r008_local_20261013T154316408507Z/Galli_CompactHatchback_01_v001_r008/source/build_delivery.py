"""Compose original render sheets, inventory the release and produce a verified ZIP.
Python 3 + Pillow (only for render-sheet layout). No source photos are included.
"""
from pathlib import Path
import json,hashlib,zipfile
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(__file__).resolve().parents[1];P=R/'previews'
required=['front_threequarter.png','rear_threequarter.png','side_profile_r3.png','front_detail.png','cabin_detail.png','interior_component_study.png','lod1.png','lod2.png','paint_silver.png','paint_warm_white.png','paint_brick_red.png']
for f in required:assert (P/f).is_file(),f
qa=json.loads((R/'qa/roundtrip_report.json').read_text());assert qa['status']=='PASS',qa
fonts=Path('/usr/share/fonts/truetype/dejavu')
def font(sz,bold=False):
 path=fonts/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
 if path.is_file():return ImageFont.truetype(str(path),sz)
 try:return ImageFont.load_default(size=sz)
 except TypeError:return ImageFont.load_default()
def panel(canvas,xy,wh,file,label,sub=''):
 x,y=xy;w,h=wh;dr=ImageDraw.Draw(canvas);im=Image.open(P/file).convert('RGB');im=ImageOps.contain(im,(w,h-66),Image.Resampling.LANCZOS);canvas.paste(im,(x+(w-im.width)//2,y));dr.text((x+12,y+h-56),label,font=font(24,True),fill='#EEF3F6');dr.text((x+12,y+h-24),sub,font=font(15),fill='#A3B2BC')
bg='#14232D';im=Image.new('RGB',(1800,1508),bg);d=ImageDraw.Draw(im);d.text((46,28),'GALLI  /  COMPACT HATCHBACK 01',font=font(39,True),fill='#F2F7F8');d.text((47,82),'Original unbadged game prop  |  Blender + GLB  |  RHD  |  v001 / r008',font=font(21),fill='#A4C1D0')
panel(im,(40,133),(848,620),'front_threequarter.png','Front three-quarter','Near mesh. Independent wheels; original geometry and materials.')
panel(im,(912,133),(848,620),'rear_threequarter.png','Rear three-quarter','Closed rear quarter surfaces, blank plates and no manufacturer badges.')
panel(im,(40,770),(848,620),'side_profile_r3.png','Full side profile','2.380 m wheelbase; reference-based scale, artist-authored body details.')
panel(im,(912,770),(848,620),'interior_component_study.png','Simplified RHD interior study','Exterior removed for this component view. Not a first-person cockpit.')
d.text((47,1430),'77,958 / 35,642 / 7,727 triangles  |  3 LODs  |  5 paints  |  Separate collision proxy',font=font(22),fill='#D2E2EC');d.text((47,1469),'Blender / GLB QA checked. Engine import, physics and driving rig remain untested.',font=font(17),fill='#8EA9BA');im.save(P/'contact_sheet.jpg',quality=94,subsampling=0)
im=Image.new('RGB',(1800,1450),bg);d=ImageDraw.Draw(im);d.text((46,30),'DISTANCE LEVELS + PAINT OPTIONS',font=font(36,True),fill='#F2F7F8');d.text((47,81),'All previews below use the same original vehicle. Material changes do not duplicate the mesh.',font=font(20),fill='#A4C1D0')
panel(im,(40,135),(848,620),'lod1.png','LOD1  /  35,642 triangles','Authored coachwork retained; wheel and small-detail reduction.')
panel(im,(912,135),(848,620),'lod2.png','LOD2  /  7,727 triangles','Far-distance candidate. Curved details are visibly simpler at close range.')
for x,f,label in [(40,'paint_silver.png','Silver'),(628,'paint_warm_white.png','Warm white'),(1216,'paint_brick_red.png','Brick red')]:panel(im,(x,800),(548,448),f,label,'Standard PBR paint slot')
palette=json.loads((R/'source/car_config.json').read_text())['paint_variants']
for i,(name,c) in enumerate(palette.items()):
 x=55+i*345;color=tuple(round(255*max(0,min(1,v))**(1/2.2)) for v in c[:3]);d.rounded_rectangle((x,1280,x+52,1332),radius=8,fill=color);d.text((x+67,1294),name.replace('_',' ').title(),font=font(20),fill='#D2E2EC')
d.text((47,1390),'Actual game-distance thresholds, glass response and material-section cost require engine review.',font=font(19),fill='#8EA9BA');im.save(P/'lod_and_paint_sheet.jpg',quality=94,subsampling=0)
# Exclude preserved superseded presentation and incidental process logs from delivery.
excluded={'previews/side_profile.png','previews/side_profile_r2.png'}
files=sorted(p for p in R.rglob('*') if p.is_file() and p.relative_to(R).as_posix() not in excluded and p.suffix not in ('.log','.blend1','.zip') and p.name not in ('manifest.json','SHA256SUMS.txt','PACKAGE_VALIDATION.json'))
entries=[]
for p in files:
 b=p.read_bytes();entries.append({'path':p.relative_to(R).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
manifest={'asset_id':'Galli_CompactHatchback_01','asset_version':'v001','mesh_revision':'r008','authored_date_utc':'2026-10-13','source':'Original procedural geometry, PBR materials and preview renders','reference_family':'2022-generation Alto K10; unbadged original interpretation, not licensed replica','units':'metres','blender_axes':{'front':'+X','left':'+Y','up':'+Z'},'gltf_axes':{'front':'+X','up':'+Y','left':'-Z'},'lod_triangle_counts':{k:qa['verified'][k]['rendered_triangles_including_wheel_instances'] for k in ('LOD0','LOD1','LOD2')},'visual_envelope_m':qa['verified']['LOD0']['bounds_blender_m'],'collision_proxy_triangles':24,'mesh_instances_per_lod':8,'paint_variants':list(palette),'external_asset_dependencies':[],'build_tools':['Blender 5.2.1 LTS','Python 3 + Pillow for optional render-sheet packaging'],'engine_tested':False,'rigged_drivable':False,'rights_note':'Original work; manufacturer design / trade-dress clearance is not implied by logo removal. See README.','files':entries}
(R/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
files.append(R/'manifest.json');sums=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(R).as_posix()+'\n' for p in sorted(files));(R/'SHA256SUMS.txt').write_text(sums);files.append(R/'SHA256SUMS.txt')
archive=R.parent/'Galli_CompactHatchback_01_v001_r008.zip';prefix='Galli_CompactHatchback_01_v001_r008/'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p in sorted(files):z.write(p,prefix+p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for e in entries:assert hashlib.sha256(z.read(prefix+e['path'])).hexdigest()==e['sha256']
result={'status':'PASS','archive':archive.name,'archive_bytes':archive.stat().st_size,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'archived_files':len(files),'manifest_content_files':len(entries),'reference_images_in_archive':False,'original_preview_images':len([e for e in entries if e['path'].startswith('previews/')]),'glb_roundtrip_status':qa['status']}
(R/'qa/PACKAGE_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
