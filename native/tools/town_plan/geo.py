import math
def fillet(V):
    """V: [[x,z,y,r]] -> dense [(x,z,y)], arcs {index:(from,to,center)}. The elevation of a corner belongs to the middle of its arc."""
    out=[tuple(V[0][:2])];arcs={};mid=[(0,V[0][2])];ms=[]
    for i in range(1,len(V)-1):
        p,q,n=V[i-1],V[i],V[i+1];r=q[3]
        if not r: out.append(tuple(q[:2]));ms.append((len(out)-1,q[2]));continue
        a=(p[0]-q[0],p[1]-q[1]);c=(n[0]-q[0],n[1]-q[1]);la,lc=math.hypot(*a),math.hypot(*c);a=(a[0]/la,a[1]/la);c=(c[0]/lc,c[1]/lc)
        ang=math.acos(max(-1,min(1,a[0]*c[0]+a[1]*c[1])));t=r/math.tan(ang/2);A=(q[0]+a[0]*t,q[1]+a[1]*t);B=(q[0]+c[0]*t,q[1]+c[1]*t)
        bx,bz=a[0]+c[0],a[1]+c[1];l=math.hypot(bx,bz);h=r/math.sin(ang/2);C=(q[0]+bx/l*h,q[1]+bz/l*h)
        a0=math.atan2(A[1]-C[1],A[0]-C[0]);d=(math.atan2(B[1]-C[1],B[0]-C[0])-a0+math.pi)%(2*math.pi)-math.pi
        for k in range(17): out.append((C[0]+r*math.cos(a0+d*k/16),C[1]+r*math.sin(a0+d*k/16)))
        ms.append((len(out)-9,q[2]));arcs[i]=(A,B,C,t)
    out.append(tuple(V[-1][:2]));s=[0]
    for u,v in zip(out,out[1:]): s.append(s[-1]+math.dist(u,v))
    ks=[(0,V[0][2])]+[(s[i],y) for i,y in ms]+[(s[-1],V[-1][2])];res=[]
    for p,d in zip(out,s):
        for (d0,y0),(d1,y1) in zip(ks,ks[1:]):
            if d0-1e-9<=d<=d1+1e-9: res.append((*p,y0+(y1-y0)*(d-d0)/max(1e-9,d1-d0)));break
    return res,arcs,s
def near(p,L):
    """distance to a dense line, elevation there, chainage"""
    best=(9e9,0,0);s=0
    for a,b in zip(L,L[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1];l=dx*dx+dz*dz;n=math.sqrt(l)
        t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)) if l else 0
        d=math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)
        if d<best[0]: best=(d,a[2]+t*(b[2]-a[2]) if len(a)>2 else 0,s+t*n)
        s+=n
    return best
