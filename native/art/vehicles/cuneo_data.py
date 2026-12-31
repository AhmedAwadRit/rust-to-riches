"""The Cuneo for the data file: V8 lengthwise behind the seats, gearbox behind it, radiator, battery and trunk in the nose, wishbones and discs at all four wheels, head lamps that hide."""
CAR = dict(name='Fazzari Cuneo', engine='v8', years=[1981, 1989], size=[1.93, 1.11, 4.16], colors=['#c4231f', '#e6c02e', '#efece4', '#20242a'],
           mass=1340, com=[0, .40, .22], drive='rwd', lock_turns=1.45,
           open=(58, 88, 66),
           needles={'speed': [0, -144], 'rpm': [0, -210], 'temp': [0, -90], 'fuel': [0, -90]})          # 0 to 300 km/h over 240 degrees, the game counts to 180; 0 to 8000 rpm over 240, it counts to 7000
_W = lambda kg, t, price: dict(about=f'Cast alloy, 16 inches, {t} tire. Fifteen slots, and brake dust in every one of them.', kg=kg, price=price)
_BOOT = {k: {'where': 'boot'} for k in ('battery', 'battery_clamp', 'battery_lead_neg', 'battery_lead_pos', 'fuse_box')}
_NO = {k: None for k in ('driveshaft_fl', 'driveshaft_fr', 'beam', 'antiroll', 'drum_rl', 'drum_rr', 'shoes_rl', 'shoes_rr')}
PARTS = {
    **{'wheel_' + k: _W(17.5, '215/50', 240) for k in ('fl', 'fr')}, **{'wheel_' + k: _W(20.5, '265/45', 290) for k in ('rl', 'rr')}, **_BOOT, **_NO,
    **{'disc_' + k: dict(about='268 mm of cast iron. It has to stop 280 kilometers an hour, or at least the idea of it.', kg=6.4, price=120) for k in ('fl', 'fr')},
    **{'caliper_' + k: dict(kg=4.8, price=260) for k in ('fl', 'fr')}, **{'pads_' + k: dict(kg=1.1, price=48) for k in ('fl', 'fr')},
    'battery': dict(where='boot', about='12 volts, 60 amp hours, 17 kilos. It rides in the nose, where the car is too light anyway.', kg=17.0, price=110),
    'tank': dict(about='70 liters behind the right door. It empties while you look at it.', kg=11.5, price=420, slide=[.12, -.99, 0], blocked_by=[]),
    'fuse_box': dict(where='boot', about='On the back wall of the trunk. Somebody has replaced a fuse with the foil of a chocolate bar.', slide=[0, .3, -.95], travel=.10),
    'rack': dict(about='A bar with teeth and a small wheel on it, bolted behind the front crossmember. No help from any pump: the car expects arms.', kg=6.4, price=310, slide=[0, -1, 0]),
    'radiator': dict(about='Lies in the nose, behind the slot. The engine is three meters away, so it has fourteen liters of water to look after.', kg=7.2, price=380, where='under', slide=[0, -.94, .34], travel=.30),
    'fan': dict(about='Hangs behind the radiator and starts at 92 degrees. If it does not, you will smell it.', kg=1.8, price=130, where='under', slide=[0, -.80, .60], travel=.24, blocked_by=[]),
    'hose_top': dict(about='From the front of the engine down to the steel pipe that runs to the nose. Hot.', slide=[0, .98, -.2], price=34), 'hose_bottom': dict(about='The way back, cold side. Open this one and three meters of pipe come out with it.', where='bay', slide=[0, .98, -.2], price=36),
    'coolant_tank': dict(about='Next to the gearbox, the highest point of all the water. You can see the level, and the color.', slide=[0, .5, -.87], price=60),
    'loom': dict(about='Goes from the wall behind your ears to the tail lamps, and past the exhaust. That last part explains a lot.', price=780, slide=[0, .94, .2]),
    'exhaust_front': dict(name='Front pipes', about='One from each bank, back under the gearbox. Four nuts, hot and wet for years.', kg=7.6, price=290),
    'exhaust_mid': dict(name='Silencer', about='Lies across the whole tail. It does what it can.', kg=11.8, price=420, slide=[0, -.94, .34]),
    'exhaust_rear': dict(name='Tail pipes', about='Two chrome ends. Everybody behind you knows them.', kg=1.9, price=140, slide=[0, -.3, .95]),
    'seat_l': dict(about='One piece of tan leather from the knees to the head. Four bolts, beside the cushion.', kg=17, price=480), 'seat_r': dict(about='Hardly used. Nobody wanted to come along a second time.', kg=17, price=480),
    'seal_windshield': dict(about='Four meters of rubber round a very flat window.', price=95), 'heater_core': dict(price=260, about='A small radiator behind the console. On warm days you get its heat for nothing.', slide=[0, -.75, .66])}
def finish(D, part, fst):
    P = D['parts']; by = {p['id']: p for p in P}; W = lambda k: ['wheel_' + k]
    for k, nm, sx in (('fl', 'Front left', -1), ('fr', 'Front right', 1), ('rl', 'Rear left', -1), ('rr', 'Rear right', 1)):
        out, fr = [sx, 0, 0], k[0] == 'f'
        if not fr:
            part('caliper_' + k, nm + ' brake caliper', 'One piston and two slide pins. Squeezes the pads when it feels like it.', 'brakes', 4.4, 240, [0, .34, .94], .12, 'wheel', [fst(f'caliper_{k}_{i+1}', 'bolt', 13, 34, 1.25, 35) for i in range(2)], W(k), loose='caliper')
            part('pads_' + k, nm + ' brake pads', 'The rear ones last twice as long, so nobody looks at them.', 'brakes', 1.0, 44, [0, .34, .94], .09, 'wheel', [], ['caliper_' + k], shows=['discs'], consumable=True)
            part('disc_' + k, nm + ' brake disc', '268 mm of cast iron. A lip at the edge means the middle has gone.', 'brakes', 6.4, 115, out, .12, 'wheel', [fst(f'disc_{k}_1', 'screw', 2, 9, 1.0, 5, 'phillips')], ['pads_' + k], shows=['discs'], cures=['discs'])
            part('driveshaft_' + k, nm + ' driveshaft', 'Short and thick, with two joints packed in grease. A click in a tight bend is the outer one.', 'drivetrain', 7.8, 210, out, .16, 'under', [], ['hub_' + k])
            part('arm_' + k, nm + ' wishbones', 'Two of them, one over the other. Four rubber bushings, and the car goes where they let it.', 'chassis', 6.8, 260, [sx, -.2, 0], .12, 'under', [fst(f'arm_{k}_{i+1}', 'bolt', 19 if i < 2 else 17, 56, 1.75, 78) for i in range(4)], ['hub_' + k, 'shock_' + k], shows=['bushes'], cures=['bushes'])
        n = 'strut_' + k if fr else 'shock_' + k
        by['hub_' + k].update(name=nm + ' upright and bearing', about='Holds the wheel, the brake and both wishbones together, so all of them have to let go of it first.', kg=7.4, price=220, blocked_by=['disc_' + k] + (['tie_rod_' + k] if fr else []), fasteners=[fst(f'hub_{k}_1', 'nut', 22, 16, 1.5, 200, name='hub nut'), fst(f'hub_{k}_2', 'nut', 17, 12, 1.25, 45, name='upper ball joint nut'), fst(f'hub_{k}_3', 'bolt', 13, 30, 1.25, 38, name='lower ball joint pinch bolt')])
        by[n].update(name=nm + ' coil-over', about='Shock absorber with the spring round it. Two bolts through two rubber eyes, and the car must hang first.', kg=3.6, price=190, slide=[sx * .55, -.2, -.8] if fr else [sx * .55, -.2, .8], travel=.18, where='wheel', blocked_by=W(k), fasteners=[fst(f'{n}_1', 'bolt', 17, 56, 1.5, 62, name='upper bolt'), fst(f'{n}_2', 'bolt', 17, 56, 1.5, 62, name='lower bolt')]); by['spring_' + k].update(about='Sits on the shock absorber. Under load until the whole leg is out.', where='wheel', slide=[sx * .55, .2, -.8 if fr else .8], blocked_by=[n], price=70)
        if fr: by['arm_' + k].update(name=nm + ' wishbones', about='Two of them, one over the other. When the rubber lets go, the wheel wanders.', kg=5.9, price=240, blocked_by=['hub_' + k, 'strut_' + k], fasteners=[fst(f'arm_{k}_{i+1}', 'bolt', 19 if i < 2 else 17, 56, 1.75, 78) for i in range(4)])
        else: D['wheels'][k]['width'] = __import__('cuneo_numbers').TIRE_WR
    by['exhaust_front']['fasteners'] = [fst(f'exhaust_front_{i+1}', 'bolt', 13, 24, 1.25, 24) for i in range(4)]; by['exhaust_mid']['fasteners'] = [fst(f'exhaust_mid_{i+1}', 'clamp', 13, 26, 1.25, 20) for i in range(2)]
    part('crossmember', 'Gearbox crossmember', 'Four bolts, and the end of the gearbox lies on it. Put a jack under there first.', 'chassis', 3.8, 90, [0, -1, 0], .14, 'under', [fst(f'crossmember_{i+1}', 'bolt', 17, 30, 1.5, 55) for i in range(4)], ['exhaust_front'])
    D['engine_dress'] = 'v8_cuneo'          # oval air cleaner, ribbed covers, final drive in the gearbox: assets/engines/v8_cuneo.glb
    D['engine_lid'], D['engine_ties'], D['engine_without'] = 'engine', ['crossmember'], ['cooling_fan']; D['lamps_up'] = {'nodes': ['hinge_lamp_l', 'hinge_lamp_r'], 'axis': [1, 0, 0], 'degrees': 55}
    H = D['hinges']; D['hinges'] = {('engine' if k == 'hatch' else k): ({**v, 'node': 'hinge_engine'} if k == 'hatch' else v) for k, v in H.items()}
    n = D['paint']['nodes']; n[n.index('hinge_hatch')], n[n.index('hatch_inner')] = 'hinge_engine', 'engine_lid_inner'; n += ['body_floor', 'hinge_lamp_l', 'hinge_lamp_r', 'body_lamp_wells']
    h = D['hide_when']; del h['hatch_shut']; bolts = lambda *a: [f'bolt_{x}_*' for x in a]
    h['hood_shut'] = ['part_battery', 'part_battery_clamp', 'part_battery_lead_neg', 'part_battery_lead_pos', 'body_battery_tray', 'part_fuse_box', 'part_brake_servo', 'part_brake_reservoir', 'part_washer_bottle', 'body_loom_front', 'part_wheel_spare', 'body_spare_clamp', 'hood_inner', 'hood_stay', 'hood_stay_clip', *bolts('battery', 'brake_servo', 'fuse_box')]
    h['engine_shut'] = ['part_hose_top', 'part_hose_bottom', 'part_hose_heater', 'part_coolant_tank', 'body_regulator', 'part_loom', 'body_engine_mounts', 'engine_lid_inner', 'engine_stay', *bolts('hose', 'coolant_tank', 'loom')]; h['wheels_on'] = ['part_pads_' + k for k in ('fl', 'fr', 'rl', 'rr')]
