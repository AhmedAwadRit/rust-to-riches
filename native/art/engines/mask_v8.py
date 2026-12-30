"""Where the V8 leaks, runs and burns: the four's rules are in mask.py. p is in the engine's frame, one row a corner."""
import numpy as np
import layout as L

BATH = ('camshaft', 'cam_plate', 'tappet', 'valve_spring', 'valve_seals', 'valve_1', 'valve_2', 'valve_3', 'valve_4', 'pushrods', 'rocker_shaft', 'timing_chain', 'cam_pulley', 'crank_sprocket', 'crankshaft', 'main_cap',
        'rod_cap', 'piston', 'oil_pump', 'synchro_set')
LITTLE = ('air_filter', 'fan_belt', 'clutch', 'thermostat', 'head_gasket_l', 'distributor', 'ignition_leads', 'ignition_leads_l', 'air_box', 'air_box_lid')


def bank(p):
    """x, v, w in the bank a point belongs to."""
    s = np.where(p[:, 1] > 0, 1.0, -1.0)
    q = p * np.stack([s, s, np.ones(len(p))], 1) - [L.OFF, 0, 0]
    return q @ L.BANK.T


def oil_at(p, wave):
    x, y, z = p.T
    streak = np.clip(wave(np.stack([x, y * .5, z * .06], 1), .10, 3) * 2.2 - .75, 0, 1)
    blot = wave(p, .03, 5)
    near = lambda c, f, k: np.exp(-np.linalg.norm((p - np.array(c, float)) * f, axis=1) / k)
    b = bank(p)
    o = np.zeros(len(p))
    o = np.maximum(o, (b[:, 1] > 55) * (b[:, 2] < 333) * (np.abs(x) < 250) * np.exp(-np.maximum(330 - b[:, 2], 0) / 75) * (.25 + .8 * streak))        # below the covers, on the exhaust side
    o = np.maximum(o, (np.abs(x) > 238) * (np.abs(y) < 96) * (z < 216) * (z > 60) * np.exp(-(214 - z) / np.where(x < 0, 80, 35)) * (.3 + .7 * streak))    # ends of the intake manifold
    r = np.hypot(y, z)
    o = np.maximum(o, (x > 250) * (x < 312) * np.exp(-np.maximum(r - 32, 0) / 46) * (.35 + .5 * blot) * np.where(z < 10, 1, .6))                      # front crank seal
    o = np.maximum(o, (x < -248) * (x > -372) * np.exp(-np.maximum(np.abs(y) - 70, 0) / 60) * np.clip((40 - z) / 100, 0, 1) * (.4 + .5 * blot))      # rear crank seal, bell housing
    o = np.maximum(o, (z < 246) * near((-224, 41, 238), (1, 1, 1), 42) * (.3 + .6 * streak))                                                         # foot of the distributor
    o = np.maximum(o, (y < -90) * (z < 24) * near((150, -120, -8), (1, 1, .5), 46) * (.35 + .6 * streak))                                            # fuel pump
    o = np.maximum(o, np.clip((-50 - z) / 14, 0, 1) * (.25 + .6 * blot) * (x > -272))                                                              # pan rail and pan
    o = np.maximum(o, (y > 84) * (z < 34) * near((-172, 122, 4), (1, .6, .6), 44) * (.3 + .5 * streak))                                              # oil filter
    o = np.maximum(o, (x < -376) * np.clip((-84 - z) / 60, 0, 1) * (.3 + .6 * blot))                                                               # belly of the gearbox
    o = np.maximum(o, np.exp(-np.abs(x + 624) / 9) * (x < -560) * (.2 + .6 * blot))                                                                # its tail's joint
    o = np.maximum(o, (x < -800) * (z < 10) * np.exp(-np.abs(x + 830) / 22) * (.35 + .5 * blot))                                                   # and the seal at the end
    return np.clip(o, 0, 1)


def soot(n, p, wave):
    """Combustion surfaces."""
    if n.startswith(('piston_', 'spark_plug_')):
        m, o = L.FRAME[n]
        h = (p - o) @ m.T
        if n[0] == 'p':
            return np.clip((h[:, 2] - 38.6) / 3, 0, 1) * (np.hypot(h[:, 0], h[:, 1]) < 52) * (.72 + .22 * wave(p, .07, 8))
        return np.clip((-14.5 - h[:, 2]) / 3, 0, 1) * .7
    if not n.endswith(('head_l', 'manifold_l', '_1', '_2', '_3', '_4')) or n.startswith(('main', 'rod', 'tappet', 'engine', 'valve_spring')):
        return np.zeros(len(p))
    x, v, w = bank(p).T
    port = np.min([np.hypot(x - c, w - L.PWE) for c in L.PORTE], axis=0)
    if n == 'cylinder_head_l':
        r = np.min([np.hypot(x - c, v) for c in L.BX], axis=0)
        return np.maximum((w > L.HB + .3) * (w < L.HB + 28) * np.clip((49.5 - r) / 1.5, 0, 1) * .8, (v > 20) * (v < L.VEX - .5) * (port < 17.5) * .9)
    if n == 'exhaust_manifold_l':
        return (port < 17.2) * (v < 90) * .9
    if n.startswith('valve_') and n[6:].isdigit():
        e = np.min([np.abs(x - c) for c in L.VE], axis=0) < np.min([np.abs(x - c) for c in L.VI], axis=0)
        low = np.where(e, L.HB + 5, L.HB + 5)
        return np.clip((low + np.where(e, 18, 8) - w) / 6, 0, 1) * np.where(e, .55, .85)
    return np.zeros(len(p))
