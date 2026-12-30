"""The Brute for the data file: what it is, how it drives, where its parts differ from the list in make_data.py."""
import hauler_parts
CAR = dict(name='Stallard Brute', engine='v8', years=[1968, 1974], size=[1.90, 1.33, 4.73], colors=['#c9601f', '#1f2a36', '#8e1f24', '#3d6b45', '#d8c23a'],
           mass=1690, com=[0, .50, -.10], drive='rwd', lock_turns=1.9,
           open=(62, 70, 66),
           needles={'speed': [0, -192], 'rpm': [0, -256], 'temp': [0, -240], 'fuel': [0, -240]})           # the speed dial goes to 240, the game sends 180 for full
PARTS = {}
def finish(D, part, fst):
    by = hauler_parts.change(D, part, fst, wheel='Five bolts, a bright ring and raised letters. 225/70 on 15 inches. The rear ones wear out first, nobody knows why.',
        tank='68 liters behind the axle, held by two straps. At full throttle that is an hour.', leaf='Five leaves. With the throttle down they wind up like a clock and let go like one.', tail='Over the axle and out behind the wheels, one on each side. The chrome end has outlived the pipe twice.')
    D['drive'].update(power_kw=276, peak_rpm=5000, torque_nm=600, torque_rpm=3200, idle=700, redline=5600, gears=[2.52, 1.88, 1.46, 1.0], reverse=2.6, final=3.31, drag_area=.92, travel=.15, spring_hz=1.55, damping=.28, grip=.92, steer=34, brake_g=.84)
    p = by('propshaft'); p['fasteners'] = p['fasteners'][:4]; h = D['hide_when']['trunk_shut']; h[:] = [n for n in h if n != 'trunk_board']          # one length of shaft without a bearing in the middle; no board over the spare wheel
    D['hide_when']['far'].append('speaker_*')
    N = D['paint']['nodes']; N[:] = [n for n in N if 'hatch' not in n] + [n for n in ('hinge_trunk', 'trunk_inner', 'body_back', 'body_trunk') if n not in N]
    for k in ('fl', 'fr'): by('arm_' + k).update(about='Two rubber bushings as big as a fist. When they split, the car picks its own lane, and at this power it picks quickly.')
    by('exhaust_front').update(name='Front pipes', about='One from each side of the engine. Four nuts, and every one of them knows it is winter.', kg=7.6, price=88)
    by('exhaust_mid').update(name='Silencers', about='Two of them, one beside each rail. Calling them silencers is generous.', kg=12.5, price=124, fasteners=[fst(f'exhaust_mid_{i}', 'clamp', 13, 26, 1.25, 22) for i in (1, 2)]); by('exhaust_rear').update(name='Tail pipes', kg=7.8, price=92, fasteners=[fst(f'exhaust_rear_{i}', 'clamp', 13, 26, 1.25, 22) for i in (1, 2)])
    for k, nm in (('l', "Driver's seat"), ('r', "Passenger's seat")): by('seat_' + k).update(name=nm, about='Four bolts in the floor. Shaped like a bucket and about as soft.' if k == 'l' else 'Four bolts in the floor. The marks in the door handle were made by someone who sat here.', kg=18, price=140, fasteners=[fst(f'seat_{k}_{i+1}', 'bolt', 17, 26, 1.5, 40) for i in range(4)])
