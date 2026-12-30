"""The town of Careen as data. One source for plan.json and WORLD_DESIGN.md."""
import math, re
ROT={'-Z':0,'-X':90,'+Z':180,'+X':-90}
def rd(id,name,pts,w,side,surf,**k): return dict(id=id,name=name,points=pts,width=w,sidewalks={'left':side[0],'right':side[1]},surface=surf,crossfall=2.0,**k)
ROADS=[
 rd('harbor_road','Harbor Road',[[-225,17,.4],[-190,17,-.25],[170,17,-.25],[225,17,.6]],8.0,(2,2),'asphalt_old',
    sections=[dict(axis='x',**{'from':60,'to':165},surface='asphalt_new',crossfall=.5)]),
 rd('market_street','Market Street',[[-62,17,-.25],[-62,8,-.05],[-62,-88,6.0],[-62,-95,6.1]],8.2,(2.5,2.5),'setts_under_asphalt',parking=dict(side='left',width=2.2)),
 rd('caulkers_row','Caulkers Row',[[-104,-95,6.2],[-62,-95,6.1],[0,-95,6.4],[100,-95,6.2],[170,-95,6.1]],7.0,(1.8,1.8),'asphalt_trenched',parking=dict(side='left',width=2.0)),
 rd('railside','Railside',[[-150,-200,13],[170,-200,13]],8.0,(0,1.8),'asphalt_coarse'),
 rd('customs_hill','Customs Hill',[[170,17,-.25],[170,-25,.3],[170,-85,6.0],[170,-105,6.2],[170,-175,12.6],[170,-200,13]],7.0,(1.8,0),'concrete_ribbed',guardrail='right'),
 rd('ropewalk_bends','Ropewalk Bends',[[-150,-200,13],[-198,-200,11.6],[-198,-128,8.0],[-150,-104,5.8],[-150,-62,3.9],[-190,-44,2.2],[-190,17,-.25]],7.0,(0,0),'asphalt_leaves',guardrail='outside_of_bends',
    corners=[(1,30,4),(2,26,3),(3,26,-2),(4,24,3),(5,30,3)]),
 rd('slip_lane','Slip Lane',[[-90,17,-.25],[-104,35,-.1],[-178,35,-.1],[-190,17,-.25]],6.0,(0,0),'concrete_slabs_broken',corners=[(1,14,0),(2,14,0)]),
 rd('farm_track','Farm track',[[100,-200,13],[100,-220,13.6]],3.5,(0,0),'dirt_ruts'),
]
PATHS=[
 dict(id='the_steps',name='The Steps',width=4.0,surface='concrete_steps',
   points=[[40.5,11,-.15],[40.5,-28,-.1],[40.5,-30.24,1.475],[40.5,-34,1.5],[40.5,-36.24,3.075],[40.5,-47,3.15],[40.5,-49.24,4.725],[40.5,-58,4.75],[40.5,-60.24,6.325],[40.5,-89.6,6.4]],
   stairs=[dict(segment=i,risers=9,rise=.175,tread=.28) for i in (1,3,5,7)],handrail='both'),
 dict(id='back_lane',name='Back Lane',width=2.4,surface='concrete_ribbed',points=[[-85,-100.3,6.25],[-85,-141,10.5],[-85,-146,10.9],[-88,-151,11.3],[-88,-194,12.95]],stairs=[],handrail='left'),
]
def b(label,x,z,w,d,h,**k): return dict(name=label,center=[x,z],size=[w,d,h],**k)
def pl(id,name,xr,zr,floor,blds,faces,ent,build,stage,use,**k):
    for q in blds: q.setdefault('rotation',ROT[faces])
    return dict(id=id,name=name,x=list(xr),z=list(zr),floor=floor,rotation=ROT[faces],entrance=list(ent),build=build,stage=stage,buildings=blds,use=use,_f=faces,**k)
UNIT=lambda n:(58+6*((n-1)%8+.5),(-184,-172,-160)[(n-1)//8])      # storage unit center
PLOTS=[
pl('A1','The garage (player)',(-14,36),(-32,11),0,[b('garage',0,-5,15.6,10,5.6),b('annex for bay 4',-10.9,-5,6.2,10,4.6,appears='g.bay >= 3')],'+Z',(0,0),'in',1,'Home. Three shutters and ground for an annex, your sales row on the east side, a yard with your scrap behind',shutters=[-4.4,0,4.4],bay_pitch=4.4,bay_clear_height=4.0),
pl('A2','Valdane Motors',(-24,24),(23,47),-.15,[b('office',16,35,8,6,3.4)],'-Z',(16,32),'counter',1,"Rico's lot. Low on purpose: you look over it to the sea"),
pl('A3','Vacant lot',(-36,-15),(-28,11),-.1,[],'+Z',(-25,11),'open',1,'Weeds and a billboard. Keeps the view from the road to the town hall clock'),
pl('A4','Bait shop',(28,40),(23.5,36),-.15,[b('shop',33,30,7,6,3.2)],'-Z',(33,27),'counter',1,'The kid who helps with bodywork (`HELPER_RATE`). Bait, ice, one bench'),
pl('B1','Low Tide Car Wash',(46,84),(-22,11),0,[b('three wash bays',66,-7,16,7,4.2,open=True)],'+Z',(66,11),'in',3,'Pressure washer before you own a good one. Test for leaks'),
pl('B2','Tern Gas',(90,138),(-22,11),0,[b('canopy',108,0,14,8,5.2,open=True),b('kiosk',126,-13,9,7,3.6)],'+Z',(126,-9.5),'counter',2,'Price board follows the news. Drivers meet here after five'),
pl('B3','Old Customs House',(144,164),(-16,11),0,[b('house',154,-5,12,10,9.5)],'+Z',(154,0),'front',3,'The landlord. Upper window lit when rent is due tomorrow'),
pl('C1','Halyard Auto Parts',(-96,-68.6),(-14,11),0.4,[b('shop',-77,-2,15,14,5.5)],'+X',(-69.5,2),'counter',3,'Aftermarket and factory parts, over a counter'),
pl('C2','Osei Bakery',(-92,-68.6),(-32,-14.5),2,[b('shop and flat',-74,-23.5,10,13,7.5)],'+X',(-69,-23),'counter',3,'Marguerite Osei. Lights on at 04:00'),
pl('C3','Achterberg Driving School',(-92,-68.6),(-46,-32.5),3,[b('shop and flat',-74,-39,10,11,7.5)],'+X',(-69,-39),'front',3,'Desmond Achterberg. School car at the curb'),
pl('C4','The Careen Tidings',(-92,-68.6),(-62,-46.5),3.95,[b('office and press',-74,-54,10,13,7.5)],'+X',(-69,-54),'front',4,'Prints the paper on your mat. News board outside'),
pl('C5','Cormorant Cinema',(-96,-68.6),(-88,-62.5),5.3,[b('hall',-78,-75,18,22,10)],'+X',(-69,-75),'front',4,'Marquee changes with the news'),
pl('D1','Leading Light Diner',(-55.4,-38),(-8,11),0,[b('diner',-47,2,12,10,4.2)],'+Z',(-51,7),'counter',3,'Cleo Marsh works from the corner table. Uncles in the window'),
pl('D2','Brightwork Paint and Varnish',(-55.4,-38),(-30,-8.5),1.75,[b('shop',-48,-19,13,16,5.5)],'-X',(-54.5,-19),'counter',3,'Primer, paint, filler. Color cards in the window'),
pl('D3','Tran Photo Studio',(-55.4,-38),(-44,-30.5),2.9,[b('shop and flat',-49,-37,11,11,7.5)],'-X',(-54.5,-37),'front',4,'Solveig Tran works below and lives above'),
pl('D4','Laundromat and flats',(-55.4,-38),(-60,-44.5),3.85,[b('two floors',-49,-52,11,13,7.2)],'-X',(-54.5,-52),'front',4,'Student flats above'),
pl('D5','The Bilge Pump (bar)',(-55.4,-38),(-88,-60.5),5.15,[b('bar',-48,-73,13,16,7)],'-X',(-54.5,-73),'front',4,'Muffled bass, a side door, posters'),
pl('E1','Town hall',(-82,-44),(-130,-100.4),6.4,[b('hall',-62,-113,22,13,9),b('clock tower',-62,-108.5,4.2,4.2,17.5,part_of='hall',clock=15.5)],'+Z',(-62,-106.3),'front',3,'Small claims court in the side door. The clock shows game time'),
pl('E2','Cone yard',(-114,-87),(-126,-100.4),6.3,[],'+Z',(-100,-100.4),'open',4,'Learners between cones'),
pl('F1','Sallow Quay Car Auctions',(-165,-100),(-45,11),0,[b('old fish hall',-132,-32,36,18,8)],'+Z',(-132,11),'in',2,'Sold fish until 1987, sells cars now. Open front, the block just outside it'),
pl('F2','Hook and Chain Salvage (junkyard)',(-152,-96),(39,78),-.1,[b('cabin',-104,43,6,2.5,2.6)],'-Z',(-124,39),'open',3,'Used parts, scrapping your car, a crane'),
pl('F3','Cannery, empty',(-200,-156),(39,78),-.1,[b('shell',-178,60,36,24,11)],'-Z',(-178,39),'front',4,'Film crew parks here. One lit door into a set'),
pl('H0','Overlook',(-36,8),(-89.6,-62),6.3,[],'-Z',(-14,-89.6),'open',2,'A bench above your own roof, facing the sea'),
pl('H1','Lock-ups 1 to 8',(-36,8),(-122,-100.4),6.6,[b('row',-14,-116,25.6,5.5,2.7)],'+Z',(-14,-113),'in',2,'Where the young sellers keep their projects. Doors 1, 3, 5, 7'),
pl('N1','No. 1, bungalow',(12,33),(-126,-100.4),6.6,[b('house',20,-114,11,8,4.6)],'+Z',(20,-110),'front',2,'Commuter: Carla Benning'),
pl('N2','No. 3, bungalow',(34,55),(-126,-100.4),6.6,[b('house',42,-114,11,8,4.6)],'+Z',(42,-110),'front',2,'Commuter: Hugh Sato'),
pl('N3','Nos. 5 and 7, duplex',(56,85),(-126,-100.4),6.5,[b('house',70.5,-114,14,9,7.8)],'+Z',(70.5,-109.5),'front',2,'Leaving town: Dana Okafor (5), Milo Petrescu (7)'),
pl('N4','No. 9, bungalow',(86,107),(-126,-100.4),6.4,[b('house',94,-114,11,8,4.6)],'+Z',(94,-110),'front',2,'Commuter: Amira Nassar'),
pl('N5','No. 11, bungalow',(108,129),(-126,-100.4),6.4,[b('house',116,-114,11,8,4.6)],'+Z',(116,-110),'front',2,'Commuter: Pat Lindqvist. The band rehearses in the carport'),
pl('S1','No. 2, old house and shed garage',(12,36),(-89.6,-61),6.2,[b('house',20,-78,8,9,8.2),b('garage',30,-78,3.4,6,3)],'-Z',(20,-82.5),'front',1,'Clearing a garage: Ines Kowalczyk'),
pl('S2','No. 4, old house and shed garage',(44,68),(-89.6,-61),6.2,[b('house',52,-78,8,9,8.2),b('garage',62,-78,3.4,6,3)],'-Z',(52,-82.5),'front',2,'Clearing a garage: Tomas Bright'),
pl('S3','Nos. 6 and 8, duplex',(69,98),(-89.6,-61),6.1,[b('house',83.5,-78,14,9,7.8)],'-Z',(83.5,-82.5),'front',2,'Leaving town: Priya Raman (6), Jules Haddad (8)'),
pl('S4','No. 10, old house and shed garage',(99,123),(-89.6,-61),6,[b('house',107,-78,8,9,8.2),b('garage',117,-78,3.4,6,3)],'-Z',(107,-82.5),'front',2,'Clearing a garage: Ruth Adeyemi'),
pl('S5','No. 12, old house and shed garage',(124,148),(-89.6,-61),6,[b('house',132,-78,8,9,8.2),b('garage',142,-78,3.4,6,3)],'-Z',(132,-82.5),'front',2,'Clearing a garage: Oskar Lind'),
pl('I1','Water tower',(-146,-122),(-194,-150),12.9,[b('tower',-134,-170,9,9,26)],'-Z',(-134,-194),'front',2,'The landmark you steer by. Town name painted on it, half gone'),
pl('I2','Pruitt Bodywork',(-118,-90),(-194,-152),12.9,[b('shop',-104,-178,20,16,6)],'-Z',(-104,-186),'counter',3,'Walt Pruitt. Panels hung outside like washing'),
pl('I3','Brandt Engines',(-86,-58),(-194,-152),12.9,[b('shop',-72,-178,18,14,5.5)],'-Z',(-72,-185),'counter',3,'Nadia Brandt. An engine always running on a stand'),
pl('I4',"Halina's cottage",(-83,-65),(-150,-133),10.5,[b('cottage',-74,-141,8,7,5)],'-X',(-78,-141),'front',4,'Halina Brandt, right behind that engine. Hence the wish for quiet'),
pl('I5','Reyes Courier depot',(-54,-20),(-194,-152),12.9,[b('depot',-37,-174,24,16,6)],'-Z',(-37,-182),'front',4,'Tamsin Reyes. Vans in and out all day'),
pl('I6','Railside Pitches 1 to 4',(-16,48),(-194,-172),12.9,[b(f'cabin {i+1}',x,-176,4,2.4,2.6) for i,x in enumerate((-8,8,24,40))],'-Z',(16,-194),'open',2,'The four traders, one pitch each, own name on each cabin'),
pl('I7','Railside Storage, units 1 to 24',(54,110),(-194,-150),12.9,[b(f'units {8*i+1} to {8*i+8}',82,z,48,6,2.8) for i,z in enumerate((-184,-172,-160))],'-Z',(82,-194),'in',3,'Teo Varga (unit 6), Kit Moreno (unit 2), flippers'),
pl('I8','Ice works, empty',(116,160),(-194,-152),12.9,[b('block',138,-174,32,26,12)],'-Z',(138,-187),'far',4,'Big dead wall. Blocks the view and the wind'),
pl('J1','Top Farm',(66,132),(-250,-218),13.6,[b('barn A',84,-238,12,16,8),b('barn B',116,-238,12,16,8),b('goat shed',126,-224,8,5,2.8)],'+Z',(100,-218),'in',2,"Four barn doors for four farmers. Wren Halloran's goats"),
pl('K1','New estates',(178,225),(-85,4),2,[b(f'house frame {3*i+j+1}',x,z,9,8,7) for i,x in enumerate((190,210)) for j,z in enumerate((-70,-44,-18))],'-X',(178,4),'far',4,'House frames that get finished as weeks pass'),
pl('K2','Headland house',(180,216),(34,74),9,[b('house',198,54,16,12,6.5)],'-X',(190,54),'far',4,'August Delacroix. One glass room with a lamp and a car in it'),
]
BY={p['id']:p for p in PLOTS}
SEA=dict(level=-3.0,seabed=-7.0,edges=[
 dict(kind='rock',points=[[-225,40],[-204,40]]),
 dict(kind='quay',points=[[-204,40],[-204,80],[-90,80],[-90,24],[-25,24],[-25,47],[26,47],[26,38],[44,38],[44,24]],top=-.15),
 dict(kind='seawall',points=[[44,24],[176,24]],top=-.15,foot=-1.2),
 dict(kind='waterline',points=[[44,36],[176,36]]),
 dict(kind='rock',points=[[176,24],[176,78],[218,78],[218,40],[225,40]]),
],breakwater=dict(points=[[-92,80],[-70,92],[-42,98]],width=6.0,top=1.5),harbor_light=dict(at=[-42,98],height=9.0,lamp=10.5))
RAIL=dict(points=[[-225,-209],[225,-209]],elevation=13.25,gauge=1.435)
SPOT=[]      # viewing spots
def sp(id,plot,x,z,rot,use,inside=False,second_for=None):
    d=dict(id=id,plot=plot,at=[x,z],rotation=rot,use=use)
    if inside:d['inside']=True
    if second_for:d['second_for']=second_for
    SPOT.append(d)
# address, plot, name, seller type, door, first spot, second spot
def door(n):   # lock-up n
    return round(-26.8+3.2*(n-.5),2)
AD=[('caulkers_1','N1','No. 1','Carla Benning','commuter',(20,-110),(29.2,-105.2),(25.6,-105.2)),
('caulkers_3','N2','No. 3','Hugh Sato','commuter',(42,-110),(51.2,-105.2),(47.6,-105.2)),
('caulkers_5','N3','No. 5','Dana Okafor','mover',(67,-109.5),(59.7,-105.2),(63.3,-105.2)),
('caulkers_7','N3','No. 7','Milo Petrescu','mover',(74,-109.5),(81.2,-105.2),(77.6,-105.2)),
('caulkers_9','N4','No. 9','Amira Nassar','commuter',(94,-110),(103.2,-105.2),(99.6,-105.2)),
('caulkers_11','N5','No. 11','Pat Lindqvist','commuter',(116,-110),(125.2,-105.2),(121.6,-105.2)),
('caulkers_2','S1','No. 2','Ines Kowalczyk','heir',(20,-82.5),(30,-85.3),(26.3,-85.3)),
('caulkers_4','S2','No. 4','Tomas Bright','heir',(52,-82.5),(62,-85.3),(58.3,-85.3)),
('caulkers_6','S3','No. 6','Priya Raman','mover',(80,-82.5),(72.7,-85.3),(76.3,-85.3)),
('caulkers_8','S3','No. 8','Jules Haddad','mover',(87,-82.5),(94.2,-85.3),(90.6,-85.3)),
('caulkers_10','S4','No. 10','Ruth Adeyemi','heir',(107,-82.5),(117,-85.3),(113.3,-85.3)),
('caulkers_12','S5','No. 12','Oskar Lind','heir',(132,-82.5),(142,-85.3),(138.3,-85.3))]
for n,who in zip((1,3,5,7),('Dex Moreau','Kiki Tanaka','Bram Solberg','Nico Ferrante')):
    AD.append((f'lockup_{n}','H1',f'Lock-up {n}',who,'kid',(door(n),-113.25),(door(n),-107),(door(n+1),-107)))
for n,x,who in zip((1,2,3,4),(-8,8,24,40),('Rhea Stanton','Bev Costigan','Len Marchetti','Sol Abramian')):
    AD.append((f'pitch_{n}','I6',f'Pitch {n}',who,'trader',(x,-177.2),(x,-186),(x+3.6,-186)))
for n,x,x2,who in zip((1,2,3,4),(81,87,113,119),(75.5,92.5,107.5,124.5),('Walt Hennigan','Greta Moss','Eli Yoder','Svea Dahl')):
    AD.append((f'barn_{n}','J1',f'Barn door {n}',who,'farmer',(x,-230),(x,-236),(x2,-236)))
PLACE={'farmer':'barn','trader':'lot'}
SELLERS={}
ADDR=[]
for id,p,nm,who,typ,dr,s1,s2 in AD:
    f=BY[p]['rotation']
    sp(id,p,*s1,f,'seller',inside=typ=='farmer');sp(id+'_b',p,*s2,f,'seller',second_for=id)
    SELLERS[who]=dict(address=nm,type=typ,place=PLACE.get(typ,'street'),plot=p,door=list(dr),door_rotation=f,spot=id,second_spot=id+'_b')
for i,x in enumerate((-19,-14,-9,-4,1)): sp(f'valdane_{i+1}','A2',x,27.5,0,'rival')
for i,x in enumerate((-147,-137,-127,-117)): sp(f'auction_{i+1}','F1',x,-8,180,'auction_lot')
sp('auction_block','F1',-132,-19.5,90,'auction_block')
for i,x in enumerate((13.5,18.5,23.5,28.5)): sp(f'sale_{i+1}','A1',x,4,180,'your_sale')
SELLERS['Rico Valdane']=dict(address='Valdane Motors',type='rico',place='rival',plot='A2',door=[16,32],door_rotation=0,spot='valdane_1',second_spot='valdane_2')
CUST=[]
def cu(names,group,plot,at,arr,inside=False,**k):
    for i,n in enumerate(names if isinstance(names,list) else [names]):
        a=at[i] if isinstance(at,list) else at
        d=dict(name=n,group=group,plot=plot,at=[round(v,2) for v in a],arrives=arr)
        if inside:d['inside']=True
        d.update(k);CUST.append(d)
U=lambda n:(UNIT(n)[0],UNIT(n)[1]-3.6)
cu(['Theo Marsh','Lina Farouk','Sam Oduya','Bea Novak'],'student','D4',[(-55,-50),(-55,-51.2),(-55,-53),(-55,-54.2)],'on foot or by bus')
cu(['Noor Bakker','Greg Tillman','Yusra Demir','Anneke Vos'],'family','K1',[(182,-74),(182,-48),(182,-22),(182,0)],'by car, Harbor Road from the east')
cu(['Marta and Uncle Joe','Dev and Uncle Raj','Hana and Uncle Emil','Chris and Uncle Stan'],'uncle','D1',[(-48.5,5.8),(-46.5,5.8),(-44.5,5.8),(-42.5,5.8)],'on foot, from the window table',True)
cu(['Remy Laurent','Tess Okonkwo','Hiro Matsuda','Zane Whitlock'],'driver','B2',[(94,-6),(94,-2),(94,2),(94,6)],'by car, down Customs Hill')
cu(['Bo Lindgren','Marisol Vega','Finn Gallagher','Abdi Warsame'],'trade','C1',[(-90,-9),(-90,-5),(-90,-1),(-90,3)],'by van, Harbor Road from the west')
cu(['Jo Tremblay','Vic Sandoval','Cass Merriweather'],'flipper','I7',[U(11),U(14),U(19)],'by car, down Customs Hill',auction_at=None)
cu(['Augustin Vale','Philippa Thorne','Kenji Arakawa'],'collector','K2',[(186,46),(186,50),(186,58)],'by car with a driver, Harbor Road from the east')
for c in CUST: c.pop('auction_at',None)
cu('Nadia Brandt','bidder','I3',(-72,-188),'on foot, Back Lane')
cu('Walt Pruitt','bidder','I2',(-104,-188),'on foot, Back Lane')
cu('Cleo Marsh','bidder','D1',(-51.8,-1.8),'on foot, Harbor Road',True)
cu('Teo Varga','bidder','I7',U(6),'on foot, Back Lane')
cu('Rico Valdane','rival','A2',(12,29),'on foot, across the road')
cu('Marguerite Osei','order','C2',(-70.5,-23),'on foot',True)
cu('Desmond Achterberg','order','C3',(-70.5,-39),'in the school car',True)
cu('Wren Halloran','order','J1',(126,-220),'on foot, a long way')
cu('Imre Falk','order','F3',(-178,44),'by film truck, Slip Lane')
cu('Tamsin Reyes','order','I5',(-37,-185),'by van, down Customs Hill')
cu('Odd Lindqvist','order','N5',(125.2,-111),'on foot, by the Steps')
cu('Halina Brandt','order','I4',(-80,-141),'on foot, Back Lane')
cu('Kit Moreno','order','I7',U(2),'by car, down Customs Hill')
cu('Solveig Tran','order','D3',(-53,-37),'on foot',True)
cu('August Delacroix','order','K2',(186,54),'by car, Harbor Road from the east')
OTHER=[('the kid','helper','A4',(33,25.5)),('the landlord','landlord','B3',(154,2)),('the auctioneer','staff','F1',(-128,-21)),('the court clerk','staff','E1',(-52,-105)),
('the junkyard owner','staff','F2',(-104,40.5)),('parts counter','staff','C1',(-72,2)),('paint counter','staff','D2',(-52,-19)),('gas counter','staff','B2',(126,-12))]
for n,g,p,a in OTHER: cu(n,g,p,a,'stays there',n in('parts counter','paint counter','gas counter'))
HOLES=[dict(at=[x,z],width=w,depth=d) for x,z,w,d in ((-115,32.8,.4,.04),(-122,34.2,.5,.05),(-129.5,32.8,.6,.06),(-137,34.2,.7,.06),(-144,32.8,.5,.09),(-151.5,34.2,.9,.07),(-158,32.8,.8,.08),(-166,34.2,.6,.09))]
