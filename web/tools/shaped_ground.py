"""How much the ground in front of the school row west of the Tinau bridge is higher (or lower) than the map's, one number a metre in 1/25 m -> src/shaped_ground.json (used by src/shaped_ground.js).
python tools/shaped_ground.py <folder with ground_after.f32 and ground_before.f32>"""
import numpy as np,json,sys,base64
D=sys.argv[1]+'/';L=lambda n:np.fromfile(D+n,np.float32).reshape(961,1141)
d=(L('ground_after.f32')-L('ground_before.f32'))[::2,::2]   # metres from x -900, z -420
x0,z0,x1,z1=-641,-290,-518,-236;q=d[z0+420:z1+421,x0+900:x1+901].copy();q[abs(q)<.03]=0
print('largest left out at the rim',abs(q[0]).max(),abs(q[-1]).max(),abs(q[:,0]).max(),abs(q[:,-1]).max(),'range',q.min(),q.max(),'cells',(q!=0).sum())
for e in range(3):
    w=(e+1)/4
    for s in(np.s_[e,:],np.s_[-1-e,:],np.s_[:,e],np.s_[:,-1-e]):q[s]*=w   # to nothing at the rim: no step in the ground
b=np.clip(np.round(q*25),-127,127).astype(np.int8);json.dump(dict(x=x0,z=z0,w=b.shape[1],h=b.shape[0],d=base64.b64encode(b.tobytes()).decode()),open('src/shaped_ground.json','w'))
