"""Canal-front buildings. Local front +Z, shared origin at quay level."""
from math import pi,cos,sin,hypot
from watercity import box,q,tri,beam,bulb,tint

INK=0x282e30
TILE=0x40494b
ASH=0x646965
LIME=0xe6dfc9
SAND=0xb4a389
GRANITE=0x908d80
ROCK=0x706f66
OAK=0x5f4332
TEAK=0x79503a
LACQUER=0x3a2d29
CINNABAR=0x914531
VERMILION=0xbd472e
LEAF=0xd7af63
RICE=0xedd8ac
JADE=0x486359
BOTH=(-1,1)

def _pane(x,y,z,w,h,t,m=0):
    a,b=x-w/2,x+w/2
    q((a,y,z),(b,y,z),(b,y+h,z),(a,y+h,z),t,m)

def _side(u,y,z,w,h,t):
    q((u,y,z-w/2),(u,y,z+w/2),(u,y+h,z+w/2),(u,y+h,z-w/2),t)

def _stone(a,front,h):
    rear=-3.31
    depth=front-rear
    box(0,-1.4,(front+rear)/2,2*a,1.4+h-.132,depth,ROCK)
    box(0,h-.132,(front+rear)/2,2*a+.133,.132,depth+.101,GRANITE)
    for k in range(4):
        y=h-.147-(k+1)*(.31+.22*h)
        x=-a
        for j in range(10):
            b=min(a,x+(2*a/9)*(.55 if not j and k%2 else 1.0))
            if b-x>.04:
                _pane((x+b)/2,y,front+.009,b-x-.028,.284+.22*h,
                      tint(GRANITE,.86+.13*sin(1.8*j+5*k)))
            x=b

def _stair(x,z,w,y,h,n,d):
    for k in range(n):
        top=y-(k+1)*h/n
        box(x,-1.4,z+d*(k+.5),w,top+1.4,d+.008,tint(GRANITE,1+.043*sin(k*2)))
        box(x,top-.078,z+d*(k+1),w+.033,.077,.056,SAND)

def _lantern(x,y,z,r=.19):
    a=y-r*2.15
    beam((x,y,z),(x,a+r,z),.019,OAK)
    bulb(x,a,z,r,r*1.32,VERMILION,8,12)
    for d in BOTH:
        beam((x,a+d*1.021*r,z),(x,a+d*1.31*r,z),r*.52,LEAF,n=6)
    beam((x,a-1.31*r,z),(x,a-2.27*r,z),r*.178,CINNABAR,.021)

def _window(x,y,z,w,h,n=6,c=OAK,lace=False):
    out=1 if z>=0 else -1
    _pane(x,y,z,w,h,LACQUER)
    _pane(x,y+.066,z+out*.011,w-.124,h-.132,RICE,11)
    for i in range(1,n):
        _pane(x+w*(i/n-.5),y,z+out*.027,.072 if i%3==0 else .035,h,c)
    for v in (.221,.5,.779):
        _pane(x,y+h*v-.023,z+out*.037,w,.046,c)
    if lace:
        for i in range(n):
            u=x+w*((i+.5)/n-.5)
            for s in BOTH:
                for d in BOTH:
                    v=y+h*(.5+.279*d)
                    tri((u+s*w*.5/n,v,z+out*.045),(u+s*w*.5/n,v+d*.116,z+out*.045),
                        (u+s*(w*.5/n-.089),v,z+out*.045),c)
    box(x,y-.071,z+out*.037,w+.121,.081,.099,c)

def _post(x,z,y,h,c=OAK):
    box(x,y,z,.156,h,.156,c)
    box(x,y,z,.239,.184,.246,GRANITE)
    box(x,y+h-.213,z,.307,.121,.265,c)
    for s in BOTH:
        beam((x,y+h-.439,z),(x+s*.338,y+h-.082,z),.067,c)

def _rail(x,z,u,v,y,n,c,shared_end=False):
    for h in (.141,.629):
        beam((x,y+h,z),(u,y+h,v),.061,c)
    for i in range(n+1):
        f=i/n
        a=x+(u-x)*f
        b=z+(v-z)*f
        if i<n or not shared_end:
            box(a,y,b,.104,.727,.105,c)
        if i<n:
            for p in (.25,.5,.75):
                box(a+(u-x)*p/n,y+.156,b+(v-z)*p/n,.044,.451,.044,c)

def _roof(x,y,z,w,d,h,n=28,hip=1,front=False,lift=.13):
    """Concave tile runs and swept arrises. hip is the ridge to eave width ratio."""
    a=w/2
    b=d if front else d/2
    def p(u,t,s,side=False):
        r=hip+(1-hip)*t
        v,hz=(r*s,u*t) if side else (r*u,s*t)
        return (x+a*v,y+h*(1-t)**1.46+lift*abs(v)**6*(.46+.54*t*t),z+b*hz)
    def lower(pt):
        return pt[0],pt[1]-.114,pt[2]
    for s in ((1,) if front else BOTH):
        for side in ((False,True) if hip<1 else (False,)):
            count=10 if side else n
            for i in range(count):
                u=i*2/count-1
                v=(i+1)*2/count-1
                for k in range(4):
                    f=k/4
                    t=(k+1)/4
                    A,B,C,D=(p(l,j,s,side) for l,j in [(u,f),(v,f),(v,t),(u,t)])
                    tone=tint(TILE,1.042-.033*k+.076*cos(1.44*i))
                    if side and k==0:tri(A,C,D,tone)
                    else:q(A,B,C,D,tone)
                    if not side and i==0:beam(A,D,.068,INK,n=4)
                    if not side and i==count-1:beam(B,C,.068,INK,n=4)
                    if i%2==1 and (not side or k):
                        def strip(l,j):
                            g,h0,e=p(l,j,s,side)
                            return (g,h0+.017,e)
                        q(strip(u-.009,f),strip(u+.009,f),strip(u+.009,t),strip(u-.009,t),ASH)
                q(D,C,lower(C),lower(D),INK)
                q(lower(D),lower(C),lower(p(v,.69,s,side)),lower(p(u,.69,s,side)),OAK)
                if not side and i%2==0:
                    beam(lower(p(v,.826,s)),lower(C),.055,TEAK)
            if not side and hip==1:
                for t in BOTH:
                    for k in range(4):
                        A=p(t,k/4,s)
                        B=p(t,(k+1)/4,s)
                        q(A,B,lower(B),lower(A),INK)
            if not side and hip<1:
                for t in BOTH:
                    g,h0,e=p(t,1,s)
                    beam((g,h0,e),(g+t*.138,h0+.169,e+s*.134),.081,INK,.028)
    if not front:
        for i in range(8):
            beam(p(i/4-1,0,1),p((i+1)/4-1,0,1),.115,INK,n=6)
        for s in BOTH:
            g,h0,e=p(s,0,1)
            beam((g,h0-.067,e),(g+s*.124,h0+.267,e),.149,INK,.071,5)
            bulb(g,h0+.104,e,.082,.109,ASH,5)

def _writing(x,y,z,h,character,c):
    # Small brush strokes in a ten-by-ten cartouche, coordinates from top left.
    strokes={
        '茶':[(.7,2,9.3,1.8),(3,.46,3.4,3.16),(7,.42,6.61,3.19),
              (5,2.76,2.88,4.66),(2.88,4.66,.51,5.59),(5,2.94,7,4.51),
              (7,4.51,9.56,5.32),(2,6.26,8,6.06),(5,4.61,5,9.49),
              (3.37,7,1.28,9.08),(6.49,7.11,8.8,8.92)],
        '布':[(.67,2.66,9.4,2.35),(4.3,.39,3.39,3.24),(3.39,3.24,.371,6.78),
              (2.71,5.05,2.71,8.55),(2.71,5.05,8.64,4.93),(8.64,4.93,8.53,8.26),
              (8.53,8.26,7.51,8.02),(5.56,3.25,5.56,9.59)],
        '仓':[(5,.5,3.15,2.57),(3.15,2.57,.51,4.42),(5,.5,6.8,2.42),
              (6.8,2.42,9.38,4.03),(2.54,4.41,7.32,4.24),(7.32,4.24,7.21,6.76),
              (7.21,6.76,5.45,6.45),(2.54,4.41,2.63,8.72),(2.63,8.72,8.26,8.73),(8.26,8.73,8.53,7.53)]
    }
    for i,(a,b,g,f) in enumerate(strokes[character]):
        dx=g-a;dy=f-b
        length=hypot(dx,dy)
        dx,dy=dx/length,dy/length
        def pt(u,v,r):
            return x+(u+dy*r-5)*h*.1,y+(5-v+dx*r)*h*.1,z+i*.0005
        q(pt(a,b,.44),pt(a,b,-.44),pt(g,f,-.281),pt(g,f,.281),c)

def _moongate(u,y,z,s):
    def p(t,r,d):
        return u+s*d,y+sin(t)*r,z+cos(t)*r
    for i in range(20):
        a=i*pi/10;b=a+pi/10
        tri((u+s*.012,y,z),p(a,.658,.012),p(b,.658,.012),0x7a8279)
        q(p(a,.72,.033),p(b,.72,.033),p(b,.6,.033),p(a,.6,.033),TILE)
        if i%2==0:
            beam(p(a,.615,.046),p(a,.321,.046),.029,INK)
            beam(p(a,.317,.046),p(a+pi/5,.317,.046),.02,INK)
    for i in range(2):
        beam(p(i*pi*.5,.316,.047),p(i*pi*.5+pi,.316,.047),.023,TILE)

def _bamboo(x,y,z):
    box(x,y,z,.589,.383,.611,0x726651)
    box(x,y+.334,z,.662,.096,.668,0x918065)
    for j in range(5):
        t=j*2.4
        h=1.45+.63*cos(j*3.2)
        def p(f):
            return x+cos(t)*(.085+.254*f),y+.406+f*h,z+sin(t)*(.111+.28*f)
        beam(p(0),p(1),.032,0x756b38,.02)
        for i in range(6):
            u,v,w=p(.42+i*.11)
            a=t+2.9*i
            for k in (-1,0,1):
                g=a+k*.52
                tri((u,v,w),(u+.34*cos(g),v+.122+k*.046,w+.34*sin(g)),
                    (u+.24*cos(g)-.08*sin(g),v+.179+k*.044,w+.24*sin(g)+.08*cos(g)),
                    (0x59673f,0x3f594a,0x7a804c)[k])

def _deck(x,z,y,w,d,n):
    """Timbers projecting beyond the stone quay."""
    box(x,y-.197,z,w,.164,d,LACQUER)
    for i in range(10):
        box(x,y-.041,z+d*((i+.5)/10-.5),w,.041,d*.096,tint(TEAK,.881+.071*cos(i*2)))
    for i in range(n):
        u=x+(w-.317)*(i/(n-1)-.5)
        v=z+d*.5-.215
        box(u,-1.4,v,.223,1.4+y-.164,.231,OAK)
        box(u,y-.292,z,.173,.136,d+.138,TEAK)
        beam((u,-.87,v),(u,y-.229,v-.589),.098,OAK)
        if i+1<n:
            beam((u,-.958,v),(u+(w-.317)/(n-1),y-.281,v),.089,OAK)

def _water_house():
    _stone(4.146,1.28,.272)
    _stair(3.182,1.326,1.599,.274,1.314,7,.31)
    _deck(-.986,2.032,.272,6.224,1.743,4)
    box(0,.272,-1.076,7.686,3.146,3.978,LIME)
    box(0,.272,-1.076,7.74,.342,4.036,ASH)
    # Tiered fire walls, each capped by a row of blue-grey tiles.
    _roof(0,3.331,-1.076,7.778,4.451,1.309,32,lift=.061)
    for s in BOTH:
        x=s*3.892
        for i,level in enumerate((3.747,4.263,4.891,4.263,3.747)):
            z=-1.076+(i-2)*.887
            box(x,.273,z,.248,level-.273,.887,tint(LIME,1-.009*(i%2)))
            box(x,level-.126,z,.294,.078,.902,0xb4ad98)
            box(x,level-.039,z,.352,.086,.933,TILE)
            box(x,level+.047,z,.241,.079,.937,INK)
            for k in range(5):
                box(x,level+.111,z+(k-2)*.185,.292,.042,.046,ASH)
        _moongate(x+s*.124,2.144,-1.076,s)
        for j in range(2):
            v=-1.076+(2*j-1)*1.446
            _side(x+s*.14,1.553,v,.389,.988,TILE)
            for k in BOTH:
                _side(x+s*.153,1.609,v+.079*k,.077,.864,0x909489)
        _window(s*1.861,1.133,-3.136,2.39,1.458,9)
    # A shaded gallery opens onto the wooden deck. Steps occupy the last bay.
    for i in range(3):
        x=-2.879+i*1.963
        _window(x,.858,.929,1.769,1.522,6,OAK,True)
        box(x,.356,.974,1.811,.441,.122,OAK)
        for s in BOTH:
            _pane(x+s*.421,.406,1.041,.739,.317,TEAK)
        _window(x,2.572,.941,1.792,.499,6)
    _window(2.976,.311,.943,1.279,2.048,6,OAK,True)
    _window(2.976,2.57,.943,1.441,.516,5)
    box(2.976,.341,1.014,1.258,.516,.098,TEAK)
    box(2.976,.272,1.098,1.473,.094,.312,ROCK)
    box(2.976,.355,1.091,.064,1.952,.081,OAK)
    for x in (-3.772,-1.894,.067,2.021,3.725):
        box(x,.272,.96,.138,3.021,.152,OAK)
    box(0,3.192,.94,7.579,.166,.192,OAK)
    _roof(-.981,2.465,.804,6.457,2.446,.747,26,front=True)
    for i in range(4):
        x=-3.935+i*1.969
        _post(x,2.667,.272,2.154)
        beam((x,2.263,2.681),(x,2.757,.967),.067,OAK)
    box(-.981,2.289,2.667,6.114,.124,.174,TEAK)
    _rail(-4.01,2.796,1.924,2.796,.272,6,OAK)
    _rail(-4.01,1.238,-4.01,2.796,.272,2,OAK,True)
    for x in (-3.513,1.556):
        _lantern(x,2.324,2.719,.16)
    _bamboo(-3.381,.272,1.691)
    # A low bench is built into the railing, leaving the landing clear.
    box(.062,.646,2.512,2.817,.082,.34,TEAK)
    for x in (-1.16,1.234):
        box(x,.272,2.512,.115,.382,.248,OAK)
    for s in BOTH:
        u=3.182+s*.835
        box(u,-1.4,1.46,.163,1.902,.192,GRANITE)
        box(u,-1.4,3.292,.163,.621,.192,GRANITE)

def _tea_set(x,y,z):
    for s in BOTH:
        for d in BOTH:
            box(x+s*.38,y,z+d*.277,.062,.669,.062,OAK)
        box(x+s*.79,y+.363,z,.305,.066,.589,TEAK)
        for d in BOTH:
            box(x+s*.79,y,z+d*.221,.21,.364,.053,OAK)
    box(x,y+.639,z,.986,.084,.773,TEAK)
    for d in BOTH:
        bulb(x+d*.336,y+.772,z+.066,.071,.057,LIME,5)
    bulb(x,y+.815,z-.047,.135,.112,JADE,7)
    bulb(x,y+.918,z-.047,.053,.033,LIME,5)
    beam((x+.076,y+.831,z-.047),(x+.221,y+.898,z-.047),.046,JADE,.026)

def _teahouse():
    _stone(3.99,1.211,.203)
    _deck(0,2.172,.203,7.935,2.143,5)
    box(0,.203,-1.141,6.798,2.47,3.87,0xd1bea0)
    box(0,2.653,-.486,7.706,.187,5.192,LACQUER)
    box(0,2.84,-.873,6.276,2.398,3.841,0xdec9a5)
    box(0,5.209,-.279,7.713,.331,4.438,LACQUER)
    box(0,5.267,-.279,7.776,.092,4.571,TEAK)
    for i in range(3):
        u=(i-1)*2.204
        _window(u,.873 if i!=1 else .331,.82,2.015,1.51 if i!=1 else 2.052,6,OAK)
        _window(u*.946,3.154,1.061,1.924,1.814,6,TEAK,True)
        _window(u*.946,3.41,-2.816,1.798,1.248)
        _window(u,.949,-3.105,1.814,1.353)
    for s in BOTH:
        for i in range(2):
            z=-1.899+i*1.887
            _side(s*3.155,3.145,z,1.65,1.774,OAK)
            _side(s*3.166,3.237,z,1.458,1.573,RICE)
            _side(s*3.412,1.012,z,1.421,1.22,TEAK)
            for k in range(5):
                v=z+(k-2)*.275
                _side(s*3.18,3.184,v,.046,1.71,OAK)
                _side(s*3.426,1.094,v,.112,1.046,0xbca47c)
            for dy in (.381,.861,1.313):
                _side(s*3.197,3.19+dy,z,1.622,.055,OAK)
        _rail(3.704*s,-2.814,3.704*s,1.973,2.839,4,CINNABAR,True)
        for z in (-2.752,-.584):
            _post(s*3.627,z,2.841,2.445,CINNABAR)
        _tea_set(s*2.151,.203,1.709)
        _rail(s*3.82,1.26,s*3.82,3.141,.203,2,OAK,True)
        _rail(s*3.82,3.141,s*.893,3.141,.203,3,OAK)
    _rail(-3.704,1.973,3.704,1.973,2.839,8,CINNABAR)
    for i in range(4):
        x=(i-1.5)*2.42
        _post(x,2.635,.203,2.103,OAK)
        _post(x,1.834,2.84,2.446,CINNABAR)
        box(x,5.165,1.849,.469,.121,.432,TEAK)
    for y,z in ((2.187,2.645),(5.137,1.868)):
        box(0,y,z,7.731,.175,.204,LACQUER)
        box(0,y+.018,z+.103,7.761,.036,.046,LEAF)
    _roof(0,2.386,1.012,8.44,2.059,.542,22,front=True,lift=.199)
    _roof(0,5.302,-.279,8.894,6.246,1.639,26,.568,lift=.333)
    for s in BOTH:
        _lantern(s*2.471,5.201,1.872,.212)
        _lantern(s*1.608,2.2,2.669,.169)
    # Black lacquer sign, a gold hairline and a vermilion hanging tea flag.
    box(0,4.511,1.933,1.285,.783,.122,LACQUER)
    _pane(0,4.558,2,1.19,.686,LEAF)
    _pane(0,4.583,2.011,1.141,.634,INK)
    _writing(0,4.896,2.03,.579,'茶',LEAF)
    beam((3.625,4.811,1.862),(4.689,4.806,2.061),.045,LACQUER)
    beam((3.648,4.463,1.854),(4.113,4.809,1.943),.038,TEAK)
    _pane(4.246,3.314,1.984,.737,1.479,VERMILION)
    _pane(4.246,3.46,1.992,.614,1.206,RICE)
    _writing(4.246,4.112,2.008,.614,'茶',LACQUER)
    for i in range(6):
        u=3.882+.122*i
        tri((u,3.318,1.984),(u+.116,3.318,1.984),(u+.078,3.141,2.039),VERMILION)

def _doors(z,y,w,h,c,studs=False):
    """Panel doors with raised strapping, brass bosses and forged ring pulls."""
    box(0,y,z,w+.116,h,.124,INK)
    for i in range(12):
        _pane(w*((i+.5)/12-.5),y+.013,z+.066,w/12-.012,h-.035,tint(c,.947+.109*sin(i*1.64)))
    for s in BOTH:
        u=s*w*.25
        box(u,y+.054,z+.075,w*.5-.025,.123,.071,LACQUER)
        box(u,y+h-.147,z+.075,w*.5-.025,.118,.071,LACQUER)
        for d in BOTH:
            box(u+d*(w*.25-.051),y,z+.085,.067,h,.049,LACQUER)
        if studs:
            for j in range(4):
                v=y+(.175+.218*j)*h
                box(u,v,z+.085,w*.5-.011,.064,.065,INK)
                for i in range(4):
                    bulb(u+(i-1.5)*w*.102,v+.033,z+.134,.034,.034,LEAF,4)
        else:
            for v in (y+.712,y+h-.58):
                box(u,v,z+.085,w*.5-.089,.088,.054,LACQUER)
        a=s*.178
        b=y+h*.476
        bulb(a,b,z+.124,.107,.096,0x987442,7,rz=.634)
        for i in range(10):
            def ring(t):
                return a+cos(t)*.087,b-.098+sin(t)*.114,z+.194
            beam(ring(i*pi/5),ring((i+1)*pi/5),.019,LEAF,n=3)

def _awning(x):
    colors=(0x365565,0x3a596b,0x54717b,0x435e6a)
    for s in BOTH:
        u=x+s*1.124
        beam((u,1.981,1.316),(u,2.553,2.791),.041,TEAK)
        beam((u,2.966,1.316),(u,2.553,2.791),.048,OAK)
    beam((x-1.226,2.553,2.791),(x+1.226,2.553,2.791),.048,LACQUER)
    def p(i,j):
        return x+2.416*(i/10-.5),2.991-j*.436-.083*sin(j*pi),1.31+1.526*j
    for i in range(10):
        c=colors[i%4] if i not in (1,8) else 0xbaa88b
        for k in range(3):
            q(p(i,k/3),p(i+1,k/3),p(i+1,(k+1)/3),p(i,(k+1)/3),c)
        a,b,v=p(i,1)
        u=a+.2416
        q((a,b,v),(u,b,v),(u,b-.197,v+.011),(a,b-.197,v+.011),tint(c,.88))
        tri((a,b-.197,v+.011),(u,b-.197,v+.011),((a+u)/2,b-.278,v+.021),c)

def _scrollwork(z):
    """Grey stone pilasters and a moulded, broken pediment above the shop door."""
    for s in BOTH:
        u=s*1.079
        box(u,.318,z,.316,2.66,.439,SAND)
        for k in range(6):
            box(u,.677+.324*k,z+.221,.298,.303,.059,tint(0xbdb4a1,.985+.047*sin(k*2)))
        for y,w,h in ((.323,.486,.211),(.531,.407,.152),(2.626,.411,.102),(2.728,.501,.154)):
            box(u,y,z,w,h,.536,GRANITE)
        box(u,3.209,z+.068,.195,.313,.304,SAND)
        bulb(u,3.581,z+.068,.117,.149,GRANITE,6)
    for y,w,h,depth,c in ((2.874,2.61,.302,.561,SAND),(3.172,2.761,.098,.616,GRANITE),
                           (3.269,2.572,.051,.579,LIME)):
        box(0,y,z,w,h,depth,c)
    for j in range(18):
        a=j*pi/18
        b=a+pi/18
        def p(t,r,v):
            return 1.003*r*cos(t),3.291+.623*r*sin(t),z+v
        q(p(a,.866,.25),p(b,.866,.25),p(b,1,.25),p(a,1,.25),tint(GRANITE,1.11+.071*sin(j)))
        tri((0,3.291,z+.208),p(a,.872,.208),p(b,.872,.208),0xbcb19b)
        q(p(a,1,.25),p(b,1,.25),p(b,1,-.128),p(a,1,-.128),GRANITE)
        q(p(a,.866,.25),p(b,.866,.25),p(b,.866,.207),p(a,.866,.207),ROCK)
        beam(p(a,1,.25),p(b,1,.25),.051,LIME)
        beam(p(a,.866,.25),p(b,.866,.25),.025,ROCK,n=3)
        if j%2:
            tri((0,3.316,z+.216),p(a,.819,.216),p(b,.819,.216),0x908b79)
    box(0,3.687,z+.253,.155,.329,.152,LIME)
    box(0,3.347,z+.227,.531,.364,.102,SAND)
    bulb(0,3.517,z+.306,.137,.142,0xa88554,8,rz=.47)

def _draper():
    _stone(4.375,2.876,.312)
    _stair(0,2.931,2.578,.313,.654,3,.218)
    # Cool brick, rusticated stonework and dark timber bays beside the entrance.
    brick=0x757570
    box(0,.312,-.894,8.213,3.804,4.348,brick)
    box(0,.316,-.894,8.282,.291,4.408,ROCK)
    _roof(0,4.081,-.878,8.471,4.832,1.032,30,lift=.044)
    for s in BOTH:
        x=s*4.093
        box(s*3.961,.321,1.351,.497,3.757,.178,brick)
        for i in range(3):
            box(x,.315,-.871+(i-1)*1.535,.243,4.18 if i!=1 else 4.988,1.536,brick)
            y=4.495 if i!=1 else 5.303
            box(x,y,-.871+(i-1)*1.535,.361,.126,1.599,INK)
            box(x,y-.118,-.871+(i-1)*1.535,.312,.111,1.548,SAND)
        for j in range(13):
            for d in BOTH:
                w=.318 if j%2 else .503
                _side(s*4.228,.336+j*.288,-.875+d*(2.309-w/2),w,.261,tint(GRANITE,1.05+.07*cos(j)))
            _pane(s*(4.214-w/2),.336+j*.288,1.449,w,.262,tint(GRANITE,1.05+.07*cos(j)))
        _window(2.093*s,1.237,-3.081,1.986,1.711,8)
        for j in range(2):
            v=-1.803+j*1.858
            _side(s*4.224,1.448,v,.912,1.723,INK)
            for k in BOTH:
                _side(s*4.243,1.527,v+k*.201,.343,1.511,0xb6aa93)
            for k in range(3):
                _side(s*4.251,1.927+.349*k,v,.914,.039,INK)
            box(s*4.264,1.381,v,.163,.099,1.104,GRANITE)
        u=2.563*s
        _pane(u,.602,1.298,2.34,2.425,LACQUER)
        _window(u,2.036,1.324,2.212,.742,8)
        _window(u,3.159,1.307,1.932,.679,9)
        box(u,3.878,1.325,2.303,.102,.191,SAND)
        for k in range(9):
            box(u+(k-4)*.252,3.971,1.351,.127,.128,.212,GRANITE)
        for d in BOTH:
            box(u+d*1.136,.311,1.398,.137,2.779,.217,TEAK)
        for k in range(4):
            box(u,.683+.411*k,1.431,2.137,.051,.313,TEAK)
        # Bolts of silk on the shelves and hanging over the counter edge.
        hues=(0xa65b47,0x7e8e72,0xcdaf73,0xc6a598,0x778d93,0x977378)
        for row in range(3):
            for k in range(6):
                a=u+(k-2.5)*.327
                c=hues[(k+row+(2 if s<0 else 0))%6]
                box(a,.735+row*.411,1.481,.288,.314,.213,c)
                _pane(a,.809+row*.411,1.598,.283,.047,0xe4cfa7)
        box(u,.312,1.926,2.212,.716,.608,OAK)
        box(u,1.024,1.93,2.302,.081,.699,TEAK)
        for k in range(5):
            a=u+(k-2)*.412
            c=hues[(k+(1 if s<0 else 0))%6]
            beam((a-.182,1.208,1.958),(a+.182,1.208,1.958),.121,c,n=8)
            for side in BOTH:
                u0=a+.182*side
                def roll(j):
                    t=(j+.5)*pi/4
                    return (u0,1.208-.121*sin(t),1.958+.121*cos(t))
                for j in range(8):
                    tri((u0,1.208,1.958),roll(j),roll(j+1),tint(c,1.17))
            q((a-.172,1.223,1.994),(a+.172,1.223,1.994),(a+.172,1.117,2.304),(a-.172,1.117,2.304),c)
            _pane(a,.559+.078*cos(k),2.304,.344,.559-.078*cos(k),c)
            _pane(a,.613+.078*cos(k),2.313,.344,.038,RICE)
        _awning(u)
    _doors(1.355,.413,1.743,2.409,0x383333)
    _scrollwork(1.469)
    box(0,.313,1.754,1.986,.141,.723,GRANITE)
    # A wood-framed fabric sign, hung high enough to clear the awning.
    box(-2.548,3.11,1.406,.194,.826,.292,OAK)
    box(-2.548,3.077,1.555,.887,.896,.143,LACQUER)
    _pane(-2.548,3.124,1.638,.797,.81,LEAF)
    _pane(-2.548,3.16,1.65,.732,.735,0x3a5058)
    _writing(-2.548,3.528,1.667,.671,'布',RICE)
    for x in (-1.551,1.551):
        _lantern(x,2.518,2.733,.132)

def _sack(x,y,z,j):
    c=(0xcbb58a,0xb49a6b,0xbfa87c)[j%3]
    def p(i,k):
        t=i*pi/4
        r=(.236,.325,.3,.117,.154)[k]
        return x+r*cos(t)+.031*k,y+(.003,.133,.391,.557,.659)[k],z+r*.741*sin(t)
    for i in range(8):
        for k in range(4):
            q(p(i,k),p(i+1,k),p(i+1,k+1),p(i,k+1),tint(c,1+.051*cos(i*1.84)+.028*k))
        tri(p(i,4),p(i+1,4),(x+.119,y+.571,z),0x9a8057)
    beam((x+.113,y+.521,z),(x+.116,y+.564,z),.166,OAK,n=6)
    _pane(x+.05,y+.166,z+.244,.1,.189,0x98674a)

def _vent(x,y,z,w,h):
    _pane(x,y,z,w,h,INK)
    for i in range(6):
        u=x+(i-2.5)*w/6
        _pane(u,y,z+.016,.052,h,0x99856b)
    for d in BOTH:
        box(x,y+h*.5+d*h*.511,z+.035,w+.143,.089,.142,SAND)
        box(x+d*w*.5,y,z+.029,.067,h,.098,GRANITE)
    box(x,y+.495*h,z+.061,w,.045,.085,ROCK)

def _granary():
    _stone(4.407,2.531,.737)
    # Twin loading tracks and a stone ramp down to the towpath.
    for s in BOTH:
        a=s*1.112
        q((a,.764,2.511),(a,.764,2.675),(a,-.083,3.591),(a,-1.399,3.591),ROCK)
        tri((a,.764,2.511),(a,-1.399,3.591),(a,-1.399,2.511),ROCK)
        beam((s*1.087,.779,2.652),(s*1.087,-.061,3.588),.065,SAND)
    q((-1.112,.764,2.511),(1.112,.764,2.511),(1.112,.764,2.675),(-1.112,.764,2.675),SAND)
    q((-1.112,.764,2.675),(1.112,.764,2.675),(1.112,-.083,3.591),(-1.112,-.083,3.591),GRANITE)
    _pane(0,-1.399,3.591,2.224,1.318,ROCK)
    for i in range(8):
        f=(i+.5)/8
        beam((-1.077,.769-.847*f,2.675+.916*f),(1.077,.769-.847*f,2.675+.916*f),.023,ROCK)
    brick=0xa35039
    box(0,.737,-.857,7.928,3.681,4.116,brick)
    box(0,.739,-.857,8.012,.427,4.226,0x735e50)
    _roof(0,4.281,-.857,9.118,5.302,1.496,34,lift=.159)
    # Solid brick gables beneath the oversailing roof, with pale verge strips.
    for s in BOTH:
        x=s*3.964
        for d in BOTH:
            def p(f,b=False):
                return x,4.403 if b else 4.31+1.496*(1-.79*f)**1.46,-.857+2.059*d*f
            for i in range(4):
                a=p(i/4);b=p((i+1)/4)
                q(a,b,p((i+1)/4,True),p(i/4,True),brick)
                beam(a,b,.087,SAND)
        for j in range(3):
            z=-.857+1.87*(j-1)
            box(s*4.023,.742,z,.359,3.489,.448,0x8a4131)
            box(s*4.023,.743,z,.411,.484,.554,GRANITE)
        for d in BOTH:
            v=-.857+.916*d
            _side(s*3.979,2.836,v,.688,.923,LACQUER)
            for k in range(4):
                _side(s*3.992,2.836,v+(k-1.5)*.16,.049,.925,0x957b57)
            box(s*4.009,2.783,v,.174,.096,.822,SAND)
            box(s*4.009,3.752,v,.174,.096,.822,SAND)
        for z in (1.222,-2.947):
            for u in (1.413,3.722):
                x=s*u
                box(x,.744,z,.367,3.478,.356,CINNABAR)
                box(x,.738,z,.519,.45,.495,ROCK)
                box(x,1.179,z,.534,.121,.519,GRANITE)
                box(x,3.991,z,.534,.121,.519,0xb8754b)
        _vent(s*2.585,2.521,1.228,1.226,.991)
        box(s*2.585,3.609,1.31,1.542,.081,.311,INK)
        for i in range(2):
            u=s*(2.011+i*1.026)
            _pane(u,2.576,-2.944,.657,.949,INK)
            for k in range(4):
                _pane(u+(k-1.5)*.155,2.576,-2.957,.046,.949,SAND)
        box(s*4.183,4.184,-.857,.173,.167,4.642,TEAK)
    for z in (1.389,-3.122):
        box(0,4.036,z,8.127,.212,.209,LACQUER)
        box(0,4.103,z,8.38,.059,.237,0xc1905b)
    _doors(1.361,.794,2.334,2.576,0x723d2d,True)
    box(0,.738,1.539,2.353,.108,.439,SAND)
    box(0,3.379,1.457,2.749,.113,.354,TEAK)
    box(0,3.439,1.48,1.049,.681,.134,LEAF)
    _pane(0,3.484,1.559,.964,.599,INK)
    _writing(0,3.78,1.569,.54,'仓',LEAF)
    # A raised roof monitor ventilates the grain, dark louvers below its cap.
    box(0,5.319,-.857,3.893,.833,.915,CINNABAR)
    for z in (-.384,-1.329):
        _pane(0,5.657,z,3.61,.433,INK)
        for j in range(13):
            box((j-6)*.271,5.671,z,.067,.406,.067,SAND)
    _roof(0,6.123,-.857,4.29,1.409,.543,14,lift=.077)
    for s in BOTH:
        for j in range(3):
            _sack(s*(1.871+j*.699),.741,1.738,j+int(s))
        for j in range(2 if s<0 else 1):
            _sack(s*(2.273+j*.712),.741,2.229,j+1)

def home(j):
    """Water house, tea pavilion, draper's shop and canal granary."""
    if j not in range(4):
        raise ValueError('Expected a canal building number in the range 0..3')
    (_water_house,_teahouse,_draper,_granary)[j]()
