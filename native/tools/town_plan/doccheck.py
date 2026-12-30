# run inside validate.py: every number in the document's tables against the JSON
num=lambda s:[float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',s)]
def table(head):
    i=DOC.index(head);L=DOC[i:].split('\n');o=[]
    for l in L[2:]:
        if not l.startswith('|'): break
        o.append([c.strip() for c in l.strip().strip('|').split('|')])
    return o
close=lambda a,b:len(a)==len(b) and all(abs(x-y)<1e-6 for x,y in zip(a,b))
rt=table('| Road | Center line');check('document: roads',len(rt)==len(R),len(rt))
for c in rt:
    r=[q for q in R.values() if q['name']==c[0]][0];w=num(c[2]);check('document: roads',w[0]==r['width'] and (len(w)==1 or w[1]==r['parking']['width']),c[0])
    if r['id']!='ropewalk_bends': check('document: roads',close(num(c[1]),[v for p in r['points'] for v in p]),f'{c[0]} points')
    sw=num(c[3])[:1] or [0];check('document: roads',max(r['sidewalks'].values())==sw[0],f'{c[0]} sidewalks')
ct=table('| Corner | Radius');rb=R['ropewalk_bends'];check('document: corners',len(ct)==len(rb['corners']),'')
for c,q in zip(ct,rb['corners']):
    p=rb['points'][q['point']];b=num(c[3])[0]*(-1 if 'out' in c[3] else 1);check('document: corners',close(num(c[0]),p[:2]) and num(c[1])==[q['radius']] and num(c[2])==[p[2]] and b==q['bank'],c)
check('document: corners','Slip Lane rounds its two corners with 14 m' in DOC and all(c['radius']==14 for c in R['slip_lane']['corners']),'slip lane')
for c in table('| Path | Center'):
    f=[q for q in F.values() if q['name']==c[0]][0];check('document: paths',close(num(c[1]),[v for p in f['points'] for v in p]) and num(c[2])==[f['width']],c[0])
pt_=table('| Id | Place |');check('document: plots',len(pt_)==len(PL),len(pt_));FC={'-Z':0,'-X':90,'+Z':180,'+X':-90}
for c in pt_:
    p=PL[c[0]];rng=lambda s:[float(v) for v in s.split('..')]
    check('document: plots',c[1]==p['name'] and rng(c[2])==p['x'] and rng(c[3])==p['z'] and float(c[4])==p['floor'] and FC[c[6]]==p['rotation'] and num(c[7])==p['entrance'] and c[8].lower()==p['build'] and int(c[9])==p['stage'],c[:5])
    bs=[] if c[5]=='none' else c[5].split('; ');check('document: buildings',len(bs)==len(p['buildings']),c[0])
    for s,q in zip(bs,p['buildings']): check('document: buildings',s.startswith(q['name']+' ') and close(num(s[len(q['name']):]),q['size']+q['center']),f'{c[0]} {s}')
st=table('| Seller | Address');check('document: sellers',{c[0] for c in st}==set(P['sellers']),'')
for c in st:
    s=P['sellers'][c[0]];check('document: sellers',c[1]==s['address'] and num(c[2])==s['door'] and num(c[3])==SP[s['spot']]['at'] and num(c[4])==SP[s['second_spot']]['at'],c)
seen_=0
for c in table('| Other spots |'):
    xs=num(c[1]);z=float(c[2]);q=[s for s in SP.values() if s['at'][1]==z and s['at'][0] in xs and s['rotation']==FC[c[3]]];seen_+=len(q);check('document: spots',len(q)==len(xs),c)
check('document: spots',seen_+2*(len(P['sellers'])-1)==len(SP),f'{seen_} other spots of {len(SP)}')
lt=table('| From start |');check('document: loop',len(lt)==len(T['stretches']),'')
for c,q in zip(lt,T['stretches']):
    check('document: loop',num(c[0].replace(' to ',' , '))==[q['from'],q['to']] and (q['test'] is None or f"`{q['test']}`" in c[2]),c[:3])
hx=lt[1][3].split('x = ')[1];check('document: loop',num(hx)==[h['at'][0] for h in T['slip_lane']['holes']],hx)
who=DOC[DOC.index('| Who | Place |'):DOC.index('## Build order')]
for n in [*P['sellers'],*have]:
    parts=[n] if n in who else [w for w in n.replace(' and Uncle ',' and ').split(' and ')]
    check('document: everybody has a place',all(w in who for w in parts) or n in('parts counter','paint counter','gas counter'),n)
s=P['sea'];check('document: sea','Sea level is -3.0' in DOC and s['level']==-3 and all(f'({g(x)}, {g(z)})' in DOC for x,z in s['breakwater']['points']) if (g:=lambda v:f'{v:g}') else 0,'')
