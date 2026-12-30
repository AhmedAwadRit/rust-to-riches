"""The straight six's gearbox is the V8's, 40 mm further back: bell housing and case, tail, gears, clutch cable, mount."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

L.TAILX -= L.BACK8                                  # the V8's script reads its place when it is loaded
import v8_gearbox as G8
L.TAILX += L.BACK8

if __name__ == '__main__':
    back = lambda f: lambda: moved((L.BACK8, 0, 0), f)
    store.run({'gearbox': back(G8.gearbox), 'gearbox_cover': back(G8.tail), 'synchro_set': back(G8.synchro_set), 'clutch_cable': back(G8.clutch_cable), 'engine_mount_3': back(G8.gearbox_mount)})
