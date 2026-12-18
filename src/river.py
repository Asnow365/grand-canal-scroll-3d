"""An interpretive towpath through a fine JRC occurrence grid.
Every search is bounded by two documented control points from places.tsv.
World X points north and Z east. All data processing is done in WGS84 EQC.
"""
from pathlib import Path
import numpy as np,json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy import ndimage as nd
from PIL import Image
Image.MAX_IMAGE_PIXELS=330000000
BASE=Path('demo/cache');BASE.mkdir(exist_ok=True,parents=True)
W,Z=3104,1632
def project(lon,lat):
    return np.array([(lat-35.1)*556.597453966368,(lon-118.6)*455.3800496820713])
def sample(p):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return np.stack([np.interp(np.arange(0,s[-1],1.),s,x) for x in p.T],1)
def trace(a,b,w):
    # Work in a strip around each line. The path may meander to reach water.
    i,j=np.round([a,b]).astype(int)
    D=np.linalg.norm(j-i)
    pad=int(np.clip(D*.23,31,142))
    u,v=np.minimum(i,j)-pad-1
    c,d=np.maximum(i,j)+pad+2
    sea=w[u:c,v:d]
    assert sea.shape==(c-u,d-v)
    r,t=np.ogrid[u:c,v:d]
    gap=np.abs((r-i[0])*(j[1]-i[1])-(t-i[1])*(j[0]-i[0]))/D
    params=np.clip(((r-i[0])*(j[0]-i[0])+(t-i[1])*(j[1]-i[1]))/(D*D),0,1)
    dist=np.maximum(gap,np.hypot(r-i[0]-(j[0]-i[0])*params,t-i[1]-(j[1]-i[1])*params))
    ok=dist<pad
    score=.38+3.2*(1-np.minimum(1,sea.astype('f')/81))**3+.61*(dist/pad)**1.65
    k=np.arange(ok.sum(),dtype='i')
    ix=np.full(sea.shape,-1,'i');ix[ok]=k
    p,q=np.nonzero(ok);edge=[]
    for x,y in ((0,1),(1,0),(1,1),(1,-1)):
        adj=ix[p+x,q+y]
        cost=(score[p,q]+score[p+x,q+y])*(1.4142 if y*x else 1.)
        mask=adj>=0
        edge.append(np.array([k[mask],adj[mask],cost[mask]]))
    e,f,l=np.hstack(edge)
    graph=csr_matrix((l,(e.astype('i'),f.astype('i'))),shape=(len(p),len(p)))
    begin=ix[tuple(i-[u,v])];end=ix[tuple(j-[u,v])]
    _,prev=dijkstra(graph,directed=False,indices=begin,return_predecessors=True)
    chain=[end]
    while chain[-1]!=begin:
        chain.append(prev[chain[-1]])
        assert chain[-1]>=0
    return np.stack([p[chain]+u,q[chain]+v],1)[::-1]
def build():
    entries=[l.split() for l in Path('src/places.tsv').read_text().splitlines() if l and l[0]!='#']
    names=[r[0] for r in entries]
    targets=np.stack([project(float(x),float(y)) for _,x,y in entries])
    w=np.array(Image.open('data/w50.tif'))[::-1,:].copy()
    fine=(targets+[W,Z])*4+1.5
    path=[trace(a,b,w)[:-1] for a,b in zip(fine,fine[1:])]
    raw=np.vstack(path)
    vals=w[tuple(raw.T)]
    print('anchors',len(names),'fine route',len(raw),'25% or higher occurrence',np.mean(vals>=25))
    q=sample(nd.gaussian_filter1d((raw-1.5)/4-[W,Z],5.2,axis=0,mode='nearest'))
    q=nd.gaussian_filter1d(q,1.14,axis=0,mode='nearest')
    stops={k:int(np.argmin(np.linalg.norm(q-pt,axis=1))) for k,pt in zip(names,targets)}
    assert np.all(np.diff(list(stops.values()))>0)
    wet=(np.array(Image.open('data/w.tif'))>=36)|(np.array(Image.open('data/sea.tif'))>0)
    wet=wet[::-1,:].T.copy()
    j=np.arange(len(q))
    width=3.45+.33*np.sin(j*.04)**2
    for name,r in [('Gongchen',9.9),('Tangqi',6.8),('Jiaxing',6),('Suzhou',7.9),('Huqiu',6),('Wuxi',6),('Zhenjiang',6),('Yangzhou',7.7),('Gaoyou',5),('Qingjiang',5.95),('Suqian',6),('Taierzhuang',7.3),('Jining',5.8),('Nanwang',5.95),('Liaocheng',5.6),('Linqing',7.2),('Dezhou',5.6),('Tianjin',7),('Tongzhou',8.5)]:
        i=stops[name]
        t=np.clip((46-np.abs(j-i))/23.,0,1)
        width+=t*(r-width)
        if name in ('Gongchen','Suzhou','Qingjiang','Nanwang','Tongzhou','Yangzhou','Taierzhuang'):
            tangent=q[i+13]-q[i-13]; tangent/=np.linalg.norm(tangent)
            a=np.clip((30-abs(j-i))/13.,0,1)[:,None]
            q+=(q[i]+(j-i)[:,None]*tangent-q)*(a*a*(3-2*a))
    pix=np.rint(q+[W,Z]).astype(int)[:,::-1]
    for r in range(3,11):
        sub=pix[np.rint(width)==r]
        if not len(sub):continue
        a,b=np.mgrid[-r:r+1,-r:r+1]
        v=np.stack([a,b],2)[a*a+b*b<=r*r]
        wet[tuple((sub[:,None,:]+v).reshape(-1,2).T)]=True
    for name,i in stops.items():
        a,b=q[i].round(1)
        dx,dz=q[min(len(q)-1,i+7)]-q[max(0,i-7)]
        print(name,i,round(a,1),round(b,1),round(np.arctan2(dz,dx),3))
    print('total samples',len(q),'wet',wet.sum())
    assert wet[tuple(pix.T)].all()
    np.save(BASE/'wet.npy',wet);np.save(BASE/'route.npy',q)
    (BASE/'marks.json').write_text(json.dumps(stops))
if __name__=='__main__':build()
