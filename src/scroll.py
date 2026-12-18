"""Project the full Grand Canal on one handscroll and the entire terrain north up.
The atlas keeps geographic positions. The scroll bends the orthographic projection
to follow the water. The renderer projects every vertex using the same global axis.
"""
from views import *
from math import sin,cos,pi
from scipy.ndimage import gaussian_filter1d
def axis(a):
    x,z=np.load('demo/cache/route.npy').T
    u=np.rint(x*cos(a)-z*sin(a)).astype('i')+4096
    v=-x*sin(a)-z*cos(a)
    mid=np.zeros(8193)
    count=np.zeros(8193)
    np.add.at(mid,u,v);np.add.at(count,u,1)
    on=np.where(count>0)[0]
    q=np.interp(np.arange(8193),on,mid[on]/count[on])
    q=gaussian_filter1d(q,36,mode='nearest').astype('f')
    print('survey',min(u)-4096,max(u)-4096,q.min(),q.max(),max(abs(q[u]-v)),np.abs(np.diff(q)).max(),flush=True)
    q.tofile('demo/cache/river-axis.bin')
def scroll(preview=False,atlas=False):
    if atlas:
        a=-pi/2;pitch=pi/2;start=-1632
        width,height=3264,6208
        size=.25 if preview else 1.5
        d=700.;n=408 if preview else 306
        name='Atlas';y=0
    else:
        a=pi+.17;pitch=.605;start=-2880
        axis(a)
        width,height=5760,192
        size=1 if preview else 10
        d=3200.;n=1152 if preview else 1800
        name='Scroll';y=7
    w=int(width*size);h=int(height*size)
    pad=max(24,round(size*5))
    draw=open_city(n+pad*2,h)
    full=Image.new('RGB',(w,h))
    for i in range(0,w,n):
        u=start+(i+n/2)/size
        cam=[u*cos(a),y,-u*sin(a),d,a,pitch,6,.067,-1.12,.17,d/height,1]
        im=Image.fromarray(draw(cam))
        full.paste(im.crop((pad,0,pad+n,h)),(i,0))
        print(i,flush=True)
    if preview:
        full.save('checks/'+name+'.jpg',quality=94)
    else:
        full.save('Canal-'+name+'.jpg',quality=93,subsampling=0)
        full.resize((1224,2328) if atlas else (8640,288),Image.Resampling.LANCZOS).save('media/'+name+'.jpg',quality=94)
if __name__=='__main__':scroll('preview' in sys.argv,'atlas' in sys.argv)
