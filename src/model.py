"""One self-contained GLB, shared meshes, a northbound camera, moving figures and boats."""
from pathlib import Path
import math, json,struct
from math import sin,cos
import numpy as np
from scipy.interpolate import PchipInterpolator
from ground import H,wet
out=Path('Canal.glb')
folder=Path('demo/cache')
# The aim follows a smoothed watercourse at altitude. Drop into the
# river at specific moorings, retaining the true bank coordinates.
from scipy.ndimage import gaussian_filter1d
xy=gaussian_filter1d(np.load(folder/'route.npy'),18.,axis=0,mode='nearest')
# Seconds, route sample, target height, orbit radius, yaw, pitch, optional north & east
K=[
(0,0,7,102,-1.77,.274,-2719,724),(5,45,6,76,-1.52,.316),
(9,74,3.89,38,-1.23,.221,-2661.5,699),(14,76,3.1,25,-1.46,.163,-2660,699),
(19,178,8,122,-1.89,.423),(31,529,6,108,-2.04,.32),(36,669,7,117,-1.28,.39),
(41,815,8,95,-.94,.29),(46,878,6.7,49,-1.001,.22,-2111,906),
(52,894,7.62,54,-.16,.236,-2104,902),(57,998,9,139,-.94,.38),
(68,1313,7,110,-.86,.413),(78,1643,8,109,-.42,.37),
(81,1686,5.23,67,-.18,.216,-1593,372),(84,1745,7,85,-.02,.38),
(88,1795,4.86,44,.178,.231,-1504,381),(92,1797,4.38,39,-.235,.21,-1504,381),
(99,2029,7,132,-1.37,.311),(109,2387,8,127,-1.48,.375),(113,2507,9,109,-.91,.43),
(117,2574,3.3,38,-.715,.254,-834.5,195),(121,2577,2.37,24,-.951,.21,-834.5,195),
(125,2678,9,125,-.73,.421),(135,3051,8,128,-.764,.36),(143,3335,7,112,-.385,.46),
(149,3514,3.86,55,.32,.255,-305,-395),(154,3675,9,134,.09,.38),
(161,3955,10,142,-.54,.39),(170,4291,8,112,-1.49,.43),
(175,4446,4.1,48,-1.373,.287,267,-958),(178,4448,3.18,39,-1.008,.243,267,-958),
(183,4597,8,107,-.627,.316),(189,4818,7,132,-.354,.412),
(197,5048,6,97,-1.224,.35),(204,5247,9,119,-1.623,.377),
(208,5310,4.45,48,-1.669,.25,970,-1321),(211,5315,4.68,46,-2.012,.21,972,-1321),
(219,5508,8,117,-2.34,.427),(229,5833,9,125,-1.63,.38),
(239,6191,8,122,-1.71,.315),(247,6432,8,132,-2.16,.343),
(257,6798,7,113,-2.3,.391),(264,6981,8,108,-2.64,.39),
(268,7026,4.54,44,-2.39,.23,2261,-643),(273,7131,9,116,-1.425,.37),
(281,7391,7,103,-1.17,.35),(285,7500,8,97,-1.26,.344),
(289,7570,6.83,54,-1.58,.217,2683,-881),(293,7573,7.21,52,-1.31,.196,2685,-881),
(296,7624,9.25,83,-.44,.333),(300,7677,4.78,47,.26,.213,2673,-976)]
R=[]
for i,(t,j,h,d,a,b,*pin) in enumerate(K):
 if i:
    t0,j0,h0,d0,a0,b0,*_=K[i-1]
    if j-j0>80:
        # Survey the bends at a much finer interval than the stop list.
        for r in range(j0+30,j-21,30):
            w=(r-j0)/(j-j0)
            x,z=xy[r]
            R.append([t0+w*(t-t0),x,h0+w*(h-h0),z,d0+w*(d-d0),a0+w*(a-a0),b0+w*(b-b0)])
 x,z=pin or xy[j]
 R.append([t,x,h,z,d,a,b])
R=np.array(R)
P=PchipInterpolator(R[:,0],R[:,1:])
def trip(t):return P(t)
def quat(y,x):
 sy,cy=sin(y/2),cos(y/2);sx,cx=sin(x/2),cos(x/2)
 return [cy*sx,sy*cx,-sy*sx,cy*cx]
def camera(t):
    x,y,z,d,a,b=trip(t)
    return [x+d*sin(a)*cos(b),y+d*sin(b),z+d*cos(a)*cos(b)],quat(a,-b)
def main():
    objects=json.loads((folder/'objects.json').read_text())
    src=np.load(folder/'library.npz')
    array=bytearray();vias=[];attrs=[];primitives=[];nodes=[]
    def push(k,v):k.append(v);return len(k)-1
    def view(b,**kw):
        p=push(vias,dict(buffer=0,byteLength=len(b),byteOffset=len(array),**kw))
        array.extend(b);array.extend(b'\0'*(-len(array)%4))
        return p
    def accessor(v,ty,n,code=5126,**kw):
        return push(attrs,dict(bufferView=v,componentType=code,type=ty,count=n,**kw))
    def positions(p):
        v=view(p.astype('<f4').tobytes(),target=34962)
        return accessor(v,'VEC3',len(p),min=p.min(0).tolist(),max=p.max(0).tolist())
    def indices(f):
        size=f.max()>65535
        v=view(f.astype('<u4' if size else '<u2').tobytes(),target=34963)
        return accessor(v,'SCALAR',f.size,5125 if size else 5123)
    def colors(rgb):
        c=rgb.astype('f4')/255
        c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        ca=np.full((len(c),4),65535,'<u2')
        ca[:,:3]=np.rint(65535*c)
        return accessor(view(ca.tobytes(),target=34962),'VEC4',len(ca),5123,normalized=True)
    def geom(key,fs):
        xyz=fs['p'].reshape(-1,3);rgb=np.repeat(fs['color'],3,0)
        raw=np.zeros((len(xyz),16),'u1')
        raw[:,:12]=xyz.astype('<f4').view('u1').reshape(-1,12);raw[:,12:15]=rgb
        _,ix,faces=np.unique(raw.view('V16').ravel(),return_index=True,return_inverse=True)
        p=xyz[ix];c=rgb[ix]
        f=faces.reshape(-1,3)
        # Share the position/color stream across the silk lights and opaque materials.
        attributes=dict(POSITION=positions(p),COLOR_0=colors(c))
        part=[]
        for mat,mask in [(2,~np.isin(fs['id'],[11,12])),(3,fs['id']==11),(4,fs['id']==12)]:
            if np.any(mask):part.append(dict(attributes=attributes,indices=indices(f[mask]),material=mat))
        return push(primitives,dict(name=key,primitives=part))
    terrain=np.load(folder/'terrain.npz')
    f=terrain['f'];ix,idx=np.unique(f,return_inverse=True)
    idx=idx.reshape(-1,3)
    z,x=np.divmod(ix,6209)
    p=np.stack([x-3104,H[z,x],z-1632],axis=1).astype('f4')
    rgb=terrain['rgb'][z,x]
    lake=wet.ravel()[f].all(1)
    normal=np.zeros_like(p)
    diff=p[idx[:,1]]-p[idx[:,0]]
    n=np.cross(diff,p[idx[:,2]]-p[idx[:,0]])
    for i in range(3):np.add.at(normal,idx[:,i],n)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    attr=dict(POSITION=positions(p),COLOR_0=colors(rgb),NORMAL=accessor(view(normal.tobytes(),target=34962),'VEC3',len(p)))
    water_attr=dict(POSITION=attr['POSITION'])
    g=push(primitives,dict(name='墨染江山',primitives=[dict(attributes=attr,indices=indices(idx[~lake]),material=0),dict(attributes=water_attr,indices=indices(idx[lake]),material=1)]))
    root=dict(name='京杭大运河全图 · 一水通京',children=[],extras=dict(centre=[118.6,35.1],grid='WGS84 eqc lat_ts=35.1',axes='X north, Z east, Y elevation, local river plane Y=0',metresPerUnit=200,theme='stylized miniature'))
    nodes.append(root);root['children'].append(push(nodes,dict(name='京杭运河 · 钱塘江至通惠河',mesh=g)))
    kinds={'building':'村舍与楼阁','tree':'松柳与寒林','boat':'舟楫与船夫','bank':'石滩、水禽与芦苇','people':'游人','set':'埠头与乡道'}
    groups={}
    for k,title in kinds.items():
        groups[k]=push(nodes,dict(name=title,children=[]))
        root['children'].append(groups[k])
    mesh={k:geom(k,src[k]) for k in src.files if k in {o[0] for o in objects}}
    print('mesh bytes',len(array),flush=True)
    anim=dict(name='一水通京 · 由南向北',channels=[],samplers=[])
    def grid(dt):
        t=np.arange(0,300+dt*.5,dt,dtype='<f4')
        return t,accessor(view(t.tobytes()),'SCALAR',len(t),min=[0],max=[300])
    def track(i,attr,clock,p):
        a=np.asarray(p,dtype='<f4')
        assert np.isfinite(a).all()
        if attr=='rotation':assert abs(np.linalg.norm(a,axis=1)-1).max()<.00001
        output=accessor(view(a.tobytes()),'VEC'+str(a.shape[1]),len(a))
        samp=push(anim['samplers'],dict(input=clock,output=output,interpolation='LINEAR'))
        anim['channels'].append(dict(sampler=samp,target=dict(node=i,path=attr)))
        nodes[i][attr]=a[0].tolist()
    t,clock=grid(.25);tv,tc=grid(.5)
    nb=npeople=0
    for j,(key,x,y,z,a,s,k) in enumerate(objects):
        v=push(nodes,dict(name=f'{key if k!="set" or not key.startswith("boat") else "towboat"}_{j:04d}',mesh=mesh[key],translation=[x,y,z],scale=[s,s,s],rotation=quat(-a,0)))
        nodes[groups[k]]['children'].append(v)
        if k=='boat':
            phase=2*np.pi*(t+5)/5+nb*2.386
            pos=np.stack([x+.52*cos(a)*np.sin(phase),y+.057*np.sin(2*phase+.3),z+.35*sin(a)*np.sin(phase)+.1*np.cos(phase)],axis=1)
            if key=='barque':
                progress=-11.4*np.cos((t+5-6.62)*(math.pi/10))
                pos[:,0]+=progress*cos(a);pos[:,2]+=progress*sin(a)
            rot=[quat(-.036*cos(u)-a,-.021*sin(u-.8)) for u in phase]
            track(v,'translation',clock,pos);track(v,'rotation',clock,rot)
            nb+=1
        if k=='people':
            ph=tv*math.tau/5+npeople*4.71
            track(v,'rotation',tc,[quat(-a+.092*cos(u),.024*sin(u-.7)) for u in ph])
            npeople+=1
    camera_node=push(nodes,dict(name='沿河行舟',camera=0))
    root['children'].append(camera_node)
    t,clock=grid(.125)
    loc,rot=zip(*(camera(j) for j in t))
    track(camera_node,'translation',clock,loc);track(camera_node,'rotation',clock,rot)
    def material(name,r=.9,col=[1,1,1,1],**prop):
        return dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=0,roughnessFactor=r),**prop)
    materials=[material('汀岸与山野'),material('浅碧运河',.31,[.126,.389,.287,1]),material('漆木、布衫与枝叶'),material('纸窗',emissiveFactor=[.091,.042,.008]),material('灯笼',emissiveFactor=[.52,.087,.016])]
    notice='Adapted from Mapzen Terrain Tiles (SRTM and contributors), EC JRC/Google Global Surface Water v1.4 (Pekel et al. 2016) and Natural Earth. See CREDITS.md.'
    doc=dict(asset=dict(version='2.0',generator='Canal | Along the Grand Canal',copyright=notice),scene=0,scenes=[dict(name='京杭大运河全图',nodes=[0])],nodes=nodes,animations=[anim],meshes=primitives,accessors=attrs,materials=materials,bufferViews=vias,buffers=[dict(byteLength=len(array))],cameras=[dict(type='perspective',perspective=dict(yfov=2*math.atan(.5/1.56),znear=.14,zfar=12200,aspectRatio=16/7))])
    js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with out.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(array)))
        f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js)
        f.write(struct.pack('<I4s',len(array),b'BIN\0'));f.write(array)
    print('nodes',len(nodes),'bytes',out.stat().st_size,'camera',len(loc))
if __name__=='__main__':main()
