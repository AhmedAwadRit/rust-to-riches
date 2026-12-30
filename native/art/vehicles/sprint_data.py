"""The Sprint GT for the data file: what it is, and where its parts differ from the list in make_data.py."""
CAR = dict(name='Kasai Sprint GT', engine='i4', years=[1989, 1998], size=[1.63, 1.27, 3.95], colors=['#e9e7df', '#c33b2e', '#2b2f36', '#d7b23c', '#3a7a78'],
           mass=985, com=[0, .44, -.03], drive='rwd', lock_turns=1.75,
           open=(60, 66, 74),                                                        # hood, hatch, doors, degrees
           needles={'speed': [0, -230.4], 'rpm': [0, -256], 'fuel': [0, -120], 'temp': [0, -120]})          # the speed dial goes to 200, the game sends 180 for full
_W = dict(about='Four bolts and it is in your arms. Cast alloy, 14 inches, 185/60 tire. It likes to swap ends in the wet.', kg=14.2, price=95)
PARTS = {**{'wheel_' + k: _W for k in ('fl', 'fr', 'rl', 'rr')},
         'tank': dict(about='45 liters behind the back seat, held by two straps.'),
         'battery': dict(about='12 volts, 50 amp hours, 14 kilos. It sits as far back as they could push it, for the balance.')}
def finish(D, part, fst): pass
