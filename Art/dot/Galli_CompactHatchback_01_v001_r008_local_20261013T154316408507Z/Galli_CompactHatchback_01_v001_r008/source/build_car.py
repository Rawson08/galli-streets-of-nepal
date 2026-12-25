"""Original procedural small hatchback, no third-party meshes or textures.
Blender 5.2.1 LTS. +X front, +Y left, +Z up, metres. See README for limitations.
Run: blender -b --factory-startup --python source/build_car.py -- --output DIR
Changing major dimensions scales the artist-authored body; wheelbase/tyres independent.
"""
import bpy, bmesh, math, json, sys, argparse, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt
p=argparse.ArgumentParser();p.add_argument('--output',default=str(Path(__file__).resolve().parents[1]));p.add_argument('--config',default=str(Path(__file__).with_name('car_config.json')));p.add_argument('--skip-render',action='store_true');p.add_argument('--preview-only',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=Path(a.output);C=json.loads(Path(a.config).read_text());[ (OUT/d).mkdir(parents=True,exist_ok=True) for d in ('exports','previews','qa','docs')]
bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.context.preferences.edit.use_global_undo=False
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.unit_settings.system='METRIC';S.unit_settings.scale_length=1;S.unit_settings.length_unit='METERS';S.render.film_transparent=False
SX=C['length_m']/3.53;SY=C['width_body_m']/1.49;SZ=C['height_roof_m']/1.52
M={};ALL={};COLLS={};ROOTS={};STATS={};LEV='';DETAIL=2;N=64;CUR=None;ROOT=None;GROUPS={}
def collection(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
STAGE=collection('90_Studio_preview_only')
def mat(n,c,metal=0,rough=.5,coat=0,trans=0,alpha=1,emit=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c[:3],alpha)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c[:3],alpha);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough;bs.inputs['Coat Weight'].default_value=coat;bs.inputs['Coat Roughness'].default_value=.17;bs.inputs['Transmission Weight'].default_value=trans;bs.inputs['Alpha'].default_value=alpha;bs.inputs['IOR'].default_value=1.47
 if emit:bs.inputs['Emission Color'].default_value=(*c[:3],1);bs.inputs['Emission Strength'].default_value=emit
 if alpha<1:m.surface_render_method='DITHERED'
 m['PBR_note']='Original constant-factor PBR; UV0 supplied; no external bitmap textures.';M[n]=m;return m
for k,v in C['paint_variants'].items():mat('Paint_'+k,v,.48,.25,.65).use_fake_user=True
M['paint']=M['Paint_'+C['paint']]
mat('Rubber',(.014,.017,.019,1),0,.74);mat('Trim_satin',(.022,.027,.03,1),.08,.43);mat('Cavity',(.005,.008,.01,1),0,.89);mat('Wheel_silver',(.50,.54,.57,1),.85,.26);mat('Chrome_reflector',(.72,.79,.82,1),.92,.13);mat('Glass_smoke',(.09,.14,.16,1),.05,.10,.25,.65,.82);mat('Glass_mirror',(.58,.66,.69,1),.96,.08);mat('Lamp_clear',(.66,.74,.79,1),.3,.17,.55,.12,1);mat('Lamp_red',(.48,.012,.012,1),.15,.22,.7,0,1,.15);mat('Lamp_amber',(.65,.19,.014,1),.2,.24,.45,0,1,.08);mat('Cabin_fabric',(.045,.054,.061,1),0,.94);mat('Cabin_insert',(.12,.14,.15,1),0,.86);mat('Cabin_plastic',(.026,.033,.038,1),0,.54);mat('Screen',(.012,.027,.035,1),.1,.23);mat('Plate_blank',(.10,.12,.13,1),.2,.46);mat('Studio_ground',(.095,.117,.132,1),0,.82)
def vscale(v):return(v[0]*SX,v[1]*SY,v[2]*SZ)
def geom(n,v,f,ma,group='body',smooth=True,scale=True,bevel=0):
 me=bpy.data.meshes.new(n);me.from_pydata([vscale(x) if scale else x for x in v],[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me)
 if bevel:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=3 if DETAIL==2 else 2 if DETAIL==1 else 1,profile=.5,affect='EDGES',clamp_overlap=True)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();me.materials.append(M[ma])
 for poly in me.polygons:poly.use_smooth=smooth
 ob=bpy.data.objects.new(n,me);CUR.objects.link(ob);ob.parent=ROOT;GROUPS.setdefault(group,[]).append(ob);return ob
F=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def box(n,c,sz,ma,group='body',bevel=.01,rot=None,scale=True):
 vs=[Vector((dx*sz[0]/2,dy*sz[1]/2,dz*sz[2]/2)) for dx,dy,dz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 if rot:vs=[rot@v for v in vs]
 return geom(n,[tuple(v+Vector(c)) for v in vs],F,ma,group,False,scale,bevel)
def patch(n,rows,ma,group='body',smooth=True,solid=0):
 v=[p for row in rows for p in row];nn=len(rows[0]);f=[]
 for i in range(len(rows)-1):
  for j in range(nn-1):k=i*nn+j;f.append((k,k+1,k+1+nn,k+nn))
 ob=geom(n,v,f,ma,group,smooth)
 if solid:
  mod=ob.modifiers.new('Panel thickness','SOLIDIFY');mod.thickness=solid;bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False)
 return ob
def poly(n,pts,ma,group='body',smooth=False):return geom(n,pts,[tuple(range(len(pts)))],ma,group,smooth)
def tube(n,pts,r,ma,group='body',segments=None,scale=True,closed=False):
 ns=segments or (8 if DETAIL>0 else 5);vs=[];fs=[];np=len(pts)
 for i,p in enumerate(pts):
  t=Vector(pts[(i+1)%np] if closed else pts[min(i+1,np-1)])-Vector(pts[(i-1)%np] if closed else pts[max(i-1,0)]);t.normalize();q=Vector((0,0,1)) if abs(t.z)<.92 else Vector((0,1,0));u=t.cross(q).normalized();w=t.cross(u).normalized()
  for j in range(ns):vs.append(tuple(Vector(p)+r*(u*cos(2*pi*j/ns)+w*sin(2*pi*j/ns))))
 for i in range(np if closed else np-1):
  for j in range(ns):fs.append((i*ns+j,i*ns+(j+1)%ns,((i+1)%np)*ns+(j+1)%ns,((i+1)%np)*ns+j))
 if not closed:fs.extend([tuple(range(ns-1,-1,-1)),tuple((np-1)*ns+j for j in range(ns))])
 return geom(n,vs,fs,ma,group,True,scale)
def lathe(n,profile,ma,group='body',segments=None,axis='Y',origin=(0,0,0),scale=True):
 ns=segments or N;v=[];f=[]
 for ax,r in profile:
  for i in range(ns):
   aa=2*pi*i/ns;co=(r*cos(aa),ax,r*sin(aa)) if axis=='Y' else (ax,r*cos(aa),r*sin(aa)) if axis=='X' else(r*cos(aa),r*sin(aa),ax);v.append(tuple(Vector(co)+Vector(origin)))
 for i in range(len(profile)-1):
  for j in range(ns):k=i*ns+j;l=i*ns+(j+1)%ns;f.append((k,l,l+ns,k+ns))
 return geom(n,v,f,ma,group,True,scale)
def ring(n,outer,inner,ma,group='body'):
 nn=len(outer);return geom(n,outer+inner,[(i,(i+1)%nn,(i+1)%nn+nn,i+nn) for i in range(nn)],ma,group,True)
def rr2(x0,y0,x1,y1,r,steps=5):
 pts=[]
 for cx,cy,base in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
  for i in range(steps+1):a=math.radians(base+i*90/steps);pts.append((cx+r*cos(a),cy+r*sin(a)))
 return pts
def lerp(a,b,t):return a+(b-a)*t
def interp(x,ctrl):
 if x<=ctrl[0][0]:return ctrl[0][1]
 for (a,b),(c,d) in zip(ctrl,ctrl[1:]):
  if x<=c:return lerp(b,d,(x-a)/(c-a))
 return ctrl[-1][1]
def cubic(points,steps):
 # Catmull-Rom, including exact endpoints.
 out=[]
 for i in range(len(points)-1):
  a=Vector(points[max(0,i-1)]);b=Vector(points[i]);c=Vector(points[i+1]);d=Vector(points[min(len(points)-1,i+2)])
  for j in range(steps):
   t=j/steps;out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
 out.append(points[-1]);return out

def belt(x):return interp(x,[(-1.765,.89),(-1.56,1.015),(-1.20,1.045),(-.50,1.02),(.40,1.005),(.72,.987),(1.30,.955),(1.765,.77)])
def width(x,z):
 wx=interp(x,[(-1.765,.61),(-1.65,.706),(-1.40,.738),(-.8,.745),(.8,.74),(1.30,.73),(1.6,.710),(1.765,.59)])
 # Low sill taper and broad stamped shoulder.
 dz=interp(z,[(.2,-.040),(.34,-.013),(.55,.0),(.80,-.004),(.94,-.018),(1.08,-.04)])
 return wx+dz
AXF=C['front_axle_x_m']/SX;AXR=AXF-C['wheelbase_m']/SX;R=C['tyre_outer_radius_m']/SZ;AR=.335

def lowerbody():
 nx=C['levels'][LEV]['body_samples'];xs=set(lerp(-1.65,1.60,i/nx) for i in range(nx+1))
 for ax in (AXF,AXR):
  for i in range(33 if DETAIL==2 else 17 if DETAIL==1 else 9):xs.add(ax+AR*cos(pi*i/(32 if DETAIL==2 else 16 if DETAIL==1 else 8)))
 xs=sorted(x for x in xs if -1.65<=x<=1.60)
 for side in (-1,1):
  rows=[]
  for x in xs:
   zmin=.245
   for ax in (AXF,AXR):
    if abs(x-ax)<AR:zmin=max(zmin,R+sqrt(max(0,AR*AR-(x-ax)**2)))
   top=belt(x);zs=[lerp(zmin,top,t) for t in (0,.07,.28,.62,.90,1)]
   rows.append([(x,side*width(x,z),z) for z in zs])
  patch('Sculpted_side_'+str(side),rows,'paint',solid=.008)
  # Actual rolled arch edge, tapered outboard lip. Inner dark wheel well behind it.
  for ax in (AXF,AXR):
   arcN=40 if DETAIL==2 else 24 if DETAIL==1 else 16;rows=[];inside=[]
   for i in range(arcN+1):
    t=pi*i/arcN;row=[]
    for r,out in ((AR+.025,-.004),(AR+.009,.007),(AR,.008)):
     x=ax+r*cos(t);z=R+r*sin(t);row.append((x,side*(width(x,z)+out),z))
    rows.append(row);x=ax+AR*cos(t);z=R+AR*sin(t);inside.append([(x,side*(width(x,z)-.006),z),(x,side*.53,z)])
   patch('Rolled_wheel_arch',rows,'paint');patch('Wheel_well_liner',inside,'Cavity')
   pts=[(ax+AR*cos(pi*i/arcN),side*.518,R+AR*sin(pi*i/arcN)) for i in range(arcN+1)]+[(ax-AR,side*.518,.19),(ax+AR,side*.518,.19)]
   poly('Wheel_house_inner_backing',pts,'Cavity')
  # Straight sill seam between axles, ending before wheel openings.
  xa=AXR+AR+.015;xb=AXF-AR-.015
  tube('Sill_fold',[(x,side*(width(x,.28)+.001),.28) for x in (xa,lerp(xa,xb,.4),xb)],.01,'paint')
 box('Underfloor',(-.08,0,.225),(2.74,1.15,.075),'Cavity',bevel=.025)
 # Hood loft, several longitudinal and transverse curvatures.
 rows=[]
 for i in range(18 if DETAIL==2 else 10):
  x=lerp(.56,1.68,i/(17 if DETAIL==2 else 9));edge=belt(x);w=width(x,edge)
  rows.append([(x-.13*t*t*max(0,(x-1.15)/.53),w*t,edge+.030*(1-t*t)) for t in [lerp(-1,1,j/16) for j in range(17)]])
 patch('Curved_bonnet',rows,'paint',solid=.008)
 # Bonnet edge perimeter and two subtle creases.
 for side in (-1,1):
  pts=[]
  for i in range(15):x=lerp(.6,1.35,i/14);z=belt(x)+.008;pts.append((x,side*(width(x,z)-.035),z))
  tube('Bonnet_panel_gap',pts,.0023,'Cavity',segments=5)
  if DETAIL:
   pts=[]
   for i in range(14):x=lerp(.62,1.46,i/13);y=side*lerp(.42,.31,i/13);z=belt(x)+.030*(1-(y/width(x,belt(x)))**2)+.001;pts.append((x,y,z))
   tube('Bonnet_stamping',pts,.0018,'paint',segments=5)
 # Rear lower hatch broad crowned panel.
 rows=[]
 for z in (.66,.72,.82,.94,1.02,1.065):
  w=interp(z,[(.66,.55),(.82,.61),(1.065,.67)]);x=interp(z,[(.66,-1.735),(.82,-1.755),(1.065,-1.67)])
  rows.append([(x+.047*(t*t),t*w,z+.008*(1-t*t)) for t in [lerp(-1,1,j/16) for j in range(17)]])
 patch('Hatch_lower_skin',rows,'paint',solid=.007)

def cabin():
 # Roof crown is 1.520 m; rain channels and open glazed frame.
 rows=[];cnt=20 if DETAIL==2 else 12
 for i in range(cnt):
  x=lerp(-1.24,.13,i/(cnt-1));cz=interp(x,[(-1.24,1.438),(-1.09,1.496),(-.80,1.518),(-.45,1.52),(-.07,1.504),(.13,1.454)])
  w=interp(x,[(-1.24,.59),(-.8,.615),(-.3,.619),(.13,.595)])
  rows.append([(x,t*w,cz-.025*t*t) for t in [lerp(-1,1,j/16) for j in range(17)]])
 patch('Crowned_roof',rows,'paint',solid=.012)
 def wy(z):return interp(z,[(1.0,.707),(1.2,.67),(1.45,.607),(1.5,.596)])
 fronts=[(.57,1.035),(.08,1.434),(-.425,1.451),(-.447,1.032)]
 rears=[(-.505,1.036),(-.489,1.45),(-1.119,1.413),(-1.366,1.10),(-1.324,1.04)]
 for side in (-1,1):
  for tag,outline in (('Front',fronts),('Rear',rears)):
   cx=sum(x for x,z in outline)/len(outline);cz=sum(z for x,z in outline)/len(outline)
   outer=[(x,side*wy(z),z) for x,z in outline];inner=[(lerp(x,cx,.035),side*(wy(lerp(z,cz,.07))+.001),lerp(z,cz,.07)) for x,z in outline]
   ring(tag+'_window_painted_frame',outer,inner,'paint');tube(tag+'_window_rubber',inner,.008,'Rubber',closed=True)
   # Fan with gently convex central glazing, avoids a false cabin solid.
   cen=(sum(p[0] for p in inner)/len(inner),side*(wy(sum(p[2] for p in inner)/len(inner))+.004),sum(p[2] for p in inner)/len(inner))
   geom(tag+'_side_glass',inner+[cen],[(i,(i+1)%len(inner),len(inner)) for i in range(len(inner))],'Glass_smoke','glass',True)
  # Painted pillars as wide connected ribbons in side plane.
  A=[(.635,1.005),(.595,1.06),(.115,1.440),(.072,1.447),(.038,1.43),(.54,1.012)]
  B=[(-.434,1.015),(-.413,1.457),(-.505,1.469),(-.548,1.445),(-.559,1.024)]
  D=[(-1.327,1.035),(-1.375,1.098),(-1.145,1.435),(-1.216,1.473),(-1.466,1.195),(-1.627,1.064)]
  for tag,pts in [('A',A),('B',B)]:poly(tag+'_pillar',[(x,side*(wy(z)-.002),z) for x,z in pts],'paint')
  tube('Belt_weatherstrip',[(x,side*(wy(z)+.004),z) for x,z in [(.55,1.025),(-.44,1.027),(-1.325,1.034)]],.008,'Rubber')
  # Wide roof-side sheetmetal, joining the roof to the glazing instead of
  # isolated decorative rail tubes. Windows and C pillar have no open void.
  header=[]
  for i in range(24 if DETAIL else 12):
   x=lerp(-1.22,.125,i/(23 if DETAIL else 11))
   ztop=interp(x,[(-1.24,1.438),(-1.09,1.496),(-.80,1.518),(-.45,1.52),(-.07,1.504),(.13,1.454)])-.025
   yt=interp(x,[(-1.24,.59),(-.8,.615),(-.3,.619),(.13,.595)])
   zl=interp(x,[(-1.22,1.397),(-1.119,1.414),(-.489,1.454),(-.425,1.455),(.08,1.438),(.125,1.400)])
   header.append([(x,side*yt,ztop),(x,side*wy(zl),zl)])
  patch('Roof_side_header',header,'paint',solid=.006)
  # Belt sheet bridges the small transition between lower door body and glass.
  shoulder=[]
  for i in range(32 if DETAIL else 16):
   x=lerp(-1.65,.62,i/(31 if DETAIL else 15));zt=interp(x,[(-1.65,1.065),(-1.32,1.043),(-.5,1.030),(.55,1.029),(.62,1.011)])
   shoulder.append([(x,side*width(x,belt(x)),belt(x)-.002),(x,side*wy(zt),zt)])
  patch('Belt_transition_sheet',shoulder,'paint',solid=.005)
 # Curved front windshield rows. Full clear opening, no opaque body behind.
 rows=[];rs=12 if DETAIL==2 else 6
 for i in range(rs+1):
  t=i/rs;z=lerp(1.043,1.449,t);x=lerp(.568,.093,t);w=lerp(.67,.554,t)
  rows.append([(x+.019*(1-u*u)*sin(pi*t),u*w,z+.012*(1-u*u)) for u in [lerp(-1,1,j/18) for j in range(19)]])
 patch('Windshield_glass',rows,'Glass_smoke','glass')
 border=rows[0]+[r[-1] for r in rows[1:]]+list(reversed(rows[-1][:-1]))+[r[0] for r in list(reversed(rows))[1:-1]]
 tube('Windshield_seal',border,.012,'Rubber',closed=True)
 # Continuous painted A-pillar return from outer windshield seal to side frame.
 # Side and front glass live in different planes; bridge the full intervening width.
 for side in (-1,1):
  surround=[]
  for i in range(rs+1):
   t=i/rs;z=lerp(1.043,1.449,t);x=lerp(.568,.093,t);wi=lerp(.67,.554,t);wo=lerp(.705,.596,t)
   surround.append([(x,side*wi,z),(x+lerp(.016,0,t),side*wo,z-.006*t)])
  patch('Windshield_outer_A_surround',surround,'paint',solid=.006)
 # Cowl: curved strip between bonnet and windshield base.
 patch('Cowl_panel',[[(.61,t*.694,1.000+.019*(1-t*t)) for t in [lerp(-1,1,j/18) for j in range(19)]],[(.568,t*.68,1.04+.014*(1-t*t)) for t in [lerp(-1,1,j/18) for j in range(19)]]],'Trim_satin')
 # Rear window.
 rows=[]
 for i in range(10 if DETAIL==2 else 6):
  t=i/(9 if DETAIL==2 else 5);x=lerp(-1.64,-1.234,t);z=lerp(1.097,1.434,t);w=lerp(.609,.53,t)
  rows.append([(x-.022*(1-u*u)*sin(pi*t),u*w,z+.012*(1-u*u)) for u in [lerp(-1,1,j/14) for j in range(15)]])
 patch('Rear_window_glass',rows,'Glass_smoke','glass');border=rows[0]+[r[-1] for r in rows[1:]]+list(reversed(rows[-1][:-1]))+[r[0] for r in list(reversed(rows))[1:-1]];tube('Rear_window_seal',border,.012,'Rubber',closed=True)
 # Painted rear glass surround: two side returns and header/sill strips.
 for side in (-1,1):
  # Continuous compound C pillar: side-window edge -> shoulder fold -> back glass.
  # This fills the complete width, not two unconnected thin planar strips.
  side_rows=[[(-1.324,side*wy(1.04),1.04),(-1.65,side*.69,1.065),(-1.677,side*.672,1.065)]]
  for i in range(13 if DETAIL else 7):
   t=i/(12 if DETAIL else 6);xf=lerp(-1.366,-1.119,t);zf=lerp(1.10,1.413,t)
   side_rows.append([(xf,side*wy(zf),zf),(lerp(-1.65,-1.22,t),side*lerp(.695,.603,t),lerp(1.086,1.44,t)),(lerp(-1.64,-1.234,t),side*lerp(.609,.53,t),lerp(1.097,1.434,t))])
  patch('Continuous_C_pillar',side_rows,'paint',solid=.008)
 patch('Rear_glass_lower_surround', [[(-1.677,u*.672,1.063+.010*(1-u*u)) for u in [lerp(-1,1,j/18) for j in range(19)]],[(-1.64,u*.609,1.097+.012*(1-u*u)) for u in [lerp(-1,1,j/18) for j in range(19)]]],'paint',solid=.006)
 patch('Rear_glass_upper_surround', [[(-1.234,u*.53,1.434+.012*(1-u*u)) for u in [lerp(-1,1,j/18) for j in range(19)]],[(-1.24,u*.591,1.438-.025*u*u) for u in [lerp(-1,1,j/18) for j in range(19)]]],'paint',solid=.006)
 # Small spoiler is a painted roof termination, no aftermarket fins.
 tube('Roof_trailing_edge',[(-1.243,u*.59,1.438-.025*u*u) for u in [lerp(-1,1,i/16) for i in range(17)]],.014,'paint',segments=8)
 box('High_stop_lamp',(-1.313,0,1.409),(.018,.24,.022),'Lamp_red','lamps',bevel=.007)
 if DETAIL:
  for z in (1.15,1.20,1.25,1.30,1.35):
   t=(z-1.097)/.337;x=lerp(-1.64,-1.234,t)-.014;w=lerp(.609,.53,t)-.05;tube('Rear_defroster',[(x,y,z+.006) for y in (-w,0,w)],.00065,'Cabin_insert','glass',segments=4)
 # Two wipers parked above cowl.
 for yy in (-.34,.27):
  pts=[(.603,yy,1.052),(.547,yy+.10,1.082),(.523,yy+.24,1.105)]
  tube('Wiper_arm',pts,.005,'Trim_satin');tube('Wiper_blade',[(.516,yy+.07,1.112),(.516,yy+.38,1.112)],.006,'Rubber')
 # Front roof aerial, modest external accessory distinct from measured roof height.
 box('Aerial_base',(-.07,0,1.526),(.074,.065,.019),'Trim_satin',bevel=.008)
 tube('Aerial', [(-.07,0,1.533),(-.23,0,1.71)],.0028,'Rubber',segments=6)

def doors():
 for side in (-1,1):
  def path(n,pts,r=.0024,ma='Cavity'):
   projected=[]
   for aa,bb in zip(pts,pts[1:]):
    seg=max(2,math.ceil((Vector(aa)-Vector(bb)).length/.03))
    for j in range(seg):
     x=lerp(aa[0],bb[0],j/seg);z=lerp(aa[1],bb[1],j/seg);projected.append((x,side*(width(x,z)+.0018),z))
   x,z=pts[-1];projected.append((x,side*(width(x,z)+.0018),z));tube(n,projected,r,ma,segments=5)
  # Seams follow the door openings, including the rear wheel cut-in.
  path('Front_door_shutline',[(.62,.978),(.65,.88),(.61,.68),(.56,.36),(.48,.285),(-.45,.285),(-.48,.51),(-.47,1.018)])
  path('Rear_door_shutline',[(-.495,1.023),(-.51,.65),(-.49,.29),(-.79,.30),(-.89,.41),(-1.02,.59),(-1.23,.66),(-1.39,1.018)])
  # Shallow formed shoulder crest across two doors.
  path('Door_shoulder_stamp',[(.62,.91),(.42,.913),(-.47,.919),(-1.37,.941)],.0026,'paint')
  for x in (-.30,-1.16):
   y=side*(width(x,.937)+.008)
   box('Handle_recess',(x,y,.94),(.151,.013,.060),'Trim_satin',bevel=.018)
   box('Painted_pull_handle',(x,y+side*.014,.947),(.129,.022,.035),'paint',bevel=.012)
   if DETAIL:box('Handle_key_slot',(x+.052,y+side*.027,.947),(.009,.003,.018),'Wheel_silver',bevel=.002)
  # Side indicator on front fender, proper small amber lens.
  ob=lathe('Fender_repeater',[(-.005,.0),(-.007,.018),(.0,.018),(.004,.009)],'Lamp_amber','lamps',segments=16,origin=(.84,side*(width(.84,.83)+.002),.83))
  # Mirror on short black stalk and triangular sail.
  sail=[(.57,side*.708,1.046),(.40,side*.706,1.051),(.49,side*.682,1.148)];poly('Mirror_sail',sail,'Trim_satin');tube('Mirror_stalk',[(.49,side*.708,1.085),(.44,side*.801,1.095)],.018,'Trim_satin')
  # Sculpted asymmetric closed mirror cover with rounded bevel.
  mirrorrows=[]
  for xx,f in ((.350,.73),(.359,.93),(.39,1),(.455,1),(.51,.8),(.532,.30)):
   mirrorrows.append([(xx,side*.818+yy*f,1.113+zz*f) for yy,zz in rr2(-.078,-.046,.078,.046,.035,5)])
  vs=[v for row in mirrorrows for v in row];nn=len(mirrorrows[0]);fs=[]
  for ii in range(len(mirrorrows)-1):
   for jj in range(nn):fs.append((ii*nn+jj,ii*nn+(jj+1)%nn,(ii+1)*nn+(jj+1)%nn,(ii+1)*nn+jj))
  fs.extend((tuple(range(nn-1,-1,-1)),tuple((len(mirrorrows)-1)*nn+j for j in range(nn))))
  geom('Mirror_housing',vs,fs,'Trim_satin')
  # Reflective plane faces rearward (-X), housed and inset, not on outer side.
  outline=rr2(-.065,-.035,.065,.035,.02,4);pts=[(.348,side*.818+y*.82,1.113+z*.84) for y,z in outline];poly('Mirror_surface',pts,'Glass_mirror','glass')
 if DETAIL:
  # Filler door only on vehicle left rear quarter.
  pts=rr2(-1.53,.76,-1.36,.92,.036,5);tube('Fuel_flap_seam',[(x,width(x,z)+.005,z) for x,z in pts],.0021,'Cavity',closed=True,segments=5)

def frontbumper():
 # Front bumper is a true perimeter annulus surrounding a recessed intake.
 steps=8 if DETAIL==2 else 5
 outer=rr2(-.712,.235,.712,.793,.125,steps)
 inner=rr2(-.512,.35,.512,.685,.13,steps)
 def fx(y,z):return 1.765-.185*(abs(y)/.745)**2-.02*((z-.47)/.4)**2
 o=[(fx(y,z),y,z) for y,z in outer];inn=[(fx(y,z)+.002,y,z) for y,z in inner]
 ring('Front_bumper_skin',o,inn,'paint')
 back=[(x-.027,y*.975,z) for x,y,z in inn];ring('Grille_recess_lip',inn,back,'Trim_satin');poly('Grille_dark_back',[(x-.012,y,z) for x,y,z in back],'Cavity')
 tube('Grille_black_border',inn,.009,'Trim_satin',closed=True)
 # Fine geometric honeycomb, all original layout; inset in opening.
 if DETAIL:
  rad=.021 if DETAIL==2 else .035;row=0;z=.381
  while z<.655:
   step=sqrt(3)*rad;y=-.468+(step/2 if row%2 else 0)
   while y<.48:
    # Clipped clear of rounded opening corners.
    if abs(y)<.46 and (abs(y)<.38 or .40<z<.63):
     pts=[]
     for k in range(6):t=pi/6+k*pi/3;yy=y+rad*cos(t);zz=z+rad*sin(t);pts.append((fx(yy,zz)-.015,yy,zz))
     tube('Honeycomb_cell',pts,.0019 if DETAIL==2 else .0026,'Trim_satin',segments=4,closed=True)
    y+=step
   z+=1.5*rad;row+=1
 for side in (-1,1):
  returns=[]
  for z in (.245,.28,.36,.48,.60,.668,.74,.793):
   if z<.36:yy=.587+sqrt(max(0,.125**2-(z-.36)**2))
   elif z>.668:yy=.587+sqrt(max(0,.125**2-(z-.668)**2))
   else:yy=.712
   returns.append([(1.60,side*width(1.60,z),z),(fx(yy,z),side*yy,z)])
  patch('Front_bumper_cheek_return',returns,'paint',solid=.008)
  # Upper corner between lamp/fender crown and the front fascia.
  pts=[(1.60,side*width(1.60,belt(1.60)),belt(1.60)),(1.60,side*width(1.60,.74),.74),(fx(.653,.774),side*.653,.774),(1.565,side*.668,.831)]
  poly('Front_upper_cheek',pts,'paint')
 # Narrow lower air inlet in lower valance.
 box('Lower_intake',(1.756,0,.273),(.014,.75,.045),'Cavity',bevel=.014)
 if DETAIL:
  for y in (-.29,-.145,0,.145,.29):box('Lower_intake_vane',(1.766,y,.274),(.008,.010,.04),'Trim_satin',bevel=.002)
 # Blank removable plate with holder. No letters, logo or real registration.
 box('Front_plate_holder',(1.783,0,.428),(.024,.455,.133),'Trim_satin',bevel=.012)
 box('Front_blank_plate',(1.798,0,.429),(.006,.420,.108),'Plate_blank',bevel=.006)
 if DETAIL:
  for y in (-.18,.18):lathe('Front_plate_fixing',[(-.001,.005),(.001,.005)],'Wheel_silver',segments=10,axis='X',origin=(1.803,y,.466))
 # Upper front nose, connects bonnet and lamp surround.
 rows=[]
 for t in (0,.3,.65,1):
  row=[]
  for j in range(25):
   y=lerp(-.67,.67,j/24);z=lerp(.72,.833,t)+.014*(1-(y/.67)**2);row.append((1.710-.15*(abs(y)/.67)**2+.025*(1-t),y,z))
  rows.append(row)
 patch('Nose_upper_skin',rows,'paint')
 for side in (-1,1):
  # Swept hood-corner lamp. Projected onto the curved bonnet, with a gasket
  # and bowl layers. No surface fold or intersecting polygon at its outer tip.
  outline=[(1.673,.333),(1.58,.38),(1.345,.60),(1.335,.70),(1.43,.726),(1.625,.688),(1.69,.52),(1.724,.382)]
  def lamppt(x,y,off=0):
   z=max(.837,belt(x)+.030*(1-(y/width(x,belt(x)))**2))+off
   return(x,side*y,z)
  cx=sum(x for x,y in outline)/len(outline);cy=sum(y for x,y in outline)/len(outline)
  # Slight round-over around 2D perimeter rather than an angular eight-sided lens.
  rounded=[]
  for i,pt in enumerate(outline):
   prev=Vector(outline[i-1]);cur=Vector(pt);nxt=Vector(outline[(i+1)%len(outline)])
   aa=cur.lerp(prev,.13);bb=cur.lerp(nxt,.13)
   for j in range(3 if DETAIL else 2):
    t=j/(2 if DETAIL else 1);q=aa*(1-t)**2+cur*2*t*(1-t)+bb*t*t;rounded.append(tuple(q))
  outer=[lamppt(x,y,.012) for x,y in rounded]
  inner=[lamppt(lerp(x,cx,.08),lerp(y,cy,.08),.016) for x,y in rounded]
  ring('Headlight_gasket',outer,inner,'Trim_satin','lamps');ring('Headlight_enclosure',outer,[(x,y,z-.028) for x,y,z in outer],'Trim_satin','lamps')
  cent=lamppt(cx,cy,.022);geom('Headlight_reflector',inner+[cent],[(i,(i+1)%len(inner),len(inner)) for i in range(len(inner))],'Chrome_reflector','lamps',False)
  tube('Headlight_lens_edge',inner,.0035,'Lamp_clear','lamps',segments=5,closed=True)
  if DETAIL:
   # Radial reflective facets and glass ridges, kept inside the lens boundary.
   for t in (.25,.42,.59,.76):
    x=lerp(1.59,1.49,t);y=lerp(.45,.64,t)
    tube('Lens_optical_rib',[lamppt(x+.035,y-.026,.023),lamppt(x-.025,y+.022,.023)],.0018,'Lamp_clear','lamps',segments=4)
   # Main bulb cavity and clear hemispherical-looking ring.
   x,y=1.55,.55;pts=[lamppt(x+.032*cos(i*2*pi/24),y+.041*sin(i*2*pi/24),.024) for i in range(24)]
   tube('Main_bulb_ring',pts,.005,'Lamp_clear','lamps',segments=6,closed=True)
   x,y=1.663,.394;pts=[lamppt(x+.012*cos(i*2*pi/14),y+.018*sin(i*2*pi/14),.024) for i in range(14)];poly('Headlight_amber',pts,'Lamp_amber','lamps')
  pts=[(fx(side*y,z)+.002,side*y,z) for y,z in [( .57,.37),(.65,.38),(.665,.47),(.652,.57)]];tube('Bumper_side_stamping',pts,.002,'paint')

def rearbumper():
 for side in (-1,1):
  returns=[]
  for z in (.245,.28,.41,.57,.67,.72,.82,.94,1.015,1.065):
   if z<=.72:
    w=interp(z,[(.235,.62),(.28,.70),(.41,.714),(.57,.706),(.72,.645)]);x=-1.765+.10+.04*abs((z-.46)/.3)**2
   else:
    w=interp(z,[(.66,.55),(.82,.61),(1.065,.67)]);x=interp(z,[(.66,-1.735),(.82,-1.755),(1.065,-1.67)])+.047
   returns.append([(-1.649,side*width(-1.65,min(z,1.02)),z),(x,side*w,z)])
  patch('Rear_quarter_return',returns,'paint',solid=.008)
 # Dedicated hatch-side return overlaps the bumper return at the stamped break,
 # sealing the region below each rear lamp where the surfaces have different widths.
 for side in (-1,1):
  upper=[]
  for z in (.656,.68,.72,.76,.82,.90,.97,1.065):
   w=interp(z,[(.66,.55),(.82,.61),(1.065,.67)]);x=interp(z,[(.66,-1.735),(.82,-1.755),(1.065,-1.67)])+.047
   upper.append([(-1.649,side*width(-1.65,min(z,1.02)),z),(x-.001,side*w,z)])
  patch('Hatch_corner_skin',upper,'paint',solid=.008)
 # Crowned rear bumper with bevelled, tapering side corners.
 rows=[]
 for z in (.235,.28,.41,.57,.67,.72):
  row=[]
  for j in range(25):
   u=lerp(-1,1,j/24);w=interp(z,[(.235,.62),(.28,.70),(.41,.714),(.57,.706),(.72,.645)]);x=-1.765+.10*u*u+.04*abs((z-.46)/.3)**2;row.append((x,u*w,z))
  rows.append(row)
 patch('Rear_bumper_skin',rows,'paint',solid=.012)
 box('Rear_plate_recess',(-1.772,0,.439),(.014,.47,.143),'Trim_satin',bevel=.016)
 box('Rear_blank_plate',(-1.783,0,.44),(.007,.414,.105),'Plate_blank',bevel=.006)
 tube('Rear_lower_valance',[(-1.70,y,.267) for y in (-.60,-.47,0,.47,.60)],.026,'Trim_satin')
 tube('Hatch_shutline',[(-1.702,-.59,1.038),(-1.734,-.59,.81),(-1.735,-.52,.673),(-1.744,0,.664),(-1.735,.52,.673),(-1.734,.59,.81),(-1.702,.59,1.038)],.0026,'Cavity',segments=6)
 box('Hatch_release',(-1.772,0,.768),(.017,.129,.029),'Trim_satin',bevel=.010)
 for side in (-1,1):
  # Near-square red combination lamps, wrapping around both rear corners.
  outline=rr2(.485,.800,.710,1.034,.058,7 if DETAIL==2 else 4)
  def rearpt(y,z,depth=0):return(-1.768+.55*max(0,y-.545)+depth,side*y,z)
  outer=[rearpt(y,z,-.002) for y,z in outline];inner=[rearpt(lerp(y,.60,.10),lerp(z,.913,.075),-.010) for y,z in outline]
  ring('Tail_lamp_gasket',outer,inner,'Trim_satin','lamps');ring('Tail_lamp_enclosure',outer,[(x+.024,y,z) for x,y,z in outer],'Trim_satin','lamps');poly('Tail_lamp_red_lens',inner,'Lamp_red','lamps')
  wh=rr2(.538,.903,.684,.982,.031,5 if DETAIL else 3);poly('Tail_reverse_clear',[rearpt(y,z,-.015) for y,z in wh],'Lamp_clear','lamps')
  if DETAIL:
   for z in (.828,.847,.866,.885):tube('Tail_lens_rib',[rearpt(y,z,-.018) for y in (.536,.63,.666)],.0012,'Lamp_red','lamps',segments=4)
   amber=rr2(.51,.937,.541,.959,.010,3);poly('Tail_indicator',[rearpt(y,z,-.019) for y,z in amber],'Lamp_amber','lamps')
  box('Rear_reflector',(-1.700,side*.593,.43),(.019,.105,.031),'Lamp_red','lamps',bevel=.01)
  if DETAIL:lathe('Parking_sensor',[(0,.01),(.002,.01)],'Trim_satin',segments=14,axis='X',origin=(-1.757,side*.40,.578))
 if DETAIL:
  lathe('Exhaust_tip',[(-.055,.024),(0,.024),(0,.019),(-.053,.019)],'Trim_satin',axis='X',origin=(-1.68,-.43,.213),segments=20)

def interior():
 box('Cabin_floor',(-.39,0,.371),(2.26,1.22,.056),'Cabin_plastic','interior',bevel=.015)
 # Visible seats: restrained contours and fabric inserts, right-hand-drive cockpit.
 for y in (-.336,.336):
  box('Seat_cushion',(-.34,y,.567),(.46,.438,.14),'Cabin_fabric','interior',bevel=.065)
  rot=Matrix.Rotation(math.radians(-11),3,'Y')
  box('Seat_back',(-.566,y,.925),(.13,.43,.63),'Cabin_fabric','interior',bevel=.053,rot=rot)
  if DETAIL:
   box('Seat_insert',(-.464,y,.937),(.026,.31,.44),'Cabin_insert','interior',bevel=.032,rot=rot)
   box('Seat_base_insert',(-.29,y,.643),(.30,.30,.02),'Cabin_insert','interior',bevel=.014)
   box('Integrated_headrest_neck',(-.636,y,1.211),(.12,.20,.12),'Cabin_fabric','interior',bevel=.03)
  box('Front_headrest',(-.673,y,1.302),(.12,.267,.19),'Cabin_fabric','interior',bevel=.047)
 box('Rear_bench',(-1.105,0,.57),(.40,1.11,.15),'Cabin_fabric','interior',bevel=.05)
 box('Rear_seat_back',(-1.299,0,.882),(.12,1.105,.49),'Cabin_fabric','interior',bevel=.04,rot=Matrix.Rotation(math.radians(-9),3,'Y'))
 for y in (-.345,.345):box('Rear_headrest',(-1.34,y,1.151),(.10,.24,.155),'Cabin_fabric','interior',bevel=.034)
 box('Rear_parcel_shelf',(-1.495,0,1.007),(.28,1.13,.034),'Cabin_plastic','interior',bevel=.018)
 box('Dashboard',(.368,0,.947),(.34,1.26,.197),'Cabin_plastic','interior',bevel=.06)
 box('Dashboard_fascia',(.194,0,.903),(.02,1.115,.128),'Cabin_insert','interior',bevel=.026)
 # Steering wheel in right-hand (-Y) seat; free-standing unbranded hub.
 cen=Vector((.10,-.345,.986));u=Vector((0,1,0));v=Vector((.42,0,.907));nr=32 if DETAIL else 16
 pts=[tuple(cen+.154*(u*cos(i*2*pi/nr)+v*sin(i*2*pi/nr))) for i in range(nr)];tube('Steering_rim',pts,.018,'Trim_satin','interior',segments=8 if DETAIL else 5,closed=True)
 box('Steering_hub',tuple(cen),(.066,.115,.084),'Cabin_plastic','interior',bevel=.027)
 for t in (0,pi,1.5*pi):tube('Steering_spoke',[tuple(cen),tuple(cen+.142*(u*cos(t)+v*sin(t)))],.014,'Cabin_plastic','interior')
 if DETAIL:
  box('Instrument_hood',(.241,-.35,1.065),(.20,.29,.078),'Cabin_plastic','interior',bevel=.028)
  box('Instrument_lens',(.137,-.35,1.059),(.008,.22,.062),'Screen','interior',bevel=.008)
  box('Center_screen',(.177,.04,.968),(.013,.20,.117),'Screen','interior',bevel=.008)
  for y in (-.10,.18):
   for z in (.845,.88):box('Dash_vent',(.175,y,z),(.008,.065,.015),'Cavity','interior',bevel=.004)
  for y in (-.53,.52):box('Outer_vent',(.185,y,.960),(.008,.105,.052),'Cavity','interior',bevel=.013)
  box('Console',(-.14,0,.49),(.43,.16,.22),'Cabin_plastic','interior',bevel=.035)
  tube('Gear_lever',[(-.025,0,.56),(-.075,0,.715)],.01,'Trim_satin','interior');box('Gear_knob',(-.075,0,.721),(.048,.047,.047),'Cabin_plastic','interior',bevel=.018)
  tube('Handbrake',[(-.31,.07,.58),(-.17,.07,.62)],.015,'Cabin_plastic','interior')
  for side in (-1,1):
   box('Door_inner_panel',(-.15,side*.655,.705),(1.04,.036,.35),'Cabin_plastic','interior',bevel=.026)
   box('Door_inner_armrest',(-.20,side*.623,.826),(.40,.056,.06),'Cabin_insert','interior',bevel=.02)
   box('Sunvisor',(.06,side*.30,1.407),(.036,.28,.074),'Cabin_insert','interior',bevel=.013)
  box('Cabin_rearview_mirror',(.23,0,1.331),(.035,.21,.078),'Trim_satin','interior',bevel=.016)
  box('Cabin_rearview_glass',(.209,0,1.332),(.006,.183,.055),'Glass_mirror','interior',bevel=.007)

def wheel():
 # Reusable centred wheel, all geometry unscaled in local metres. Rotation axis Y.
 r=C['tyre_outer_radius_m'];hw=C['tyre_width_m']/2;rim=C['rim_radius_m'];profile=[(-hw*.70,rim),(-hw*.96,rim+.035),(-hw,r*.84),(-hw*.94,r*.95),(-hw*.76,r*.99),(-hw*.52,r),(0,r),(hw*.52,r),(hw*.76,r*.99),(hw*.94,r*.95),(hw,r*.84),(hw*.96,rim+.035),(hw*.7,rim)]
 if DETAIL==1:profile=[profile[k] for k in (0,2,3,5,6,7,9,10,12)]
 if DETAIL==0:profile=[profile[k] for k in (0,2,5,7,10,12)]
 lathe('Tyre_carcass',profile,'Rubber','wheel',scale=False)
 # Smooth sidewall ribs with no manufactured lettering.
 if DETAIL:
  for s in (-1,1):
   lathe('Sidewall_ring',[(s*hw*.984,.216),(s*hw*1.007,.219),(s*hw*.99,.222)],'Rubber','wheel',scale=False)
 # Individual tread blocks are extremely shallow, radially conforming meshes.
 if DETAIL==2:
  vs=[];fs=[];count=56
  for i in range(count):
   for lane in range(4):
    y0=lerp(-hw*.70,hw*.70,lane/4)+.0012;y1=lerp(-hw*.70,hw*.70,(lane+1)/4)-.0012;t=2*pi*(i+(.18 if lane%2 else 0))/count;gap=.022
    p=[]
    for yy,tt in ((y0,t+gap),(y1,t+gap+.011),(y1,t+2*pi/count-gap+.011),(y0,t+2*pi/count-gap)):
     rr=r*sqrt(max(.95,1-.03*(yy/hw)**2))+.0009;p.append((rr*cos(tt),yy,rr*sin(tt)))
    k=len(vs);vs+=p;fs.append(tuple(k+j for j in range(4)))
  geom('Tread_blocks',vs,fs,'Trim_satin','wheel',True,False)
 for side in (-1,1):
  y=side*hw*.92
  # Barrel / black brake backing / double rim lip.
  lathe('Rim_barrel',[(side*hw*.72,rim-.018),(side*hw*.9,rim-.006),(side*hw*.99,rim+.002),(side*hw*1.014,rim-.002),(side*hw*.98,rim-.010)],'Wheel_silver','wheel',scale=False)
  lathe('Brake_backplate',[(y*.92,0),(y*.92,rim*.91)],'Cavity','wheel',scale=False)
  # Six sculpted spokes, independent faceted wedge solids, unbranded original pattern.
  num=6
  for i in range(num):
   t=2*pi*i/num;aa=[(-.052,.046),(.037,.056),(.028,.137),(-.020,.151),(-.037,.137)];front=[];back=[]
   for tang,rad in aa:
    xx=rad*cos(t)-tang*sin(t);zz=rad*sin(t)+tang*cos(t);front.append((xx,side*(hw*1.022+.006*(1-rad/rim)),zz));back.append((xx,side*(hw*.88),zz))
   nn=len(front);f=[tuple(range(nn)),tuple(range(nn,2*nn))]+[(j,(j+1)%nn,(j+1)%nn+nn,j+nn) for j in range(nn)];geom('Wheel_spoke',front+back,f,'Wheel_silver','wheel',False,False,bevel=.002 if DETAIL else 0)
  lathe('Hub_cap',[(side*hw*.99,0),(side*hw*.99,.050),(side*hw*1.07,.047),(side*hw*1.09,0)],'Wheel_silver','wheel',segments=max(16,N//2),scale=False)
  if DETAIL:
   for i in range(4):
    t=pi/4+i*pi/2;lathe('Wheel_bolt',[(0,.006),(.006,.006),(.008,.004)],'Chrome_reflector','wheel',segments=6,origin=(.065*cos(t),side*hw*1.012,.065*sin(t)),scale=False)
   tube('Valve',[(.126,side*hw*.99,-.073),(.13,side*hw*1.10,-.075)],.003,'Rubber','wheel',segments=5,scale=False)

def join_group(obs,name,pivot=(0,0,0)):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=obs[0];ob.name=name;ob.data.name=name+'_Mesh'
 # Recenter by translating mesh, not by leaving object transforms unapplied.
 if any(pivot):
  ob.data.transform(Matrix.Translation(-Vector(pivot)));ob.location=pivot
 # Weld radial cap centres and clear any near-zero faces before UV/LOD work.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-8);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.validate(verbose=False,clean_customdata=False);ob.data.update()
 # Smart projection supplies UV0 for later authored textures; no lightmap promise.
 bpy.context.view_layer.objects.active=ob;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.009);bpy.ops.object.mode_set(mode='OBJECT')
 if ob.data.uv_layers:ob.data.uv_layers[0].name='UV0'
 if LEV in ('LOD1','LOD2') and not (LEV=='LOD1' and name.startswith('SM_body')):
  ratio=.53 if LEV=='LOD1' else .39
  # Collapse only secondary local detail; wheel/outer surface extrema are protected.
  group=ob.vertex_groups.new(name='Decimate_interior')
  vs=ob.data.vertices;lo=[min(v.co[i] for v in vs) for i in range(3)];hi=[max(v.co[i] for v in vs) for i in range(3)]
  for v in vs:
   boundary=any(abs(v.co[i]-lo[i])<.0001 or abs(v.co[i]-hi[i])<.0001 for i in range(3))
   group.add([v.index],0 if boundary else 1,'REPLACE')
  mod=ob.modifiers.new('Distance_detail_reduction','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True;mod.vertex_group=group.name;mod.vertex_group_factor=10
  bpy.ops.object.modifier_apply(modifier=mod.name)
  ob.data.validate(verbose=False,clean_customdata=False);ob.data.update()
 ob['asset_origin']='Original procedural geometry';ob['lod']=LEV;ob['axes']='X forward, Y left, Z up';ob['units']='metres';return ob

def build_level(lev):
 global LEV,DETAIL,N,CUR,ROOT,GROUPS
 LEV=lev;DETAIL=C['levels'][lev]['detail'];N=C['levels'][lev]['wheel_segments'];CUR=collection('01_'+lev);COLLS[lev]=CUR;GROUPS={};ROOT=bpy.data.objects.new('VH_CompactHatchback_'+lev,None);CUR.objects.link(ROOT);ROOTS[lev]=ROOT;ROOT.empty_display_type='PLAIN_AXES';ROOT.empty_display_size=.4;ROOT['wheelbase_m']=C['wheelbase_m'];ROOT['is_drivable_rig']=False;ROOT['generation_reference']='2022-generation compact hatchback; original interpretation'
 lowerbody();cabin();doors();frontbumper();rearbumper();interior()
 wheel();mesh=join_group(GROUPS.pop('wheel'),'Wheel_FL_'+lev);mesh['rotation_axis_local']='Y';mesh['tyre_radius_m']=C['tyre_outer_radius_m'];mesh['tyre_width_m']=C['tyre_width_m']
 wheelobjects=[]
 for label,x,y in [('FL',C['front_axle_x_m'],C['track_front_m']/2),('FR',C['front_axle_x_m'],-C['track_front_m']/2),('RL',C['front_axle_x_m']-C['wheelbase_m'],C['track_rear_m']/2),('RR',C['front_axle_x_m']-C['wheelbase_m'],-C['track_rear_m']/2)]:
  o=mesh if label=='FL' else bpy.data.objects.new('Wheel_'+label+'_'+lev,mesh.data)
  if label!='FL':CUR.objects.link(o)
  pivot=bpy.data.objects.new('Hub_'+label+'_'+lev,None);CUR.objects.link(pivot);pivot.parent=ROOT;pivot.location=(x,y,C['tyre_outer_radius_m']);pivot.empty_display_type='ARROWS';pivot.empty_display_size=.13;pivot['steering_axis']='Z';pivot['rolling_axis']='Y';pivot['rig_status']='separated pivots only, no physics or constraints';o.parent=pivot;o.location=(0,0,0);wheelobjects.append(o)
 for group,obs in GROUPS.items():join_group(obs,'SM_'+group+'_'+lev)
 ALL[lev]=list(CUR.objects)
 for ob in ALL[lev]:
  if ob.type=='MESH':
   ob.data.calc_loop_triangles()
 STATS[lev]={'triangles':sum(len(o.data.loop_triangles) for o in ALL[lev] if o.type=='MESH'),'mesh_objects':sum(o.type=='MESH' for o in ALL[lev]),'materials':sorted(set(m.name for o in ALL[lev] if o.type=='MESH' for m in o.data.materials))}
 # Export only this hierarchy. glTF standard +Y up conversion performed by exporter.
 bpy.ops.object.select_all(action='DESELECT')
 for o in ALL[lev]:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=str(OUT/'exports'/('Galli_CompactHatchback_01_'+lev+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_materials='EXPORT',export_extras=True,export_cameras=False,export_lights=False)
 CUR.hide_render=True;CUR.hide_viewport=True
 print('LEVEL_COMPLETE',lev,json.dumps(STATS[lev]),flush=True)
for lev in C['levels']:build_level(lev)
# Separate simple closed convex collision, never using visual wheel-arch cavities.
LEV='COLLISION';DETAIL=0;CUR=collection('04_Collision_proxies');GROUPS={};ROOT=bpy.data.objects.new('COL_CompactHatchback',None);CUR.objects.link(ROOT);ROOT['engine_validation']='unvalidated'
box('UCX_CompactHatchback_00',(-.03,0,.594),(3.25,1.38,.67),'Cavity','collision',bevel=0)
# Convex cabin shell, 8 vertices with front windscreen/rear hatch slope.
v=[(.55,-.66,.90),(.55,.66,.90),(-1.59,.66,.90),(-1.59,-.66,.90),(.09,-.56,1.46),(.09,.56,1.46),(-1.19,.56,1.46),(-1.19,-.56,1.46)]
geom('UCX_CompactHatchback_01',v,F,'Cavity','collision',False)
for o in CUR.objects:o.display_type='WIRE'
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in CUR.objects];bpy.ops.export_scene.gltf(filepath=str(OUT/'exports'/'Galli_CompactHatchback_01_Collision.glb'),export_format='GLB',use_selection=True,export_yup=True,export_extras=True);CUR.hide_render=True;CUR.hide_viewport=True
COLLS['LOD0'].hide_render=False;COLLS['LOD0'].hide_viewport=False
# Studio lighting and cameras. Presentation objects are never in vehicle exports.
CUR=STAGE;ROOT=None;GROUPS={};LEV='STUDIO';DETAIL=2
box('Studio_ground',(0,0,-.065),(200,200,.10),'Studio_ground','stage',bevel=0,scale=False)
world=bpy.data.worlds.new('Studio_world');S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.18,.22,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45
for n,loc,power,size,col in [('Key',(4,2.5,6),1500,5,(.82,.91,1)),('Fill',(1,-4,3.5),1100,4,(1,.85,.66)),('Rim',(-4,2,4),1900,3,(.73,.87,1)),('Top',(-.8,0,7),1400,3,(1,1,1))]:
 data=bpy.data.lights.new(n,'AREA');ob=bpy.data.objects.new(n,data);STAGE.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,.7))-ob.location).to_track_quat('-Z','Y').to_euler();data.energy=power;data.shape='DISK';data.size=size;data.color=col
camd=bpy.data.cameras.new('Preview_camera');cam=bpy.data.objects.new('Preview_camera',camd);STAGE.objects.link(cam);S.camera=cam;camd.lens=55
S.render.threads_mode='FIXED';S.render.threads=4;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=32;S.cycles.use_denoising=True;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.resolution_x=1500;S.render.resolution_y=1000;S.view_settings.view_transform='AgX'
# Store component and envelope measurements from actual built geometry.
from mathutils import Vector
def bounds(obs):
 pts=[o.matrix_world@Vector(v) for o in obs if o.type=='MESH' for v in o.bound_box];return {'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)],'size':[max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3)]}
bpy.context.view_layer.update()
for lev in ALL:STATS[lev]['bounds_blender_m']=bounds(ALL[lev]);STATS[lev]['wheel_hubs_m']={o.name:list(o.location) for o in ALL[lev] if o.name.startswith('Hub_')}
(OUT/'qa'/'build_stats.json').write_text(json.dumps({'blender_version':bpy.app.version_string,'levels':STATS,'config':C},indent=2))
# Set an immediately useful viewport on open.
cam.location=(5.2,4.5,2.8);cam.rotation_euler=(Vector((0,0,.77))-cam.location).to_track_quat('-Z','Y').to_euler()
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_distance=5.2;area.spaces.active.region_3d.view_location=(0,0,.7);area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion();area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.object.select_all(action='DESELECT');ROOTS['LOD0'].select_set(True);bpy.context.view_layer.objects.active=ROOTS['LOD0'];S.render.filepath=str(OUT/'previews'/'front_threequarter.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Galli_CompactHatchback_01_v001_r008.blend'))
if not a.skip_render:
 shots=[('front_threequarter',(5.2,4.5,2.8),(0,0,.78),55),('rear_threequarter',(-5.1,4.3,2.7),(-.15,0,.78),55),('side_profile',(0,6,1.65),(0,0,.78),60),('front_detail',(4.2,-2.8,1.95),(.55,0,.65),60),('cabin_detail',(2.5,-2.2,2.3),(-.18,-.03,1.02),70)]
 for name,loc,target,lens in shots:
  cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=lens;S.render.filepath=str(OUT/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('RENDER_COMPLETE',name,flush=True)
print('BUILD_COMPLETE',str(OUT),flush=True)
