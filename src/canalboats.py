"""Grand Canal traffic. Positions are local, +X forward, water at y=0."""
from math import sin,cos,pi
from watercity import beam,box,bulb,q,tri,tint

__all__=('vessel','CREW')
CREW=(2,2,2,3)
_S=(-1,1)
_INK,_NIGHT,_TEAL=0x2c2928,0x30393e,0x40625f
_OAK,_TEA,_REED=0x69432d,0xa16e46,0xc99f67
_MILK,_RICE,_GOLD=0xf4e6c5,0xdbc599,0xeab858
_FACE,_RED,_CARMINE=0xd89c70,0xb4432b,0x80372b
_A=(4.23,2.957,4.032,3.741)
_B=(1.322,.667,1.173,1.087)
_Y=(.527,.298,.469,.421)


def _between(a,b,t):
    return tuple(u+t*(v-u) for u,v in zip(a,b))


def _oval(x,y,z,rows,n=8):
    """Anisotropic courses with a raked axis and a solid top and bottom."""
    for k,(dx,h,r,b,c) in enumerate(rows):
        ring=[(x+dx+r*cos(i*2*pi/n),y+h,z+b*sin(i*2*pi/n)) for i in range(n)]
        for i,p in enumerate(ring):
            if k:q(prev[i-1],ring[i-1],p,prev[i],c)
            else:tri((x+dx,y+h,z),ring[i-1],p,c)
            if k==len(rows)-1:tri((x+dx,y+h,z),p,ring[i-1],c)
        prev=ring


def _rail(j,t,d):
    bend=(max(0,abs(t)-.667)/.333)**2
    bow=(.401,.352,.523,.326)[j]
    pinch=(.581,.926,.712,.476)[j]+(.131,.044,.134,.138)[j]*t
    return _A[j]*t,_Y[j]+bend*bow*(1+.226*t),d*_B[j]*(1-pinch*abs(t)**(3 if j==1 else 4))


def _hull(j):
    """Raked stem and square stern on the large carriers, fine ends on the skiff."""
    plank=(0x805134,0x40332c,0x904334,0x704833)[j]
    stripe=(_CARMINE,_REED,_GOLD,_TEAL)[j]
    def frame(t,d):
        x,y,z=_rail(j,t,d)
        return [(x,y,z),(x*.998,y-.073,z*.985),(x*.995,y-.125,z*.969),
                (x*.967,.045+.119*t**6,z*.881),(x*.906,-.258+.166*t**4,z*.651)]
    for i in range(19):
        t=i/9-1
        a,b=frame(t,-1),frame(t,1)
        if i:
            q(A[0],B[0],b[0],a[0],tint(0xbd8f5f if j!=1 else 0x885d3e,.946+.053*(i%2)))
            q(A[-1],a[-1],b[-1],B[-1],_INK)
            for before,after in ((A,a),(B,b)):
                for k,c in enumerate((_INK,stripe,plank,tint(plank,.673))):
                    q(before[k],after[k],after[k+1],before[k+1],tint(c,1-.035*(i%2)))
                beam(before[0],after[0],.043 if j==1 else .058,_CARMINE if j==2 else _INK)
                beam(before[3],after[3],.028,_INK,n=3)
            if abs(t)<.72:beam(a[0],b[0],.009,_OAK,n=3)
        if i in (0,18):
            for k in range(4):
                q(a[k],b[k],b[k+1],a[k+1],(_INK,stripe,plank,_OAK)[k])
            beam(a[0],b[0],.055,_OAK)
            x,y,z=a[0]
            if j==1:
                beam((.967*x,y-.164,0),(1.039*x,y+.156,0),.075,_INK,.044,6)
            else:
                for d in _S:
                    peak=(x+t*.144,y+.23,z*d)
                    beam((.986*x,y-.139,z*d),peak,.077,plank,.049,5)
                    bulb(*peak,.058,.06,_GOLD if j==2 else _OAK,5)
        A,B=a,b
    if j==1:return
    for d in _S:
        # Low running rails keep the aft sculling station clear.
        for k in range(11):
            t=-.524+.142*k
            if j==3 and 3<=k<7:continue
            x,y,z=_rail(j,t,d)
            post=(x,y+.266,z)
            beam((x,y-.024,z),post,.04,plank)
            if k and not (j==3 and k==7):
                beam(prev,post,.037,stripe if j==2 else _OAK)
            prev=post
    # Hung rudder with a lifting eye and long, offset tiller.
    a=_A[j]; h=_Y[j]+.671
    beam((-a-.074,-.269,0),(-a+.116,h,0),.074,_INK,n=5)
    q((-a-.074,-.241,0),(-a+.013,.412,0),(-a-.205,.349,0),(-a-.22,-.147,0),plank)
    beam((-a+.102,h-.079,0),(-a+1.177,h-.146,-.454),.056,_TEA,.037,5)
    bulb(-a+.116,h,0,.078,.091,_GOLD if j==2 else _OAK,5)


def _flag(x,y,z,r,c):
    """Gold-edged pennon with scissored lower tail."""
    def p(t,s):
        return (x-r*t,y+r*(.307*s+.086*sin(2*pi*t)-.126*t),z+.153*r*sin(1.53*pi*t))
    for i in range(8):
        a,b=i/8,(i+1)/8
        q(p(a,0),p(b,0),p(b,.87),p(a,.87),tint(c,.951+.049*(i%2)))
        q(p(a,.87),p(b,.87),p(b,1),p(a,1),_GOLD)
    for d in (0,1):tri(p(1,.49),p(1,d),p(1.396,d+.248*(2*d-1)),c)


def _lamp(x,y,z,h=.479):
    """Paper lantern suspended from the given beam."""
    beam((x,y,z),(x,y-h,z),.012,_INK,n=3)
    y-=h
    bulb(x,y,z,.144,.207,0xe4673c,8,12)
    for d in _S:
        beam((x,y+.14*d,z),(x,y+.179*d,z),.1,_GOLD,n=6)
    beam((x,y-.158,z),(x,y-.317,z),.031,_RED,.014,4)


def _oar(p,q0):
    def at(t):return _between(p,q0,t)
    beam(at(-.041),at(.93),.031,_TEA,.042,5)
    beam(at(.628),at(.658),.046,_RED,n=5)
    beam(at(.7),q0,.046,_OAK,.051,5)
    for d in _S:
        def edge(t,r):
            u,v,w=at(t)
            return u+r*d,v,w
        tri(at(.68),edge(.754,.099),at(.754),_TEA)
        q(at(.754),edge(.754,.099),edge(.967,.139),at(.967),_OAK if d==1 else _TEA)
        q(at(.967),edge(.967,.139),edge(1,.111),q0,_INK)
    return at


def _head(x,y,z,role):
    face=0xe9b990 if role in ('fan','flute') else _FACE
    _oval(x,y,z,[(.028,-.118,.07,.071,face),(.019,-.049,.133,.122,face),
            (.008,.051,.152,.133,tint(face,1.055)),(-.021,.114,.144,.133,_INK),
            (-.039,.156,.096,.091,_INK)])
    for d in _S:
        beam((x+.139,y+.009,z+.041*d),(x+.115,y+.019,z+.088*d),.009,_INK,n=3)
        bulb(x-.014,y-.016,z+.122*d,.025,.038,face,4)
    beam((x+.139,y+.01,z),(x+.169,y-.022,z),.012,face,.019,4)
    beam((x+.126,y-.061,z-.036),(x+.126,y-.063,z+.036),.009,_CARMINE,n=3)
    if role=='foot':
        # The turned-up brim of a Shaoxing felt hat.
        _oval(x,y,z,[(0,.072,.146,.148,_INK),(0,.084,.244,.23,_INK),
              (0,.149,.252,.241,0x414343),(0,.127,.174,.162,_INK),
              (-.024,.233,.141,.136,_NIGHT),(-.024,.255,.091,.093,_INK)],10)
        beam((x+.115,y-.087,z),(x+.168,y-.199,z),.047,_NIGHT,.01,5)
    elif role in ('scull','pole'):
        for i in range(13):
            u=i*pi/6
            a=(x+.321*cos(u),y+.091+.026*cos(2*u),z+.329*sin(u))
            b=(x+.133*cos(u),y+.198,z+.138*sin(u))
            if i:
                q(A,a,b,B,_REED if i%3 else _TEA)
                tri(B,b,(x-.015,y+.254,z),0xb68951)
                beam(A,a,.013,_OAK,n=3)
            A,B=a,b
    elif role in ('flute','fan'):
        bulb(x-.109,y+.145,z,.111,.116,_INK,6)
        beam((x-.153,y+.163,z-.189),(x-.093,y+.207,z+.194),.013,_GOLD,n=4)
        for d in _S:bulb(x-.078,y+.161,z+.109+d*.031,.044,.041,_RED,5)
    else:
        _oval(x,y,z,[(0,.048,.156,.139,_INK),(-.01,.122,.164,.15,_TEAL),
              (-.047,.172,.111,.092,_NIGHT)])
        beam((x-.124,y+.076,z),(x-.283,y-.045,z+.081),.045,_TEAL,.017,4)


def _fan(x,y,z):
    """Lacquer ribs and folded paper around a brass pivot."""
    def tip(i,r):
        a=(i/5-1)*1.071
        return x+.054*r+.031*(i%2),y+r*cos(a),z+r*sin(a)
    for i in range(11):
        a,b=tip(i,.122),tip(i,.369)
        if i:q(A,B,b,a,_MILK if i%2 else _RICE)
        beam((x,y,z),b,.009,_TEA,n=3)
        A,B=a,b
    bulb(x,y,z,.03,.028,_GOLD,4)


def _actor(x,y,z,role,target=None):
    """Pose around actual prop contact points. Positions start on deck."""
    coat=dict(scull=0x576965,foot=0x34505b,fan=0xc65a44,flute=0x98b3a2,
              grain=0x9e6741,winch=0x686251,pole=0xd1b583)[role]
    seat=role in ('foot','fan','grain')
    k=-.286 if seat else 0
    lean=dict(scull=.103,foot=-.098,fan=.006,flute=.032,grain=.123,winch=-.068,pole=.092)[role]
    def p(u,v,w):return x+u,y+v+k,z+w
    if seat:box(x-.036,y,z,.356,.227,.409,_OAK)
    rich=role in ('fan','flute')
    for d in _S:
        knee=p(.312 if seat else .048+d*.157,.62 if seat else .321,.122*d)
        if role=='foot' and d==1:
            heel=p(.552,.548,.232)
            foot=(heel[0]+.042,heel[1]+.021,heel[2])
        else:
            heel=(x+(.374 if seat else d*.224),y+.067,z+d*.141)
            foot=(heel[0]+.049,y+.056,heel[2])
        beam(p(0,.582,.089*d),knee,.106,_NIGHT,.092,5)
        beam(knee,heel,.086,_NIGHT,.055,5)
        bulb(*foot,.114,.058,_INK,5,rz=.586)
    bottom=.106 if role=='flute' else .469
    _oval(x,y+k,z,[(0,bottom,.194,.212,_INK),(0,bottom+.051,.195,.211,tint(coat,.79)),
        (0,.672,.122,.156,coat),(.012,.737,.123,.16,_CARMINE if not rich else _GOLD),
        (lean,.954,.149,.198,coat),(lean,1.036,.093,.119,coat),(lean,1.104,.07,.078,_FACE)])
    for d in _S:
        beam(p(lean+.085,1.042,.092*d),p(lean+.16,.958,0),.018,_MILK,n=3)
    beam(p(lean+.16,.958,0),p(.097,.747,-.121),.016,_MILK,.009,4)
    _head(*p(lean+.037,1.168,0),role)
    if role=='scull':
        shaft=_oar(p(.423,1.173,.037),(x+.072,-.174,1.586))
        hands=[shaft(0),shaft(.227)]
    elif role=='foot':
        # A short shoe loop turns the sweep. The other oar is hand-steered.
        shaft=_oar(p(.587,.531,.231),(x+.442,-.112,1.493))
        for i in (-1,1):beam(shaft(.049),p(.607+i*.066,.619,.218),.015,_REED,n=3)
        guide=_oar(p(.176,.793,-.181),(x-1.102,-.134,-1.456))
        hands=[guide(.045),p(.219,.647,.136)]
        glass=hands[1]
        _oval(*glass,[(0,-.057,.061,.06,_MILK),(0,.082,.074,.073,_MILK),
                     (0,.093,.079,.078,_TEAL),(0,.097,.064,.064,_TEA)])
    elif role=='fan':
        hands=[p(.294,.827,-.116),p(.342,.722,.123)]
        _fan(*hands[0])
    elif role=='flute':
        a,b=p(.141,1.12,-.183),p(.503,1.029,.984)
        beam(a,b,.026,_REED,n=6)
        for t in (.012,.731,.887,.957):
            beam(_between(a,b,t),_between(a,b,t+.029),.031,_CARMINE,n=5)
        beam(b,(b[0],b[1]-.176,b[2]),.016,_RED,.028,4)
        hands=[_between(a,b,t) for t in (.229,.48)]
    elif role=='pole':
        a,b=p(.239,1.968,-.034),(x+.829,-.129,-1.475)
        beam(a,b,.032,_OAK,n=6)
        hands=[_between(a,b,t) for t in (.466,.276)]
    elif role=='grain':
        hands=[p(.384,.653,d*.164) for d in _S]
        _sack(x+.421,y+.293,z,.648,_RICE)
    else:hands=target
    for d,hand in zip(_S,hands):
        elbow=p(lean+.044,.768,.293*d)
        if role=='scull' and d<0:elbow=p(lean+.091,1.089,-.273)
        if role=='pole':elbow=p(.17,1.244,-.069) if d>0 else p(.203,.773,-.328)
        if role=='winch':elbow=p(.062,.835,.236*d)
        if role=='flute':elbow=p(.103,.822,.241*d)
        cuff=_between(elbow,hand,.79 if rich else .619)
        beam(p(lean,.97,.157*d),elbow,.085,coat,.101 if rich else .081,5)
        beam(elbow,cuff,.094,coat,.13 if rich else .077,5)
        beam(_between(elbow,hand,.544 if not rich else .697),cuff,.083 if not rich else .134,
             _MILK if rich else tint(coat,.7),n=5)
        beam(cuff,hand,.058,_FACE,.042,5)
        bulb(*hand,.056,.069,_FACE,5)


def _sack(x,y,z,s,c):
    """Pinched corners and a wax tally on a tied rice sack."""
    rows=[(0,h*s,a*s,b*s,col) for h,a,b,col in (
         (.0,.304,.199,tint(c,.72)),(.137,.374,.244,c),
         (.277,.366,.242,tint(c,.95)),(.358,.283,.189,c))]
    _oval(x,y,z,rows)
    for d in _S:
        for sign in _S:
            tri((x+.285*d*s,y+.343*s,z+.081*sign*s),
                (x+.169*d*s,y+.343*s,z+.167*sign*s),
                (x+.348*d*s,y+.404*s,z+.219*sign*s),tint(c,.8))
        u=x+.132*d*s
        q((u-.02*s,y+.36*s,z-.176*s),(u+.02*s,y+.36*s,z-.176*s),
          (u+.02*s,y+.36*s,z+.176*s),(u-.02*s,y+.36*s,z+.176*s),_TEA)
    box(x,y+.354*s,z,.118*s,.01*s,.103*s,_RED)


def _coil(x,y,z):
    for i in range(34):
        r=.066+i*.0051
        u=i*pi/5
        p=(x+r*cos(u),y+.023,z+r*sin(u))
        if i:beam(last,p,.023,_TEA,n=3)
        last=p
    post=(x+.261,y+.083,z+.192)
    beam(last,post,.024,_TEA,n=3)
    beam((post[0],y,post[2]),(post[0],y+.236,post[2]),.069,_INK,n=5)
    beam((post[0]-.101,y+.197,post[2]),(post[0]+.101,y+.197,post[2]),.042,_OAK)


def _hold(y):
    # Reveal the starboard side of a half-open hatch and a shifting pile of rice.
    box(-.201,y,0,3.713,.146,1.81,_NIGHT)
    for d in _S:
        box(-.201,y,.926*d,3.83,.369,.094,_OAK)
        box(-.201,y+.354,.926*d,3.86,.049,.132,_REED)
        for i in range(7):box(-1.928+i*.574,y,.989*d,.077,.376,.077,_INK)
        box(-.201+d*1.858,y,0,.069,.364,1.812,_OAK)
    for i in range(3):
        for d in (-1,0,1):
            _sack(-.288+i*.758,y+.148,d*.553,1.,(_RICE,0xcda168,_MILK)[(i+2*d)%3])
    for d in _S:_sack(.835,y+.507,d*.298,1.,_RICE)
    for i in range(9):
        x=-2.024+i*.147
        box(x,y+.405,0,.143,.087,1.988,0x926343 if i%3 else 0xaf8053)
    for d in _S:
        box(-1.441,y+.494,d*.634,1.381,.052,.082,_INK)
    # Low folded tarp over the aft hatch, tied into the coaming.
    for i in range(6):
        u,v=i/6,(i+1)/6
        def p(t,a):
            return -1.416+.575*a,y+.543+.342*sin(pi*t)**.667,.85*cos(pi*t)
        q(p(u,-1),p(u,1),p(v,1),p(v,-1),tint(_TEAL,.912+.088*(i%2)))
        for d in (-1,0,1):
            beam(p(u,d),p(v,d),.02,_RICE,n=3)
            if d:tri(p(u,d),p(v,d),(-1.416+.575*d,y+.511,0),_NIGHT)
    for d in _S:
        for a in (-1,0,1):
            x=-1.416+.575*a
            beam((x,y+.546,d*.85),(x,y+.281,d*.992),.024,_RICE,n=3)


def _sail(y):
    """A tan, battened sail drawing over a loose foot and a sharply pitched yard."""
    mast=-.72
    beam((mast,y,0),(mast,5.661,0),.084,_OAK,.043,7)
    bulb(mast,5.675,0,.066,.081,_GOLD,5)
    _flag(mast,5.179,0,1.308,_RED)
    def p(t,u):
        h=1.873+2.583*t+u*(.147+.427*t)
        belly=sin(pi*t)
        return (mast+.239-.269*t+u*(1.649-.492*t+.252*belly),
                h-.157*(1-u*u)+.081*belly,
                .264*u+.165+(.334*belly+.122)*(1-u*u)+.066*sin(8*pi*t)**2)
    for i in range(9):
        t=i/8
        for k in range(6):
            u,v=k/3-1,(k+1)/3-1
            if i<8:
                mid=t+.0625
                c=tint(0xe5c694 if i not in (0,7) else 0xcda36e,
                       1.-.041*(k%2)-.027*(i%2))
                if i in (2,3) and k==1:c=0xeddbad
                q(p(t,u),p(t,v),p(mid,v),p(mid,u),c)
                q(p(mid,u),p(mid,v),p(t+.125,v),p(t+.125,u),tint(c,.951))
            beam(p(t,u),p(t,v),.035 if i in (0,8) else .022,_OAK,n=3)
        if i:
            for d in _S:beam(p(t-.125,d),p(t,d),.024,_TEA,n=3)
        center=p(t,0)
        beam(center,(mast,center[1],0),.021,_INK,n=3)
    for d in _S:
        anchor=_rail(0,d*.743,d)
        beam((mast,5.197,0),anchor,.015,_OAK,n=3)
        beam(p(1,d),(mast,5.123,0),.018,_INK,n=3)
        beam(p(0,d),anchor,.018,_OAK,n=3)
        for t in (.261,.512,.758):
            beam(p(t,d),anchor,.012,_TEA,n=3)
    # A vermilion cash motif. Project the dye through the same triangle
    # split as the sail so it follows the folds between bamboo battens.
    def mark(u,v,s):
        t=.5+v
        i,j=int(16*t),int(3*(u+1))
        a,b=16*t-i,3*(u+1)-j
        p0=p(i/16,j/3-1)
        p1=p((i+1)/16,(j+1)/3-1)
        p2=p((i+(a>b))/16,(j+(b>=a))/3-1)
        x,h,z=(l*(1-max(a,b))+m*min(a,b)+n*abs(a-b) for l,m,n in zip(p0,p1,p2))
        return x,h,z+.018*s
    for s in _S:
        for i in range(49):
            a=pi*i/24
            u=.267*cos(a);v=.167*sin(a)
            k=.32/max(abs(cos(a)),abs(sin(a)))
            b=mark(u,v,s)
            c=mark(.761*u,.761*v,s)
            f=mark(k*u,k*v,s)
            if i:q(B,b,c,C,_CARMINE)
            if i:beam(F,f,.022,_CARMINE,n=3)
            B,C,F=b,c,f


def _grain():
    y=_Y[0]
    _hold(y)
    _sail(y)
    _actor(-2.553,y,.842,'scull')
    _actor(1.951,y,-.394,'grain')
    _coil(2.244,y,.461)
    x,z=-2.216,-.846
    beam((x,y,z),(x,2.377,z),.041,_OAK,.022,5)
    beam((x-.426,2.311,z),(x+.172,2.311,z),.031,_INK)
    _lamp(x-.346,2.311,z)
    _flag(x,1.987,z,.786,_TEAL)


def _awning(x0,x1,y,r,h,window):
    """Split-bamboo hoops covered with blackened matting and shell panes."""
    def p(x,i):
        a=i*pi/14
        return (x,y+h*sin(a)**.813,r*cos(a))
    for i in range(14):
        # A pale shell light let into each side of the blue-black hood.
        for k in range(5):
            a=x0+(x1-x0)*k/5
            b=x0+(x1-x0)*(k+1)/5
            shell=window and i in (1,2,3,10,11,12) and k in (1,2,3)
            c=0xdece9f if shell else tint(_NIGHT,1.-.078*((i+k)%3))
            q(p(a,i),p(a,i+1),p(b,i+1),p(b,i),c,11 if shell else 0)
            if shell:
                beam(p(a,i),p(b,i),.016,_OAK,n=3)
                if i in (3,12):beam(p(a,i+1),p(b,i+1),.018,_OAK,n=3)
                beam(p(a,i),p(a,i+1),.021,_OAK,n=3)
                if k==3:beam(p(b,i),p(b,i+1),.021,_OAK,n=3)
        for x in (x0,x1):
            beam(p(x,i),p(x,i+1),.029,_TEA,n=3)
        if not window:
            x=(x0+x1)/2
            beam(p(x,i),p(x,i+1),.024,_INK,n=3)
    for d in _S:beam((x0,y,d*r),(x1,y,d*r),.044,_INK,n=5)


def _wupeng():
    y=_Y[1]
    for i,(a,b,r,h) in enumerate(((-1.039,-.458,.575,.989),(-.459,.414,.609,1.046),
                                     (.416,.984,.578,.963))):
        _awning(a,b,y+.037,r,h,i==1)
    for d in _S:
        beam((-1.098,y+.071,d*.584),(1.023,y+.071,d*.584),.03,_TEA,n=4)
        # A red silk knot at each lip of the sliding canopy.
        for x in (-1.043,.987):
            bulb(x,y+.617,d*.509,.047,.062,_RED,5)
            beam((x,y+.605,d*.509),(x-.039,y+.413,d*.561),.021,_RED,.008,4)
    _actor(-1.788,y,0,'foot')
    _actor(1.269,y,.024,'fan')
    # A porcelain wine bottle, glazed band and stopper beside a square stool.
    x,z=1.889,-.289
    box(x,y,z,.291,.136,.266,_OAK)
    _oval(x,y+.136,z,[(0,0,.062,.061,_TEAL),(0,.105,.104,.1,_MILK),
        (0,.189,.089,.085,_TEAL),(0,.232,.039,.04,_MILK),
        (0,.295,.041,.041,_MILK),(0,.33,.051,.05,_RED)])
    beam((1.914,y,.307),(1.914,1.524,.307),.029,_INK,n=5)
    beam((1.837,1.506,.307),(2.24,1.506,.307),.022,_OAK)
    _lamp(2.173,1.506,.307,.419)


def _roof():
    """Glazed ridge, swept hips, pale soffit and four flared corner rafters."""
    def p(u,v,d):
        return ((2.047-.634*v)*u,
                2.027+.619*(.398*v+.602*v*v)+.243*abs(u)**4*(1-v)**2,
                d*1.181*(1-v))
    for d in _S:
        for i in range(12):
            a,b=i/6-1,(i+1)/6-1
            for k in range(4):
                u,v=k/4,(k+1)/4
                q(p(a,u,d),p(a,v,d),p(b,v,d),p(b,u,d),
                  tint(0x355553,.911+.089*(i%2)+.057*k))
                if i%2==0:beam(p(a,u,d),p(a,v,d),.018,0x59736a,n=3)
            low,high=p(a,0,d),p(b,0,d)
            beam(low,high,.051,_CARMINE,n=4)
            beam((low[0],low[1]-.054,low[2]),(high[0],high[1]-.054,high[2]),.024,_GOLD,n=3)
            q(low,high,(high[0]*.81,1.961,d*.825),(low[0]*.81,1.961,d*.825),_OAK)
        for k in range(4):
            a,b=k/4,(k+1)/4
            if k==3:tri(p(d,a,-1),p(d,a,1),p(d,b,1),_TEAL)
            else:q(p(d,a,-1),p(d,a,1),p(d,b,1),p(d,b,-1),_TEAL)
            for s in _S:beam(p(d,a,s),p(d,b,s),.041,_NIGHT,n=4)
        # Underside of the hip. Painted brackets rise from the lintel.
        q(p(d,0,-1),p(d,0,1),(d*1.659,1.961,.825),(d*1.659,1.961,-.825),_RED)
        beam(p(d,0,-1),p(d,0,1),.047,_CARMINE,n=5)
        for k in (-2,-1,0,1,2):
            beam((d*1.677,1.957,k*.333),(d*2.028,2.242,k*.407),.032,_GOLD,n=4)
        for s in _S:
            tip=(2.169*d,2.429,1.214*s)
            beam(p(d,0,s),tip,.069,_CARMINE,.027,5)
            bulb(*tip,.037,.046,_GOLD,4)
            beam((1.574*d,1.709,.804*s),p(d,0,s),.043,_CARMINE)
            _lamp(1.841*d,2.112,.96*s,.512)
        x,y,z=p(d,1,1)
        fin=(x+.178*d,y+.219,0)
        beam((x-.097*d,y,0),fin,.093,_NIGHT,.039,5)
        beam(fin,(x+.105*d,y+.261,0),.042,_GOLD,.023,5)
    beam(p(-1,1,1),p(1,1,1),.077,_NIGHT,n=6)
    beam((-1.433,2.697,0),(1.433,2.697,0),.032,_GOLD,n=5)


def _salon():
    """A moon opening on each broadside, lattice side lights, sliding end doors."""
    y=_Y[2]
    box(0,y,0,3.48,.119,1.897,_CARMINE)
    box(0,1.855,0,3.48,.135,1.946,_CARMINE)
    for d in _S:
        z=.832*d
        box(0,y+.117,z,3.331,.323,.097,_RED)
        box(0,y+.417,z,3.394,.057,.146,_GOLD)
        q((-1.656,.891,z),(1.656,.891,z),(1.656,1.866,z),(-1.656,1.866,z),_RICE,11)
        for k in range(-3,4):
            u=.436*k
            w=.925*d
            for e in _S:
                v=(u+e*.118,.743,w)
                beam((u,.827,w),v,.012,_GOLD,n=3)
                beam(v,(u,.657,w),.012,_GOLD,n=3)
            bulb(u,.743,w,.043,.042,_TEAL,5)
        for s in _S:
            x=1.644*s
            beam((x,y+.085,z),(x,1.954,z),.086,_CARMINE,n=6)
            beam((s*.584,.863,z),(s*.584,1.921,z),.062,_RED,n=4)
            box(1.107*s,.643,z+.063*d,.851,.179,.021,_CARMINE)
            for i in range(5):
                t=s*(.693+.202*i)
                beam((t,.936,.867*d),(t,1.895,.867*d),.024,_CARMINE,n=3)
            for h in (1.095,1.696):
                beam((s*.58,h,.867*d),(s*1.648,h,.867*d),.026,_CARMINE,n=4)
            for k in (0,1):
                u=s*(.878+.417*k)
                for r in _S:
                    a=(u+.182*r,1.399,.888*d)
                    beam((u,1.095,.888*d),a,.018,_RED,n=3)
                    beam(a,(u,1.696,.888*d),.018,_RED,n=3)
        # Back the round window with warm paper. A dark lacquer frame
        # and a fine gilt fillet keep the circle readable from a distance.
        for i in range(17):
            a=i*pi/8
            p=(.452*cos(a),1.387+.452*sin(a),.881*d)
            u=(.398*cos(a),1.387+.398*sin(a),.893*d)
            if i:
                tri(U,u,(0,1.387,.893*d),_MILK,11)
                q(P,p,u,U,_CARMINE)
                beam(P,p,.017,_GOLD,n=3)
            P,U=p,u
        for k in (-1,0,1):
            h=.392 if not k else .331
            beam((k*.207,1.387-h,.901*d),(k*.207,1.387+h,.901*d),.021,_TEAL,n=3)
        beam((-.416,1.387,.902*d),(.416,1.387,.902*d),.021,_TEAL,n=3)
        x=d*1.642
        q((x,.58,-.789),(x,.58,.789),(x,1.861,.789),(x,1.861,-.789),_CARMINE)
        for s in _S:
            box(x+d*.019,.662,s*.244,.058,1.173,.469,_OAK)
            box(x+d*.051,1.091,s*.244,.027,.669,.368,_RICE,11)
            beam((x+d*.084,1.091,s*.244),(x+d*.084,1.761,s*.244),.024,_CARMINE)
            bulb(x+d*.091,1.008,s*.085,.034,.034,_GOLD,4)
    _roof()


def _pleasure():
    _salon()
    _actor(-2.543,_Y[2],.748,'scull')
    _actor(2.346,_Y[2],-.219,'flute')


def _boxload(x,y,z,h,shade):
    """Corner boards, latched lid, bindings and a small paper docket."""
    box(x,y,z,.713,h,.649,shade)
    box(x,y+h-.047,z,.731,.052,.661,tint(shade,1.114))
    for d in _S:
        box(x+d*.241,y+.002,z,.052,h+.023,.679,_OAK)
        box(x,y+h*.352,z+d*.329,.156,.142,.016,_MILK)
        box(x,y+h*.414,z+d*.339,.074,.048,.008,_RED)


def _pulley(x,y,z,r):
    """Wooden sheave between two iron straps."""
    beam((x,y,z-.096),(x,y,z+.096),r,_TEA,n=10)
    for d in _S:
        for i in range(11):
            t=i*pi/5
            a=x+r*cos(t),y+r*sin(t),z+.096*d
            if i:tri(b,a,(x,y,z+.096*d),_OAK if i%2 else _TEA)
            b=a
        bulb(x,y,z+.103*d,r*.35,r*.35,_INK,5)
        beam((x,y,z+.101*d),(x,y+.243,z+.101*d),.024,_INK,n=4)


def _derrick():
    y=_Y[3]
    # Pair of braced bipods, with a flying jib above the open side.
    for d in _S:
        a=(.219,y,d*.91)
        b=(.324,3.271,d*.178)
        beam(a,b,.088,_OAK,.059,6)
        beam((-.606,y,d*.901),_between(a,b,.473),.061,_TEA,n=5)
        beam(_between(a,b,.883),(-2.085,y,d*.902),.021,_TEA,n=3)
        for t in (.213,.556,.816,.92):
            beam(_between(a,b,t),_between(a,b,t+.031),.088 if t<.5 else .076,_INK,n=5)
    beam((.324,3.233,-.361),(.324,3.233,.361),.069,_INK,n=5)
    beam((.215,y,-.189),(1.543,2.815,.427),.091,_TEA,.063,6)
    beam((.326,3.311,0),(1.48,2.762,.411),.029,_OAK,n=4)
    beam((.318,3.226,0),(.318,3.942,0),.038,_INK,.024,4)
    _flag(.318,3.566,0,.971,_RED)
    _pulley(.314,3.007,0,.157)
    _pulley(1.484,2.538,.412,.128)
    beam((1.484,2.767,.258),(1.484,2.767,.566),.046,_OAK,n=5)
    beam((.314,3.146,0),(1.517,2.661,.411),.027,_REED,n=4)
    beam((1.592,2.564,.41),(1.592,1.911,.41),.027,_REED,n=4)
    beam((.171,3.042,0),(-.753,1.131,0),.029,_REED,n=4)
    _boxload(1.592,.976,.41,.545,0xb27544)
    bulb(1.592,1.931,.41,.068,.079,_INK,5)
    for d in _S:
        for s in _S:
            a=1.592+d*.236,1.556,.41+s*.352
            beam((1.592,1.911,.41),a,.018,_RICE,n=3)
            beam(a,(a[0],.958,a[2]),.02,_RICE,n=3)
        beam((1.592+d*.236,.958,.058),(1.592+d*.236,.958,.762),.021,_RICE,n=3)
    # Windlass, reeled rope and an offset crank held in both hands.
    x=-.758
    for d in _S:
        box(x,y,.379*d,.144,.603,.123,_OAK)
        beam((x,1.024,.247*d),(x,1.024,.345*d),.161,_INK,n=8)
    beam((x,1.024,-.47),(x,1.024,.47),.084,_OAK,n=7)
    for i in range(9):
        beam((x,1.024,-.247+i*.055),(x,1.024,-.195+i*.055),.129,_REED if i%2 else _TEA,n=7)
    for d in _S:
        beam((x,1.024,d*.464),(x-.166,1.219,d*.464),.041,_INK,n=4)
    beam((x-.166,1.219,-.464),(x-.166,1.219,.464),.034,_OAK,n=5)
    _actor(-1.312,y,0,'winch',[(x-.166,1.219,d*.132) for d in _S])


def _lighter():
    y=_Y[3]
    _derrick()
    _actor(-2.374,y,.763,'scull')
    _actor(2.159,y,-.547,'pole')
    for d in _S:
        _boxload(-1.894,y,d*.536,.479,_TEA if d==1 else _REED)
    _boxload(-1.894,y+.502,0,.44,_TEAL)
    # A hatch and a stack of long slats waiting to be loaded.
    for i in range(8):
        box(.411+i*.176,y,-.621,.169,.077,.642,_TEA if i%2 else _OAK)
    for i in range(4):
        box(.765,y+.079+i*.061,-.613,.889,.055,.317,tint(_REED,1-.059*i))
    for d in _S:box(.765+d*.267,y+.079,-.613,.041,.252,.348,_INK)
    _coil(-2.543,y,-.146)
    # Double timber skids and droppers along the side of the hoisting bay.
    for d in _S:
        for i in (-1,0,1,2):
            x=.456*i
            beam((x,y+.047,d*.902),(x,y+.047,d*1.182),.063,_OAK,n=4)
            beam((x,y+.047,d*1.177),(x,.165,d*1.184),.025,_TEA,n=3)
            bulb(x,.193,d*1.174,.089,.161,_REED,6)
            beam((x,.139,d*1.174),(x,.198,d*1.174),.094,_OAK,n=6)
        beam((-.593,y+.099,d*1.143),(1.073,y+.099,d*1.143),.052,_INK,n=5)


def vessel(j):
    """Append a tribute grain junk, foot-rowed skiff, pleasure barge or lighter."""
    j=int(j)%4
    _hull(j)
    (_grain,_wupeng,_pleasure,_lighter)[j]()
