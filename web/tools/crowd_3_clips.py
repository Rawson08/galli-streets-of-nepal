"""Crowd, step 3: movement clips -> one small file of bone turns. usage: python -I crowd_3_clips.py <raw> <cast.json> <out folder>"""
import sys,json,numpy as np,gzip
RAW,CAST,O=sys.argv[1:4];C=np.load(RAW+'/clips.npz');J=json.load(open(CAST));META=json.load(open(RAW+'/clips.json'))
# name: clip, from second, seconds (0 = whole walking cycle), rows per second
L={'walk':('walk_neutral',0,0,20),'walk2':('walk_neutral_02',0,0,20),'slow':('walk_slow_01',0,0,18),'fast':('walk_fast_01',0,0,20),'run':('run_neutral',0,0,30),'idle':('idle_neutral_01',1.5,7.5,6),'idle2':('idle_neutral_02',1,8,6),'look':('idle_look_around_01',.5,3.6,8),'wait':('idle_waiting_01',4,9,7),'phone':('cell_phone_talk_01',4,8,7),'text':('cell_phone_textmessage',4,7,5),
 'talk':('gestic_talk_neutral_01',3,8.5,9),'talk2':('gestic_talk_neutral_02',3,8.5,9),'listen':('gestic_listen_neutral_01',3,7,6),'laugh':('gestic_laugh_low',2,6,9),'squat':('crouch_idle',.8,5.8,5),'sit':('sit_chair_idle_neutral_01',3,7,5),'sit2':('sit_chair_idle_look_around',.8,5.5,7),'umbrella':('umbrella_idle_01',4,6,5),'bag':('hold_bag_idle',3,6,5),'wave':('wave_01',.3,2.5,10)}
out=[];tab={'m':{},'f':{}};tot={}
def nlerp(a,b,t):
    b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b);q=a+(b-a)*t;return q/np.linalg.norm(q,axis=-1,keepdims=True)
for g in 'mf':
    r=0
    for k,(c,s0,sec,fps) in L.items():
        n=f'{g}_{c}';n=n if n+'_q' in C else n+'_01'
        if n+'_q' not in C:print('missing',n);continue
        q,p=C[n+'_q'],C[n+'_p'];N=len(q)
        if sec==0:a,b=0,N-1;fade=0
        else:a=int(s0*30);b=min(N-1,a+int(sec*30));fade=min(a,15)
        m=max(8,round((b-a)/30*fps));Q=[];P=[]
        def at(f):
            i=int(np.clip(np.floor(f),0,N-2));t=np.clip(f-i,0,1);return nlerp(q[i],q[i+1],t),p[i]*(1-t)+p[i+1]*t
        for i in range(m):
            f=a+(b-a)*i/m;qq,pp=at(f)
            if fade and f>b-fade:t=(f-(b-fade))/fade;q2,p2=at(f-(b-a));qq=nlerp(qq,q2,t);pp=pp*(1-t)+p2*t
            Q.append(qq);P.append(pp)
        Q=np.array(Q);P=np.array(P)
        if sec==0:gap=np.abs((q[0]*q[N-1]).sum(-1)).min();P[:,0]-=0;assert gap>.9,(n,gap)
        P[:,[0,2]]-=P[:,[0,2]].mean(0)*(1 if sec==0 else 1);tab[g][k]=[r,m,round(m/((b-a)/30),3)];r+=m
        out.append(np.round(Q[...,[1,2,3,0]]*32767).astype('<i2').tobytes()+np.round(P*8000).astype('<i2').tobytes())
    tot[g]=r
raw=b''.join(out);open(O+'/clips.bin','wb').write(gzip.compress(raw,9));legs={g:META[g+'_walk_neutral']['leg'] for g in 'mf'}
R={s:[[*[round(v,5) for v in (m[0][3],m[1][3],m[2][3])],*m[0][:3],*m[1][:3],*m[2][:3]] for m in rest] for s,rest in J['rest'].items()}
json.dump({'cast':J['cast'],'clips':tab,'leg':legs,'rest':R,'bones':J['bones']},open(O+'/people.json','w'),separators=(',',':'));print(tot,'rows; clips KB',len(gzip.compress(raw,9))>>10,tab['m'])
