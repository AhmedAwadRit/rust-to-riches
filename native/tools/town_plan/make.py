import json,sys
from layout import *;from geo import *;import ground as G
out=sys.argv[1]
A,fx=G.build(None);L=G.lattice(A)
r2=lambda v:round(v,2)
roads=[]
for r in ROADS:
    d,arcs,s=G.DL[r['id']];q={k:v for k,v in r.items() if k!='corners'};q['length']=round(s[-1],1)
    q['corners']=[dict(point=i,radius=R,bank=bk,arc_from=[r2(v) for v in arcs[i][0]],arc_to=[r2(v) for v in arcs[i][1]],center=[r2(v) for v in arcs[i][2]]) for i,R,bk in r.get('corners',[])]
    roads.append(q)
S=[  # id, from, to chainage, road, start, end, test, purpose
 ('warm_up',0,90,'harbor_road',[0,17],[-90,17],None,'Town speed, people about'),
 ('slip_lane',90,206,'slip_lane',[-90,17],[-190,17],'potholes','Joints every 5 m and eight holes: shocks and bushings'),
 ('bends_up',206,499,'ropewalk_bends',[-190,17],[-150,-200],'gears','Uphill, second to third and back at each corner'),
 ('straight',499,767,'railside',[-150,-200],[118,-200],'floorIt','Power, clutch, temperature'),
 ('stop',767,807,'railside',[118,-200],[158,-200],'brakeHard','Rotors and calipers. Stop line at x = 158, gravel bed behind the junction'),
 ('hill_down',819,1036,'customs_hill',[170,-200],[170,17],None,'Brakes again and engine braking. Uphill it is the hill start'),
 ('flat_piece',1046,1146,'harbor_road',[160,17],[60,17],'handsOff','Nearly flat across, new asphalt: a straight car stays straight'),
 ('home',1146,1206,'harbor_road',[60,17],[0,17],None,'Turn right into your own yard'),
]
loop=dict(direction='clockwise, right turn at every junction',length=1190,length_by_slip_lane=1206,stop_line=dict(road='railside',x=158),gravel_bed=dict(x=[174,200],z=[-206,-194]),
  slip_lane=dict(slab=5.0,optional=True,holes=HOLES),stretches=[dict(id=a,**{'from':b,'to':c},road=d,start=e,end=f,test=t,purpose=p) for a,b,c,d,e,f,t,p in S])
plots=[{k:v for k,v in p.items() if not k.startswith('_')} for p in PLOTS]
plan=dict(
 name='Careen',version=1,document='native/docs/WORLD_DESIGN.md',
 conventions=dict(units='meters, degrees, percent',axes='Godot: x east, y up, z south. North and forward are -z',
  origin='garage floor, middle of the front wall, at the shutter line. Shutters face +z',
  points='[x, z, elevation] on roads and paths, [x, z] elsewhere',
  rotation='rotation.y in degrees. The front (-z of the model) then faces: 0 north, 90 west, 180 south, -90 east',
  size='[along world x, along world z, height above the plot floor]. Already in world axes, do not turn it by rotation',
  sides='left and right as you travel along the points, first to last',
  road_elevation='crown of the road. Straight between points by distance along the center line. A corner elevation belongs to the middle of its arc. Round crests and dips over 10 m',
  crossfall='percent, falling from the crown to both gutters. In a corner with bank not 0, bank replaces it across the full width, fading over 12 m on both sides of the arc',
  bank='percent. Positive falls toward the inside of the bend, negative toward the outside',
  build='in: walk in. counter: a door or hatch with a real room 3 m deep. front: detail on the street sides. open: a yard. far: seen, never reached',
  stage='1 is built first, 4 last',
  open='a building with open true is a roof on posts or an open bay: cars go under it',
  spots='middle of a parked car, 2.0 wide and 4.9 long, with 0.9 m free on both sides. The car faces its rotation'),
 curb=dict(height=.15,dropped=.025,junction_radius=4.0),
 roads=roads,footpaths=PATHS,railway=RAIL,plots=plots,
 ground=dict(about='Natural ground on a lattice, bilinear between points, row by row in z, then x. Inside a plot the ground is the plot floor. Under a road or path it is the road or path. Blend over 3 m outside them. Where two levels meet with more than 0.6 m difference, build a stone wall on the edge of the higher one. South of a quay or rock edge there is no ground.',
  x=G.XS,z=G.ZS,points=[[x,z,L[j][i]] for j,z in enumerate(G.ZS) for i,x in enumerate(G.XS)],
  walls=[dict(id='garage_yard',points=[[-14,-32],[36,-32]],bottom=0.0,top=2.5)]),
 sea=SEA,test_loop=loop,spots=SPOT,sellers=SELLERS,people=CUST)
def dump(o,ind=0,key=None):
    p=' '*ind
    if isinstance(o,dict) and (ind<2 or len(json.dumps(o,ensure_ascii=False))>230) :
        return '{\n'+',\n'.join(f'{p} {json.dumps(k,ensure_ascii=False)}: {dump(v,ind+1,k)}' for k,v in o.items())+f'\n{p}}}'
    if isinstance(o,list) and o and (isinstance(o[0],dict)): return '[\n'+',\n'.join(p+' '+dump(v,ind+1) for v in o)+f'\n{p}]'
    if key=='points' and len(o)>100:
        n=len(G.XS);return '[\n'+',\n'.join(p+' '+', '.join(json.dumps(v) for v in o[i:i+n]) for i in range(0,len(o),n))+f'\n{p}]'
    return json.dumps(o,ensure_ascii=False)
t=dump(plan)+'\n';assert json.loads(t)==json.loads(json.dumps(plan));open(out,'w',encoding='utf8',newline='\n').write(t);print(out,len(t)//1024,'KB')
