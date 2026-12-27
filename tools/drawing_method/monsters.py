"""The twelve monsters of floors 1 to 6, in the order a player meets them. Numbers only; figure.py draws them.

Each has one shape of its own, so that it can be told apart as a black cutout at phone size:
  orc          a big low head with tusks and a topknot, a club, a rope       skeleton     thin, striped ribs, a sword held up, a round shield
  orc brute    a wall with fists at the knees, a tree trunk on his back       cave spider  low and wide, eight knees
  orc shaman   antlers, a white beard and a staff                            web spider   a pale ball held high on thin legs
  skirmisher   narrow, legs apart, spears behind him, a knife in each hand   fire beetle  a split dome with two horns, a lit seam
  troll        tall and bent, broken weapons in his back                        slime        a low dome. Large: a hill, with a sword in it
  necromancer  a tall narrow spike of a hood, wide sleeves
Orcs and the troll have hand-set faces. The rest: a helm's shadow, a hood, or none to begin with.
"""
from figure import *
from cast import seen

C = seen(1.5, orc=(94, 109, 74), orc_d=(78, 90, 62), iron=(112, 116, 120), rust=(118, 84, 66), hide=(84, 68, 54), hide_l=(122, 98, 72), fur=(168, 162, 150), fur_d=(110, 98, 86), blackiron=(88, 86, 92), brute=(122, 124, 78), hemp=(152, 128, 86), tusk=(214, 198, 158),
         timber=(116, 84, 54), strap=(48, 38, 32), dark=(22, 18, 18), bone=(196, 184, 150), bone_d=(140, 130, 106), steel=(156, 160, 162), robe=(94, 84, 108), robe_d=(56, 48, 64),
         pale=(178, 170, 156), troll=(98, 108, 106), troll_l=(126, 134, 124), moss=(82, 98, 58), slime=(104, 124, 66), slime_l=(162, 176, 104), slime_d=(56, 66, 42), wet=(206, 214, 160), beetle=(84, 78, 98), sunk=(134, 140, 112), shell=(112, 100, 106), chitin=(134, 118, 108), wing=(88, 76, 84),
         ember=(255, 150, 50), silk=(170, 162, 148), mark=(226, 190, 74), rag=(148, 134, 104))
C.update(seen(1.5, rope=(186,166,118), grey=(150,146,138), grey_d=(98,96,96), skin_t=(104,122,116), belly=(158,150,118), belly_d=(122,116,94), newarm=(186,160,146), wood=(128,94,60), tooth=(226,212,170), nose=(132,112,98), spider=(96,84,92), leg_l=(150,132,120), leg_d=(98,86,82)))
c = C.__getitem__


def key(skin, **more):
    s=V(*c(skin)); tt=V(*c('tooth')); k={'L':s*1.42,'G':s*1.2,'g':s*1.0,'m':s*.82,'d':s*.64,'x':s*.44,'T':tt,'t':tt*.72,'e':c('dark')}
    for n,v in more.items(): k[n]=v
    return k


FACE_ORC=["....LLLL....",
        "..LLGGGGGm..",
        ".LGGGGGGGgm.",
        ".GGGGGGGGgm.",
        "LLGGgmmgGGLL",
        "GxLLGmmGLLxd",
        "GeexLGGLxeed",
        ".GeegGGgeem.",
        "..GGGGGggm..",
        "TGgxeggexgmT",
        "TGgmxxxxmgmT",
        "TTxxGGGgxxTT",
        "GTxGGGGGgxTd",
        "GGLLGGGGggmd",
        ".GGGGGGgggd.",
        "..mggggmmd.."]
Z = 3                                                                     # how far a soldier's body is lifted, so that his legs are long enough


def _soldier_legs(f):
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.8)):
        f.limb((sx*3.8,Z+13,1+dd),(sx*5.4,8.4,.2+dd),3.6,3.1,c('hide'),'leg'+g).limb((sx*5.4,8.2,.2+dd),(sx*5.6,2.6,.6+dd),2.8,2.5,c('orc_d'),'shin'+g).limb((sx*5.6,1.8,.8+dd),(sx*6.2,1.4,-2.8+dd),2.3,2.0,c('hide'),'foot'+g)
        for z in (4.4,6.6): f.box((sx*5.55,z,.5+dd),(3.0,.6,3.0),c('rope'),'bind'+g+str(z),lift=.8)


def _oath(f):
    """the knotted rope every Unshriven soldier wears: he is bound to the line"""
    f.box((0,Z+13.0,1.2),(7.2,1.1,5.1),c('rope'),'rope').limb((-1.6,Z+13,-4.6),(-2.2,Z+4.6,-5.2),.95,.95,c('rope'),'tail',lift=.9).limb((1.4,Z+13,-4.6),(2.2,Z+7.4,-5.2),.95,.95,c('rope'),'tail2',lift=.9)
    for x,z in ((-1.8,Z+10),(-2.2,Z+5)): f.ball((x,z,-5.4),(1.7,1.4,1.2),c('rope'),f'knot{z}',lift=1.1)
    f.ball((2.2,Z+7.4,-5.4),(1.6,1.3,1.2),c('rope'),'knot3',lift=1.1)


def orc():
    """head low and forward, long jaw, grey topknot; sloping bare shoulders; the oath rope round both forearms and across the chest"""
    f=Fig(near=-5); _soldier_legs(f)
    f.skirt(Z+6.6,Z+14.6,7.2,6.2,.66,c('hide'),'kilt',d=1.4)
    f.limb((0,Z+14,1.6),(0,Z+22,2.4),6.2,8.0,c('hide_l'),'body',deep=.66,lift=.9)
    f.box((0,Z+15.0,1.2),(6.9,1.0,4.9),c('strap'),'belt')
    f.limb((-8,Z+24.6,2),(8,Z+24.6,2.6),3.6,3.6,c('orc'),'yoke',deep=1)
    f.limb((-9.4,Z+23.8,1.4),(-11.6,Z+17.4,.4),3.5,3.1,c('orc'),'armR').limb((-11.6,Z+17,.4),(-11.0,Z+11.8,-2.4),2.9,2.8,c('rope'),'wrapR',lift=.92)
    f.limb((9.4,Z+23.6,2.2),(12.0,Z+17.4,1.2),3.5,3.1,c('orc'),'armL').limb((12,Z+17,1.2),(11.6,Z+11.8,-1),2.9,2.8,c('rope'),'wrapL',lift=.92)
    for sx,x,d in ((-1,-11.3,-3.6),(1,11.8,-2.4)):
        for z in (12.6,14.8): f.limb((x-2.6,Z+z,d),(x+2.6,Z+z+.6,d),.45,.45,c('strap'),f'turn{sx}{z}')
    f.limb((-11.2,Z+14,-4.6),(-12.2,6.4,-4.6),1.2,1.6,c('timber'),'haft',lift=1.15).limb((-12.3,6.4,-4.6),(-12.6,3,-4.6),2.8,3.2,c('timber'),'club',lift=1.25).rod((-12.4,5,-4.6),(-12.4,6.4,-4.6),3.3,c('iron'),'band',lift=1.1)
    f.ball((-11.0,Z+9.8,-4.4),(2.9,2.7,2.6),c('orc'),'fistR',lift=1.1).ball((11.6,Z+9.2,-1.6),(3.0,3.0,2.8),c('orc'),'fistL',lift=1.1)
    _oath(f)
    f.ball((-.4,Z+26.2,-3.6),(5.4,6.2,4.6),c('orc'),'head')
    f.limb((.4,Z+32.4,-1.6),(1.8,Z+35.4,.4),1.5,1.9,c('grey'),'knot').limb((1.8,Z+35.4,.4),(6.2,Z+30.6,3),1.9,.9,c('grey'),'knot',lift=.85).ball((.8,Z+33,-1.4),(1.6,1.0,1.4),c('rope'),'tie')
    f.stamp((-.4,Z+25.8,-3.6),FACE_ORC,key('orc'))
    return f


FACE_CAP=["...LLLLLL...",
        "..LIIIIIij..",
        ".LIIIIIIijk.",
        ".IIIIIIiijk.",
        "LLLLLLLLLIIk",
        "IIiiiiiijjJk",
        "GxMMGmmGMMxd",
        "GeexMGGMxeed",
        ".GeegGGgeem.",
        "..GGGGGggm..",
        "TGgxeggexgmT",
        "TGgmxxxxmgmT",
        "TTxxGGGgxxTT",
        "GTxGGGGGgxTd",
        "GGMMGGGGggmd",
        ".GGGGGGgggd.",
        "..mggggmmd.."]


def orc_capped():
    """the same soldier in a patched iron cap, a hide mantle sloping off his neck"""
    f=Fig(near=-5); _soldier_legs(f)
    f.skirt(Z+6.6,Z+14.6,7.2,6.2,.66,c('hide'),'kilt',d=1.4)
    f.limb((0,Z+14,1.6),(0,Z+22,2.4),6.2,8.2,c('hide'),'body',deep=.66).box((0,Z+18.6,-3.4),(5.2,2.9,1.0),c('iron'),'plate',lean=6)
    f.box((0,Z+15.0,1.2),(6.9,1.0,4.9),c('strap'),'belt')
    f.limb((-7.4,Z+24.2,1.6),(7.4,Z+24.2,2.2),4.4,4.4,c('hide_l'),'mantle').ball((-9.6,Z+22.4,1.4),(4.3,4.0,4.2),c('hide_l'),'mantle').ball((9.8,Z+22.4,2.2),(4.3,4.0,4.2),c('hide_l'),'mantle')
    f.limb((-10,Z+21,1),(-11.6,Z+17.4,.4),3.0,2.9,c('orc'),'armR').limb((-11.6,Z+17,.4),(-11.0,Z+11.8,-2.4),2.8,2.4,c('orc'),'armR')
    f.limb((10,Z+21,1.8),(12.0,Z+17.4,1.2),3.0,2.9,c('orc'),'armL').limb((12,Z+17,1.2),(11.6,Z+11.8,-1),2.8,2.4,c('orc'),'armL')
    for x,d,g in ((-11.2,-1.4,'R'),(11.8,0,'L')): f.box((x,Z+13.6,d),(3.0,1.3,3.0),c('rope'),'wrap'+g,lift=.95)
    f.limb((-11.2,Z+14,-4.6),(-12.2,6.4,-4.6),1.2,1.6,c('timber'),'haft',lift=1.15).limb((-12.3,6.4,-4.6),(-12.6,3,-4.6),2.8,3.2,c('timber'),'club',lift=1.25).rod((-12.4,5,-4.6),(-12.4,6.4,-4.6),3.3,c('iron'),'band',lift=1.1)
    f.ball((-11.0,Z+9.8,-4.4),(2.9,2.7,2.6),c('orc'),'fistR',lift=1.1).ball((11.6,Z+9.2,-1.6),(3.0,3.0,2.8),c('orc'),'fistL',lift=1.1)
    _oath(f)
    f.ball((-.4,Z+26,-3.6),(5.4,4.9,4.6),c('orc'),'head')
    i=V(*c('iron')); f.stamp((-.4,26.6,-3.6),FACE_CAP,key('orc',I=i*1.2,i=i,j=i*.82,J=i*.7,k=i*.5,L=i*1.45,M=V(*c('orc'))*1.2))
    return f


FACE_BEARD=["LLGGgmmgGGLL",
        "GxLLGmmGLLxd",
        "GeexLGGLxeed",
        ".GeegGGgeem.",
        "..GGGGGggm..",
        "TGgxeggexgmT",
        "TGgmxxxxmgmT",
        "TTHHHHHHhhTT",
        "GTHHHHHHhhTd",
        ".HHHHHHHhhh.",
        "..HHHHHHhh..",
        "..HHHHHhh...",
        "...RRRRr....",
        "...HHHHh....",
        "....HHh....."]


def _staff(f):                                                          # exactly the first one
    f.limb((-11.4, 1, -5.4), (-11.4, 33, -5.4), .95, .95, c('timber'), 'staff', lift=1.1).ball((-11.4, 35, -5.4), (2.9, 3.0, 2.4), c('bone'), 'skull').dot((-12.6, 34.6, -5.4), c('dark')).dot((-10.4, 34.6, -5.4), c('dark'))
    f.limb((-13.0, 31, -5.8), (-14.0, 26, -5.8), .7, .7, c('hemp'), 'cord1').limb((-9.8, 31, -5.8), (-9.2, 27, -5.8), .7, .7, c('hemp'), 'cord2')


def _shaman(f):
    for sx, g, dd in ((-1,'R',0),(1,'L',1.6)): f.limb((sx*3.4,6,dd),(sx*3.8,2.4,.6+dd),2.4,2.2,c('orc_d'),'shin'+g).limb((sx*3.9,1.6,.6+dd),(sx*4.4,1.3,-2.6+dd),2.1,1.8,c('orc_d'),'foot'+g)
    f.skirt(4.2,15,7.8,5.6,.7,c('hide_l'),'robe',d=1.2)
    f.limb((0,14,1.6),(0,21,2),5.8,7.2,c('orc'),'body',deep=.66).box((0,14.0,1.2),(6.1,1.1,4.6),c('strap'),'belt')
    for x,l in ((-3.4,7.4),(0,6.2),(3.4,7.4)): f.limb((x,13.4,-4.4),(x*1.1,l,-5.2),.75,.75,c('rope'),'cord'+str(x)).ball((x*1.1,l,-5.2),(1.2,1.2,1.0),c('bone'),'charm'+str(x))


def orc_shaman_beard():
    """an orc first: bare green arms, grey beard bound with the oath rope, an antlered hide pulled over his brow"""
    f=Fig(near=-5); _staff(f); _shaman(f)
    f.limb((-8.4,21.4,1),(-10.6,17.2,-1),3.1,2.7,c('orc'),'armR').limb((-10.6,17,-1),(-11.2,18.6,-4),2.4,2.2,c('orc'),'armR').ball((-11.3,18.8,-5.2),(2.6,2.4,2.2),c('orc'),'fistR',lift=1.1)
    f.limb((8.4,21.4,1.8),(11.2,15.8,1.2),3.1,2.7,c('orc'),'armL').limb((11.2,15.6,1.2),(10.4,10.6,-1),2.5,2.2,c('rope'),'wrapL',lift=.92).ball((10.2,8.8,-1.4),(2.6,2.6,2.4),c('orc'),'fistL',lift=1.1)
    f.limb((-6.4,23,1.8),(6.6,23,2.2),4.4,4.4,c('fur_d'),'mantle').ball((-8.2,21.6,1.6),(3.6,3.6,3.8),c('fur_d'),'mantle').ball((8.6,21.6,2.2),(3.6,3.6,3.8),c('fur_d'),'mantle')
    f.ball((0,25,-3.4),(5.4,5.6,4.4),c('orc'),'head').ball((0,29.8,-2),(6.0,3.6,4.8),c('fur'),'pelt').limb((-5.4,28.4,-2),(-6.2,23.6,-1),1.5,1.0,c('fur'),'pelt').limb((5.2,28.4,-2),(6.2,23.6,-1),1.5,1.0,c('fur'),'pelt')
    for sx in (-1,1): f.limb((sx*3.2,32.4,-1.4),(sx*7.2,35,-1),1.15,1.05,c('bone'),'horn').limb((sx*7.2,35,-1),(sx*7.8,40,-1),1.05,.6,c('bone'),'horn').limb((sx*5.8,34.4,-1),(sx*5.0,38.6,-1),.95,.5,c('bone'),'horn')
    g=V(*c('grey')); f.stamp((0,23.4,-3.4),FACE_BEARD,key('orc',H=g*1.25,h=g*.9,R=V(*c('rope')),r=V(*c('rope'))*.7))
    return f


def orc_shaman(braids=False):
    """Rafe's mix: the bare jaw of the second one under the antlers of the first. No beard, and no braids either: beside the pelt they crowd his jaw"""
    f=Fig(near=-5); _staff(f); _shaman(f)
    f.limb((-8.4,21.4,1),(-10.6,17.2,-1),3.1,2.7,c('orc'),'armR').limb((-10.6,17,-1),(-11.2,18.6,-4),2.4,2.2,c('orc'),'armR').ball((-11.3,18.8,-5.2),(2.6,2.4,2.2),c('orc'),'fistR',lift=1.1)
    f.limb((8.4,21.4,1.8),(11.2,15.8,1.2),3.1,2.7,c('orc'),'armL').limb((11.2,15.6,1.2),(10.4,10.6,-1),2.5,2.2,c('rope'),'wrapL',lift=.92).ball((10.2,8.8,-1.4),(2.6,2.6,2.4),c('orc'),'fistL',lift=1.1)
    f.limb((-6.4,23,1.8),(6.6,23,2.2),4.4,4.4,c('fur_d'),'mantle').ball((-8.2,21.6,1.6),(3.6,3.6,3.8),c('fur_d'),'mantle').ball((8.6,21.6,2.2),(3.6,3.6,3.8),c('fur_d'),'mantle')
    f.ball((0,25.6,-3.4),(5.4,6.0,4.4),c('orc'),'head').ball((0,31.2,-2),(6.2,3.4,4.8),c('fur'),'pelt').limb((-5.6,30.0,-2),(-6.4,25.6,-1),1.5,1.0,c('fur'),'pelt').limb((5.4,30.0,-2),(6.4,25.6,-1),1.5,1.0,c('fur'),'pelt')
    if braids:
        for sx in (-1,1): f.limb((sx*6.2,25.8,-3.6),(sx*6.3,20.6,-4.6),1.2,1.0,c('grey'),'braid'+str(sx)).ball((sx*6.3,19.8,-5),(1.3,1.2,1.1),c('rope'),'tie'+str(sx))
    for sx in (-1,1): f.limb((sx*3.2,33.8,-1.4),(sx*7.2,36.4,-1),1.15,1.05,c('bone'),'horn').limb((sx*7.2,36.4,-1),(sx*7.8,41.4,-1),1.05,.6,c('bone'),'horn').limb((sx*5.8,35.8,-1),(sx*5.0,40.0,-1),.95,.5,c('bone'),'horn')
    f.stamp((0,24.0,-3.4),FACE_ORC[4:],key('orc'))
    return f


def orc_shaman_braids():
    """bare headed: a high white mane of fur behind him, two long braids, the same staff"""
    f=Fig(near=-5); _staff(f); _shaman(f)
    f.limb((-8.8,21.8,1),(-10.8,17.2,-1),3.3,2.8,c('orc'),'armR').limb((-10.8,17,-1),(-11.2,18.6,-4),2.4,2.2,c('orc'),'armR').ball((-11.3,18.8,-5.2),(2.6,2.4,2.2),c('orc'),'fistR',lift=1.1)
    f.limb((8.8,21.8,1.8),(11.4,15.8,1.2),3.3,2.8,c('orc'),'armL').limb((11.4,15.6,1.2),(10.6,10.6,-1),2.5,2.2,c('rope'),'wrapL',lift=.92).ball((10.4,8.8,-1.4),(2.6,2.6,2.4),c('orc'),'fistL',lift=1.1)
    f.ball((0,26.6,2.6),(10.4,6.6,4),c('fur'),'ruff')
    f.ball((0,26.0,-3.4),(5.3,6.4,4.4),c('orc'),'head').ball((0,31.6,-1.6),(4.6,2.0,3.6),c('grey'),'hair')
    for sx in (-1,1): f.limb((sx*5.4,29,-3.6),(sx*6.4,17.4,-5),1.35,1.0,c('grey'),'braid'+str(sx)).ball((sx*6.3,18.4,-5),(1.5,.9,1.3),c('rope'),'tie'+str(sx)).ball((sx*6.4,16.6,-5),(1.2,1.3,1.1),c('bone'),'bead'+str(sx))
    f.stamp((0,25.2,-3.4),FACE_ORC[1:],key('orc'))
    return f


FACE_TROLL=["...LLLLLLL....",
        "..LGGGGGGgm...",
        ".LGGGGGGGGgm..",
        "LLLLGGGGLLLgm.",
        "xxLLLgmLLLxxd.",
        "xeexLGGmxeexm.",
        "GxeGGGGmgexgm.",
        ".GGNNNNNnggmd.",
        ".GNNNNNNnngmd.",
        "GGNNNNNnnngmd.",
        "GGxNNNnnnxgmdd",
        "GxxxxxxxxxxxmD",
        "GTTxTxxTxTTgmd",
        "LTTLLLLLLTTgmd",
        "GGGGGGGGGggmd.",
        ".GGGGGGgggmd..",
        "..mggggmmdd..."]


def _tkey(skin='troll'):
    n=V(*c('nose')); k=key(skin,N=n*1.12,n=n*.8); k['D']=k['d']; return k


def _thand(f,x,z,d,g,col,r=3.4):
    f.ball((x,z,d),(r,r*.95,r*.9),c(col),'hand'+g,lift=1.1)
    for q in (-1,0,1): f.limb((x+q*r*.66,z-r*.6,d-1.4),(x+q*r*.78,z-r*1.55,d-2.2),r*.34,r*.24,c(col),f'fing{g}{q}',lift=1.0)


def troll():
    """four hundred years of orc spears, healed over: the broken shafts still stand in his back"""
    f=Fig(near=-5); t=c('troll')
    f.limb((5,34,5),(9.6,46.6,6),1.35,1.25,c('wood'),'spear',lift=1.15).box((7.2,40.0,5),(2.1,.9,1.8),c('rope'),'lash',r=.5,tilt=20).limb((9.8,46.4,6),(11.2,48.4,6),.9,.3,c('wood'),'spear',lift=1.3)
    f.limb((-5,34,5),(-10.4,45.4,6),1.2,1.1,c('strap'),'hilt',lift=1.6).box((-8.1,40.6,5.4),(4.0,1.0,1.2),c('iron'),'guard',r=.5,tilt=-26,lift=1.2).ball((-10.8,46.4,6),(1.7,1.6,1.5),c('iron'),'pommel',lift=1.2)
    f.limb((11,32,3),(17.6,38.6,4),1.35,1.3,c('wood'),'stub',lift=1.1)
    for sx,g,dd in ((-1,'R',0),(1,'L',2.2)): f.limb((sx*4.2,17,2+dd),(sx*6.4,9.4,-.4+dd),4.2,3.4,t,'leg'+g).limb((sx*6.4,9,-.4+dd),(sx*6.2,2.8,1+dd),3.0,2.6,t,'shin'+g,lift=.94).limb((sx*6.2,1.8,1+dd),(sx*7.8,1.5,-3.2+dd),2.5,2.1,t,'foot'+g,lift=1.05)
    f.skirt(9.6,18,7.4,6.0,.7,c('hide'),'rag',d=1.6).limb((-6,17.6,-2.6),(6.4,17.2,-2.2),1.1,1.1,c('hide_l'),'belt')
    f.limb((0,18,2),(0,31,3.2),6.4,10.0,t,'body',deep=.7).ball((0,22.4,-3.2),(5.4,5.6,3.0),c('belly'),'belly').ball((7.4,33.6,1.0),(5.0,2.8,4.4),c('moss'),'moss1').ball((-9.2,32.8,.4),(3.8,2.4,4),c('moss'),'moss2')
    for sx,g,dd in ((-1,'R',0),(1,'L',1.8)):
        f.limb((sx*10.6,31.6,1.6+dd),(sx*14.2,21.4,.6+dd),4.6,3.4,t,'arm'+g).limb((sx*14.2,21,.6+dd),(sx*13.8,10.6,-3+dd),3.4,3.0,t,'fore'+g,lift=1.05)
        _thand(f,sx*13.8,7.6,-3.8+dd,g,'troll_l')
    for sx in (-1,1): f.limb((-1+sx*6,30.4,-4),(-1+sx*11.4,32.0,-3),1.9,.6,c('troll_l'),'ear'+str(sx))
    f.ball((-1,29.4,-5),(6.2,7.2,5),c('troll_l'),'head').stamp((-.6,28.8,-5),FACE_TROLL,_tkey('troll_l'))
    return f


def troll_regrown():
    """broad and low. One arm was taken off, and has grown back pale, and too big"""
    f=Fig(near=-5); t=c('troll')
    for sx,g,dd in ((-1,'R',0),(1,'L',2.2)): f.limb((sx*5.4,15,2+dd),(sx*7.6,8.4,0+dd),4.8,4.0,t,'leg'+g).limb((sx*7.6,8,dd),(sx*7.4,2.8,1+dd),3.5,3.0,t,'shin'+g,lift=.94).limb((sx*7.4,1.9,1+dd),(sx*8.8,1.6,-3.2+dd),2.8,2.3,t,'foot'+g,lift=1.05)
    f.skirt(8.6,17,8.8,7.8,.7,c('hide'),'rag',d=1.6).limb((-8,16.6,-2.6),(8.4,16.2,-2.2),1.2,1.2,c('hide_l'),'belt')
    f.limb((0,18,2),(0,28.6,2.8),8.8,10.4,t,'body',deep=.7).ball((0,21.6,-3.4),(7.0,5.8,3.4),c('belly'),'belly').ball((-9.4,29.8,-.4),(4.4,2.6,4.4),c('moss'),'moss').ball((3.4,33.2,.6),(4.4,2.2,4.4),c('moss'),'moss2')
    f.limb((-11,28.6,1.4),(-14.2,19.4,.2),4.2,3.0,t,'armR').limb((-14.2,19,.2),(-13.6,11,-3),3.0,2.6,t,'foreR',lift=1.05); _thand(f,-13.6,8.4,-3.6,'R','troll_l',3.0)
    f.limb((11.4,29.4,2.6),(15.6,19.6,1.4),5.8,4.9,c('newarm'),'armL').limb((15.6,19,1.4),(15.0,10.4,-1.6),4.8,4.5,c('newarm'),'foreL',lift=1.05); _thand(f,15.0,7.2,-2.4,'L','newarm',4.6)
    f.box((10.6,30.6,-.6),(1.1,4.6,3.6),c('troll'),'seam',tilt=24,lift=.7)
    for sx in (-1,1): f.limb((-1+sx*6,29.4,-4),(-1+sx*11,31.0,-3),1.9,.6,c('troll_l'),'ear'+str(sx))
    f.ball((-1,28.4,-5),(6.2,7.2,5),c('troll_l'),'head').stamp((-.6,27.8,-5),FACE_TROLL,_tkey('troll_l'))
    return f


SKULL=["..LLLLm..",
        ".LGGGGgm.",
        "LGGGGGGgm",
        "LGGGGGGgm",
        "GeeGgeegm",
        "GeeGgeegm",
        "GGGeegggd",
        ".mGGGggd.",
        ".xTxTxTd.",
        "..TTTTt..",
        "..mgggd.."]


RIBS=["bWWWWbWWWbn",
      "xxxxxbxxxxx",
      "WWWWbbbWWbn",
      "xxxxxbxxxxx",
      "bWWWbbbWWbn",
      ".xxxxbxxxx.",
      ".bWWbbbWbn.",
      "..xxxbxxx..",
      ".....b.....",
      ".....n.....",
      ".....b.....",
      "WWb..n..Wbn",
      "WWWWbbbWWbn",
      ".WWxxbxxbn.",
      "..Wb.n.bn.."]


def skeleton():
    f=Fig(near=-3); b,d=c('bone'),c('bone_d'); hole=c('dark')
    for sx,g,dd in ((-1,'R',0),(1,'L',1.6)):
        f.limb((sx*2.4,13.4,1+dd),(sx*3.6,8.2,dd),1.3,1.1,b,'leg'+g).ball((sx*3.6,7.6,-.4+dd),(1.8,1.6,1.6),b,'leg'+g).limb((sx*3.6,7,dd),(sx*3.8,1.8,.6+dd),1.1,1.0,b,'leg'+g).limb((sx*3.8,1.2,.6+dd),(sx*4.6,1.0,-2.4+dd),1.3,1.0,b,'leg'+g)
    f.ball((0,14.2,.6),(4.6,2.0,2.0),b,'hip').limb((0,15,1.2),(0,19,1.2),1.1,1.1,b,'spine').limb((0,18.4,.4),(0,25,.4),3.6,5.0,b,'ribs',deep=.6)
    B=V(*b); f.stamp((0,19.4,.4),RIBS,{'W':B*1.12,'b':B*.92,'n':B*.7,'x':V(*c('dark'))*1.5},on=('ribs','hip','spine','clav'))
    f.limb((-5.6,25.8,1),(5.6,25.8,1.4),1.3,1.3,b,'clav')
    f.limb((-6.0,25.2,.8),(-8.6,20.0,.4),1.2,1.1,b,'armR').limb((-8.6,19.8,.4),(-9.6,17.2,-2.4),1.1,1.0,b,'armR')
    f.limb((-10.0,17.4,-3.6),(-11.8,33.4,-3.4),1.6,1.35,c('steel'),'sword',lift=1.05).limb((-11.8,33.4,-3.4),(-12.1,36,-3.4),1.2,.4,c('steel'),'sword').box((-10.0,18.0,-3.8),(3.0,.85,1.0),c('rust'),'guard',r=.4,tilt=-6,lift=1.2).limb((-9.8,16.6,-3.6),(-9.5,13.8,-3.6),.8,.8,c('strap'),'hilt',lift=1.5).ball((-9.7,16.0,-4.0),(1.8,1.5,1.4),b,'handR')
    f.dot((-12.6,27.6,-3.4),V(*c('rust'))).dot((-12.6,28.6,-3.4),V(*c('rust'))).dot((-11.6,24.6,-3.4),V(*c('rust')))
    f.limb((6.0,25.0,1.4),(8.4,20,.4),1.2,1.1,b,'armL')
    f.rod((8.6,16.6,-3.2),(8.6,16.6,-1.6),6.8,c('timber'),'shield',flat=True).rod((8.6,16.6,-3.5),(8.6,16.6,-2.9),5.2,c('hide_l'),'board',flat=True).ball((8.6,16.6,-3.8),(2.0,2.0,1.2),c('iron'),'boss',lift=1.15)
    f.limb((0,26.4,.8),(0,28,.4),1.0,1.0,d,'neck').ball((0,32.2,0),(4.2,4.0,3.8),b,'skull',lift=1.05).stamp((0,31.2,0),SKULL,key('bone_d',L=V(*b)*1.12,G=V(*b),g=V(*b)*.86,m=V(*b)*.72,T=V(*b)*1.05,t=V(*b)*.8,x=V(*c('dark'))*1.6))
    return f


FACE_LEAN=[".LLL.LLL.",
        "gxLLgLLxd",
        "GeexGxeed",
        ".gGGGGgm.",
        "TGGxxggmT",
        "TTmxxxmTT",
        "GTgGGGgTd",
        ".gGGGggd.",
        "..mggmd.."]


def orc_skirmisher():
    f = Fig(near=-3)
    for x0, x1 in ((3, 9.4), (5.4, 13)): f.limb((x0 - 6, 12, 5), (x1, 36, 5), .75, .75, c('timber'), 'shaft' + str(x0)).limb((x1 - .1, 35, 5), (x1 + 1.3, 40, 5), 1.5, .3, c('steel'), 'tip' + str(x0))
    f.limb((-2.4, 13, 1), (-6.8, 8.6, -.6), 2.8, 2.4, c('hide'), 'legR').limb((-6.8, 8.4, -.6), (-7.2, 2.4, .8), 2.2, 1.7, c('orc_d'), 'shinR').limb((-7.2, 1.6, .8), (-8.6, 1.2, -2), 1.8, 1.4, c('hide'), 'footR')
    f.limb((2.4, 13, 1.4), (7.2, 9.2, 1.6), 2.8, 2.4, c('hide'), 'legL').limb((7.2, 9.0, 1.6), (8.6, 2.6, 3.6), 2.2, 1.7, c('orc_d'), 'shinL').limb((8.6, 1.6, 3.6), (9.8, 1.2, 1.4), 1.8, 1.4, c('hide'), 'footL')
    f.limb((0, 13, 1), (-.6, 20.6, 0), 3.9, 5.2, c('hide_l'), 'body', deep=.7).box((0, 13.2, 1), (4.4, 1.0, 3.6), c('strap'), 'belt').limb((4.4, 21, -3), (-3.6, 14.4, -3.6), .9, .9, c('strap'), 'strap')
    f.limb((-5.6, 20.6, 0), (-10.2, 17.2, -.8), 2.4, 2.1, c('orc'), 'armR').limb((-10.2, 17.2, -.8), (-11.6, 12.6, -3), 2.0, 1.7, c('orc'), 'foreR').limb((-11.8, 11.0, -3.6), (-14.0, 4.6, -4.4), 1.25, .5, c('steel'), 'knifeR', lift=1.1)
    f.limb((5.0, 20.4, .6), (9.6, 17.8, .6), 2.4, 2.1, c('orc'), 'armL').limb((9.6, 17.8, .6), (11.6, 13.4, -2), 2.0, 1.7, c('orc'), 'foreL').limb((12.0, 12.0, -2.6), (14.0, 5.8, -3.4), 1.25, .5, c('steel'), 'knifeL', lift=1.1)
    f.ball((-1.2, 25.6, -1.6), (3.6, 3.7, 3.4), c('orc'), 'head').ball((-1.0, 27.2, -.4), (4.0, 3.0, 3.8), c('rag'), 'wrap').limb((2.2, 26.6, 1.4), (6.6, 23.6, 3), 1.3, .5, c('rag'), 'wrap')
    f.stamp((-1.2, 24.2, -1.6), FACE_LEAN, key('orc'))
    return f


def _spider(f,z0,K,r,col,far):
    """Four legs a side, each with air round it: up to a knee, then one long shin. The far pairs are darker."""
    for k,(kx,kz,fx,d) in enumerate(K):
        for sx in (-1,1):
            C=c(far if k<2 else col)
            f.limb((sx*2.4,z0,d*.3),(sx*kx,kz,d*.6),r,r*.95,C,f'leg{k}{sx}').limb((sx*kx,kz,d*.6),(sx*fx,.6,d),r*.95,r*.6,C,f'leg{k}{sx}')


BACK_C=["...YY...","..YyyY..",".Yy..yY.","YY....YY"]


def cave_spider():
    f=Fig(near=-6); _spider(f,7,((5.6,17.0,9.2,7),(10.2,15.6,16.6,3),(12.6,10.6,18.6,-2),(8.2,8.6,11.4,-7)),1.3,'leg_l','leg_d')
    f.ball((0,11.0,4.6),(6.6,5.8,5.6),c('spider'),'belly').ball((0,6.4,-2.6),(4.3,3.5,3.4),c('spider'),'head',lift=1.25)
    y=V(*c('mark')); f.stamp((.4,13.2,2),BACK_C,{'Y':y,'y':y*.72})
    for sx in (-1,1): f.limb((sx*1.5,4.6,-5.2),(sx*1.9,1.6,-5.8),1.05,.55,c('bone'),'fang')
    for x,z in ((-3.0,7.2),(-1.1,8.2),(.9,8.2),(2.8,7.2)): f.dot((x,z,-3.6),c('bone'))
    return f


BACK_W=["dd.......dd",".ddd...ddx.","...ddddx...","...........","dd.......dd",".ddd...ddx.","...ddddx..."]


def web_spider():
    f=Fig(near=-6); _spider(f,11,((7.0,24.0,8.6,7),(12.0,21.0,15.4,3),(13.4,15.4,18.0,-2),(8.0,13.0,10.4,-7)),1.15,'leg_l','leg_d')
    f.ball((0,20.0,4.4),(7.6,7.2,6.6),c('silk'),'belly',lift=1.1).ball((0,10.8,-1.8),(3.8,3.3,3.2),c('spider'),'head',lift=1.25)
    q=V(*c('spider')); f.stamp((.6,20.6,1),BACK_W,{'d':q*1.15,'x':q*.85},on=('belly',))
    for sx in (-1,1): f.limb((sx*1.4,9.0,-4.4),(sx*1.7,6.0,-5.0),.95,.5,c('bone'),'fang')
    for x,z in ((-3.0,11.4),(-1.1,12.4),(.9,12.4),(2.8,11.4)): f.dot((x,z,-2.6),c('bone'))
    return f


def orc_brute():
    f = Fig(near=-5)
    f.limb((8.4, 20, 7), (13.4, 41, 8), 2.2, 4.2, c('timber'), 'log', lift=1.1).rod((11.6, 33.4, 7.6), (12.0, 35.2, 7.7), 4.0, c('blackiron'), 'hoop1').rod((13.0, 39.4, 8), (13.4, 41.2, 8), 4.6, c('blackiron'), 'hoop2')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 2)):
        f.limb((sx * 5.0, 13, 1 + dd), (sx * 6.0, 6, dd), 4.4, 3.8, c('hide'), 'leg' + g).limb((sx * 6.2, 3.4, dd), (sx * 6.8, 2.0, -3 + dd), 3.0, 2.5, c('brute'), 'foot' + g)
    f.skirt(8, 15, 8.8, 8.0, .62, c('hide'), 'kilt', d=1.4)
    f.limb((0, 15, 1.6), (0, 26, 2.4), 8.0, 10.6, c('hide_l'), 'body', deep=.6, lift=.86).box((0, 15.4, 1.2), (8.4, 1.4, 5.6), c('strap'), 'belt').box((0, 15.4, -4.8), (2.4, 2.0, .8), c('blackiron'), 'buckle')
    f.limb((-6.4, 24.6, -4.4), (6.4, 16.8, -4.4), 1.1, 1.1, c('strap'), 'strap').limb((6.4, 24.6, -4.2), (-6.4, 16.8, -4.2), 1.1, 1.1, c('strap'), 'strap')
    for sx, g, dd in ((-1, 'R', 0), (1, 'L', 1.4)):
        f.ball((sx * 11.0, 28.6, 1.6 + dd), (5.8, 5.6, 5.4), c('blackiron'), 'cap' + g)
        f.limb((sx * 12.4, 25, 1 + dd), (sx * 14.2, 18, dd), 4.3, 3.9, c('brute'), 'arm' + g).limb((sx * 14.2, 17.4, dd), (sx * 13.0, 10.6, -3 + dd), 4.1, 3.6, c('brute'), 'fore' + g).ball((sx * 12.6, 7.8, -4 + dd), (4.1, 3.8, 3.8), c('brute'), 'fist' + g, lift=1.12)
        f.box((sx * 13.7, 14, -1.6 + dd), (4.3, 1.3, 4.2), c('blackiron'), 'cuff' + g)
    f.ball((0, 28.4, -4.6), (4.3, 4.0, 3.8), c('brute'), 'head', lift=1.1).rod((0, 29.4, -4.6), (0, 30.8, -4.6), 4.9, c('blackiron'), 'brim', lift=1.15).ball((0, 30.8, -4.6), (4.6, 3.6, 4.4), c('blackiron'), 'helm', lift=1.2)
    f.limb((-2.6, 28.6, -8.0), (2.6, 28.6, -8.0), 1.0, 1.0, c('dark'), 'shadow').limb((-2.9, 25.6, -8.2), (-3.3, 28.2, -8.4), 1.0, .5, c('tusk'), 'tusk').limb((2.9, 25.6, -8.2), (3.3, 28.2, -8.4), 1.0, .5, c('tusk'), 'tusk')
    return f


def fire_beetle():
    """The fire is under the shell: one thin seam of it, and never a flame, or he reads as a campfire."""
    f = Fig(near=-8)
    for k, d in enumerate((5.4, .8, -3.8)):
        for sx in (-1, 1): f.limb((sx * 6, 5.6, d), (sx * 12.0, 7.4, d - .4), 1.15, 1.0, c('wing'), f'leg{k}{sx}').limb((sx * 12.0, 7.4, d - .4), (sx * 13.8, .6, d - 1), 1.0, .6, c('wing'), f'leg{k}{sx}')
    f.ball((0, 7.6, 2.0), (9.2, 7.6, 7.6), c('ember'), 'glow', lift=1.1)
    for sx in (-1, 1): f.ball((sx * 3.9, 8.4, 2.2), (6.1, 8.0, 8.2), c('beetle'), 'wing' + str(sx), lift=1.05)
    f.ball((0, 6.0, -5.0), (5.2, 3.8, 3.2), c('beetle'), 'head', lift=.9)
    for sx in (-1, 1): f.limb((sx * 2.6, 6.4, -7.6), (sx * 6.2, 9.0, -9.6), 1.3, 1.1, c('bone_d'), 'jaw' + str(sx)).limb((sx * 6.2, 9.0, -9.6), (sx * 3.4, 12.6, -11), 1.1, .45, c('bone_d'), 'jaw' + str(sx), lift=1.1).dot((sx * 2.6 - .4, 6.4, -5.0), c('ember'))
    return f


def slime():
    f = Fig(near=-8, lip=1.2)
    f.blob([((-.6, 6.4, 0), (8.6, 7.4, 7.0)), ((5.4, 4.6, -1), (4.8, 4.4, 4.6)), ((-8.4, 1.6, -2), (3.6, 1.7, 3.2)), ((9.6, 1.3, 1), (3.0, 1.4, 2.8)), ((1.6, 1.4, -5), (4.6, 1.5, 3.0))], 1.6, c('slime'), 'body')
    f.limb((0.4, 4.0, -8.4), (3.4, 8.6, -7.6), .85, .85, c('sunk'), 'bone')                       # one bone on end: two of anything reads as a face
    for q in ((-.2, 3.6), (1.2, 3.4), (2.8, 9.2), (4.0, 8.8)): f.ball((q[0], q[1], -8.4 + (q[1] > 5) * .8), (.95, .95, .7), c('sunk'), 'bone')
    for p in ((-5, 9.2), (-4, 9.2), (-4, 10.2), (-3, 10.2), (-6, 8.2), (-6, 7.2)): f.dot((p[0], p[1] + 2.4, 0), c('wet'))
    return f


def large_slime():
    f = Fig(near=-10, lip=1.2)
    f.blob([((-2.6, 11.0, 0), (12.6, 12.4, 9.4)), ((8.0, 8.4, 0), (8.4, 8.8, 7.6)), ((-13.6, 2.6, -2), (4.4, 2.8, 4.0)), ((14.6, 2.0, 0), (3.4, 2.1, 3.6)), ((0, 2.2, -7), (9.0, 2.4, 3.6)), ((1.0, 20.4, 1), (5.4, 3.2, 4.4))], 2.2, c('slime'), 'body')
    f.limb((-7.6, 4.8, -10.4), (1.4, 16.0, -9.6), 1.05, 1.05, c('sunk'), 'sword').limb((-7.6, 8.6, -10.6), (-3.8, 5.4, -10.6), .95, .95, c('sunk'), 'sword').limb((6.4, 5.6, -9.6), (10.4, 9.0, -8.6), .95, .95, c('sunk'), 'bone').ball((10.8, 9.4, -8.6), (1.2, 1.2, .8), c('sunk'), 'bone')     # a sword and a bone
    for p in ((-10, 14.4), (-10, 15.4), (-9, 16.4), (-9, 17.4), (-8, 17.4), (-8, 18.4), (-7, 18.4), (9, 12.4), (10, 12.4), (10, 11.4)): f.dot((p[0], p[1], 0), c('wet'))
    return f


def necromancer():
    f = Fig(near=-6)
    f.skirt(0.6, 24, 8.2, 3.9, .78, c('robe'), 'robe', d=1).limb((-4.2, 27.4, 1), (4.2, 27.0, 1), 2.5, 2.5, c('robe'), 'yoke')
    f.limb((0, 25, -3.6), (0, 2, -6.4), 1.5, 2.2, c('robe_d'), 'panel', deep=.6)
    for sx, g in ((-1, 'R'), (1, 'L')):
        f.limb((sx * 5.0, 26.4, 0), (sx * 8.6, 20.2, -3), 2.3, 3.0, c('robe'), 'arm' + g).limb((sx * 8.8, 19.8, -3.2), (sx * 9.4, 14.6, -4), 3.0, 1.6, c('robe_d'), 'cuff' + g, lift=1.1).limb((sx * 9.2, 20.4, -5.4), (sx * 10.6, 23.2, -6.4), 1.3, .9, c('pale'), 'hand' + g)
        for q in (-1.2, .2, 1.6): f.limb((sx * 10.6 + q * .6, 23, -6.4), (sx * 11 + q, 26, -6.6), .6, .4, c('pale'), 'hand' + g)
    f.ball((0, 31.4, -.2), (4.5, 5.0, 4.6), c('robe'), 'hood', lift=1.15).limb((.2, 34.4, .8), (1.6, 41.4, 3), 3.3, .5, c('robe'), 'hood', lift=1.08).ball((-.1, 30.4, -3.4), (2.9, 3.6, 2.0), c('dark'), 'void')
    for x, z in ((-2.6, 25.2), (0, 24.2), (2.4, 25.2)): f.ball((x, z, -4.6), (1.2, 1.2, .9), c('bone'), 'beads')
    return f


ALL = [('orc', orc, 1), ('orc_brute', orc_brute, 2), ('orc_shaman', orc_shaman, 2), ('skeleton', skeleton, 2), ('cave_spider', cave_spider, 2), ('fire_beetle', fire_beetle, 2), ('slime', slime, 2),
       ('orc_skirmisher', orc_skirmisher, 3), ('web_spider', web_spider, 3), ('large_slime', large_slime, 3), ('troll', troll, 4), ('necromancer', necromancer, 5)]
# A second look for the same monster, picked by Rafe. An ordinary orc is one or the other at random, looks only
ALTERNATES = {'orc': orc_capped}
# Not used: what the picks were made from
TRIED = {'orc_shaman_beard': orc_shaman_beard, 'orc_shaman_braids': orc_shaman_braids, 'troll_regrown': troll_regrown}
