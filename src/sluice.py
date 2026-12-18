"""A miniature double lock inspired by the Qingjiangpu reach of the Grand Canal.

Boats travel on local Z. The two pairs of gates are folded against the
chamber walls. Everything is built in the frame provided by watercity.
"""
from math import pi, sin, cos
from watercity import tri, q, box, beam, bulb, tint

__all__ = ('lock',)
_S = (-1,1)
_INK, _IRON, _BRASS = 0x262825, 0x3b3931, 0xc49955
_TIMBER, _ELM, _TEAK = 0x52382c, 0x956445, 0x765039
_RED, _PAINT, _PAPER = 0x894031, 0xad4d33, 0xe8d9b7
_TILE, _RIDGE, _JADE = 0x464c4b, 0x313b3c, 0x49736a
_CAP, _JOINT, _ASH, _GRANITE = 0xbfb195, 0x685f52, 0x8e8779, 0xa99e89
_CORD = 0xc09965
_DECK = 1.52


def _turn(x,y,z,profile,n=8,upright=False):
    """Lathed stone, bronze or wood. Each profile station is (offset,radius,colour)."""
    def p(a,h,r):
        u,v=r*cos(a),r*sin(a)
        return (x+u,y+h,z-v) if upright else (x+u,y+v,z+h)
    for i in range(n):
        a,b=2*pi*i/n,2*pi*(i+1)/n
        for (h,r,c),(j,l,_) in zip(profile,profile[1:]):
            q(p(a,h,r),p(b,h,r),p(b,j,l),p(a,j,l),tint(c,.97+.061*cos(i*2.49)))
        for k in (0,-1):
            h,r,c=profile[k]
            tri(p(a,h,0),p(a if k else b,h,r),p(b if k else a,h,r),c)


def _course(s,d,a,b,h,k,r,t,col,end):
    """Two successive cross sections on the flared masonry quay."""
    def cross(sec,level):
        z,inner,outer,top=sec
        return ((s*(inner-r),top+level,d*z),(s*(outer+t),top+level,d*z))
    A,B=cross(a,h)
    C,D=cross(b,h)
    E,F=cross(a,k)
    G,H=cross(b,k)
    q(A,C,D,B,col)
    q(E,F,H,G,tint(col,.69))
    q(A,E,G,C,tint(col,.88))
    q(B,D,H,F,tint(col,.77))
    if end:q(C,G,H,D,tint(col,.86))


def _landing(s,d):
    # Recess the stair at mid-chamber. Outward-curving wing walls meet the banks.
    path=[(0,5.62,8.15,1.52),(1.26,5.62,8.15,1.52),
          (1.26,3.96,8.15,1.52),(3.18,3.96,8.15,1.52),
          (5.1,3.96,8.15,1.52),(7.04,3.96,8.15,1.52),
          (7.04,3.49,8.15,1.52),(8.05,3.49,8.15,1.52),
          (8.94,3.62,8.13,1.49),(10.13,3.97,8.24,1.42),
          (11.48,4.53,8.41,1.25),(12.95,5.28,8.58,1.027),
          (14.49,5.91,8.73,.784)]
    for j,(a,b) in enumerate(zip(path,path[1:])):
        if a[0]!=b[0]:
            end=j==len(path)-2
            _course(s,d,a,b,-.157,-2.12,0,0,_ASH,end)
            _course(s,d,a,b,0,-.161,.068,.038,tint(_CAP,.986+.05*cos(2*j)),end)
        else:
            # Cut stone on the return faces of each recess.
            z,x,_,y=a
            box(s*(x+b[1])/2,-.54,d*z,abs(x-b[1]),y+.54,.047,_ASH)
            box(s*(x+b[1])/2,y-.16,d*z,abs(x-b[1])+.09,.16,.099,_CAP)
            continue

        def face(f,y,lip=0):
            z,x,_,top=[u+(v-u)*f for u,v in zip(a,b)]
            return s*(x-lip),top+y,d*z
        count=max(1,round((b[0]-a[0])/.68))
        for k in range(5):
            bottom=-.161-(k+1)*.378
            for i in range(count+k%2):
                l=max(0,(i-.5*(k%2))/count)
                u=min(1,(i+1-.5*(k%2))/count)
                col=tint((_GRANITE,_ASH,_GRANITE,_ASH,0x756e5c)[k],
                         .97+.092*cos(j*6.2+i*3.12+s*1.6+d*k))
                q(face(l,bottom,.013),face(l,bottom+.371,.013),
                  face(u,bottom+.371,.013),face(u,bottom,.013),col)
                q(face(l,bottom,.014),face(l,bottom+.371,.014),
                  face(l+.009,bottom+.371,.014),face(l+.009,bottom,.014),_JOINT)
        for i in range(1,count):
            p=face(i/count,.004,.067)
            q(p,face(i/count+.012,.004,.067),face(i/count+.012,.004,-.452),
              face(i/count,.004,-.452),_ASH)
    # Setts at the heel of the wing. The matching granite post takes the hinge.
    x=s*3.69
    box(x,-.49,7.42*d,.622,2.234,.887,_GRANITE)
    box(x,1.717,7.42*d,.755,.146,1.01,_CAP)
    box(x,1.863,7.42*d,.637,.113,.903,_ASH)
    box(x,1.976,7.42*d,.7,.082,.961,_CAP)
    # Recessed gauge with ochre and vermilion graduation marks.
    box(s*3.366,.033,7.42*d,.039,1.547,.263,_PAPER)
    for i in range(15):
        z=d*(7.42-.033*(i%5!=0))
        box(s*3.341,.084+i*.098,z,.017,.018,.203 if i%5==0 else .125,
            _PAINT if not i%5 else _INK)


def _steps(s):
    for i in range(9):
        y=(i+1)*_DECK/9
        box(s*(3.77+.221*i),-.373,0,.223,y+.373,2.48,tint(_GRANITE,1+.042*cos(3*i)))
        box(s*(3.715+.221*i),y-.051,0,.146,.052,2.483,_CAP)
    for d in _S:
        beam((3.659*s,.24,1.221*d),(5.706*s,1.69,1.221*d),.123,_CAP)
        for x,y in ((3.78,.185),(5.56,1.47)):
            box(s*x,y-.084,d*1.217,.173,.327,.175,_GRANITE)
            box(s*x,y+.24,d*1.217,.201,.062,.203,_CAP)


def _bollard(s,d,x,z,y):
    # Mushroom-shaped mooring stone, its narrow waist scored by many ropes.
    x*=s
    z*=d
    box(x,y-.027,z,.514,.097,.486,_GRANITE)
    _turn(x,y,z,[(.058,.204,_ASH),(.126,.183,_GRANITE),(.173,.128,_JOINT),
                 (.32,.119,_GRANITE),(.36,.201,_CAP),(.468,.197,_ASH),
                 (.523,.142,_CAP)],8,True)


def _leaf(s,d):
    # A fully open gate. The heel is at the masonry quoin, the mitre at z=3.28.
    x=3.57*s
    for i in range(14):
        z=d*(3.276+.259*(i+.5))
        box(x,-.52,z,.177,1.96,.256,tint(_TEAK,.98+.124*cos(i*3.63+d+s)))
    for h in (.159,.701,1.267):
        box(3.457*s,h,d*5.089,.087,.137,3.698,_TIMBER)
        box(3.405*s,h+.029,d*5.089,.036,.085,3.663,_IRON)
        for i in range(7):
            box(3.379*s,h+.042,d*(3.418+i*.557),.037,.05,.05,_BRASS)
    for i in range(3):
        z=3.344+i*1.156
        beam((3.457*s,.217,d*z),(3.457*s,1.31,d*(z+1.113)),.087,_ELM)
        box(3.409*s,-.372,d*z,.112,1.861,.12,_TIMBER)
    box(3.547*s,1.425,d*5.086,.326,.084,3.766,_ELM)
    box(3.554*s,1.509,d*5.086,.189,.016,3.766,_TIMBER)
    for z in (3.337,6.849):
        # Sacrificial fenders give the navigable opening its exact clear width.
        box(3.314*s,-.422,d*z,.228,1.968,.191,_TIMBER)
        for h in (.204,1.304):
            box(3.316*s,h,d*z,.23,.095,.209,_IRON)
    _turn(3.592*s,0,6.878*d,[(-.39,.127,_IRON),(1.504,.127,_BRASS),
          (1.562,.165,_IRON),(1.679,.112,_BRASS)],8,True)
    for y in (.119,1.196):
        box(s*3.546,y,7.024*d,.218,.14,.601,_IRON)
    # A lug for the hauling line on the top of the free end.
    box(3.571*s,1.517,3.475*d,.153,.248,.156,_IRON)


def _winch(s,d):
    """Oak cradle, grooved horizontal barrel, spoked hand wheel and hauling line."""
    x,z=4.827*s,4.326*d
    box(x,_DECK,z,1.57,.117,1.651,_TIMBER)
    y=2.407
    for v in _S:
        e=z+.554*v
        box(x,1.617,e,1.489,.141,.193,_ELM)
        for u in _S:
            beam((x+u*.579,1.728,e),(x+u*.067,y,e),.111,_TEAK)
        box(x,y-.188,e,.573,.121,.245,_TIMBER)
        box(x,y+.09,e,.571,.081,.245,_ELM)
        for u in _S:
            box(x+.189*u,y-.08,e,.076,.189,.212,_IRON)
    _turn(x,y,z,[(-.912,.089,_IRON),(-.361,.089,_BRASS),(-.345,.277,_TIMBER),
          (-.282,.277,_ELM),(-.257,.18,_TEAK),(.257,.18,_ELM),(.282,.277,_TIMBER),
          (.345,.277,_BRASS),(.361,.089,_IRON),(.912,.089,_BRASS)],10)
    for i in range(7):
        a=z-.239+i*.071
        beam((x,y,a),(x,y,a+.057),.193,_CORD,n=9)
    # Hand wheel on the outward face. Extended handles and iron-banded hub.
    e=z+.826*d
    for i in range(10):
        a=i*pi*.2
        b=(i+1)*pi*.2
        def p(r,angle):
            return x+r*cos(angle),y+r*sin(angle),e
        beam(p(.08,a),p(.735,a),.037,_ELM)
        beam(p(.584,a),p(.584,b),.071,_TEAK)
        beam(p(.643,a),p(.643,b),.024,_IRON)
        beam(p(.687,a),p(.762,a),.047,_TIMBER)
    _turn(x,y,e,[(-.104,.114,_TIMBER),(-.024,.157,_IRON),(.024,.157,_TIMBER),
                 (.104,.114,_BRASS)],8)
    lead=[(x-.194*s,y,z-.089*d),(4.23*s,1.858,3.749*d),
          (3.898*s,1.708,3.658*d),(3.565*s,1.69,3.474*d)]
    for a,b in zip(lead,lead[1:]):
        beam(a,b,.028,_CORD,n=5)


def _roof(x,z):
    # Hip roof with a raised ridge, bowed tile courses and four kicked-up corners.
    eaves=4.749
    n=11
    def point(axis,d,u,t):
        width=.363+.637*t
        if axis:
            v,w=u*t,width*d
            spring=.127*(1-t)+.362*t**1.8*u**4
        else:
            v,w=t*d,width*u
            spring=(.127*(1-t)+.362*t**1.8)*u**4
        return x+v*2.433,eaves+1.223*(1-t)**1.84+spring,z+w*2.572
    def lower(p,y):
        return p[0],p[1]+y,p[2]
    for axis in (0,1):
        for d in _S:
            def p(u,t):
                return point(axis,d,u,t)
            for i in range(n):
                u,v=i*2/n-1,(i+1)*2/n-1
                for j in range(4):
                    a,b=j*.25,(j+1)*.25
                    col=tint(_TILE,1.071-.052*j+.055*cos(3.48*i))
                    A,B,C,D=p(u,a),p(v,a),p(v,b),p(u,b)
                    if axis and not j:tri(A,C,D,col)
                    else:q(A,B,C,D,col)
                    if j:
                        mid=(u+v)/2
                        q(*[lower(r,.012) for r in (p(mid-.009,a),p(mid+.009,a),
                          p(mid+.009,b),p(mid-.009,b))],0x666965)
                A,B=p(u,1),p(v,1)
                C,D=lower(B,-.109),lower(A,-.109)
                q(A,B,C,D,_RIDGE)
                q(D,C,p(v,.633),p(u,.633),_TIMBER)
                beam(A,B,.035,0x63635a,n=3)
            if axis:continue
            for k in _S:
                for j in range(4):
                    beam(p(k,j*.25),p(k,(j+1)*.25),.082,_RIDGE,.068,n=5)
                a,b,c=p(k,1)
                tip=(a+.175*d,b+.189,c+.188*k)
                beam((a,b,c),tip,.083,_RIDGE,.027,n=5)
                # A minute bronze eaves bell with its clapper.
                beam((a,b-.055,c),(a,b-.312,c),.011,_IRON)
                beam((a,b-.194,c),(a,b-.306,c),.041,_BRASS,.079,n=6)
                bulb(a,b-.346,c,.029,.044,_BRASS,4)
    for i in range(10):
        beam(point(0,1,i*.2-1,0),point(0,1,i*.2-.8,0),.106,_RIDGE,n=6)
    for d in _S:
        a,b,c=point(1,d,0,0)
        tip=(a,b+.257,c+.134*d)
        beam((a,b,c),tip,.139,_RIDGE,.107,n=6)
        beam(tip,(a,b+.411,c-.057*d),.111,_TILE,.033,n=6)
        bulb(a,b+.21,c+.128*d,.071,.08,_BRASS,5)


def _lamp(x,y,z):
    beam((x,y,z),(x,y-.188,z),.014,_IRON)
    beam((x,y-.152,z),(x,y-.207,z),.112,_BRASS,n=8)
    bulb(x,y-.345,z,.193,.227,0xc34b32,8,12)
    beam((x,y-.517,z),(x,y-.566,z),.085,_BRASS,n=7)
    beam((x,y-.564,z),(x,y-.749,z),.034,_RED,.014)


def _screen(x,z,s):
    # Recessed window leaves over a whitewashed apron wall.
    box(x+.496*s,2.31,z,1.713,2.04,2.789,_PAPER)
    for axis in (0,1):
        for v in _S:
            width=.84 if axis else 1.38
            n=2 if axis else 4
            def p(t,h,o):
                if axis:return x+.496*s+t,h,z+v*(1.4+o)
                return x+.496*s+v*(.863+o),h,z+t
            def panel(a,b,c,d,k,hue,m=0):
                q(p(a,b,k),p(c,b,k),p(c,d,k),p(a,d,k),hue,m)
            for i in range(n):
                a,b=width*(2*i/n-1),width*(2*(i+1)/n-1)
                door=not axis and v==-s and i in (1,2)
                h=2.355 if door else 2.872
                panel(a,h,b,4.126,0,_TIMBER)
                panel(a+.054,2.953,b-.054,4.037,.014,0xdfc698,11)
                if door:
                    panel(a+.054,2.448,b-.054,2.869,.011,_RED)
                    panel((a+b)/2-.029,2.79,(a+b)/2+.029,2.864,.032,_BRASS)
                for k in range(1,5):
                    u=a+(b-a)*k*.2
                    panel(u-.013,2.936,u+.013,4.041,.024,_TEAK)
                for j in (3.075,3.194,3.786,3.905):
                    panel(a,j,b,j+.022,.028,_TIMBER)
                panel(a,2.33,a+.035,4.266,.041,_RED)
            panel(-width,4.129,width,4.261,.028,_RED)


def _pavilion(s,d):
    x,z=7.428*s,6.357*d
    box(x,-.37,z,3.789,2.574,4.171,_ASH)
    box(x,1.817,z,3.883,.111,4.253,_GRANITE)
    box(x,2.172,z,3.949,.154,4.338,_CAP)
    for i in range(5):
        box(x,_DECK,d*(4.111-.254*i),1.986,.801-i*.16,.257,
            _CAP if i%2 else _GRANITE)
    for k in _S:
        beam((x+k*1.019,2.429,d*4.235),(x+k*1.019,1.692,d*2.93),.105,_CAP)
    _screen(x,z,s)
    for v in _S:
        # Colonnade and paired interlocking brackets under the eaves.
        for k in _S:
            a,c=x+v*1.528,z+k*1.598
            box(a,2.326,c,.36,.121,.36,_GRANITE)
            beam((a,2.432,c),(a,2.529,c),.174,_CAP,.126,n=8)
            beam((a,2.511,c),(a,4.347,c),.113,_RED,.107,n=10)
            box(a,4.221,c,.263,.132,.263,_TEAK)
            box(a,4.333,c,.348,.117,.623,_JADE)
            box(a,4.439,c,.719,.113,.264,_RED)
            box(a,4.551,c,.266,.115,.859,_TIMBER)
            box(a,4.646,c,.913,.095,.327,_JADE)
            beam((a,4.061,c),(a+v*.468,4.648,c),.063,_TEAK)
            beam((a,4.061,c),(a,4.648,c+k*.468),.063,_TEAK)
        box(x+v*1.524,4.262,z,.169,.218,3.648,_RED)
        box(x+v*1.529,4.446,z,.187,.044,3.686,_BRASS)
        box(x,4.262,z+v*1.598,3.526,.218,.163,_TIMBER)
        box(x,4.428,z+v*1.598,3.552,.064,.176,_JADE)
        _lamp(x-1.807*s,4.696,z+v*1.534)
    # The river-facing gallery has a bronze-bordered sign and side balustrades.
    box(x-1.742*s,4.044,z,.067,.428,1.107,_BRASS)
    box(x-1.787*s,4.081,z,.031,.353,1.03,_RIDGE)
    for k in (-1,0,1):
        y=4.245
        u=z+k*.271
        a=x-1.807*s
        q((a,y+.091,u),(a,y,u+.075),(a,y-.091,u),(a,y,u-.075),_BRASS)
    for k in _S:
        a=x-1.753*s
        beam((a,2.883,z+.612*k),(a,2.883,z+1.872*k),.057,_RED)
        beam((a,2.474,z+.612*k),(a,2.474,z+1.872*k),.047,_TEAK)
        for i in range(5):
            c=z+k*(.62+.306*i)
            box(a,2.312,c,.067,.633,.069,_TEAK)
            if i in (0,4):bulb(a,2.952,c,.066,.085,_BRASS,5)
    _roof(x,z)


def _flag(s,d):
    """Mast with crossed stays and a two-tailed, silk-bound signal pennant."""
    x,z=6.12*s,3.21*d
    box(x,1.519,z,.69,.177,.698,_ASH)
    box(x,1.694,z,.521,.11,.538,_CAP)
    beam((x,1.802,z),(x,6.162,z),.087,_TIMBER,.043,n=8)
    for k in _S:
        for i in _S:
            a,b=x+k*.363,z+i*.332
            beam((a,1.592,b),(x,2.574,z),.043,_TEAK)
            box(a,1.515,b,.142,.091,.137,_ELM)
    for h in (2.458,2.554,4.963,5.971):
        beam((x,h,z),(x,h+.061,z),.092 if h<3 else .071,_BRASS,n=7)
    bulb(x,6.191,z,.091,.161,_BRASS,7)
    def point(t,u):
        a=t*(1-.247*(1-abs(2*u-1))**.67)
        w=.196*sin(a*8+.61*u+s)*a
        return (x+s*1.927*a,5.993-u*.986-.187*a+.059*sin(a*9+u)*a,
                z+w-.267*a)
    for i in range(12):
        t,v=i/12,(i+1)/12
        for a,b in zip((0,.066,.5,.93),(.066,.5,.93,1)):
            col=_BRASS if a==0 or b==1 or i==11 else _PAINT
            q(point(t,a),point(v,a),point(v,b),point(t,b),tint(col,.99+.081*cos(9*t)))
    # A roundel stitched in yellow silk. Follow the folds of the flag.
    for v in _S:
        def patch(t,u):
            a,b,c=point(t,u)
            return (a,b,c+v*.022)
        for i in range(6):
            t=i/6
            a=.419+.253*(t-.5)
            b=a+.253/6
            h=.211*sin(pi*t)**.56
            k=.211*sin(pi*(i+1)/6)**.56 if i!=5 else 0
            if i==0:tri(patch(a,.5),patch(b,.5+k),patch(b,.5-k),_BRASS)
            elif i==5:tri(patch(a,.5-h),patch(a,.5+h),patch(b,.5),_BRASS)
            else:q(patch(a,.5-h),patch(a,.5+h),patch(b,.5+k),patch(b,.5-k),_BRASS)


def _watch(s,d):
    # An open signaling stand, with a suspended gong beneath a tiled rain hood.
    x,z=7.323*s,6.582*d
    box(x,-.37,z,3.288,2.329,3.211,_GRANITE)
    box(x,1.936,z,3.422,.157,3.344,_CAP)
    for i in range(3):
        box(x,_DECK,d*(4.771-i*.257),1.65,.571-.189*i,.262,_GRANITE if i==1 else _CAP)
    box(x,2.093,z,2.91,.101,.772,_TIMBER)
    for k in _S:
        a=x+k*1.04
        box(a,2.185,z,.361,.131,.331,_ASH)
        box(a,2.303,z,.214,2.167,.21,_RED)
        box(a,4.214,z,.428,.144,.408,_TEAK)
        box(a,4.345,z,.263,.114,.794,_JADE)
        for v in _S:
            beam((a,2.236,z+v*.475),(a,2.961,z),.073,_TEAK)
            box(a,2.092,z+.451*v,.247,.168,.224,_TEAK)
            beam((a,3.784,z),(a,4.386,z+v*.435),.049,_RED)
        beam((a,3.729,z),(x+.537*k,4.243,z),.056,_TEAK)
        beam((x+.402*k,4.295,z),(x+.263*k,3.893,z),.028,_CORD)
    box(x,4.198,z,2.796,.165,.232,_RED)
    box(x,4.317,z,2.988,.082,.312,_BRASS)
    box(x,4.41,z,2.943,.134,1.177,_TIMBER)
    y=3.395
    _turn(x,y,z,[(-.143,.131,_BRASS),(-.108,.198,0x927341),
          (-.049,.413,0xc39c56),(-.025,.542,_TIMBER),(-.071,.587,0xa57c46),
          (.071,.587,_TIMBER),(.025,.542,0xc39c56),(.049,.413,0x927341),
          (.108,.198,_BRASS),(.143,.131,_BRASS)],20)
    for i in range(12):
        a=i*pi/6
        for k in _S:
            bulb(x+.481*cos(a),y+.481*sin(a),z+k*.046,.021,.024,_BRASS,4)
    # Wooden striker at rest.
    a=x+.824*s
    beam((a,2.591,z+d*.18),(a-s*.145,3.503,z+d*.18),.043,_ELM)
    bulb(a-s*.145,3.489,z+d*.18,.098,.146,_RED,7)
    beam((a-.153*s,3.437,z+.166*d),(a+.201*s,3.411,z+.078*d),.021,_CORD)
    for k in _S:
        def p(u,t):
            return (x+u*1.674,4.499+.56*(1-t)**1.69+(.049+.16*t)*u**4,z+k*.873*t)
        for i in range(14):
            a,b=i/7-1,(i+1)/7-1
            for j in range(3):
                t,v=j/3,(j+1)/3
                q(p(a,t),p(a,v),p(b,v),p(b,t),tint(_TILE,1.018+.083*sin(2.88*i)-.053*j))
                m=(a+b)/2
                def r(u,l):
                    X,Y,Z=p(u,l)
                    return X,Y+.009,Z
                q(r(m-.009,t),r(m+.009,t),r(m+.009,v),r(m-.009,v),0x707167)
            A,B=p(a,1),p(b,1)
            q(A,B,(B[0],B[1]-.094,B[2]),(A[0],A[1]-.094,A[2]),_RIDGE)
            beam(A,B,.034,0x616359,n=3)
            if k>0:beam(p(a,0),p(b,0),.072,_RIDGE)
        for i in _S:
            for j in range(3):
                beam(p(i,j/3),p(i,(j+1)/3),.046,_RIDGE)
            a,b,c=p(i,0)
            if k>0:beam((a,b,c),(a+i*.062,b+.147,c),.069,_TILE,.031,n=5)
    _flag(s,d)


def _hawser(s,d):
    # One turn around the stone, then a flat coil on the quay.
    points=[]
    for i in range(17):
        a=-pi*.53+i*pi/7
        points.append((s*(4.429+.151*cos(a)),1.801-i*.004,
                       d*(2.297+.151*sin(a))))
    points.extend([(s*4.779,1.631,d*2.155),(s*5.087,1.563,d*2.037)])
    for i in range(48):
        a=pi+i*2*pi/15
        r=.312-i*.0046
        points.append((s*(5.454+r*cos(a)),1.546,d*(2.019+r*sin(a))))
    for a,b in zip(points,points[1:]):
        beam(a,b,.024,_CORD,n=4)


def _revetment(s,d):
    # Short granite fence on the landward side of each flared wing.
    posts=[(6.831,8.968,1.488),(7.088,10.128,1.422),(7.392,11.471,1.252),
           (7.683,12.948,1.026),(8.031,14.197,.832)]
    for i,(x,z,y) in enumerate(posts):
        box(s*x,y-.053,d*z,.206,.716,.201,_GRANITE)
        box(s*x,y+.613,d*z,.247,.096,.245,_CAP)
        bulb(s*x,y+.761,d*z,.102,.091,_CAP,6)
        if i:
            a,c,h=posts[i-1]
            for b,r in ((.174,.06),(.533,.083)):
                beam((s*a,h+b,d*c),(s*x,y+b,d*z),r,_CAP)
            beam((s*(a+x)/2,(h+y)/2+.189,d*(z+c)/2),
                 (s*(a+x)/2,(h+y)/2+.552,d*(z+c)/2),.054,_GRANITE)
    for x,z,y in ((4.429,2.297,1.52),(4.467,9.441,1.465),(5.763,12.813,1.05)):
        _bollard(s,d,x,z,y)
    if s==d:_hawser(s,d)
    # Worn timber facing piles under the mooring stones.
    for x,z,h in ((3.833,2.334,1.126),(3.641,9.452,1.031),(5.061,12.811,.834)):
        _turn(x*s,0,z*d,[(-.454,.13,_TIMBER),(h-.177,.129,_IRON),
              (h-.099,.135,_TEAK),(h,.123,_ELM)],7,True)


def lock():
    """Append the open double lock. Clear passage: -3.2 < x < 3.2 at all heights."""
    for s in _S:
        _steps(s)
        for d in _S:
            _landing(s,d)
            _leaf(s,d)
            _winch(s,d)
            _revetment(s,d)
            if s==d:_pavilion(s,d)
            else:_watch(s,d)
