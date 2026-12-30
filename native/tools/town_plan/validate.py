"""Checks plan.json on its own: reads only the JSON, the names in the rules and the document. Usage: validate.py plan.json names.json [WORLD_DESIGN.md]"""
import json,math,sys,re,itertools
P=json.load(open(sys.argv[1],encoding='utf8'));N=json.load(open(sys.argv[2],encoding='utf8'));DOC=open(sys.argv[3],encoding='utf8').read() if len(sys.argv)>3 else None
bad=[];ok={}
def check(group,cond,msg):
    ok.setdefault(group,[0,0]);ok[group][0 if cond else 1]+=1
    if not cond: bad.append(f'{group}: {msg}')
# ---------- geometry, written again on purpose, not shared with the generator
def dense(road,step=1.0):
    V=road['points'];C={c['point']:c for c in road.get('corners',[])};path=[tuple(V[0][:2])];ms=[(0,V[0][2])];L=0
    def go(p):
        nonlocal L
        L+=math.dist(path[-1],p);path.append(p)
    for i in range(1,len(V)):
        if i in C:
            c=C[i];A,B,O=c['arc_from'],c['arc_to'],c['center'];R=c['radius'];go(tuple(A))
            a0=math.atan2(A[1]-O[1],A[0]-O[0]);a1=math.atan2(B[1]-O[1],B[0]-O[0]);d=math.remainder(a1-a0,2*math.pi);n=40
            for k in range(1,n+1):
                go((O[0]+R*math.cos(a0+d*k/n),O[1]+R*math.sin(a0+d*k/n)))
                if k==n//2: ms.append((L,V[i][2]))
        else: go(tuple(V[i][:2]));ms.append((L,V[i][2]))
    # resample by chainage
    s=[0]
    for a,b in zip(path,path[1:]): s.append(s[-1]+math.dist(a,b))
    out=[];n=max(1,int(L/step));j=0
    for k in range(n+1):
        q=L*k/n
        while j<len(s)-2 and s[j+1]<q: j+=1
        f=(q-s[j])/max(1e-9,s[j+1]-s[j]);x=path[j][0]+f*(path[j+1][0]-path[j][0]);z=path[j][1]+f*(path[j+1][1]-path[j][1])
        for (d0,y0),(d1,y1) in zip(ms,ms[1:]):
            if d0-1e-6<=q<=d1+1e-6: y=y0+(y1-y0)*(q-d0)/max(1e-9,d1-d0);break
        out.append((x,z,y,q))
    return out,L
R={r['id']:r for r in P['roads']};D={k:dense(r) for k,r in R.items()}
F={f['id']:f for f in P['footpaths']};DF={k:dense(f) for k,f in F.items()}
PL={p['id']:p for p in P['plots']};SP={s['id']:s for s in P['spots']}
half=lambda r:r['width']/2+max(r['sidewalks'].values())
def rect(c,w,d): return (c[0]-w/2,c[0]+w/2,c[1]-d/2,c[1]+d/2)
def box(p): return (*p['x'],*p['z'])
def hit(a,b,g=0): return min(a[1],b[1])-max(a[0],b[0])>g+1e-6 and min(a[3],b[3])-max(a[2],b[2])>g+1e-6
def inside(a,b,t=.011): return a[0]>=b[0]-t and a[1]<=b[1]+t and a[2]>=b[2]-t and a[3]<=b[3]+t
def pd(x,z,b): return math.hypot(max(b[0]-x,0,x-b[1]),max(b[2]-z,0,z-b[3]))
# ---------- shape of the data
for k in ('roads','footpaths','plots','ground','sea','test_loop','spots','sellers','people'): check('keys',k in P and P[k],k)
for col,name in ((P['roads'],'road'),(P['plots'],'plot'),(P['spots'],'spot'),(P['footpaths'],'path')):
    ids=[x['id'] for x in col];check('unique ids',len(ids)==len(set(ids)),name)
for p in PL.values():
    check('plot fields',p['x'][0]<p['x'][1] and p['z'][0]<p['z'][1] and p['build'] in('in','counter','front','open','far') and p['stage'] in(1,2,3,4) and p['rotation'] in(0,90,180,-90),p['id'])
# ---------- plots, buildings, roads, sea
for a,b in itertools.combinations(PL,2): check('plots do not overlap',not hit(box(PL[a]),box(PL[b])),f'{a} {b}')
B=[]
for p in PL.values():
    bs=[(q,rect(q['center'],*q['size'][:2])) for q in p['buildings']];B+=[(p,*x) for x in bs]
    for q,r in bs: check('buildings inside plots',inside(r,box(p)),f"{p['id']} {q['name']} {r}")
    for (q,r),(q2,r2) in itertools.combinations(bs,2): check('buildings do not overlap',not hit(r,r2) or q.get('part_of')==q2['name'] or q2.get('part_of')==q['name'],f"{p['id']} {q['name']}/{q2['name']}")
JOIN={('farm_track','J1'),('market_street','E1')}   # the track runs into the farm; Market Street ends at a T in front of the town hall
for k,(L,_) in D.items():
    for p in PL.values():
        m=min(pd(x,z,box(p)) for x,z,_,_ in L);check('roads clear of plots',m>=half(R[k])-.06 or (k,p['id']) in JOIN,f'{k} {p["id"]} {m:.2f} < {half(R[k]):.2f}')
for k,(L,_) in DF.items():
    for p in PL.values():
        m=min(pd(x,z,box(p)) for x,z,_,_ in L);check('paths clear of plots',m>=F[k]['width']/2-.01,f'{k} {p["id"]} {m:.2f}')
# land outline
edge=[]
for e in P['sea']['edges']:
    if e['kind']!='seawall': 
        for q in e['points']:
            if not edge or edge[-1]!=tuple(q): edge.append(tuple(q))
land=[(-225,-260),*[q for q in edge],(225,-260)]
def onland(x,z):
    r=False
    for (x0,z0),(x1,z1) in zip(land,land[1:]+land[:1]):
        if (z0>z)!=(z1>z) and x<(x1-x0)*(z-z0)/(z1-z0)+x0: r=not r
    return r
def sd(p,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/max(1e-9,dx*dx+dz*dz)));return math.dist(p,(a[0]+t*dx,a[1]+t*dz))
for k,(L,_) in D.items():
    m=min(sd((x,z),a,b) for x,z,_,_ in L for a,b in zip(edge,edge[1:]));check('roads clear of the water',m>=(half(R[k]) if k!='market_street' else R[k]['width']/2)+.5 and all(onland(x*.9999,z) for x,z,_,_ in L),f'{k} {m:.2f}')
for p in PL.values():
    b=box(p);c=[(min(max(x,-224.9),224.9),z) for x in (b[0]+.01,b[1]-.01) for z in (b[2]+.01,b[3]-.01)];check('plots on land',all(onland(*q) for q in c),p['id'])
# ---------- corners
for k,r in R.items():
    for c in r['corners']:
        i=c['point'];a,q,n=[v[:2] for v in r['points'][i-1:i+2]]
        for e in ('arc_from','arc_to'): check('arcs',abs(math.dist(c[e],c['center'])-c['radius'])<.02,f'{k} {i} {e}')
        check('arcs',sd(c['arc_from'],a,q)<.02 and sd(c['arc_to'],q,n)<.02,f'{k} {i} not tangent to the legs')
        v=(c['arc_from'][0]-c['center'][0],c['arc_from'][1]-c['center'][1]);w=(q[0]-a[0],q[1]-a[1]);check('arcs',abs(v[0]*w[0]+v[1]*w[1])/math.hypot(*w)/c['radius']<.005,f'{k} {i} kink')
    cs=r['corners']
    for c,d in zip(cs,cs[1:]):
        if d['point']==c['point']+1:
            q=r['points'][c['point']][:2];check('arcs',math.dist(q,c['arc_to'])<=math.dist(q,d['arc_from'])+.02,f'{k} arcs overlap {c["point"]}')
grade={}
for k,(L,n) in {**D,**DF}.items():
    st=F.get(k,{}).get('stairs',[]);g=0
    for a,b in zip(L,L[1:]):
        v=abs(b[2]-a[2])/max(1e-9,b[3]-a[3])*100
        if not st: g=max(g,v)
    grade[k]=g
    if k in R: check('road lengths',abs(n-R[k]['length'])<.3,f'{k} {n:.1f} {R[k]["length"]}');check('grades',g<10.05,f'{k} {g:.1f}%')
for k,f in F.items():
    V=f['points'];S={s['segment']:s for s in f['stairs']}
    for i,(a,b) in enumerate(zip(V,V[1:])):
        run=math.dist(a[:2],b[:2]);up=b[2]-a[2]
        if i in S: s=S[i];check('stairs',abs(up-s['risers']*s['rise'])<.01 and abs(run-(s['risers']-1)*s['tread'])<.01,f'{k} {i} rise {up:.3f} run {run:.3f}')
        else: check('path grades',abs(up)/run<.12,f'{k} {i} {up/run*100:.1f}%')
# ---------- everything can be reached: network of roads and paths
nodes=list(D)+list(DF);G={n:set() for n in nodes};A={**D,**DF};hw=lambda k:half(R[k]) if k in R else F[k]['width']/2
for a,b in itertools.combinations(nodes,2):
    best=min((math.dist(p[:2],q[:2]),p,q) for p in A[a][0] for q in A[b][0])
    if best[0]<=hw(a)+hw(b)+.6:
        G[a].add(b);G[b].add(a)
        if a in R and b in R: check('junction levels',abs(best[1][2]-best[2][2])<.12,f'{a} {b} {best[1][2]:.2f} {best[2][2]:.2f}')
        else: check('junction levels',abs(best[1][2]-best[2][2])<.35,f'{a} {b} {best[1][2]:.2f} {best[2][2]:.2f}')
seen={'harbor_road'};todo=['harbor_road']
while todo:
    for n in G[todo.pop()]-seen: seen.add(n);todo.append(n)
check('road network connected',seen==set(nodes),set(nodes)-seen)
CAR={}
for p in PL.values():
    b=box(p);car=min((min(pd(x,z,b) for x,z,_,_ in D[k][0])-half(R[k]),k) for k in D);foot=min((min(pd(x,z,b) for x,z,_,_ in A[k][0])-hw(k),k) for k in A);CAR[p['id']]=car
    check('plots reach a road or path',foot[0]<2.0 or p['build']=='far',f"{p['id']} {foot}")
    if any(s['plot']==p['id'] for s in SP.values()): check('car plots reach a road',car[0]<1.0,f"{p['id']} {car}")
# ---------- entrances
def level(x,z):
    """street level beside the nearest road"""
    m=min((math.hypot(x-q[0],z-q[1])-half(R[k]),q[2],k) for k in D for q in D[k][0]);r=R[m[2]];return m[1]-r['width']/2*.02+(.15 if max(r['sidewalks'].values()) else 0),m[0]
FW={0:(0,-1),90:(-1,0),180:(0,1),-90:(1,0)}
def onface(pt,r,rot,t=.35):
    dx,dz=FW[rot];f=[(r[2]+0) if dz<0 else r[3]] if dz else [r[0] if dx<0 else r[1]]
    return (abs(pt[1]-f[0])<=t and r[0]<=pt[0]<=r[1]) if dz else (abs(pt[0]-f[0])<=t and r[2]<=pt[1]<=r[3])
for p in PL.values():
    e=p['entrance'];b=box(p);gate=abs(pd(*e,b))<.01 and min(abs(e[0]-b[0]),abs(e[0]-b[1]),abs(e[1]-b[2]),abs(e[1]-b[3]))<.05
    dr=any(onface(e,rect(q['center'],*q['size'][:2]),q['rotation']) for q in p['buildings']);check('entrance on a front wall or the plot edge',gate or dr,f"{p['id']} {e}")
    y,d=level(*e)
    if p['build']!='far' and p['id']!='I4': check('floor meets the street',abs(p['floor']-y)<=.2+max(0,d)*.1,f"{p['id']} floor {p['floor']} street {y:.2f} {d:.1f} m away")
# ---------- parked cars
def crect(s): w,d=(2.0,4.9) if s['rotation'] in(0,180) else (4.9,2.0);return rect(s['at'],w,d)
for s in SP.values():
    p=PL[s['plot']];c=crect(s);side=(c[0]-.9,c[1]+.9,c[2],c[3]) if s['rotation'] in(0,180) else (c[0],c[1],c[2]-.9,c[3]+.9)
    check('spots inside their plot',inside(side,box(p)),f"{s['id']} {side}")
    for q in p['buildings']:
        r=rect(q['center'],*q['size'][:2])
        if s.get('inside'):
            if hit(r,c): check('spots clear of buildings',inside(side,r),f"{s['id']} does not fit {q['name']}")
        elif not q.get('open'): check('spots clear of buildings',not hit(side,r),f"{s['id']} {q['name']}")
for a,b in itertools.combinations(SP.values(),2):
    ca,cb=crect(a),crect(b)
    if a['plot']==b['plot']: check('spots clear of each other',not hit((ca[0]-.9,ca[1]+.9,ca[2],ca[3]),cb),f"{a['id']} {b['id']}")
g=PL['A1'];r=rect(g['buildings'][0]['center'],*g['buildings'][0]['size'][:2]);lane=min(crect(s)[0] for s in SP.values() if s['use']=='your_sale')-r[1];check('car can pass to the yard',lane>=3.0,f'{lane:.1f} m')
r=tuple(round(v,6) for v in r);ax=[round(v,6) for v in rect(g['buildings'][1]['center'],*g['buildings'][1]['size'][:2])[:2]];check('garage as given',r==(-7.8,7.8,-10.0,0.0) and g['shutters']==[-4.4,0,4.4] and g['bay_pitch']==4.4 and g['bay_clear_height']>=4 and ax==[-14.0,-7.8],(r,ax))
for x in g['shutters']: check('garage as given',r[0]+1.65<x<r[1]-1.65,x)
# ---------- people
flat=lambda d:[(k,n) for k,v in d.items() for n in (v if isinstance(v,list) else [v])]
want=dict((n,k) for k,n in flat(N['sellers']))
check('seller names match the rules',set(want)==set(P['sellers']),set(want)^set(P['sellers']))
PLACE={'farmer':'barn','trader':'lot','rico':'rival'}
used=[]
for n,s in P['sellers'].items():
    check('seller types and places',want.get(n)==s['type'] and s['place']==PLACE.get(s['type'],'street'),n);p=PL[s['plot']];used+=[s['spot'],s['second_spot']]
    check('seller stage 2 or earlier',p['stage']<=2,f'{n} {s["plot"]} stage {p["stage"]}')
    for k in ('spot','second_spot'): check('seller spots exist',s[k] in SP and SP[s[k]]['plot']==s['plot'],f'{n} {k}')
    check('seller doors on a front wall',any(onface(s['door'],rect(q['center'],*q['size'][:2]),q['rotation'],.06) and q['rotation']==s['door_rotation'] for q in p['buildings']),f"{n} {s['door']}")
    for k in ('spot','second_spot'):
        c=crect(SP[s[k]])
        if not SP[s[k]].get('inside') and s['type']!='rico': check('car does not block the door',pd(*s['door'],c)>=1.0,f'{n} {k} {pd(*s["door"],c):.2f}')
check('one address each',len(used)==len(set(used)),'spot used twice')
for f in range(1): 
    pw={}
    for n,s in P['sellers'].items(): pw.setdefault(tuple(s['door']),[]).append(n)
    check('one address each',all(len(v)==1 for v in pw.values()),pw)
names=[n for _,n in flat(N['buyers'])+flat(N['bidders'])+flat(N['clients'])];have=[c['name'] for c in P['people']]
check('customer names match the rules',set(names)<=set(have),set(names)-set(have));check('customer names match the rules',len(have)==len(set(have)),'twice')
grp={n:k for k,n in flat(N['buyers'])}
for c in P['people']:
    b=box(PL[c['plot']]);x,z=c['at'];check('people inside their plot',pd(x,z,b)==0,f"{c['name']} {c['at']}")
    if c['name'] in grp and c['name']!='Rico Valdane': check('customer groups',c['group']==grp[c['name']],c['name'])
    q=[pd(x,z,rect(u['center'],*u['size'][:2]))==0 for u in PL[c['plot']]['buildings'] if not u.get('open')];check('people indoors or outdoors as said',any(q)==bool(c.get('inside')),f"{c['name']} {c['at']} {q}")
    for s in SP.values():
        if s['plot']==c['plot'] and not s.get('second_for'): check('people not inside a parked car',pd(x,z,crect(s))>.3,f"{c['name']} {s['id']}")
# ---------- test loop
T=P['test_loop'];tests=[s['test'] for s in T['stretches'] if s['test']];check('loop covers every road test',set(tests)=={'floorIt','gears','brakeHard','handsOff','potholes'} and set(tests)<=set(N['checks']),tests)
def ch(k,p): return min((math.dist(p,q[:2]),q[3]) for q in D[k][0])
for a in T['stretches']:
    p,q=ch(a['road'],a['start']),ch(a['road'],a['end']);check('loop stretches',p[0]<.6 and q[0]<.6 and abs(abs(p[1]-q[1])-(a['to']-a['from']))<1.6,f"{a['id']} {abs(p[1]-q[1]):.1f} m, says {a['to']-a['from']}")
for a,b in zip(T['stretches'],T['stretches'][1:]): check('loop stretches',0<=b['from']-a['to']<=12.1 and math.dist(a['end'],b['start'])<=b['from']-a['to']+.6,f"{a['id']} {b['id']}")
total=ch('harbor_road',(0,17))[1]-ch('harbor_road',(-90,17))[1]+D['slip_lane'][1]+D['ropewalk_bends'][1]+D['railside'][1]+D['customs_hill'][1]+170;check('loop length',abs(total-T['length_by_slip_lane'])<1.5 and abs(total-D['slip_lane'][1]+100-T['length'])<1.5,f'{total:.1f}')
for h in T['slip_lane']['holes']:
    d=ch('slip_lane',h['at'])[0];check('potholes on the road',1.5+.6<=d+0<=3-h['width']/2 or .5<d<1.5,f"{h} {d:.2f}")
gb=T['gravel_bed'];check('gravel bed free',all(not hit((*gb['x'],*gb['z']),box(p)) for p in PL.values()),'')
# ---------- ground
gr=P['ground'];X,Z=gr['x'],gr['z'];Q=gr['points'];check('ground lattice',len(Q)==len(X)*len(Z) and all(Q[j*len(X)+i][:2]==[X[i],Z[j]] for j in range(len(Z)) for i in range(len(X))) and X==sorted(set(X)) and Z==sorted(set(Z)),'order')
def lat(x,z):
    i=max(0,min(len(X)-2,sum(v<=x for v in X)-1));j=max(0,min(len(Z)-2,sum(v<=z for v in Z)-1));u=(x-X[i])/(X[i+1]-X[i]);v=(z-Z[j])/(Z[j+1]-Z[j]);h=lambda a,b:Q[b*len(X)+a][2]
    return h(i,j)*(1-u)*(1-v)+h(i+1,j)*u*(1-v)+h(i,j+1)*(1-u)*v+h(i+1,j+1)*u*v
SEG={k:[(a,b) for a,b in zip(L[::4]+[L[-1]],L[4::4]+[L[-1]]) if a!=b] for k,(L,_) in A.items()}
def ground(x,z):
    for p in PL.values():
        if pd(x,z,box(p))==0: return p['floor']
    if not onland(x,z) : return P['sea']['level']
    base=lat(x,z);best=(9e9,0)
    for k,S in SEG.items():
        w=hw(k)
        for a,b in S:
            dx,dz=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz)));d=math.hypot(x-a[0]-t*dx,z-a[1]-t*dz)-w
            if d<best[0]: best=(d,a[2]+t*(b[2]-a[2]))
    if best[0]<=0: return best[1]
    f=min(1,best[0]/3);return best[1]*(1-f)+base*f
gap=[]
for k,(L,_) in D.items():
    for x,z,y,_ in L[::5]:
        v=lat(x,z)-y;gap.append((abs(v),k,round(x),round(z),round(v,2)))
check('ground follows the roads',max(gap)[0]<1.0,max(gap))
for p in PL.values():
    c=(sum(p['x'])/2,sum(p['z'])/2);v=lat(*c)-p['floor'];check('ground follows the plots',abs(v)<1.0,f"{p['id']} {v:.2f}")
# ---------- sight lines, against buildings and against the ground
def look(a,b,skip=()):
    r=[]
    for p,q,c in B:
        if p['id'] in skip: continue
        lo=p['floor'] if not q.get('open') else p['floor']+3.6;hi=p['floor']+q['size'][2]
        for i in range(1,2000):
            t=i/2000;x,y,z=(a[j]+t*(b[j]-a[j]) for j in range(3))
            if c[0]<x<c[1] and c[2]<z<c[3] and lo<y<hi: r.append(f"{p['id']} {q['name']} (line {y:.1f}, top {hi:.1f})");break
    m=(9e9,)
    n=int(math.dist(a,b)/1.5)
    for i in range(2,n-1):
        t=i/n;x,y,z=(a[j]+t*(b[j]-a[j]) for j in range(3))
        if z<104 and (abs(z)>300)==False:
            h=ground(x,z)
            if y-h<m[0]: m=(y-h,round(x),round(z),round(h,1))
    if m[0]<0: r.append(f'ground at {m[1:]} by {-m[0]:.1f} m')
    return r,m
V=[('Doorway','harbor light',(0,1.68,1),(-42,10.5,98),(),1),('Left shutter','harbor light',(4.4,1.68,1),(-42,10.5,98),(),1),('Right shutter','harbor light',(-4.4,1.68,1),(-42,10.5,98),(),1),
('Doorway',"Rico's sign",(0,1.68,1),(16,4.0,31.9),('A2',),1),('Apron','headland house',(0,1.6,9),(191,14,54),('K2',),1),('Apron','gas canopy',(0,1.6,9),(102,5,4.1),('B2',),1),("Apron","landlord's upper window",(0,1.6,9),(150,7.6,.1),('B3',),1),
('Apron','diner sign',(0,1.6,9),(-42,5,7.1),('D1',),1),('Apron','water tower',(0,1.6,9),(-134,38,-170),('I1',),0),("Rico's side of the road",'water tower',(-20,1.5,22),(-134,38,-170),('I1',),1),
('Road at x = -28','town hall clock',(-28,1.4,15),(-62,21.9,-106.3),('E1',),1),("Rico's lot",'your sign',(-9,1.5,30),(0,4.4,.1),('A1',),1),('Overlook','harbor light',(-14,7.8,-63),(-42,10.5,98),(),1),('Overlook',"Rico's roof sign",(-14,7.8,-63),(16,4.9,33),('A2',),1),
('Gas station','your sign',(95,1.5,14),(0,4.4,.1),('A1',),1),('Auction gate','your sign',(-132,1.5,14),(-2,4.4,.1),('A1',),0),('Railside, east end','water tower',(160,14.6,-200),(-134,38,-170),('I1',),1),
('Top of Market Street','the sea',(-62,7.7,-92),(-62,-3,80),(),1),('Top of the Steps','your roof',(40.5,8.0,-62),(4,5.2,-6),('A1',),1),('Top of the Steps','the sea',(40.5,8.0,-62),(40.5,-3,90),(),1),('Customs Hill','the sea',(170,14.6,-190),(170,-3,120),(),1),
('Railside, middle','the horizon',(13,14.6,-198),(13,14.4,130),(),1)]
print('SIGHT LINES')
for a,b,p,q,sk,exp in V:
    r,m=look(p,q,sk);check('sight lines as the document says',(not r)==bool(exp),f'{a} to {b}: {r}')
    print(f"  {a} to {b}: {math.dist(p,q):.0f} m, {'clear' if not r else 'BLOCKED by '+', '.join(r)}, lowest gap to the ground {m[0]:.1f} m at {m[1:3]}")
# how tall may the garage be
h=5.6
gb0=[x for x in B if x[0]['id']=='A1' and x[1]['name']=='garage'][0]
while True:
    gb0[1]['size'][2]=h+.05;r=[look(p,q,sk)[0] for a,b,p,q,sk,exp in V if a=='Overlook' and 'Rico' in b][0]
    if r or h>9: break
    h+=.05
gb0[1]['size'][2]=5.6;print(f'  garage may be {h:.2f} m tall before it hides Rico\'s sign from the overlook')
print('GRADES',{k:round(v,1) for k,v in grade.items()});print('LENGTHS',{k:round(v[1],1) for k,v in A.items()},'roads',round(sum(v[1] for v in D.values())))
walk=lambda q:sum(math.dist(a,b) for a,b in zip(q,q[1:]))
W={'Rico':[(0,1),(0,23)],'No. 2':[(0,1),(0,12),(40.5,12),(40.5,-90),(20,-90),(20,-83)],'Brandt':[(0,1),(0,12),(-57,12),(-57,-90),(-85,-100),(-85,-146),(-88,-151),(-88,-195),(-72,-195),(-72,-186)],'auction':[(0,1),(0,12),(-132,12)],'farm':[(0,1),(0,12),(-57,12),(-57,-90),(-85,-100),(-85,-146),(-88,-151),(-88,-195),(100,-196),(100,-218)]}
print('WALKS',{k:round(walk(v)) for k,v in W.items()})
if DOC: exec(open('doccheck.py',encoding='utf8').read())
print('\nCHECKS');[print(f'  {k}: {a} passed'+(f', {b} FAILED' if b else '')) for k,(a,b) in ok.items()]
print('\n'.join(['FAILURES']+bad) if bad else 'NO FAILURES');print(sum(a for a,_ in ok.values()),'checks passed,',len(bad),'failed');sys.exit(bool(bad))
