from craft import *
import craft, shutil, towers, fleet, haulers
from ground import height,H,wet,sites
from ground import DT,route,detail
import bridges,grove,canalboats,quayside,gongchen,canaltowers,sluice
from ground import idx,corridor,sites
from collections import Counter
from scipy.spatial import cKDTree
folder=Path('demo/cache')
folder.mkdir(exist_ok=True,parents=True)
R.seed(811)
rng=np.random.default_rng(838)
library={};objects=[];cast=[];stops=[];anchors=[];foot=[];plants=[];docks=[]
def consume():
    space()
    fs=np.zeros(len(allFaces),DT)
    fs['p']=np.float32([f[:3] for f in allFaces])
    col=np.uint32([f[3] for f in allFaces])
    fs['color']=(col[:,None]>>[16,8,0])&255
    fs['id']=[f[4] for f in allFaces]
    allFaces.clear()
    a,b,c=fs['p'].transpose(1,0,2)
    return fs[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7]
def define(key,f,*args):
    if key not in library:
        staged=allFaces[:];allFaces.clear()
        space();f(*args);library[key]=consume();allFaces.extend(staged)
def place(key,x,y,z,a=0,s=1,kind='set'):
    objects.append((key,x,y,z,a,s,kind))
def prepare():
    for kind in ['house','hut','pavilion','tower']:
        for j in range(5):define(kind+str(j),building,kind,j)
    for kind in ['willow','round','pine','bare','bamboo']:
        for j in range(10):define(kind+str(j),grove.tree,kind,j)
    for j in range(10):define('guest'+str(j),actor,j)
    for j in range(8):define('boat'+str(j),junk,j>=4,j%4)
    for j in range(6):
        define('stone'+str(j),grove.stone,j)
        define('reed'+str(j),grove.reeds,j)
    for j in range(3):define('duck'+str(j),teal,j)

def xy(x,z,a,i,j):return x+i*cos(a)-j*sin(a),z+i*sin(a)+j*cos(a)
def clear(x,z,r,ls):
    return all((x-u)**2+(z-v)**2>(rr+r)**2 for u,v,rr in ls)
def person_at(x,y,z,a,s,j=None):
    if j is None:j=R.randrange(8)
    place('guest'+str(j),x,y,z,a,s,'people')

def support(x,z,y,s,a):
    space(x,z,a)
    for k in [-1.55,0,1.55]:
        for m in [-1.11,1.11]:
            u,v=xy(x,z,a,k*s,m*s)
            h=height(u,v)-.24*s
            beam((k*s,h,m*s),(k*s,y,m*s),.128*s,wood,n=4)
        beam((k*s,y-.159*s,-1.31*s),(k*s,y-.159*s,1.31*s),.115*s,wood)
    space()
def lodge(number,x,z,s,a,kind):
    
    best=None;score=1e4
    def search(rad,count):
        nonlocal score,best
        for i in range(count):
            d=rad*sqrt(i/count)
            u,v=xy(x,z,i*2.39996,d,0)
            if not detail(u,v) or height(u,v)<.065 or not clear(u,v,2.18*s,foot) or not clear(u,v,2.17*s,stops):continue
            heights=[height(*xy(u,v,a,dx*s,dz*s)) for dx in [-1.76,-.9,0,.9,1.76] for dz in [-1.27,0,1.27]]
            lo,hi=min(heights),max(heights)
            if lo<.04 or hi-lo>s*1.24:continue
            effort=d*.146+(hi-lo)*.94
            if effort<score:
                score=effort;best=(u,v,lo,hi)
            if effort<d*.146+.02:break
    search(11,124)
    if not best:search(16,261)
    if best is None:raise ValueError((x,z))
    x,z,lo,hi=best
    foot.append((x,z,s*2.23));y=hi+.135*s
    place(kind+str(number%5),x,y,z,a,s,'building')
    if y-lo>.69*s:support(x,z,y,s,a)
    else:
        space(x,z,a)
        box(0,lo-.24*s,0,3.58*s,y-lo+.24*s,2.57*s,0x99876a)
        space()
    return x,z

def trail(points,r):
    last=None
    for (x,z),(u,v) in zip(points,points[1:]):
        d=math.dist((x,z),(u,v))
        a=atan2(v-z,u-x)
        for t in np.linspace(0,d,max(3,int(d*4))):
            pts=[xy(x,z,a,t,k*r) for k in [-.5,.5]]
            pts=[(i,height(i,j)+.025,j) for i,j in pts]
            if min(p[1] for p in pts)<.052:last=None;continue
            if last:q(*last,*reversed(pts),0xcab998)
            last=pts
def save():
    np.savez(folder/'library.npz',**library)
    ship=0;out=folder/'land.bin'
    shutil.copyfile(folder/'t.bin',out)
    with out.open('ab') as stream:
        for key,x,y,z,a,s,k in objects:
            f=library[key].copy()
            c=cos(a);b=sin(a)
            f['p']=(f['p']@np.float32([[c,0,b],[0,1,0],[-b,0,c]]))*s+np.float32([x,y,z])
            
            if k=='people':
                f['g']=3+len(cast);cast.append((x,y,z,0.))
            if k=='boat':
                f['g']=1;f['uv'][:,:4]=[ship,round(x*8),round(z*10),round(a*1000)];ship+=1
            f.tofile(stream)
    np.asarray(cast,'<f4').tofile(folder/'actors.bin')
    print(Counter(i[-1] for i in objects),out.stat().st_size//56,'faces')
    (folder/'objects.json').write_text(json.dumps(objects))
    (folder/'stops.json').write_text(json.dumps([anchors,docks]))

def teal(j):
    plumage=[0x685b49,0x493f32,0xe2daca][j]
    bulb(0,.084,0,.295,.154,plumage,7,rz=.52)
    for s in (-1,1):
        bulb(-.034,.12,.095*s,.189,.092,0x393833,5,rz=.41)
    beam((.15,.14,0),(.206,.26,0),.073,plumage)
    bulb(.212,.27,0,.092,.094,0x343832 if j!=2 else plumage,6)
    bulb(.317,.25,0,.066,.025,0xc7834b,6,rz=.65)
    for i in (-1,1):tri((-.38,.21,.037*i),(-.2,.084,-.09*i),(-.16,.2,.096*i),plumage)

def stand(x,z,a,w,d,base):
    space(x,z,a)
    low=min(height(*xy(x,z,a,u*w,v*d)) for u in (-.5,0,.5) for v in (-.5,0,.5))
    box(0,low-.11,0,w,base-low+.11,d,0x867764)
    box(0,base-.16,0,w+.19,.16,d+.15,0xbbaa8a)
    for side in [-1,1]:
        for i in np.arange(-w/2+.25,w/2,.53):
            if abs(i)<1.23:continue
            box(i,base-.529,side*d/2,.497,.338,.068,tint(0x887767,un(.87,1.18)))
        for j in range(4):
            box(0,base-.102*(j+1),side*(d*.5+.124+j*.22),2.23,.102,.25,0xa79880)
    space()
def monument(j,x,z,a,k):
    w,d=[(5,5),(8.15,8.15),(8.98,7),(11.72,6.22),(17.63,5.46),(9.2,9.2),(9.7,9.7),(15.25,7.65),(9.6,7.4),(9.6,7.4),(9.6,7.4),(9.6,7.4)][j]
    w*=k;d*=k
    best=100
    for n in range(363):
        u,v=xy(x,z,n*2.39996,.91*sqrt(n),0)
        if not detail(u,v) or not clear(u,v,max(w,d)*.61,foot+stops):continue
        h=[height(*xy(u,v,a,b*w,c*d)) for b in [-.5,-.25,0,.25,.5] for c in [-.5,0,.5]]
        score=(max(h)-min(h))*.76+.101*sqrt(n)
        if min(h)<.05:continue
        if score<best:best=score;point=(u,v,max(h)+.224,min(h))
    if best==100:return
    x,z,y,lo=point
    if best==100:return
    name='landmark'+str(j)
    stand(x,z,a,w,d,y)
    place(name,x,y,z,a,k,'building')
    foot.append((x,z,max(w,d)*.604))
    print('tower',j,round(x,1),round(z,1),round(y,2),round(y-lo,2))
def riverline(path,i,side):
    x,z=path[i];u,v=path[i+4]-path[i-4]
    a=atan2(v,u)+(pi if side<0 else 0)
    # Face into the river, +Z local. Advance from the centre to the first dry cell.
    for r in np.arange(2.,34,.19):
        px,pz=xy(x,z,a,0,-r)
        if height(px,pz)>.078 and height(*xy(x,z,a,0,-r-1.28))>.078:
            return float(px),float(pz),a
    return None
def pier(j,x,z,a,L):
    a+=pi/2
    x,z=xy(x,z,a,-.43,0)
    h=max(height(x,z)+.105,.48)
    if h>1.35 or height(x,z)<.015 or height(*xy(x,z,a,L-.95,0))>0:return
    if not clear(x,z,1.5,foot+stops) or not detail(x,z):return
    if min(height(*xy(x,z,a,p,0)) for p in (-.5,0))<.041:return
    if any(height(*xy(x,z,a,p,0))>.002 for p in np.linspace(L*.48,L,6)):return
    j=len(docks)
    name='pier'+str(j)
    define(name,bridges.pier,L,h,j%4)
    place(name,x,0,z,a,1,'set')
    docks.append((x,z,a,L,h))
    for d in np.arange(-.3,L+.45,.5):stops.append((*xy(x,z,a,d,0),1.15))
    u,v=xy(x,z,a,L-1.12,.0)
    person_at(u,h,v,a-pi/2,.79,[1,9,3,7,5,0,4,8][j%8])
    if j%3:
        u,v=xy(x,z,a,L*.285,.04)
        person_at(u,h,v,a+pi/2,.75,3)
def bend(name):
    i=idx[name];x,z=route[i];u,v=route[min(len(route)-1,i+5)]-route[max(i-5,0)]
    return x,z,atan2(v,u)
def frame(name,u,v):
    x,z,a=bend(name)
    return xy(x,z,a,u,v)
def settings():
    x,z,a=bend('Gongchen')
    define('Gongchen',gongchen.build)
    place('Gongchen',x,0,z,a+pi/2)
    anchors.append((x,z,a+pi/2,25.2))
    for i in range(-12,13,2):stops.append((*xy(x,z,a,0,i),2.02))
    for j in range(20):
        r=-11+j*1.13
        u,v=xy(x,z,a+pi/2,r,[.63,-.56,.08,-.65][j%4])
        person_at(u,gongchen.deck(r),v,a+(pi if j%3 else 0),un(.75,.95))
    # The low black-awning boat rows through the middle opening.
    place('barque',x,0,z,a,.84,'boat')
    for i in range(-18,19,2):stops.append((*xy(x,z,a,i,0),1.95))
    define('gates',sluice.lock)
    for name in ['Qingjiang','Nanwang']:
        x,z,a=bend(name)
        place('gates',x,0,z,a-pi/2)
        for r in range(-13,14,2):
            for d in [-7,-3,0,3,7]:stops.append((*xy(x,z,a,r,d),3.55))
        place('raft1',x,0,z,a,.74,'boat')
    for j,name in enumerate(['Tangqi','Jiaxing','Pingwang','Wuxi','Changzhou','Dan','Shaobo','Baoying','Hexia','Suqian','Taierzhuang','Jining','Liaocheng','Linqing','Dezhou','Cangzhou','Xiqing','Wuqing','Gaobeidian']):
        x,z,a=bend(name);a+=pi/2
        def side(n):
            for d in np.arange(2,14,.2):
                if min(height(*xy(x,z,a,(d+t)*n,zz)) for t in (0,.67) for zz in (-.6,0,.6))>.045:return d+.65
        l=side(-1);r=side(1)
        if not l or not r:continue
        x,z=xy(x,z,a,-l,0)
        h0=height(x,z)+.155;h1=height(*xy(x,z,a,l+r,0))+.155
        if max(h0,h1)>1.43:continue
        key='span'+str(j);args=[l+r,h0,h1,'wood' if j in (3,7,11,17) else 'arch']
        define(key,bridges.bridge,*args);place(key,x,0,z,a)
        anchors.append((x,z,a,l+r))
        for t in np.linspace(0,l+r,13):stops.append((*xy(x,z,a,t,0),1.23))
        for i,t in enumerate(np.arange(1,l+r-1,1.58)):
            person_at(*[xy(x,z,a,t,.15*(-1)**i)[0],bridges.deck(t,*args),xy(x,z,a,t,.15*(-1)**i)[1]],a+(-1)**i*pi/2,un(.64,.79))
    print('crossings',len(anchors),'locks 2')

def inns(fronts):
    for x,z,a in fronts:
        x,z=xy(x,z,a,1.48,1.49)
        y=height(x,z)
        if y<.08 or not clear(x,z,.6,foot+stops):continue
        space(x,z,a)
        beam((0,y-.2,0),(0,y+3.6,0),.056,wood,n=5)
        beam((-.42,y+3.33,0),(1.34,y+3.33,0),.046,wood)
        # Forked silk banner, with a brush-stroked 酒.
        q((.19,y+3.3,0),(1.16,y+3.3,0),(1.25,y+1.71,0),(.27,y+1.71,0),0x9c3827)
        q((.263,y+3.2,.012),(1.1,y+3.2,.012),(1.16,y+1.83,.012),(.33,y+1.83,.012),0xe3c893)
        for i,b in enumerate([2.87,2.57,2.12]):beam((.415,y+b,.04),(.489,y+b-.078,.04),.032,0x352b27)
        for b in [2.06,2.31,2.77,2.97]:beam((.6,y+b,.04),(1.008,y+b,.04),.026,0x352b27)
        for u in [.609,1.0]:beam((u,y+2.06,.04),(u,y+2.77,.04),.026,0x352b27)
        for u in [.75,.89]:beam((u,y+2.97,.04),(u-.026,y+2.453,.04),.023,0x352b27)
        space();stops.append((x,z,.7))
def village():
    # Banks are laid out in the moving northbound frame of the channel.
    important=[
       ('Gongchen',0,19,-23,.78),('Huqiu',6,-3,19,.88),('Yangzhou',7,3,-16,.84),
       ('Tongzhou',5,2,19,.86),('Beijing',4,-6,-13,.79),('Tianjin',4,6,15,.76),
       ('Linqing',0,15,14,.71),('Nanwang',3,3,-17,.62),('Qingjiang',4,-8,19,.58),
       ('Taierzhuang',4,-15,17,.62),('Zhenjiang',0,9,14,.71),('Gaoyou',3,9,13,.63),
       ('Jiaxing',3,14,15,.62),('Suzhou',4,11,-16,.68),('Wuxi',3,-5,-15,.67),
       ('Qingkou',0,1,-16,.61),('Dezhou',3,5,14,.65)]
    for tag,j,x,z,k in important:
        monument(j,*frame(tag,x,z),bend(tag)[2]+(pi if z>0 else 0),k)
    for tag in ['Gongchen','Suzhou','Yangzhou','Qingjiang','Taierzhuang','Nanwang','Tianjin','Tongzhou','Linqing']:
        for i,(u,v) in enumerate([(-11,-15),(12,-15),(1,15),(-16,15),(20,15)]):
            k=(i%3 if idx[tag]<3500 else (3 if i!=1 else 2))
            monument(k+8,*frame(tag,u,v),bend(tag)[2]+(pi if v>0 else 0),.72+.04*(i%3))
    villas=[];fronts=[]
    group=[]
    for tag,i in idx.items():
        if i<15 or i>len(route)-13 or tag in ('River','Luoma','Weishan','Dushan','Hang','Wulin','Huqiu'):continue
        if tag in ('Gongchen','Suzhou','Yangzhou','Tianjin','Tongzhou','Qingjiang','Taierzhuang','Nanwang','Linqing'):
            for off,sign in [(-22,1),(4,1),(23,1),(-20,-1),(9,-1),(22,-1)]:
                group.append((tag,off,sign,pick(['hHcHH','HcHh','hHHc'])))
        else:group.append((tag,7 if i%3==0 else -5,1 if i%2 else -1,pick(['hH','HHc','cH','hhc'])))
    for index,off,side,names in group:
        path=route;i=idx[index]+off
        shore=riverline(path,i,side)
        if not shore:continue
        u,v,a=shore
        if (len(villas)%3==0 or index in ('Gongchen','Tongzhou','Yangzhou','Suzhou','Qingjiang')):
            pier(len(villas),u,v,a,4.25+.45*(len(villas)%4))
        x,z=xy(u,v,a,0,-4.17)
        villas.append((x,z,a,names))
        rooms=[]
        for j,ch in enumerate(names):
            u,v=xy(x,z,a,[0,-3.95,3.97,-.4,4.14,-4.16][j],[0,-.49,-.77,-4.07,-4.47,-4.28][j])
            kind={'c':'pavilion','H':'house','h':'hut'}[ch]
            try:rooms.append(lodge(len(rooms)+len(foot),u,v,un(.69,.85),a+un(-.13,.13),kind))
            except ValueError:continue
        if rooms:fronts.append((*rooms[0],a))
        for u,v in rooms[1:]:trail([rooms[0],(u,v)],.62)
        for j in range(len(rooms)):
            for _ in range(28):
                p,q=xy(*rooms[j],a+un(-1,1),0,un(1.9,3.61))
                if height(p,q)>.091 and clear(p,q,.49,foot+stops) and detail(p,q):
                    person_at(p,height(p,q),q,a+un(-1,1),un(.66,.85),pick([7,8,9,5,4,1,3]))
                    stops.append((p,q,.52));break
    inns(fronts[::2]);return villas
def launch():
    spots=[]
    # Shallow sampans, trackers, oared passenger boats, high-sided merchantmen.
    def sail(i,x,z,a,m,s,range2=14):
        big=m>=8
        name=('ship'+str(m-8)) if big else ('boat'+str(m))
        if m>=18:name="raft"+str(m-18)
        half=(4.64 if big else 3.46)*s+.6
        width=(2.65 if m>=15 and m<=17 else 1.65)*s+.38
        for k in range(223):
            u,v=xy(x,z,k*2.4,sqrt(k/222)*range2,0)
            if height(u,v)>0 or not clear(u,v,half*.79,stops+spots):continue
            if not detail(u,v):continue
            if all(height(*xy(u,v,a,p,q))==0 for p in np.linspace(-half,half,27) for q in [-width,0,width]):break
        else:return
        place(name,u,0,v,a,s,'boat')
        spots.append((u,v,half*.88))
    path=route
    for name,options in [
        ('Gongchen',[20,19,18,19,19,20,19,21,18]),('Tangqi',[2,18,20,12]),
        ('Jiaxing',[18,19,1,18]),('Suzhou',[19,19,21,18,20,19,14,20,19]),
        ('Wuxi',[6,18,19,21]),('River',[12,15,17,13,16,18,17,15,10]),
        ('Yangzhou',[19,20,18,21,20,19,13,18,20,15]),('Gaoyou',[8,15,4,10,19,18]),
        ('Qingjiang',[17,18,19,19,0,18,14,18,15]),('Qingkou',[11,18,19,20]),
        ('Taierzhuang',[18,19,20,0,19,12,18,19]),('Nanyang',[7,8,9,12,18,21]),
        ('Nanwang',[18,21,18,5,18,20,11]),('Linqing',[21,18,17,15,18,9,12,18]),
        ('Tianjin',[16,14,15,18,21,17,18,11,18]),('Tongzhou',[21,18,19,17,16,20,21,18,15,18,18])]:
        index=idx[name]
        for i,m in enumerate(options):
            t=round(index+8.6*(i-(len(options)-1)/2))
            x,z=path[t];dx,dz=path[t+4]-path[t-4]
            a=atan2(dz,dx)+(pi if i%3==0 else 0)
            sail(t,x,z+1.6*(-1)**i,a,m,un(.72,.94),7)
    for j in range(114,len(path)-40,98):
        x,z=path[j];u,v=path[j+4]-path[j-4]
        if clear(x,z,13,spots):sail(j,x,z,atan2(v,u),pick([18,19,20,4,5,8,10,15,21]),un(.55,.73),6)
    print('afloat',len(spots));stops.extend(spots)

def trees(villas):
    from collections import defaultdict
    cells=defaultdict(list)
    def add(x,z,r):
        cells[(int(x//7),int(z//7))].append((x,z,r))
    for p in stops+foot:add(*p)
    def free(x,z,r):
        i,j=int(x//7),int(z//7)
        return all(clear(x,z,r,cells.get((k,l),())) for k in range(i-2,i+3) for l in range(j-2,j+3))
    def plant(x,z,k,s):
        if not free(x,z,s*.74) or not detail(x,z):return
        y=height(x,z)
        if y<.093:return
        place(k+str(R.randrange(10)),x,y,z,un(-3.14,3.14),s,'tree')
        add(x,z,s*.75)
    for x,z,a,c in villas:
        for i in range(28):
            u,v=xy(x,z,a,un(-13.8,13.8),un(-13,5))
            k=pick(['pine','willow','round','bamboo','bare','willow' if i%2 else 'round'])
            if abs(v-z)<2 and i%4:continue
            plant(u,v,k,un(.55,1.01))
    for tag in ['Gongchen','Tongzhou','Yangzhou','Suzhou','Qingjiang','Huqiu','Linqing']:
        x,z=route[idx[tag]]
        for k in range(15):plant(x+un(-7,7),z+un(-5,5),pick(['pine','willow','round','bare']),un(.69,.93))
    for j in range(38,len(corridor),16):
        x,z=corridor[j]
        a=un(-3.14,3.14);r=un(6.8,12)
        k=pick(['pine','pine','round','bare','willow'])
        for _ in range(R.randint(2,6)):
            u,v=xy(x,z,a,r+un(-3,3),un(-4,4))
            plant(u,v,k,un(.47,.91))
    # Actual shoreline cells, with larger angular rocks in the gorge.
    edge=np.argwhere(wet[1:-1,1:-1]&~(wet[1:-1,:-2]&wet[1:-1,2:]&wet[2:,1:-1]&wet[:-2,1:-1]))[:,::-1]-[3103,1631]
    from ground import tree
    edge=edge[tree.query(edge,distance_upper_bound=14)[0]<14]
    for i in rng.permutation(len(edge))[:2870]:
        x,z=map(float,edge[i])
        if not free(x,z,.37):continue
        if x>940 and z<-400:k='stone';s=un(.63,1.44)
        else:k=pick(['stone','reed']);s=un(.47,1.01)
        place(k+str(R.randrange(6)),x,-.019,z,un(-3,3),s,'bank')
        add(x,z,.38)
    for tag in ['Gongchen','Jiaxing','Suzhou','Tongzhou','Taierzhuang','Yangzhou']:
        x,z=route[idx[tag]]
        for j in range(12):
            u,v=x+un(-5,5),z+un(-3,3)
            if free(u,v,.45) and all(height(u+k,v+t)==0 for k in (-.5,.5) for t in (-.5,.5)):
                place('duck'+str(j%3),u,0,v,-.77+un(-.41,.43),un(.6,.87),'bank')
                add(u,v,.53)

def mount():
    for tag in ['Tongzhou','Yangzhou','Taierzhuang','Gongchen','Qingjiang','Linqing']:
      for j,k in enumerate(['mule0','mule2','calf1','calf2']):
        x,z=frame(tag,j*3-5,-11 if j<2 else 13);a=bend(tag)[2]
        if j>1:a+=pi
        for n in range(206):
            p,q=xy(x,z,n*2.39996,.51*sqrt(n),0)
            if not clear(p,q,.99,foot+stops) or not detail(p,q):continue
            H=[height(*xy(p,q,a,i,j)) for i in (-.74,0,.74) for j in (-.19,.19)]
            if min(H)<.083 or max(H)-min(H)>.113:continue
            place(k,p,height(p,q),q,a,.78,'set');stops.append((p,q,.99));break

def main():
    prepare()
    for j in range(5):define('landmark'+str(j),towers.landmark,j)
    for j in range(10):define('ship'+str(j),fleet.ship,j)
    for j in range(4):define('mule'+str(j),haulers.mule,j)
    for j in range(3):define('calf'+str(j),haulers.calf,j)
    for j in range(3):define('landmark'+str(5+j),canaltowers.landmark,j)
    for j in range(4):define('landmark'+str(8+j),quayside.home,j)
    for j in range(4):define('raft'+str(j),canalboats.vessel,j)
    define("barque",canalboats.vessel,1)
    settings();villas=village();mount()
    library['shore']=consume();place('shore',0,0,0)
    launch();trees(villas);save()
if __name__=='__main__':main()
