"""WORLD_DESIGN.md from the template and plan.json"""
import json,sys,math
P=json.load(open(sys.argv[1],encoding='utf8'));t=open('world_tpl.md',encoding='utf8').read();g=lambda v:f'{v:g}'
pt=lambda p:'('+', '.join(g(v) for v in p)+')'
R={r['id']:r for r in P['roads']};PL={p['id']:p for p in P['plots']};SP={s['id']:s for s in P['spots']}
TXT={'harbor_road':('2.0 both','2%','Old asphalt, patched. New and smooth from x = 60 to 165'),'market_street':('2.5 both','6.3%','Stone setts showing through asphalt'),'caulkers_row':('1.8 both','0.5%','Asphalt, utility trenches'),
'railside':('1.8 south, gravel north','0','Coarse asphalt, two smooth tracks'),'customs_hill':('1.8 west, rail east','9.5% for 60 m, 9.1% for 70 m','Ribbed concrete'),'ropewalk_bends':('none, guardrail outside','5.6%','Asphalt, leaves in the gutters'),
'slip_lane':('none','1%','Concrete slabs, broken'),'farm_track':('none','3%','Two ruts, over a level crossing at z = -209')}
SIDE={'market_street':', parking 2.2 on the west','caulkers_row':', parking 2.0 on the north'}
rows=['| Road | Center line (x, z, elevation) | Width | Sidewalks | Steepest | Surface |','|---|---|---|---|---|---|']
for r in P['roads']:
    s,gr,su=TXT[r['id']];cl=' '.join(pt(p) for p in r['points']) if r['id']!='ropewalk_bends' else 'corners below'
    rows.append(f"| {r['name']} | {cl} | {r['width']:.1f}{SIDE.get(r['id'],'')} | {s} | {gr} | {su} |")
T={'ROADS':'\n'.join(rows),'TOTAL':f"{sum(r['length'] for r in P['roads'])/1000:.2f}"}
rows=['| Corner | Radius | Elevation | Banking | Comfortable speed |','|---|---|---|---|---|']
for c in R['ropewalk_bends']['corners']:
    p=R['ropewalk_bends']['points'][c['point']];v=3.6*math.sqrt(.35*9.81*c['radius']);b=f"{c['bank']:g}% in" if c['bank']>0 else f"**{-c['bank']:g}% out**"
    rows.append(f"| {pt(p[:2])} | {c['radius']} | {p[2]:g} | {b} | {v:.0f} km/h ({v/1.609:.0f} mph){', and it feels wrong. Soft bushings and shocks show here' if c['bank']<0 else ''} |")
T['CORNERS']='\n'.join(rows)
F={f['id']:f for f in P['footpaths']};s=F['the_steps'];b=F['back_lane'];rise=s['stairs'][0]
T['PATHS']=f"| The Steps | {' '.join(pt(p) for p in s['points'])} | {s['width']:g} | {sum(q['risers'] for q in s['stairs'])} risers of {rise['rise']*1000:.0f} mm in four flights of {rise['risers']}, treads {rise['tread']*1000:.0f} mm. Between flights nearly level |\n| Back Lane | {' '.join(pt(p) for p in b['points'])} | {b['width']:g} | 10% ramp to Halina's cottage, then 4%. Handrail |"
NAME={'A':'','x':''}
fmt=lambda q:f"{q['name']} {g(q['size'][0])} x {g(q['size'][1])} x {g(q['size'][2])} at {pt(q['center'])}"
face={0:'-Z',90:'-X',180:'+Z',-90:'+X'}
T['TABLE']='\n'.join(f"| {p['id']} | {p['name']} | {g(p['x'][0])}..{g(p['x'][1])} | {g(p['z'][0])}..{g(p['z'][1])} | {g(p['floor'])} | {'; '.join(fmt(q) for q in p['buildings']) or 'none'} | {face[p['rotation']]} | {g(p['entrance'][0])}, {g(p['entrance'][1])} | {p['build'].capitalize()} | {p['stage']} | {p['use']} |" for p in P['plots'])
def grp(pre): return [s for s in P['spots'] if s['id'].startswith(pre)]
rows=['| Other spots | x | z | Car faces |','|---|---|---|---|']
for n,pre in (('Valdane Motors, up to five','valdane_'),('Auction row','auction_'),('The block','auction_block'),('Your own cars for sale','sale_')):
    q=[s for s in grp(pre) if (s['id']=='auction_block')==(pre=='auction_block')];rows.append(f"| {n} | {', '.join(g(s['at'][0]) for s in q)} | {g(q[0]['at'][1])} | {face[q[0]['rotation']]} |")
T['SPOTS']='\n'.join(rows)
T['SELLERS']='\n'.join(f"| {n} | {s['address']} | {pt(s['door'])[1:-1]} | {pt(SP[s['spot']]['at'])[1:-1]} | {pt(SP[s['second_spot']]['at'])[1:-1]} |" for n,s in P['sellers'].items())
L={q['id']:q for q in P['test_loop']['stretches']}
def ho(q): return ', '.join(g(h['at'][0]) for h in q)
H=P['test_loop']['slip_lane']['holes']
W={'warm_up':('Harbor Road west','Warm up','Town speed, people about'),
'slip_lane':('Slip Lane (left fork, optional)','`potholes`',f"Slab joints every 5 m: at 25 km/h (16 mph) they hit 1.4 times a second, close to a car's own bounce, so dead shocks keep going. Eight holes, 0.4 to 0.9 m wide, 40 to 90 mm deep, right and left wheel in turn, to place a clonk: x = {ho(H)}"),
'bends_up':('Ropewalk Bends, uphill','`gears`','Second to third and back at each corner'),
'straight':('Railside, x = -150 to 118','`floorIt`',"A 45 hp car needs about 180 m to 80 km/h (50 mph), a big V8 about 90. The ice works and storage walls throw the engine's sound back at you"),
'stop':('Railside, x = 118 to the stop line at 158','`brakeHard`','From 80 km/h a good car stops in 31 m. Straight on is a gravel bed (x 174 to 200) for cars that do not'),
'hill_down':('Customs Hill, down','Brakes again, engine braking','Turn round at the bottom for the hill start: 9.5% shows a slipping clutch'),
'flat_piece':('Harbor Road, x = 160 to 60','`handsOff`','New asphalt with **0.5% crossfall**. Every other road falls 2% to the right and makes a healthy car drift. Learning to test on the flat piece is a small secret worth finding'),
'home':('Harbor Road','Home','Turn right into your own yard')}
T['LOOP']='\n'.join(f"| {q['from']} to {q['to']} | {' | '.join(W[k])} |" for k,q in L.items())
G=P['ground'];y=[q[2] for q in G['points'] if q[1]==-151 and -14<=q[0]<=112];T['BANK']=f'{min(y):.1f} and {max(y):.1f}';T['NPTS']=str(len(G['points']))
T['RIDGE']=sys.argv[3]
gar=PL['A1']['buildings'][0];T['LANE']=g(round(min(s['at'][0] for s in grp('sale_'))-1-(gar['center'][0]+gar['size'][0]/2),1))
T['W2'],T['WB'],T['WF']=sys.argv[4:7]
# drawing
CH=dict(A1='G',A2='V',A3='.',A4='b',B1='W',B2='F',B3='L',C1='P',C2='k',C3='d',C4='n',C5='m',D1='e',D2='p',D3='s',D4='l',D5='r',E1='T',E2='c',F1='A',F2='J',F3='X',H0='o',H1='g',N1='q',N2='q',N3='u',N4='q',N5='q',S1='O',S2='O',S3='u',S4='O',S5='O',I1='t',I2='B',I3='N',I4='h',I5='C',I6='$',I7='S',I8='I',J1='Y',K1='E',K2='H')
import ground as GG
def sd(p,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1];l=dx*dx+dz*dz;u=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)) if l else 0;return math.dist(p,(a[0]+u*dx,a[1]+u*dz))
edge=[q for e in P['sea']['edges'] if e['kind']!='seawall' for q in e['points']]
def sea(x,z):
    r=False;Q=[(-226,-300)]+edge+[(226,40),(226,-300)]
    for (x0,z0),(x1,z1) in zip(Q,Q[1:]+Q[:1]):
        if (z0>z)!=(z1>z) and x<(x1-x0)*(z-z0)/(z1-z0)+x0: r=not r
    return not r
DX,DZ=5,8;rowsd=[];z=-246
DL={k:v[0] for k,v in GG.DL.items()}
while z<104:
    s='';x=-222.5
    while x<225:
        c=' '
        if sea(x,z): c='~'
        if min(sd((x,z),a,b) for a,b in zip(P['sea']['breakwater']['points'],P['sea']['breakwater']['points'][1:]))<3.5: c=':'
        if abs(x+42)<2.6 and abs(z-98)<4.1: c='*'
        for k,p in PL.items():
            if p['x'][0]-.1<=x<=p['x'][1]+.1 and p['z'][0]-1<=z<=p['z'][1]+1: c=CH[k]
        for f in P['footpaths']:
            if any(min(q[0],w[0])-2.6<=x<=max(q[0],w[0])+2.4 and min(q[1],w[1])-4<=z<=max(q[1],w[1])+4 for q,w in zip(f['points'],f['points'][1:])) and c==' ': c='='
        for k,L_ in DL.items():
            xs=[q[0] for q in L_];zs=[q[1] for q in L_]
            if k in('harbor_road','caulkers_row','railside'):
                if abs(z-zs[0])<=DZ/2 and min(xs)-2<=x<=max(xs)+2: c='#'
            elif k in('market_street','customs_hill','farm_track'):
                if abs(x-xs[0])<=DX/2 and min(zs)-2<=z<=max(zs)+2: c='#'
            elif min(sd((x,z),a,b) for a,b in zip(L_,L_[1:]))<3.6: c='#'
        if abs(z+209)<=DZ/2 and c==' ': c='-'
        s+=c;x+=DX
    rowsd.append(f'{z:5.0f} {s}'.rstrip());z+=DZ
T['PLAN']='      '+''.join(f'{-225+i*DX:<10d}' for i in range(0,90,10)).rstrip()+'\n'+'\n'.join(rowsd)
for k,v in T.items(): assert f'@@{k}@@' in t,k; t=t.replace(f'@@{k}@@',v)
assert '@@' not in t;open(sys.argv[2],'w',encoding='utf8',newline='\n').write(t)
