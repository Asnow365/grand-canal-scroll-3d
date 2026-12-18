"""Five second cyclic river views. Angular positions are periodic, never reversed footage."""
from showcase import *
def loop(n,angle,zoom,tilt,travel):
    d=open_city(1152,504)
    frames=[]
    for i in range(80):
        w=i*math.tau/80
        cam=B[n].copy()
        cam[4]+=sin(w)*angle
        cam[3]*=1+zoom*cos(w)
        cam[5]+=tilt*cos(w)
        cam[0]+=cos(B[n][4])*travel*sin(w);cam[2]-=sin(B[n][4])*travel*sin(w)
        cam[6]=i/16+(14.12 if n=='Gongchen' else 5)
        im=Image.fromarray(d(cam))
        frames.append(im.resize((992,434),Image.Resampling.LANCZOS))
    for q in (82,76,69):
        dest=out/(n+'.webp')
        frames[0].save(dest,save_all=True,append_images=frames[1:],duration=[62,63]*40,quality=q,method=4,loop=0)
        if dest.stat().st_size<10000000:break
    print(n,dest.stat().st_size,flush=True)
if __name__=='__main__':
    loop('Gongchen',.128,.085,.037,.85)
    loop('Market',.114,.061,.031,1.4)
    loop('Yangzhou',.148,.075,.02,1.64)
    loop('Lock',.146,.097,.052,1.31)
    loop('Moon',.134,.075,.015,2.02)
