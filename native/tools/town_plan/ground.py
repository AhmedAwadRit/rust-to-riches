"""Natural ground between the fixed things: roads, paths and plots are given, the rest is the smoothest surface between them, then sampled on a lattice."""
from layout import *;from geo import *
import numpy as np
from matplotlib.path import Path
CELL=1.0
DL={}
for r in ROADS:
    c={i:q for i,q,_ in r.get('corners',[])};DL[r['id']]=fillet([[*p,c.get(i,0)] for i,p in enumerate(r['points'])])
nx,nz=451,377;X=np.arange(nx)*CELL-225;Z=np.arange(nz)*CELL-256
H=np.full((nz,nx),np.nan)
GX,GZ=np.meshgrid(X,Z)
def dist(L):
    D=np.full((nz,nx),9e9);Y=np.zeros((nz,nx))
    for a,b in zip(L,L[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1];l=dx*dx+dz*dz
        if l<1e-9: continue
        t=np.clip(((GX-a[0])*dx+(GZ-a[1])*dz)/l,0,1);d=np.hypot(GX-a[0]-t*dx,GZ-a[1]-t*dz);y=a[2]+t*(b[2]-a[2]);m=d<D;D[m]=d[m];Y[m]=y[m]
    return D,Y
def build(extra):
    H[:]=np.nan
    H[(GZ>=-256)&(GZ<=-252)]=14.2;H[(GZ>-215)&(GZ<-206)]=13.2        # hills behind the farm, rail shelf
    H[(GX<=-222)&(GZ<=-150)]=9;H[(GX<=-222)&(GZ>-150)&(GZ<=0)]=np.interp(GZ[(GX<=-222)&(GZ>-150)&(GZ<=0)],[-150,0],[8,1])
    H[(GX>=222)&(GZ<-90)]=np.interp(GZ[(GX>=222)&(GZ<-90)],[-256,-90],[13,4])
    m=(GX>-14)&(GX<37)&(GZ>-34)&(GZ<=-32);H[m]=2.5
    # shore
    b=(GX>=44)&(GX<=176)
    for z0,y0 in ((24,-1.2),(36,-3.0),(50,-4.2),(80,-6.5),(120,-7)): H[b&(abs(GZ-z0)<.6)]=y0
    H[(GX>=44)&(GX<=176)&(GZ>=24)&(GZ<=120)]=np.interp(GZ[(GX>=44)&(GX<=176)&(GZ>=24)&(GZ<=120)],[24,36,50,80,120],[-1.2,-3,-4.2,-6.5,-7])
    H[(GX<44)&(GZ>=24)]=-.15
    for p in PLOTS:
        m=(GX>=p['x'][0])&(GX<=p['x'][1])&(GZ>=p['z'][0])&(GZ<=p['z'][1]);H[m]=p['floor']
    for q in PATHS:
        D,Y=dist([tuple(v) for v in q['points']]);m=D<=q['width']/2;H[m]=Y[m]
    for r in ROADS:
        D,Y=dist(DL[r['id']][0]);w=r['width']/2+max(r['sidewalks'].values());m=(D<=w);H[m]=Y[m]-.05
    fixed=~np.isnan(H);A=np.where(fixed,H,np.nanmean(H))
    # multigrid-ish relaxation
    for step in (32,16,8,4,2,1):
        a=A[::step,::step].copy();f=fixed[::step,::step];h=np.where(f,H[::step,::step],0)
        for _ in range(500 if step>1 else 300):
            p=np.pad(a,1,mode='edge');n=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4;a=np.where(f,h,n)
        if step>1:
            zi=np.arange(nz)/step;xi=np.arange(nx)/step;z0=np.minimum(zi.astype(int),a.shape[0]-2);x0=np.minimum(xi.astype(int),a.shape[1]-2)
            fz=np.clip(zi-z0,0,1)[:,None];fx=np.clip(xi-x0,0,1)[None]
            up=(a[z0][:,x0]*(1-fz)*(1-fx)+a[z0+1][:,x0]*fz*(1-fx)+a[z0][:,x0+1]*(1-fz)*fx+a[z0+1][:,x0+1]*fz*fx);A=np.where(fixed,H,up)
        else: A=a
    return A,fixed
XS=[-225,-206,-190,-178,-166,-150,-134,-119,-104,-92,-85,-69,-55,-38,-25,-14,8,24,37,44,68,85,98,112,130,148,164,176,190,210,225]
ZS=[-254,-234,-218,-207,-195,-173,-151,-141,-127,-113,-101,-89,-75,-61,-46,-34,-31,-20,-8,10,23,24,36,50,80,120]
def lattice(A):
    g=lambda x,z:float(A[int(round((z+256)/CELL)),int(round((x+225)/CELL))])
    return [[round(g(x,z),2) for x in XS] for z in ZS]
def ev(L,x,z):
    i=min(max(np.searchsorted(XS,x,'right')-1,0),len(XS)-2);j=min(max(np.searchsorted(ZS,z,'right')-1,0),len(ZS)-2)
    u=(x-XS[i])/(XS[i+1]-XS[i]);v=(z-ZS[j])/(ZS[j+1]-ZS[j])
    return L[j][i]*(1-u)*(1-v)+L[j][i+1]*u*(1-v)+L[j+1][i]*(1-u)*v+L[j+1][i+1]*u*v
if __name__=='__main__':
    A,fx=build(None);L=lattice(A);np.save('raster.npy',A)
    for r in ROADS:
        e=[(ev(L,p[0],p[1])-p[2],round(p[0]),round(p[1])) for p in ([(a[0]+(b[0]-a[0])*k/8,a[1]+(b[1]-a[1])*k/8,a[2]+(b[2]-a[2])*k/8) for a,b in zip(DL[r['id']][0],DL[r['id']][0][1:]) for k in range(9)])]
        print(r['id'],'ground minus road',[(round(v,2),x,z) for v,x,z in (min(e),max(e))])
    for p in PLOTS:
        v=[ev(L,p['x'][0]+(p['x'][1]-p['x'][0])*i/8,p['z'][0]+(p['z'][1]-p['z'][0])*j/8)-p['floor'] for i in range(9) for j in range(9)]
        if max(map(abs,v))>.8: print(p['id'],'ground minus floor %.1f..%.1f'%(min(v),max(v)))
    m=~fx;print('free ground: lattice vs smooth, p95',round(float(np.percentile([abs(ev(L,X[i],Z[j])-A[j,i]) for j in range(0,nz,6) for i in range(0,nx,6) if m[j,i]],95)),2),len(XS)*len(ZS),'points')
