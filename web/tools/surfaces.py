"""Realistic surface set: colour (neutral) + packed normal/roughness strips. usage: python surfaces.py <repo> <out>"""
import sys,json,numpy as np
from PIL import Image
R,O=sys.argv[1:3];S=1024
LAY=['painted_plaster_wall','concrete_floor_worn_001','asphalt_04','asphalt_pit_lane','gravel_road','concrete_pavers','sparse_grass','red_bricks_04','running_bond_brick','corrugated_iron','ganges_river_pebbles','ceramic_tiled_band','dry_ground_01','sandy_gravel','forest_floor']
s2l=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
for S in(1024,512):
    A=Image.new('RGB',(S*4,S*4));N=Image.new('RGB',(S*4,S*4))
    for i,n in enumerate(LAY):
        g=lambda k,m='RGB':np.asarray(Image.open(f'{R}/Data/pbr/{n}/{k}.png').convert(m).resize((S,S),Image.LANCZOS),np.float32)/255
        l=s2l(g('alb'));c=l2s(np.clip(l/l.mean((0,1))*.4,0,1));nr=g('nrm');r=g('rough','L');at=(i%4*S,i//4*S)
        A.paste(Image.fromarray((c*255).round().astype('u1')),at);N.paste(Image.fromarray((np.dstack([nr[...,0],nr[...,1],r])*255).round().astype('u1')),at)
    A.save(f'{O}/surf{S}.webp',quality=80,method=6);N.save(f'{O}/surfn{S}.webp',quality=86,method=6)
