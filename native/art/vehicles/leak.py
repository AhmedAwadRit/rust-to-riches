"""Looks for holes in the walls of the cabin: from eye points inside, which directions meet no front face at all. The back of the outer skin is not drawn, so there one looks out through the body.
python leak.py <car>_full.glb [driver,rear left,...]       (the full file from the car's cache, everything shut; two to four minutes)
Prints, for each eye point, the part whose back is seen and where, in the game's axes. With names of eye points it also draws a map, height against depth.
A few rays at the waist line of a door are hairlines. Dozens at body_side, body_back or body_roof are a missing cover."""
import json,struct,sys,numpy as np
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; st=v.get('byteStride') or np.dtype(t).itemsize*k; return np.ndarray((a['count'],k),t,B,o,(st,np.dtype(t).itemsize))
def mat(nd):
    if 'matrix' in nd: return np.array(nd['matrix'],float).reshape(4,4).T
    m=np.eye(4); x,y,z,w=nd.get('rotation',[0,0,0,1]); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m[:3,:3]=R*np.array(nd.get('scale',[1,1,1])); m[:3,3]=nd.get('translation',[0,0,0]); return m
T=[];N=[];DS=[];pos={}
def walk(i,M):
    nd=J['nodes'][i]; W=M@mat(nd); pos[nd['name']]=W[:3,3]
    if 'mesh' in nd and not nd['name'].startswith('col_'):
        for p in J['meshes'][nd['mesh']]['primitives']:
            v=acc(p['attributes']['POSITION'])@W[:3,:3].T+W[:3,3]; f=acc(p['indices'])[:,0].astype(int).reshape(-1,3); T.append(v[f]); N.extend([nd['name']]*len(f)); m=J['materials'][p['material']]; DS.extend([bool(m.get('doubleSided')) or 'glass' in m['name']]*len(f))
    for c in nd.get('children',[]): walk(c,W)
for r in J['scenes'][J.get('scene',0)]['nodes']: walk(r,np.eye(4))
T=np.concatenate(T); N=np.array(N); DS=np.array(DS); e=pos.get('mount_driver_eye'); print('driver eye',e.round(2),len(T),'triangles')
only=sys.argv[2].split(',') if len(sys.argv)>2 else None
eyes={'driver':e,'rear left':e+[0,0,.72],'low left':e*[1,0,1]+[0,.72,-.1],'between':np.array([0,.85,e[2]-.15]),'bent':np.array([.12,.80,e[2]+.05])}
eyes={k:v for k,v in eyes.items() if not only or k in only}
C=T.mean(1); rad=np.linalg.norm(T-C[:,None],axis=2).max(1); out={}
g=np.arange(-88,89,2.0); 
for nm,o in eyes.items():
    d=C-o; L=np.linalg.norm(d,axis=1); d/=L[:,None]; near=L<=rad*1.02; an=np.where(near,np.pi,np.arcsin(np.minimum(rad/np.maximum(L,1e-9),1)))
    for el in range(-85,50,10):
        for az in range(0,360,10):
            ce=np.deg2rad(el); ca=np.deg2rad(az); cd=np.array([np.cos(ce)*np.sin(ca),np.sin(ce),-np.cos(ce)*np.cos(ca)]); k=np.where(np.arccos(np.clip(d@cd,-1,1))<=an+np.deg2rad(7.5))[0]
            E,A=np.meshgrid(np.deg2rad(el+np.arange(-4,5,2.)),np.deg2rad(az+np.arange(-4,5,2.))); D=np.stack([np.cos(E)*np.sin(A),np.sin(E),-np.cos(E)*np.cos(A)],-1).reshape(-1,3)
            t=T[k]; e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0]; q=o-t[:,0]; r=np.cross(q,e1)
            for dd in D:
                p=np.cross(dd,e2); De=(e1*p).sum(1); ok=np.abs(De)>1e-14; Dq=np.where(ok,De,1); u=(q*p).sum(1)/Dq; w=(r@dd)/Dq; z=(e2*r).sum(1)/Dq; h=ok&(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)&(z>.01)
                if (h&((De>0)|DS[k])).any(): continue
                hh=np.where(h)[0]
                if len(hh)==0: s='nothing'; x=o+dd*9
                else: j=hh[np.argmin(z[hh])]; s=N[k[j]]; x=o+dd*z[j]
                out.setdefault((nm,s),[]).append(x)
for (nm,s),v in sorted(out.items(),key=lambda q:-len(q[1])):
    v=np.array(v); print('%-11s %-16s %3d rays, x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f'%(nm,s,len(v),*np.stack([v.min(0),v.max(0)],1).ravel()))

if only:
    for (nm,s_),v in out.items():
        v=np.array(v)
        if len(v)<8: continue
        h,ye,ze=np.histogram2d(v[:,1],v[:,2],bins=[np.arange(.1,1.5,.1),np.arange(-.6,2.5,.1)]); print(nm,s_); [print('  y %.1f '%ye[i],' '.join('%3d'%c if c else '  .' for c in h[i])) for i in range(len(h))[::-1] if h[i].any()]; print('  z from -.6 in steps of .1')
