"""The Quarry for the data file: what it is, how it drives, where its parts differ from the list in make_data.py."""
import hauler_parts
CAR = dict(name='Stallard Quarry', engine='i4', years=[1981, 1995], size=[1.71, 1.88, 4.05], colors=['#8c8a5c', '#d8cfae', '#4d5f6b', '#7a3b2c', '#3f5a43'],
           mass=1510, com=[0, .70, -.06], drive='awd', lock_turns=2.1,
           open=(62, 105, 66),
           needles={'speed': [0, -288], 'temp': [0, -240], 'fuel': [0, -240]})
PARTS = {}
def finish(D, part, fst):
    by = hauler_parts.change(D, part, fst, solid_front=True, electric_fan=True, single=True, wheel='Five bolts, and heavier than it looks. Pressed steel, 15 inches, 235/75 tire. The same as on the Hauler.',
        tank='52 liters behind the transfer case, held by two straps. It has been to more rivers than you.', leaf='Five leaves. They came from the Hauler and nobody told them the car is lighter.')
    D['drive'].update(power_kw=66, peak_rpm=5000, torque_nm=148, torque_rpm=2800, idle=800, redline=5900, gears=[3.95, 2.15, 1.38, 1.0], reverse=4.0, final=4.30, drag_area=1.32, travel=.22, spring_hz=1.75, damping=.30, grip=.84, steer=32, brake_g=.78)
    D['hide_when']['far'].append('speaker_*')
    N = D['paint']['nodes']; N[:] = [n for n in N if 'hatch' not in n] + ['hinge_tailgate', 'tailgate_inner', 'drip_rail_l', 'drip_rail_r']
    del D['hinges']['hatch']; D['hinges']['tailgate'] = {'node': 'hinge_tailgate', 'axis': [0, 1, 0], 'degrees': -105}; D['structure']['bentFrame']['nodes'] = ['body_front', 'part_rail_l', 'part_rail_r']
    for k, nm in (('l', "Driver's seat"), ('r', "Passenger's seat")): by('seat_' + k).update(name=nm, about='Four bolts in the floor. A box with a cushion on it, and it knows every pothole by name.' if k == 'l' else 'Four bolts in the floor. The handle on the dashboard is there for a reason.', kg=17, price=95, fasteners=[fst(f'seat_{k}_{i+1}', 'bolt', 17, 26, 1.5, 40) for i in range(4)])
    p = by('propshaft'); p.update(about='From the transfer case to the rear axle. A clunk when you change gear is one of its joints.', kg=9.8, price=150, fasteners=p['fasteners'][:4])
    by('radiator').update(about='Brass and copper, two rows deep. Mud between the fins counts as insulation.', kg=8.2, price=160); by('battery').update(about='12 volts, 60 amp hours, 16 kilos. Lift with your legs.', kg=16, price=88)
