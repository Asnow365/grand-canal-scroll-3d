"""Gongchen Bridge, Hangzhou. X crosses the canal and Y is height over water."""
from watercity import box, beam, bulb, tri, q, tint, sin, cos, sqrt, pi
from bisect import bisect_right
from math import floor

L=12.6
Z=1.60
X=tuple(i*.30 for i in range(-42,43))
Y=tuple(5.-4.64*(sqrt(x*x+15.21)-3.9)/(sqrt(L*L+15.21)-3.9) for x in X)
STONE=0x939184
PALE=0xbdb49f
DARK=0x5c5a51
SILL=0x847e71

def deck(x):
    """Linearly interpolated top of the actual paving mesh."""
    x=max(-L,min(L,x))
    i=max(0,min(len(X)-2,bisect_right(X,x)-1))
    return Y[i]+(Y[i+1]-Y[i])*(x-X[i])/.30

def _poly(points,z,c):
    for i in range(2,len(points)):
        a,b,d=points[0],points[i-1],points[i]
        if abs((b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]))<1e-8:continue
        tri((*a,z),(*b,z),(*d,z),c)

def _clip(points,axis,cut,sign):
    out=[]
    if not points:return out
    a=points[-1]
    for b in points:
        f=(a[axis]-cut)*sign;g=(b[axis]-cut)*sign
        if (f<0)!=(g<0):
            t=f/(f-g)
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        if g>=0:out.append(b)
        a=b
    return out

def _band(x,u,z,r,lo,hi,col):
    """A quarried lintel, cut to the local grade."""
    a,b=deck(x),deck(u)
    A=(x,a+hi,z-r);B=(x,a+hi,z+r);C=(u,b+hi,z+r);D=(u,b+hi,z-r)
    E=(x,a+lo,z-r);F=(x,a+lo,z+r);G=(u,b+lo,z+r);H=(u,b+lo,z-r)
    q(A,B,C,D,col);q(E,H,G,F,tint(col,.58))
    q(A,D,H,E,tint(col,.87));q(B,F,G,C,tint(col,.87))
    q(A,E,F,B,tint(col,.73));q(D,C,G,H,tint(col,.73))

def _arch(cx,r,h,n):
    # Wedge-shaped stones at the two arch faces. Both edges share the
    # springing line. A lining of transverse stone courses spans the vault.
    t=.405 if cx==0 else .326
    def edge(i,offset):
        a=pi*i/n
        return (cx-(r+offset)*cos(a),-.18+(h+.18+offset)*sin(a))
    top=[edge(i,t) for i in range(n+1)]
    for i in range(n):
        a,b=edge(i,0),edge(i+1,0)
        u,v=top[i:i+2]
        c=tint(PALE,1.103 if i==n//2 else .905+.072*cos(i*4.75))
        for s in (-1,1):
            z=s*(Z+.056+(.027 if i==n//2 else 0))
            q((*a,z),(*u,z),(*v,z),(*b,z),c)
            q((*u,z),(*u,s*Z),(*v,s*Z),(*v,z),tint(c,.78))
            q((*a,z),(*a,s*Z),(*b,s*Z),(*b,z),tint(c,.68))
            beam((*a,z+.003*s),(*u,z+.003*s),.012,DARK,n=4)
        for k in range(5):
            z=-Z+.64*k
            q((*a,z),(*b,z),(*b,z+.64),(*a,z+.64),
              tint(SILL,.70+.045*sin(i*8.1+k*2.6)))
    return top

def _masonry(points):
    # Intersect the arch outlines with horizontal courses of offset ashlar.
    # This leaves the stone joints level even where the pavement rises steeply.
    for a,b in zip(points,points[1:]):
        xs=[a[0]]+[x for x in X if a[0]+1e-7<x<b[0]-1e-7]+[b[0]]
        def low(x):return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
        for x,u in zip(xs,xs[1:]):
            poly=[(x,low(x)),(u,low(u)),(u,deck(u)-.155),(x,deck(x)-.155)]
            for side in (-1,1):_poly(poly,side*Z,DARK)
            for j in range(floor(min(low(x),low(u))/.245),floor(max(deck(x),deck(u))/.245)+1):
                p=_clip(_clip(poly,1,j*.245+.008,1),1,(j+1)*.245-.008,-1)
                if not p:continue
                w=.64+.073*cos(3.17*j);dx=.346*(j%2)+.078*sin(8.3*j)
                for k in range(floor((x-dx)/w),floor((u-dx)/w)+1):
                    stone=_clip(_clip(p,0,k*w+dx+.009,1),0,(k+1)*w+dx-.009,-1)
                    c=tint(STONE,.97+.08*sin(k*5.01+j*17.)+.025*cos(k*7.-j*4.))
                    for s in (-1,1):_poly(stone,s*(Z+.008),c)
    for x in [-L,L]:
        q((x,-.18,-Z),(x,deck(x)-.155,-Z),(x,deck(x)-.155,Z),(x,-.18,Z),DARK)

def _piers():
    for sign in (-1,1):
        for a,b in ((3.60,4.73),(9.27,L)):
            box(sign*(a+b)/2,-.50,0,b-a,.32,Z*2,SILL)
        x=4.165*sign
        for s in (-1,1):
            # Pointed cutwaters and stepped coping around each pier.
            for k,(y,w,d,h) in enumerate([(-.32,.57,.77,.38),(.06,.54,.71,.26),
                                           (.32,.51,.68,.24),(.56,.54,.70,.095)]):
                p=[(x-w,1.535*s),(x+w,1.535*s),(x+w,(1.59+d*.44)*s),
                   (x,(1.59+d)*s),(x-w,(1.59+d*.44)*s)]
                col=(DARK,SILL,STONE,PALE)[k]
                for i,(a,z) in enumerate(p):
                    b,v=p[(i+1)%len(p)]
                    q((a,y,z),(a,y+h,z),(b,y+h,v),(b,y,v),tint(col,.86))
                    tri((a,y+h,z),(b,y+h,v),(x,y+h,1.76*s),col)

def _floor():
    for i,(x,u) in enumerate(zip(X,X[1:])):
        _band(x,u,0,1.765,-.16,-.014,SILL)
        # Fine joints and a staggered pattern of pale granite treads.
        edges=(-1.73,-.93,0,.93,1.73) if (i//2)%2 else (-1.73,-1.28,-.43,.43,1.28,1.73)
        for j,(a,b) in enumerate(zip(edges,edges[1:])):
            c=tint(PALE,.945+.053*cos(i*3.21+j*7.74))
            _band(x,u,(a+b)/2,(b-a)/2-.007,-.015,0,c)
        for s in (-1,1):
            _band(x,u,s*1.622,.143,-.022,.094,tint(STONE,1+.05*sin(5*i)))
            _band(x,u,s*1.746,.025,-.114,-.053,PALE)

def _drum(x,s):
    # Carved round baogu at each end, concentric bosses on both faces.
    h=deck(x);z=s*1.62
    box(x,h-.151,z,.655,.387,.364,STONE)
    box(x,h+.236,z,.643,.085,.395,PALE)
    y=h+.568
    beam((x,y,z-.158),(x,y,z+.158),.32,STONE,n=20)
    for f in (-1,1):
        for radius,offset,c in [(.32,.158,PALE),(.263,.162,SILL),(.228,.167,STONE),
                                (.131,.172,PALE),(.078,.176,SILL)]:
            a=z+f*offset
            for i in range(20):
                b=i*pi/10;d=(i+1)*pi/10
                tri((x,y,a),(x+radius*cos(b),y+radius*sin(b),a),
                    (x+radius*cos(d),y+radius*sin(d),a),c)
        bulb(x,y,z+f*.177,.067,.067,PALE,7,rz=.55)

def _rail(s):
    z=s*1.622
    xs=[1.20*i for i in range(-10,11)]
    for i,x in enumerate(xs):
        h=deck(x)
        box(x,h+.04,z,.237,.179,.243,SILL)
        box(x,h+.219,z,.184,.623,.191,STONE)
        box(x,h+.842,z,.216,.079,.217,PALE)
        box(x,h+.921,z,.19,.055,.19,SILL)
        bulb(x,h+1.042,z,.132,.133,PALE,n=8)
        if not i:continue
        a=xs[i-1]
        for lo,hi,w,col in [(.125,.226,.078,STONE),(.226,.567,.048,0xa8a18f),
                             (.567,.639,.075,PALE),(.722,.82,.089,PALE)]:
            _band(a,x,z,w,lo,hi,col)
        for t in (.21,.79):
            m=a+1.20*t
            box(m,deck(m)+.202,z,.066,.543,.121,SILL)
        m=(a+x)/2
        # A shallow lozenge relief on the outside of each stone panel.
        for w,r,c,offset in [(.226,.134,SILL,.052),(.175,.093,PALE,.057)]:
            def dot(t,dy):return (m+t,deck(m)+.40+dy+(deck(x)-deck(a))*t/1.2,z+s*offset)
            q(dot(-w,0),dot(0,r),dot(w,0),dot(0,-r),c)
    for x in (-12.27,12.27):_drum(x,s)

def build():
    outline=[(-L,-.18)]
    for x in (-7.,0.,7.):
        outline.extend(_arch(x,2.27,1.87,29) if x else _arch(0,3.60,4.,43))
    _masonry(outline+[(L,-.18)])
    _piers()
    _floor()
    for s in (-1,1):_rail(s)
    return deck
