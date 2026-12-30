"""Where the straight six leaks, runs and burns: the four's rules are in mask.py. p is in the engine's frame, one row a corner."""
import numpy as np
import layout as L

BATH = ('camshaft', 'cam_cap', 'tappet', 'valve_spring', 'valve_seals', 'valve_1', 'valve_2', 'valve_3', 'valve_6', 'crankshaft', 'main_cap', 'rod_cap', 'piston', 'oil_pump', 'synchro_set')
LITTLE = ('air_filter', 'fan_belt', 'timing_belt', 'clutch', 'thermostat', 'head_gasket', 'distributor', 'ignition_leads', 'air_box', 'air_box_lid', 'fuel_rail', 'injector')


def oil_at(p, wave):
    x, y, z = p.T
    streak = np.clip(wave(np.stack([x, y * .5, z * .06], 1), .10, 3) * 2.2 - .75, 0, 1)
    blot = wave(p, .03, 5)
    near = lambda c, f, k: np.exp(-np.linalg.norm((p - np.array(c, float)) * f, axis=1) / k)
    o = np.zeros(len(p))
    o = np.maximum(o, np.clip((np.abs(y) - 50) / 12, 0, 1) * (np.abs(y) < 76) * (np.abs(x) < 292) * (z < L.CAMZ + 6) * np.exp(-np.maximum(L.CAMZ - z, 0) / np.where(y < 0, 60, 85)) * (.2 + .8 * streak))      # below the valve cover
    r = np.hypot(y, z)
    o = np.maximum(o, (x > 284) * (x < 336) * np.exp(-np.maximum(r - 30, 0) / 44) * (.35 + .5 * blot) * np.where(z < 10, 1, .6))                          # front crank seal
    o = np.maximum(o, (x < -286) * (x > -412) * np.exp(-np.maximum(np.abs(y) - 70, 0) / 60) * np.clip((40 - z) / 100, 0, 1) * (.4 + .5 * blot))          # rear crank seal, bell housing
    o = np.maximum(o, (x < -284) * (x > -300) * (z < L.CAMZ + 4) * near((-292, 0, L.CAMZ - 24), (1, 1, .5), 34) * (.3 + .6 * streak))                    # plug behind the camshaft
    o = np.maximum(o, (y < -70) * (z < 40) * near(L.DIST_O, (1, 1, .5), 40) * (.35 + .6 * streak))                                                      # foot of the distributor
    o = np.maximum(o, np.clip((L.RAIL + 12 - z) / 14, 0, 1) * (.25 + .6 * blot) * (x > -312))                                                          # pan rail and pan
    o = np.maximum(o, (y > 84) * (z < 34) * near((L.FILTER[0], 116, L.FILTER[1] - 6), (1, .6, .6), 44) * (.3 + .5 * streak))                            # oil filter
    o = np.maximum(o, (x < -416) * np.clip((-84 - z) / 60, 0, 1) * (.3 + .6 * blot))                                                                   # belly of the gearbox
    o = np.maximum(o, np.exp(-np.abs(x - L.TAILX) / 9) * (x < -600) * (.2 + .6 * blot))                                                                # its tail's joint
    o = np.maximum(o, (x < -840) * (z < 10) * np.exp(-np.abs(x + 870) / 22) * (.35 + .5 * blot))                                                       # and the seal at the end
    return np.clip(o, 0, 1)


def soot(n, p, wave):
    """Combustion surfaces."""
    x, y, z = p.T
    if n.startswith(('piston_', 'spark_plug_')):
        m, o = L.FRAME[n]
        h = (p - o) @ m.T
        if n[0] == 'p':
            return np.clip((h[:, 2] - L.CH + 2.4) / 3, 0, 1) * (np.hypot(h[:, 0], h[:, 1]) < 44) * (.72 + .22 * wave(p, .07, 8))
        return np.clip((-14.5 - h[:, 2]) / 3, 0, 1) * .7
    port = np.min([np.hypot(x - c, z - L.PORTZ) for c in L.PORTE], axis=0)
    if n == 'cylinder_head':
        r = np.min([np.hypot(x - c, y) for c in L.CYL], axis=0)
        return np.maximum((z > L.HB + .3) * (z < L.HB + 26) * np.clip((42.5 - r) / 1.5, 0, 1) * .8, (y > 20) * (y < L.VEX - .5) * (port < 16.5) * .9)
    if n == 'exhaust_manifold':
        return (port < 16.6) * (y < 92) * .9
    if n.startswith('valve_') and n[6:].isdigit():
        e = np.min([np.abs(x - c) for c in L.VE], axis=0) < np.min([np.abs(x - c) for c in L.VI], axis=0)
        return np.clip((L.HB + 5 + np.where(e, 18, 8) - z) / 6, 0, 1) * np.where(e, .55, .85)
    return np.zeros(len(p))
