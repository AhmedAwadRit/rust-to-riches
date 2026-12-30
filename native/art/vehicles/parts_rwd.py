"""Parts of a car on common_rwd.py: what differs from the list in make_data.py."""
def change(P, part, fst, SIDE, N):
    o = getattr(N, 'RWD', {}); arms = o.get('rear', 'arms') == 'arms'; disc = o.get('brake', 'drum') == 'disc'; by = lambda k: next(p for p in P if p['id'] == k)
    drop = {'beam', 'driveshaft_fl', 'driveshaft_fr'} | ({f'{a}_r{s}' for a in ('drum', 'shoes') for s in 'lr'} if disc else set()); P[:] = [p for p in P if p['id'] not in drop]
    for s in 'lr':
        k = 'r' + s; nm, sx = SIDE[k]; out = [sx, 0, 0]
        if disc:
            part('caliper_' + k, nm + ' brake caliper', 'One piston and two slide pins. Squeezes the pads when it feels like it.', 'brakes', 3.4, 110, [0, .34, .94], .12, 'wheel', [fst(f'caliper_{k}_{i+1}', 'bolt', 13, 34, 1.25, 35) for i in range(2)], ['wheel_' + k], loose='caliper')
            part('pads_' + k, nm + ' brake pads', 'The rear ones last twice as long, so nobody looks at them.', 'brakes', .8, 14, [0, .34, .94], .09, 'wheel', [], ['caliper_' + k], shows=['discs'], consumable=True)
            part('disc_' + k, nm + ' brake disc', '227 mm of cast iron. A lip at the edge means the middle has gone.', 'brakes', 3.4, 46, out, .12, 'wheel', [fst(f'disc_{k}_1', 'screw', 2, 9, 1.0, 5, 'phillips')], ['pads_' + k], shows=['discs'], cures=['discs']); by('hub_' + k)['blocked_by'] = ['disc_' + k]
        by('hub_' + k)['about'] = 'The driveshaft comes through the middle of it. Spin it: a good one says nothing.' if arms else 'Sits on the end of the axle. Spin it: a good one says nothing.'
        if arms:
            part('driveshaft_' + k, nm + ' driveshaft', 'Two joints packed in grease, from the differential to the wheel.', 'drivetrain', 5.4, 95, out, .16, 'under', [], ['hub_' + k])
            part('arm_' + k, nm + ' trailing arm', 'Leads the wheel up and down. When its bushings are soft, the back of the car steers too.', 'chassis', 7.2, 120, [0, -.94, -.34], .16, 'under', [fst(f'arm_{k}_{i+1}', 'bolt', 19, 62, 1.75, 78) for i in range(2)], ['driveshaft_' + k, 'spring_' + k, 'hub_' + k])
        else: part('arm_' + k, nm + ' axle link', 'Keeps the axle from walking forward. Two rubber bushings, one of them tired.', 'chassis', 2.4, 32, [0, -1, 0], .12, 'under', [fst(f'arm_{k}_{i+1}', 'bolt', 19, 56, 1.75, 78) for i in range(2)], [])
        by('spring_' + k)['about'] = 'Stands loose between arm and body once the shock absorber is off.' if arms else 'Stands loose between axle and body once the shock absorber is off.'
    part('propshaft', 'Propeller shaft', 'Takes the engine to the back wheels. A hum at one certain speed is the bearing in the middle of it.', 'drivetrain', 9.8, 160, [0, -1, 0], .18, 'under', [fst(f'propshaft_{i}', 'bolt', 13, 40, 1.25, 45, name='coupling bolt') for i in (1, 2, 3)] + [fst(f'propshaft_{i}', 'bolt', 13, 22, 1.25, 24, name='center bearing bolt') for i in (4, 5)] + [fst(f'propshaft_{i}', 'bolt', 13, 24, 1.25, 45, name='flange bolt') for i in (6, 7, 8, 9)], ['exhaust_mid'])
    part('crossmember', 'Gearbox crossmember', 'Four bolts, and the whole gearbox lies on it. Put a jack under there first.', 'chassis', 3.1, 40, [0, -1, 0], .14, 'under', [fst(f'crossmember_{i+1}', 'bolt', 17, 30, 1.5, 55) for i in range(4)], ['exhaust_front'])
    if arms: part('differential', 'Differential', 'Lets the outer wheel run faster than the inner one. It howls when the oil has gone.', 'drivetrain', 27, 260, [0, -1, 0], .18, 'under', [fst(f'differential_{i+1}', 'bolt', 17, 40 if i < 2 else 50, 1.5, 80) for i in range(3)], ['propshaft', 'driveshaft_rl', 'driveshaft_rr'])
    else:
        part('panhard', 'Panhard rod', 'One rod across the car. It keeps the axle in the middle.', 'chassis', 2.0, 30, [0, -.94, -.34], .12, 'under', [fst(f'panhard_{i+1}', 'bolt', 19, 50, 1.75, 78) for i in range(2)])
        part('axle_rear', 'Rear axle', 'One heavy tube with the differential in the middle. Two people, or a jack and patience.', 'drivetrain', 58, 340, [0, -1, 0], .18, 'under', [], ['propshaft', 'panhard', 'arm_rl', 'arm_rr', 'spring_rl', 'spring_rr', 'hub_rl', 'hub_rr'])
    by('exhaust_mid')['about'] = 'A small box in the tunnel, then up and over the axle.'; by('tank').update(name='Fuel tank', about='55 liters behind the rear axle, held by two straps.', blocked_by=[]); by('rack')['about'] = 'A bar with teeth and a small wheel on it, bolted in front of the oil pan. Everything your hands say goes through here.'
