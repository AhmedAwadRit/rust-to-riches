import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
reset(); b = B('test')
b.box((.6, .3, .2), (0, 0, .1), 'steel_painted', '#73AE89', bev=.006)
b.lathe([(0, 0), (.1, 0), (.12, .2), (.05, .3), (0, .3)], (.5, 0, 0), mat='steel_bare')
b.tube(fillet([(0, .3, 0), (0, .3, .4), (.4, .3, .4)], .08), .02, 'rubber')
b.torus(.15, .04, (-.6, 0, .04)); b.poly(rrect(.2, .1, .02), .02, (0, 0, .3), 'wood_bench', holes=[circle(.02, 12)])
b.bolt((.1, 0, .2)); o = b.done(ground=0); col((.6, .3, .2), (0, 0, 0), o)
export(o, OUT + '/props/_test.glb')
