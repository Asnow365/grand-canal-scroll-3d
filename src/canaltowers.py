"""Canal landmarks. Local ground is Y=0 and the principal entrance faces +Z."""
from math import sin, cos, pi
from watercity import box, beam, bulb, q, tri, tint
from towers import _floor, _hip, _lantern

_C=cos(pi/8)
_S=sin(pi/8)
_SIDES=(-1,1)
_SAND=0xb8a884
_LIME=0xd6c9ad
_STONE=0x938978
_CHARCOAL=0x343636
_MOSS=0x656759
_BRONZE=0x927647
_GOLD=0xc49a55
_BRICK=0xa47a57
_REVEAL=0x493b32
_RED=0x924332
_WOOD=0x684735


def _side(i,r,y,lean=0):
    """A local frame on one face of the octagon, including the whole tower's lean."""
    a=i*pi/4
    def p(u,h,offset=0):
        d=_C*r+offset
        return (sin(a)*d+cos(a)*u+lean*(y+h),y+h,cos(a)*d-sin(a)*u)
    return p


def _mould(y,r,profile,lean=0,cap=False):
    """Turn a list of (rise, outer radius, colour) into connected masonry bands."""
    for dy,u,c in profile:
        for i in range(8):
            p=_side(i,r,y,lean)
            f=_side(i,u,y+dy,lean)
            q(p(-r*_S,0),p(r*_S,0),f(u*_S,0),f(-u*_S,0),c)
        r=u
        y+=dy
    if cap:
        for i in range(8):
            p=_side(i,r,y,lean)
            tri((lean*y,y,0),p(-r*_S,0),p(r*_S,0),tint(c,1.036))
    return y


def _terrace(r):
    y=_mould(0,r,[(.133,r-.038,_STONE),(.28,r-.132,_SAND),
                  (.063,r-.038,_STONE),(.108,r-.038,_LIME)],cap=True)
    for i in range(8):
        p=_side(i,r-.132,0)
        if i%2:
            for j in range(-2,3):
                u=j*.487
                q(p(u-.178,.179,.017),p(u+.178,.179,.017),
                  p(u+.178,.361,.017),p(u-.178,.361,.017),_STONE)
            continue
        for j in range(4):
            dims=(1.76,(4-j)*.12,.257)
            box(*p(0,0,.189+.24*j),*(dims[::-1] if i%4 else dims),_SAND)
        for s in _SIDES:
            beam(p(.931*s,.637,.063),p(.931*s,.097,1.075),.106,_LIME)
            for u in (.943,r*_S-.098):
                beam(p(s*u,y,-.05),p(s*u,y+.472,-.05),.078,_STONE)
                bulb(*p(s*u,y+.513,-.05),.073,.084,_LIME,6)
    return y


def _bell(p,u,h,d,k):
    a=p(u,h,d)
    b=p(u,h-.078*k,d)
    beam(a,b,.011*k,_CHARCOAL,n=3)
    beam(b,p(u,h-.165*k,d),.024*k,_BRONZE,.057*k,4)
    tri(p(u-.024*k,h-.153*k,d),p(u+.024*k,h-.153*k,d),
        p(u,h-.223*k,d),_CHARCOAL)


def _cornice(y,r,e,top):
    """Stacked brick corbels, then curved slate-green sweeps with hanging bells."""
    base=.094 if top else r-.173
    rise=1.013 if top else .433
    lip=.174 if top else .101
    _mould(y-.185,r,[(.031,r+.077,_SAND),(.069,r+.141,_STONE),
                    (.037,r+.241,_LIME),(.035,e-.046,_STONE)])
    for i in range(8):
        p=_side(i,e,y)
        def roof(u,t,dy=0):
            a=base+(e-base)*t
            return p(_S*u*a,rise*(1-t)**1.49+lip*t*t*u**4+dy,_C*(a-e))
        steps=4 if top else 2
        n=8 if top else 4
        for j in range(n):
            a,b=2*j/n-1,2*(j+1)/n-1
            for l in range(steps):
                v,t=l/steps,(l+1)/steps
                col=tint(0x626f67,1.035+.049*sin(j*4+i*2)-.065*v)
                q(roof(a,v),roof(b,v),roof(b,t),roof(a,t),col)
                if not j:beam(roof(a,v),roof(a,t),.035,_CHARCOAL,n=3)
            q(roof(a,1),roof(b,1),roof(b,1,-.072),roof(a,1,-.072),_CHARCOAL)
            q(roof(a,1,-.072),roof(b,1,-.072),
              p(_S*b*r,-.142,_C*(r-e)),p(_S*a*r,-.142,_C*(r-e)),_STONE)
        for j in range(5):
            u=-1+j*2/5
            _bell(p,u*_S*e,lip*u**4-.046,-.006,1.2 if j==0 else .834)
    return y+rise


def _randeng():
    """Tongzhou's thirteen-eave stupa with a lotus seat and guy chains."""
    y=_terrace(3.66)
    y=_mould(y,2.954,[(.141,2.913,_STONE),(.122,2.724,_LIME),
                       (.118,2.453,_STONE),(.48,2.453,_SAND),
                       (.083,2.688,_STONE),(.132,2.727,_LIME),
                       (.122,2.553,_SAND),(.242,2.14,_LIME)])
    # The petals project from the square-faced waist of the lotus pedestal.
    for i in range(8):
        p=_side(i,2.453,y-.364)
        for j in (-2,-1,0,1,2):
            x=j*.344
            a=p(x,-.706,.023)
            b=p(x-.147,-.519,.023)
            c=p(x,-.324,.023)
            d=p(x+.147,-.519,.023)
            e=p(x,-.499,.131)
            for v,w in ((a,b),(b,c),(c,d),(d,a)):
                tri(v,w,e,_LIME if v in (b,c) else _STONE)
        for j in (-1,0,1):
            x=j*.579
            q(p(x-.273,-.037,.251),p(x+.273,-.037,.251),
              p(x,.31,-.211),p(x-.067,.25,-.116),_LIME)
    for k in range(13):
        f=k/12
        h=2.716 if k==0 else .986-.463*f
        r=2.14-.962*f**1.54
        e=r+.574-.132*f
        top=k==12
        _mould(y,r,[(h,r,0xc0b49a if k else _LIME)])
        for i in range(8):
            p=_side(i,r,y)
            w=_S*r
            if k:
                # Recessed brick panels between the corbel courses.
                for j in (-1,0,1):
                    x=j*w*.622
                    q(p(x-.15*w,.064,.014),p(x+.15*w,.064,.014),
                      p(x+.15*w,h-.253,.014),p(x-.15*w,h-.253,.014),_STONE)
                beam(p(-w,.006),p(-w,h-.134),.048,_SAND,n=4)
                continue
            # Tall false doors and high relief bodhisattvas in alternating bays.
            beam(p(-w,0),p(-w,h-.089),.117,_SAND,n=6)
            for s in _SIDES:
                x=s*w*.679
                beam(p(x,.07),p(x,h-.385),.075,_STONE)
                beam(p(x,h-.508),p(x,h-.171,.376),.097,_SAND)
                beam(p(x-.186,h-.351,.105),p(x+.186,h-.351,.105),.07,_STONE)
            for off,width,color in [(.017,.437,_STONE),(.043,.356,_REVEAL)]:
                q(p(-width,.047,off),p(width,.047,off),
                  p(width,1.659,off),p(-width,1.659,off),color)
                for j in range(8):
                    def a(j):
                        return p(width*cos(j*pi/8),1.659+width*sin(j*pi/8),off)
                    tri(p(0,1.659,off),a(j),a(j+1),color)
            if i%2==0:
                beam(p(0,.043,.071),p(0,1.99,.071),.027,_CHARCOAL)
                for s in _SIDES:
                    for j in range(5):
                        bulb(*p(.254*s,.251+.318*j,.068),.033,.033,_GOLD,4)
            else:
                for v,u,w in ((.326,.316,.159),(.84,.21,.529),(1.445,.156,.214),
                              (1.711,.077,.117)):
                    bulb(*p(0,v,.076),u,w,_SAND,7)
            for j in range(5):
                x=.326*(j-2)
                q(p(x-.139,2.146,.033),p(x+.139,2.146,.033),
                  p(x+.139,2.303,.033),p(x-.139,2.303,.033),_STONE)
        peak=_cornice(y+h,r,e,top)
        if top:break
        rn=2.14-.962*((k+1)/12)**1.54
        y=_mould(y+h-.018,r-.06,[(.436,rn,_STONE)])
    _mould(peak-.081,.269,[(.149,.281,_BRONZE),(.218,.184,_GOLD)],cap=True)
    beam((0,peak+.104,0),(0,peak+2.016,0),.152,_BRONZE,.012,8)
    for j in range(7):
        bulb(0,peak+.354+.146*j,0,.279-.022*j,.085,_GOLD,8)
    bulb(0,peak+1.549,0,.176,.198,_GOLD,10)
    for i in range(8):
        a=(i-.5)*pi/4
        def chain(t):
            r=e*(1-t)
            return r*sin(a),peak-.839+2.152*t-.96*t*(1-t),r*cos(a)
        for j in range(5):
            beam(chain(j/5),chain((j+1)/5),.015,_CHARCOAL,n=3)


def _yunyan_opening(p,w,h,doorway):
    """Dark recesses, bevelled jambs and mitred stone lintels in the tower drum."""
    low=.074 if doorway else h*.265
    high=h*.747
    level=high-w*.429
    def contour(t,d):
        return [p(u,v,d) for u,v in ((-w-t,low-t*.47),(-w-t,level+t*.43),
                (-w*.558-t*.61,high+t),(w*.558+t*.61,high+t),
                (w+t,level+t*.43),(w+t,low-t*.47))]
    outer=contour(.106,.033)
    middle=contour(.012,.083)
    inner=contour(-.043,.018)
    for i in range(6):
        a=i-1
        q(outer[a],middle[a],middle[i],outer[i],0xc09b73 if i%2 else 0xb18660)
        q(middle[a],inner[a],inner[i],middle[i],0x75533a if i%2 else _REVEAL)
        tri(inner[a],p(0,(low+high)*.5,.018),inner[i],0x302b28 if doorway else _REVEAL)
    if not doorway:
        for t in (-.53,0,.53):
            beam(p(t*w,low,.046),p(t*w,high-.054,.046),.037,0x9f7652)
        for t in (.3,.74):
            v=low+(high-low)*t
            beam(p(-w,v,.045),p(w,v,.045),.033,0x986d4d)


def _yunyan():
    """Seven-storey brick pagoda on Tiger Hill, tilted westward, lost timber roofs."""
    y=_terrace(3.98)
    lean=-.063
    y=_mould(y,3.481,[(.134,3.432,_STONE),(.105,3.234,0xb19372)],lean)
    for k in range(7):
        t=k/6
        r=3.234-1.176*t
        h=2.796-.747*t
        brick=tint(_BRICK,1.098-.046*cos(k*2.37))
        w=_S*r
        _mould(y,r,[(h,r,brick)],lean)
        _mould(y,r,[(.014,r+.084,_REVEAL),(.103,r+.057,_SAND),
                    (.064,r,0x885f42)],lean)
        for i in range(8):
            p=_side(i,r,y,lean)
            # Individual stretcher courses vary in firing and weathering.
            for l in range(10):
                v=.193+l*(h-.515)/10
                for j in range(4):
                    a=(j-2+.181*(l%2))*w*.5
                    b=min(w-.018,a+.481*w)
                    if b<=a:continue
                    d=sin(61*j+19*l+7*i+2*k)
                    if d<-.884:continue
                    c=tint(brick,.925+.126*d)
                    u=v+(h-.515)*.091
                    q(p(a,v,.006),p(b,v,.006),p(b,u,.006),p(a,u,.006),c)
            _yunyan_opening(p,w*.363,h,(i+k)%2==0 or k==6)
            # Round corner piers and brick imitations of timber dougong.
            for a in (-w,-.584*w,.584*w):
                r0=.124 if a==-w else .083
                beam(p(a,.119),p(a,h-.196),r0,0xc1966d,r0*.886,6)
                beam(p(a,.118),p(a,.239),r0*1.19,0x967254,r0,6)
                beam(p(a,h-.457),p(a,h-.29,.102),r0,0x8d6547,r0*1.51)
                beam(p(a-.212,h-.266,.136),p(a+.212,h-.266,.136),.089,0x77523b)
                for s in _SIDES:
                    beam(p(a+.126*s,h-.298,.147),p(a+.248*s,h-.096,.226),
                         .058,0xb98b5e,.089,4)
            for s in _SIDES:
                # Narrow blind rectangular niches in the side bays.
                for d,c,dx in ((.018,_SAND,.121),(.028,_REVEAL,.079)):
                    a=s*.778*w
                    q(p(a-dx,.293*h,d),p(a+dx,.293*h,d),
                      p(a+dx,.661*h,d),p(a-dx,.661*h,d),c)
            for j in range(7):
                a=(j-3)*w*.285
                beam(p(a,h-.121,.076),p(a,h-.073,.416),.05,
                     0x514437 if (i*j+k)%5 else 0x907059,n=3)
        # Approximations of the rafters remain exposed between the weathered courses.
        nxt=r-.196 if k<6 else r-.037
        y=_mould(y+h-.187,r,[(.079,r+.139,0x805a3d),(.114,r+.184,0xb28b66),
                            (.033,r+.38,0x684e3f),(.095,r+.409,_STONE),
                            (.068,r+.377,0xbf9975),(.133,r+.081,0x896f57),
                            (.096,nxt,0xb4906c)],lean)
    # Broken low parapet, no modern finial. The roof well has a dark floor.
    _mould(y-.011,nxt,[(.011,nxt-.314,_MOSS),(-.796,nxt-.314,_REVEAL)],lean,True)
    for i in range(8):
        p=_side(i,nxt,y,lean)
        count=7
        for j in range(count):
            a=(j*2/count-1)*_S*nxt
            b=a+2*_S*nxt/count-.006
            h=.097+.132*((3*i+j*5)%7<3)+.042*cos(7*j+i)
            q(p(a,-.019),p(b,-.019),p(b,h),p(a,h),0x8f684c)
            q(p(a,h),p(b,h),p(b*.852,h,-.282),p(a*.852,h,-.282),_STONE)
            q(p(a*.852,-.021,-.282),p(a*.852,h,-.282),
              p(b*.852,h,-.282),p(b*.852,-.021,-.282),_REVEAL)
            for x in (a,b):
                q(p(x,-.019),p(x,h),p(x*.852,h,-.282),p(x*.852,-.021,-.282),0x986f4d)


def _dongguan_plaque(y,z):
    """Gold leaf on a green-black tablet over the eastern portal."""
    box(0,y,z,1.694,.737,.143,0xbaaa87)
    box(0,y+.057,z+.083,1.582,.622,.071,0x383e37)
    # Read right to left, 东关.
    for pos,strokes in ((.341,[((1,3),(11,3)),((6,0),(2,7),(11,7)),
                                ((7,4),(7,11.8),(5.2,11)),
                                ((4,8.5),(1,11)),((9,8.4),(11.7,11))]),
                        (-.341,[((3,0),(4.5,2)),((9,0),(7.5,2)),
                                ((1.8,3),(10.4,3)),((.6,6.3),(11.4,6.3)),
                                ((6,3),(5.8,6.4),(4.4,9.3),(.7,11.9)),
                                ((6,6.4),(8.4,9.8),(11.6,11.8))])):
        def p(u,v):return pos+.039*(u-6),y+.608-v*.04,z+.132
        for stroke in strokes:
            for a,b in zip(stroke,stroke[1:]):
                beam(p(*a),p(*b),.028,_GOLD,n=4)


def _gate_wall():
    """Lime-mortared wall, arch voussoirs, an open vaulted passage and timber leaves."""
    a,d,h=7.265,3.477,5.322
    r=1.671
    spring=2.316
    stone=0x7b7b71
    for s in _SIDES:
        x=s*(a+r)/2
        box(x,0,0,a-r,h,2*d,stone)
        box(x,0,0,a-r+.079,.304,2*d+.29,_STONE)
        box(x,.304,0,a-r+.021,.098,2*d+.177,_SAND)
        # Timber doors swung back against the passage walls.
        box(s*(r-.12),.042,.037,.146,2.021,1.731,_WOOD)
        for j in range(5):
            z=-.661+.351*j
            box(s*(r-.186),.042,z,.036,2.01,.322,
                tint(_RED,.77+.046*cos(j)))
            for k in range(5):
                bulb(s*(r-.213),.31+k*.363,z,.046,.049,_BRONZE,5)
        for k in range(3):
            box(s*(r-.224),.193+.814*k,.037,.084,.089,1.742,_CHARCOAL)
    for j in range(22):
        def arc(j,r,z):return r*cos(j*pi/22),spring+r*sin(j*pi/22),z
        q(arc(j,r,-d),arc(j,r,d),arc(j+1,r,d),arc(j+1,r,-d),tint(stone,.725+.042*(j%2)))
        for s in _SIDES:
            z=s*d
            A=arc(j,r,z)
            B=arc(j+1,r,z)
            q(A,B,(B[0],h,z),(A[0],h,z),stone)
            for u,w,v,color in ((r,r+.273,.087,_SAND),(r+.273,r+.36,.05,_STONE)):
                f=z+s*v
                q(arc(j,u,f),arc(j,w,f),arc(j+1,w,f),arc(j+1,u,f),
                  tint(color,1+.098*cos(j*4.92)))
                q(arc(j,u,z),arc(j+1,u,z),arc(j+1,u,f),arc(j,u,f),stone)
                q(arc(j,w,z),arc(j+1,w,z),arc(j+1,w,f),arc(j,w,f),stone)
    for s in _SIDES:
        z=s*d
        for t in _SIDES:
            x=t*(r+.135)
            for j in range(6):
                box(x,j*spring/6,z+.014*s,.27,spring/6-.008,.146,
                    tint(_SAND,1.02-.056*(j%2)))
            box(t*(r+.316),0,z+.014*s,.09,spring,.072,_STONE)
            box(t*(r+.184),spring-.143,z+s*.068,.465,.144,.131,_LIME)
        # Staggered jointing continues over the rounded arch and along the returns.
        for axis in (0,1):
            w=a if not axis else d
            def p(u,v):return (s*(a+.012),v,u) if axis else (u,v,s*(d+.012))
            for j in range(19):
                v=.431+j*.245
                for k in range(-10,11):
                    x=k*.792+.396*(j%2)
                    l=max(x-.384,-w)
                    u=min(x+.384,w)
                    if u-l<.024:continue
                    if not axis and max(0,abs(x)-.384)**2+max(v-spring,0)**2<(r+.357)**2:continue
                    shade=.892+.133*cos(j*1.223+k*4.278)
                    q(p(l,v),p(u,v),p(u,v+.226),p(l,v+.226),tint(stone,shade))
    _dongguan_plaque(4.302,d+.062)
    box(0,h-.253,0,2*a+.085,.105,2*d+.139,0x605f59)
    box(0,h-.148,0,2*a+.177,.148,2*d+.219,_SAND)
    # Crenels at front and rear, with a return around each corner.
    for s in _SIDES:
        for axis in (0,1):
            w=d if axis else a
            n=8 if axis else 18
            def pos(x,y):return (s*(a-.125),y,x) if axis else (x,y,s*(d-.125))
            def block(x,y,w,h,z,c):
                box(*pos(x,y),*((z,h,w) if axis else (w,h,z)),c)
            block(0,h,2*w-(.456 if axis else 0),.274,.25,stone)
            for j in range(int(axis),n+1-int(axis)):
                u=(w-.198)*(2*j/n-1)
                # Vertical arrow slits pass all the way through the merlons.
                if j%2:
                    for t in _SIDES:
                        block(u+t*.144,h+.274,.178,.391,.25,stone)
                    block(u,h+.274,.11,.091,.25,stone)
                    block(u,h+.584,.11,.081,.25,stone)
                else:
                    block(u,h+.274,.466,.391,.25,stone)
                block(u,h+.665,.493,.067,.313,_STONE)
                block(u,h+.732,.526,.058,.341,0x60635e)
    return h


def _balcony(a,b,v,n):
    """Layered dougong and painted lintels; paper lanterns above the parapet."""
    for axis in (0,1):
        w,d,count=(b,a,3) if axis else (a,b,n)
        for t in _SIDES:
            def p(x,h,z):return (t*(d+z),v+h,x) if axis else (x,v+h,t*(d+z))
            for h,r,col in ((-.175,.092,0x38605a),(-.262,.042,_GOLD)):
                beam(p(-w-.191,h,.105),p(w+.191,h,.105),r,col)
            for j in range(count):
                x=w*(2*(j+.5)/count-1)
                q(p(x-.186,-.153,.183),p(x,-.212,.183),
                  p(x+.186,-.153,.183),p(x,-.094,.183),_GOLD)
                for s in _SIDES:
                    u=x+s*w*.841/count
                    beam(p(u,-.351,.042),p(u,-.106,.515),.066,_RED,.072)
                    beam(p(u,-.18,.274),p(u-.246*s,-.113,.339),.064,_WOOD)
                    beam(p(u-.179,-.132,.404),p(u+.179,-.132,.404),.06,_GOLD)
                    # Two stepped arms under each beam meet the head of the post.
                    v0=x+s*w/count
                    end=v0-s*.288
                    beam(p(v0,-.617,0),p(end,-.339,.028),.057,_WOOD)
                    beam(p(v0,-.474,0),p(end,-.474,.015),.037,_RED)
                    beam(p(end,-.497,.015),p(end,-.239,.036),.031,_WOOD)
                if not axis and abs(j-count//2)==1:
                    _lantern(*p(x,-.123,.492),1.416)


def _fretwork(a,b,y):
    """Inset lozenges between the spindle pairs of the upper gallery."""
    for axis in (0,1):
        w,d,n=(b,a,3) if axis else (a,b,5)
        for s in _SIDES:
            def p(x,h):return (d*s,y+h,x) if axis else (x,y+h,d*s)
            for j in range(n):
                x=w*(2*(j+.5)/n-1)
                h=.309
                for t in _SIDES:
                    for u in _SIDES:
                        beam(p(x+.294*w*t/n,h),p(x,h+.154*u),.026,_GOLD,n=4)
                    beam(p(x+.294*w*t/n,h),p(x+.44*w*t/n,h),.028,_WOOD)
                beam(p(x,.16),p(x,.463),.024,_WOOD,n=4)


def _dongguan():
    """The gate tower at Yangzhou's Dongguan landing on the old canal."""
    y=_gate_wall()
    a,b,h=5.645,2.257,2.635
    _floor(a,b,y,h,7,3,False)
    _balcony(a,b,y+h,7)
    _hip(y+h,6.912,3.511,1.43,.638,'hip',0)
    box(0,y+h-.09,0,8.251,.745,3.036,_RED)
    y+=h+.793
    a,b,h=4.366,1.856,2.447
    _floor(a,b,y,h,5,3,True)
    _fretwork(a+.182,b+.182,y)
    _balcony(a,b,y+h,5)
    rise=2.2792
    peak=_hip(y+h,5.713,3.192,rise,.625,'gate',1)
    # Small glazed dragons on the horizontal ridge and turned corner ridges.
    for s in _SIDES:
        x=s*5.713*.625
        a=(x,peak+.261,0)
        b=(x+s*.139,peak+.411,0)
        c=(x+s*.034,peak+.506,0)
        beam(a,b,.081,_BRONZE,.062,6)
        beam(b,c,.064,_BRONZE,.024,6)
        for t in _SIDES:
            for f in (.628,.753,.878):
                u=5.713*(.625+.375*(f-.47)/.53)
                v=y+h+rise*(1-f)**1.34+.299*(.32*(1-f)+f**1.68)
                bulb(u*s,v+.046,f*3.192*t,.074,.111,_BRONZE,5)


def landmark(j):
    """0 Randeng Pagoda, 1 Yunyan Pagoda, 2 Dongguan Gate Tower."""
    (_randeng,_yunyan,_dongguan)[j]()
