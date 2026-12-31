"""The Kanzler for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Bremer Kanzler', engine='v8', years=[1979, 1991], size=[1.80, 1.43, 4.99], colors=['#1c2127', '#8d949a', '#2f3b52', '#5b2430', '#b9b098'],
           mass=1590, com=[0, .49, -.04], drive='rwd', lock_turns=1.9,
           open=(60, 72, 66, 64),                                                    # how far hood, trunk lid, front and rear doors open, degrees
           needles={'speed': [0, -192], 'temp': [0, -136], 'fuel': [0, -136]})       # degrees; the dial goes to 240, the game sends 180 for full
_W = dict(about='Four bolts and it is in your arms. Heavy cast wheel, 14 inches, 205/70 tire.', kg=17.8, price=120)
PARTS = {'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')}
PARTS['exhaust_front'] = dict(name='Y pipe', about='One pipe from each side of the engine, and one pipe after that. Four nuts, and the right one at the back is behind the starter.', kg=6.4, price=92)
def finish(D, part, fst): next(p for p in D['parts'] if p['id'] == 'exhaust_front')['fasteners'] = [fst(f'exhaust_front_{i+1}', 'bolt', 14, 26, 1.5, 40) for i in range(4)]
