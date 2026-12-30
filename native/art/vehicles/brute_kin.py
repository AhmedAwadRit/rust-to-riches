"""What the Brute has of its own on the family's frame: the wheel with five big round holes, a bright ring and a small cap."""
from kit import *
from car import *
import hauler_kin as K
def wheel15():
    """The Stallard steel wheel with five large holes, and the bright ring that every one of them wore when new."""
    from common_wheels import wm, to_size
    m = K.wheel15(5, .0255, .1290); k = RIM_R / .1915; q = MB(); lathe(q, [(.1560, .0575), (.1600, .0640), (.1690, .0668), (.1775, .0672), (.1830, .0660), (.1835, .0640)], 48, wm((0, 0, 0)), 'chrome', ang=40); g = q.p[0]; c = g['P'][g['F']]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); q.flip() if n[:, 0].sum() < 0 else None; return m.join(q)
def hubcap(): return K.hubcap()
