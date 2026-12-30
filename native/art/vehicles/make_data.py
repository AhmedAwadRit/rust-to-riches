"""Writes native/vehicles/data/<car>.json. Axes in the file are Godot's: x right, y up, z back. Run with any Python.

The parts below are those of a small car with the engine across and front-wheel drive. parts_<LAYOUT>.py changes them for another chassis, <car>_data.py says what the car is and changes, drops or adds parts."""
import json, os
from which import NAME, own
N, C = own('numbers'), own('data'); K = C.CAR
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('CAR_DATA') or os.path.join(HERE, '..', '..', 'vehicles', 'data', NAME + '.json')
P = []
def fst(id_, type_='bolt', size=13, thread=20, pitch=1.25, torque=25, head='hex', **k): return dict(id=id_, type=type_, head=head, size=size, thread=thread, pitch=pitch, torque=torque, **k)
def part(id_, name, about, sys, kg, price, slide, travel, where, fasteners=(), blocked_by=(), holds=(), shows=(), cures=(), **k):
    P.append(dict(id=id_, name=name, about=about, sys=sys, kg=kg, price=price, consumable=k.pop('consumable', False), slide=slide, travel=travel, blocked_by=list(blocked_by), holds=list(holds), fasteners=list(fasteners), shows=list(shows), cures=list(cures), where=where, **k))
SIDE = {'fl': ('Front left', -1), 'fr': ('Front right', 1), 'rl': ('Rear left', -1), 'rr': ('Rear right', 1)}
for k, (nm, sx) in SIDE.items():
    out = [sx, 0, 0]; front = k[0] == 'f'
    part('wheel_' + k, nm + ' wheel', 'Four bolts and it is in your arms. Pressed steel, 13 inches, 155/70 tire.', 'chassis', 12.4, 55, out, .20, 'wheel', [fst(f'wheel_{k}_{i+1}', 'bolt', 17, 22, 1.25, 86) for i in range(4)], shows=['tires'], cures=['tires'], order=[f'wheel_{k}_{i}' for i in (1, 3, 2, 4)])
    if front:
        part('caliper_' + k, nm + ' brake caliper', 'One piston and two slide pins. Squeezes the pads when it feels like it.', 'brakes', 3.6, 110, [0, .34, .94], .12, 'wheel', [fst(f'caliper_{k}_{i+1}', 'bolt', 13, 34, 1.25, 35) for i in range(2)], ['wheel_' + k], shows=['caliper'] if k == 'fr' else [], cures=['caliper'] if k == 'fr' else [], loose='caliper')
        part('pads_' + k, nm + ' brake pads', 'What is left of them tells you how the last owner drove.', 'brakes', .9, 14, [0, .34, .94], .09, 'wheel', [], ['caliper_' + k], shows=['discs'], consumable=True)
        part('disc_' + k, nm + ' brake disc', '227 mm of cast iron. A lip at the edge means the middle has gone.', 'brakes', 3.4, 46, out, .12, 'wheel', [fst(f'disc_{k}_1', 'screw', 2, 9, 1.0, 5, 'phillips')], ['pads_' + k], shows=['discs'], cures=['discs'])
        part('hub_' + k, nm + ' upright and bearing', 'Holds the wheel, the brake and the steering together, so all of them have to let go of it first.', 'chassis', 5.8, 70, out, .14, 'wheel',
             [fst(f'hub_{k}_1', 'nut', 22, 16, 1.5, 200, name='hub nut'), fst(f'hub_{k}_2', 'bolt', 17, 40, 1.5, 62, name='strut clamp bolt'), fst(f'hub_{k}_3', 'bolt', 17, 40, 1.5, 62, name='strut clamp bolt'), fst(f'hub_{k}_4', 'bolt', 13, 30, 1.25, 38, name='ball joint pinch bolt')], ['disc_' + k, 'tie_rod_' + k])
        part('tie_rod_' + k, nm + ' tie rod', 'Steers the wheel. Its length sets the toe-in, so count the turns.', 'chassis', .8, 26, [0, -1, 0], .06, 'under', [fst(f'tie_rod_{k}_1', 'nut', 17, 12, 1.25, 34)], ['wheel_' + k])
        part('strut_' + k, nm + ' strut', 'Spring and shock absorber in one leg. Never undo the top nut with the spring on it, unless the car is holding it.', 'chassis', 4.6, 45, [sx * .35, -.94, 0], .22, 'wheel', [fst(f'strut_{k}_1', 'nut', 17, 12, 1.25, 45, name='strut top nut')], ['hub_' + k], shows=['shocks'], cures=['shocks'])
        part('spring_' + k, nm + ' coil spring', 'Under load until the strut is out.', 'chassis', 1.9, 24, [0, 1, 0], .22, 'wheel', [], ['strut_' + k])
        part('arm_' + k, nm + ' lower arm', 'Pressed steel with two rubber bushings. When the rubber lets go, the wheel wanders.', 'chassis', 2.7, 38, [sx, -.2, 0], .12, 'under', [fst(f'arm_{k}_{i+1}', 'bolt', 19, 46, 1.75, 78) for i in range(2)], ['hub_' + k], shows=['bushes'], cures=['bushes'])
        part('driveshaft_' + k, nm + ' driveshaft', 'Two joints packed in grease, two boots to keep it there.', 'drivetrain', 5.1, 85, out, .16, 'under', [], ['hub_' + k])
    else:
        part('drum_' + k, nm + ' brake drum', 'Taps off with a hammer, once the two screws are out.', 'brakes', 3.9, 34, out, .10, 'wheel', [fst(f'drum_{k}_{i+1}', 'screw', 2, 9, 1.0, 5, 'phillips') for i in range(2)], ['wheel_' + k])
        part('hub_' + k, nm + ' hub and bearing', 'Spin it with your hand on the spring. A good one says nothing.', 'chassis', 2.6, 70, out, .10, 'wheel', [fst(f'hub_{k}_1', 'nut', 22, 16, 1.5, 180, name='hub nut')], ['drum_' + k], shows=['bearing'] if k == 'rl' else [], cures=['bearing'] if k == 'rl' else [])
        part('shoes_' + k, nm + ' brake shoes', 'Two shoes, two springs and a cylinder. Take a picture before you take it apart.', 'brakes', 1.8, 28, out, .10, 'wheel', [], ['hub_' + k], consumable=True)
        part('shock_' + k, nm + ' shock absorber', 'Push the corner of the car down and count. One is good.', 'chassis', 1.7, 45, [0, -1, 0], .16, 'under', [fst(f'shock_{k}_1', 'nut', 13, 10, 1.25, 22, name='upper nut, in the trunk'), fst(f'shock_{k}_2', 'bolt', 17, 38, 1.5, 55, name='lower bolt')], [], shows=['shocks'], cures=['shocks'])
        part('spring_' + k, nm + ' coil spring', 'Sits loose between axle and floor once the shock absorber is off.', 'chassis', 1.8, 24, [0, -.3, 1], .16, 'under', [], ['shock_' + k])
part('rack', 'Steering rack', 'A bar with teeth and a small wheel on it. Everything your hands say goes through here.', 'chassis', 6.2, 140, [0, .4, -.9], .14, 'under', [fst(f'rack_{i+1}', 'bolt', 13, 30, 1.25, 24) for i in range(4)], ['tie_rod_fl', 'tie_rod_fr'])
part('antiroll', 'Anti-roll bar', 'Ties the two front wheels together so the car leans less.', 'chassis', 3.4, 44, [0, -1, 0], .12, 'under', [fst(f'antiroll_{i+1}', 'bolt', 13, 22, 1.25, 24) for i in range(4)])
part('beam', 'Rear axle beam', 'One piece of steel from wheel to wheel. It twists on purpose.', 'chassis', 21, 190, [0, -1, 0], .16, 'under', [fst(f'beam_{i+1}', 'bolt', 19, 56, 1.75, 80) for i in range(2)], ['spring_rl', 'spring_rr', 'shoes_rl', 'shoes_rr'])
part('exhaust_front', 'Front pipe', 'From the manifold down and back. The two nuts have been hot and wet for years.', 'exhaust', 2.9, 38, [0, -1, 0], .14, 'under', [fst(f'exhaust_front_{i+1}', 'bolt', 13, 24, 1.25, 24) for i in range(2)], ['exhaust_mid'], shows=['exhaust'])
part('exhaust_mid', 'Middle box and pipe', 'Climbs over the axle and hangs on a rubber ring.', 'exhaust', 4.2, 52, [0, -.2, -.98], .15, 'under', [fst('exhaust_mid_1', 'clamp', 13, 26, 1.25, 20)], ['exhaust_rear'], shows=['exhaust'])
part('exhaust_rear', 'Rear silencer', 'Rusts from the inside out, because short trips leave water in it.', 'exhaust', 4.8, 50, [0, -.5, .87], .18, 'under', [fst('exhaust_rear_1', 'clamp', 13, 26, 1.25, 20)], [], shows=['exhaust'], cures=['exhaust'])
part('tank', 'Fuel tank', '38 liters under the back seat, held by two straps.', 'fuel', 7.5, 120, [0, -1, 0], .18, 'under', [fst(f'tank_{i+1}', 'bolt', 13, 28, 1.25, 20) for i in range(2)], ['exhaust_mid'])
part('battery_lead_neg', 'Negative lead', 'First off, last on. Then nothing can spark.', 'electric', .2, 9, [0, 1, 0], .06, 'bay', [fst('battery_lead_neg_1', 'nut', 10, 8, 1.0, 6)])
part('battery_lead_pos', 'Positive lead', 'The red one. Not before the black one.', 'electric', .2, 9, [0, 1, 0], .06, 'bay', [fst('battery_lead_pos_1', 'nut', 10, 8, 1.0, 6)], ['battery_lead_neg'])
part('battery_clamp', 'Battery clamp', 'A strip of steel and two long rods.', 'electric', .3, 6, [0, 1, 0], .10, 'bay', [fst(f'battery_clamp_{i+1}', 'nut', 10, 18, 1.0, 6) for i in range(2)], ['battery_lead_pos'])
part('battery', 'Battery', '12 volts, 44 amp hours, 13 kilos. Lift with your legs.', 'electric', 13.2, 75, [0, 1, 0], .24, 'bay', [], ['battery_clamp', 'battery_lead_neg', 'battery_lead_pos'], shows=['battery'], cures=['battery'])
part('hose_top', 'Upper radiator hose', 'Hot water from the head. Soft ones have a year left, hard ones a week.', 'cooling', .3, 14, [0, 1, 0], .10, 'bay', [fst(f'hose_top_{i+1}', 'clamp', 6, 8, 1.0, 3, 'slotted') for i in range(2)], wet='coolant', loose='radiator')
part('hose_bottom', 'Lower radiator hose', 'Open this one and everything comes out.', 'cooling', .3, 16, [0, -1, 0], .10, 'under', [fst(f'hose_bottom_{i+1}', 'clamp', 6, 8, 1.0, 3, 'slotted') for i in range(2)], wet='coolant', loose='radiator')
part('fan', 'Radiator fan', 'An electric motor with five blades. A switch in the radiator tells it when.', 'cooling', 1.6, 60, [0, 1, .15], .30, 'bay', [fst(f'fan_{i+1}', 'screw', 2, 12, .8, 4, 'phillips') for i in range(4)], ['hose_top'])
part('radiator', 'Radiator', 'Thin fins full of dead insects. Lift it straight up, past the slam panel.', 'cooling', 3.8, 130, [0, .94, .34], .36, 'bay', [fst(f'radiator_{i+1}', 'bolt', 10, 18, 1.0, 7) for i in range(2)], ['fan', 'hose_top', 'hose_bottom'], shows=['radiator'], cures=['radiator'], wet='coolant')
part('coolant_tank', 'Coolant tank', 'You can see the level from outside. You can also see the color.', 'cooling', .5, 18, [0, .5, -.87], .12, 'bay', [fst(f'coolant_tank_{i+1}', 'screw', 2, 14, .8, 4, 'phillips') for i in range(2)], wet='coolant')
part('fuse_box', 'Fuse box', 'Eight fuses and a list on the lid that somebody drew over.', 'electric', .4, 4, [0, 1, 0], .10, 'bay', [fst('fuse_box_1', 'clip', 0, 0, 0, 0, 'hand')], shows=['fuse'], cures=['fuse'])
part('loom', 'Wiring harness', 'Every wire of the car in one arm of black tape. One bare spot is enough.', 'electric', 3.1, 390, [0, 1, 0], .12, 'bay', [fst('loom_1', 'connector', 0, 0, 0, 0, 'hand'), fst('loom_2', 'connector', 0, 0, 0, 0, 'hand')], ['battery_lead_neg', 'battery_lead_pos', 'fuse_box'], shows=['loom'], cures=['loom'])
part('heater_core', 'Heater core', 'A small radiator behind the dashboard. When it leaks, the windows fog and the carpet smells sweet.', 'cabin', 1.7, 190, [0, -.8, .6], .16, 'cabin', [fst('heater_core_1', 'clip', 0, 0, 0, 0, 'hand')], shows=['heaterCore'], cures=['heaterCore'], wet='coolant')
part('seal_windshield', 'Windshield seal', 'Four meters of rubber between you and the rain.', 'cabin', 1.2, 38, [0, .77, -.64], .08, 'cabin', [fst('seal_windshield_1', 'clip', 0, 0, 0, 0, 'hand')], shows=['screenSeal'], cures=['screenSeal'], crush=True)
for k, nm in (('l', "Driver's seat"), ('r', 'Passenger seat')): part('seat_' + k, nm, 'Four bolts in the floor. The foam remembers everybody.', 'cabin', 14.5, 75, [0, 1, 0], .20, 'cabin', [fst(f'seat_{k}_{i+1}', 'bolt', 13, 22, 1.25, 24) for i in range(4)], shows=['seats'], cures=['seats'])
LAYOUT = getattr(N, 'LAYOUT', 'fwd'); FOUR, LID = getattr(N, 'DOORS', 2) == 4, getattr(N, 'LID', 'hatch')
if LAYOUT != 'fwd': __import__('parts_' + LAYOUT).change(P, part, fst, SIDE, N)          # another chassis: other parts
W = {k: [round(N.TRACK_F * sx if k[0] == 'f' else N.TRACK_R * sx, 3), N.WZ, -N.YF if k[0] == 'f' else -N.YR] for k, (_, sx) in SIDE.items()}
D = {
    'id': NAME, 'name': K['name'], 'model': f'res://assets/vehicles/{NAME}.glb', 'engine': K['engine'], 'years': K['years'], 'size': K['size'], 'wheelbase': round(N.YF - N.YR, 3),
    'textures': {'masks': NAME + '_masks.png', 'ao': NAME + '_ao.png'}, 'masks_channels': {'r': 'where rust starts', 'g': 'where dirt gathers', 'b': '1 = paint you can reach with everything closed, 0 = inside'},
    'paint': {'colors': K['colors'], 'material': 'paint_body', 'underside': 'paint_under',
              'nodes': ['body_side_l', 'body_side_r', 'body_roof', 'body_ends', *(['body_back'] if LID == 'trunk' else []), 'fender_l', 'fender_r', 'hinge_hood', 'hinge_' + LID, 'hinge_door_l', 'hinge_door_r', *(['hinge_door_rl', 'hinge_door_rr'] if FOUR else []), 'hinge_fuel', 'body_shuts', 'body_front', 'body_trunk', 'hood_inner', LID + '_inner', 'door_inner_l', 'door_inner_r', *(['door_inner_rl', 'door_inner_rr'] if FOUR else [])]},
    'hinges': {'hood': {'node': 'hinge_hood', 'axis': [1, 0, 0], 'degrees': K['open'][0]}, LID: {'node': 'hinge_' + LID, 'axis': [1, 0, 0], 'degrees': -K['open'][1]}, 'door_l': {'node': 'hinge_door_l', 'axis': [0, 1, 0], 'degrees': -K['open'][2]}, 'door_r': {'node': 'hinge_door_r', 'axis': [0, 1, 0], 'degrees': K['open'][2]}, **({'door_rl': {'node': 'hinge_door_rl', 'axis': [0, 1, 0], 'degrees': -K['open'][-1]}, 'door_rr': {'node': 'hinge_door_rr', 'axis': [0, 1, 0], 'degrees': K['open'][-1]}} if FOUR else {}),
               'glovebox': {'node': 'hinge_glovebox', 'axis': [1, 0, 0], 'degrees': 55}, 'fuel': {'node': 'hinge_fuel', 'axis': [0, 1, 0], 'degrees': 95}},
    'wheels': {k: {'at': v, 'radius': N.WR, 'width': N.TIRE_W, 'carrier': ('knuckle_' if k[0] == 'f' else 'carrier_') + k, 'node': 'part_wheel_' + k} for k, v in W.items()},
    'drive': {'mass': K['mass'], 'com': K['com'], 'radius': N.WR, 'drive': K['drive']},
    'steering_axis': [0, 1, 0], 'lock_turns': K['lock_turns'],
    'needles': K['needles'],
    'lights': {'head': ['light_head_l', 'light_head_r'], 'tail': ['light_tail_l', 'light_tail_r'], 'brake': ['light_brake_l', 'light_brake_r'], 'reverse': ['light_reverse_l', 'light_reverse_r'], 'indicator_l': ['light_indicator_fl', 'light_indicator_rl'], 'indicator_r': ['light_indicator_fr', 'light_indicator_rr'], 'dome': ['light_dome'],
               'warning': {k: 'light_warn_' + k for k in ('oil', 'battery', 'temp', 'brake', 'high_beam', 'indicator')}},
    'mounts': {'eye': 'mount_driver_eye', 'engine': 'mount_engine', 'exhaust_engine': 'mount_exhaust_front', 'exhaust_tip': 'mount_exhaust_tip', 'plate_f': 'mount_plate_f', 'plate_r': 'mount_plate_r', 'jack': ['mount_jack_fl', 'mount_jack_fr', 'mount_jack_rl', 'mount_jack_rr'], 'stand': ['mount_stand_fl', 'mount_stand_fr', 'mount_stand_rl', 'mount_stand_rr'], 'lift': ['mount_lift_fl', 'mount_lift_fr', 'mount_lift_rl', 'mount_lift_rr']},
    'structure': {'frameRot': {'nodes': ['part_rail_l', 'part_rail_r'], 'where': 'under', 'job': 'weld'}, 'bentFrame': {'nodes': ['body_front', 'part_subframe'], 'where': 'under', 'job': 'jig'}},
    'hide_when': {'hood_shut': ['part_battery', 'part_battery_clamp', 'part_battery_lead_neg', 'part_battery_lead_pos', 'body_battery_tray', 'part_coolant_tank', 'part_fuse_box', 'part_brake_servo', 'part_brake_reservoir', 'part_washer_bottle', 'part_hose_top', 'part_hose_bottom', 'part_hose_heater', 'part_fan', 'part_loom', 'part_horn', 'body_engine_mounts', 'hood_inner', 'hood_stay', 'hood_stay_clip', 'label_vin',
                                'bolt_battery_*', 'bolt_coolant_tank_*', 'bolt_brake_servo_*', 'bolt_hose_*', 'bolt_fan_*', 'bolt_radiator_*', 'bolt_fuse_box_*', 'bolt_loom_*', 'bolt_strut_*'],
                  LID + '_shut': ['trunk_board', 'part_wheel_spare', *(['trunk_inner', 'trunk_arms'] if LID == 'trunk' else []), 'bolt_shock_rl_1', 'bolt_shock_rr_1'], 'wheels_on': ['part_shoes_rl', 'part_shoes_rr', 'part_pads_fl', 'part_pads_fr'],
                  'far': ['bolt_*', 'needle_*', 'light_warn_*', 'pedal_*', 'body_strikers', 'door_latch_*', 'ignition_barrel', 'winder_*', 'door_pull_*', 'lock_knob_*', 'stalk_*', 'cabin_fittings', 'part_shoes_*', 'part_pads_*', 'part_hub_*', 'part_heater_core', 'body_lines', 'part_rack', 'part_tie_rod_*', 'handbrake', 'gear_lever', 'belts', 'cluster', 'radio', 'hinge_glovebox']},
    'cure_any': [], 'parts': P}
P[:] = [{**p, **C.PARTS.get(p['id'], {})} for p in P if C.PARTS.get(p['id'], {}) is not None]; C.finish(D, part, fst)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
def dump(d):
    top = [json.dumps(k) + ': ' + json.dumps(v, ensure_ascii=False) for k, v in d.items() if k != 'parts']; return '{\n  ' + ',\n  '.join(top) + ',\n  "parts": [\n    ' + ',\n    '.join(json.dumps(p, ensure_ascii=False) for p in d['parts']) + '\n  ]\n}\n'
open(OUT, 'w', encoding='utf-8', newline='\n').write(dump(D)); n = sum(len(p['fasteners']) for p in P); print(len(P), 'parts', n, 'fasteners')
