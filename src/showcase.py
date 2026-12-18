"""A film along one continuous miniature river, from the Qiantang to Beijing."""
from views import *
from math import sin,cos,pi
import math
out=Path('media')
out.mkdir(exist_ok=True)
P=Path(os.getenv('P','.'))
# Target XYZ, distance, azimuth, depression, time, day/dusk/night, celestial bearing and elevation, lens.
def shot(x,y,z,d,a,b,light=.085,e=.092,offset=-.204,f=1.465):
    return [x,y,z,d,a,b,11.0,light,a+offset,e,f]
B={
'First':shot(-2660,3.76,698.9,39,-1.069,.207),
'Mist':shot(-2660,4.2,697,73,-1.79,.311,.114),
'Gongchen':shot(-2660.25,3.56,699,26,-1.341,.142,.102,.113),
'Cross':shot(-2660,3.7,698.8,18,-.907,.191),
'Sampan':shot(-2662,1.63,699,13.7,-1.399,.111),
'Hangzhou':shot(-2657,5.5,697,54,1.26,.28),
'Market':shot(-2111,6.85,906,47,-.92,.196),
'Suzhou':shot(-2105,7.72,902,56,-.085,.225),
'Tiger':shot(-2092.1,8.24,899.9,51,2.85,.217),
'Canal':shot(-2111,6.11,902,57,2.275,.304),
'Jiang':shot(-1594,4.2,375,45,2.97,.185),
'River':shot(-1594,3.87,375,35,-1.41,.229),
'Yangzhou':shot(-1504,4.4,381,39,-.06,.193),
'Pavilion':shot(-1501,4.86,379,31,-.429,.15),
'Night':shot(-1503,3.49,382,43,-.227,.176,.829,.107),
'Lake':shot(-1288,4,375,65,.353,.196),
'Lock':shot(-834.5,2,195,37,-.738,.244),
'Gate':shot(-834.5,1.87,195,19,-.893,.114),
'Locks':shot(-834.5,3.2,195,32,.237,.491),
'Taierzhuang':shot(-305,4,-395,37,2.67,.222),
'Nanwang':shot(267,2,-958,38,1.671,.222),
'Linqing':shot(972,4.21,-1321,44,-1.867,.206),
'Grain':shot(973,2.13,-1320,18,-1.434,.11),
'Tianjin':shot(2261,3.23,-643,36,-2.29,.216),
'Tongzhou':shot(2685,7.56,-881,50,-1.36,.254),
'Port':shot(2683,7.6,-881,51,2.45,.23),
'Dusk':shot(2683,7.07,-881,51,-1.56,.171,.377,.106,.202),
'Moon':shot(2686,6.95,-879,53,2.645,.16,.884,.095),
'Capital':shot(2673,3.1,-976,42,.26,.154,.852,.127),
}
shots=[
('Mist',3,.126,.184,-.026,2.),
('Gongchen',3,.065,.082,-.023,.69),
('Sampan',2,-.073,.089,.009,.6),
('Market',3,.113,-.099,.029,2.14),
('Tiger',3,-.129,.059,-.014,-1.68),
('Jiang',3,.121,-.09,.037,2.2),
('Yangzhou',3,.104,.085,-.023,1.7),
('Locks',3,.111,.125,-.076,1.48),
('Gate',3,-.081,-.092,.018,-.27),
('Linqing',3,.095,.109,-.036,1.33),
('Grain',3,-.061,.053,-.008,-.26),
('Dusk',4,-.143,.068,-.018,-2.05),
('Moon',4,.126,-.124,.016,2.19)]
def lens(name,t,angle,zoom,tilt,travel,u,seconds):
 p=B[name].copy()
 k=u*2-1;k=(1.16-.16*k*k)*k
 p[0]+=cos(p[4])*k*travel;p[2]-=sin(p[4])*k*travel
 p[4]+=angle*k;p[3]*=1-zoom*k;p[5]+=tilt*k;p[6]=seconds+5
 if name=='Dusk':p[7]=.23+.24*u
 if name=='Moon':p[7]=.60+.305*u
 return p
def sheet():
    d=open_city(768,336)
    sheet=Image.new('RGB',(3*416,184*len(shots)))
    t=0
    for y,sh in enumerate(shots):
        for x,u in enumerate([0,.5,1]):
            im=Image.fromarray(d(lens(*sh,u,t+u*sh[1])))
            sheet.paste(im.resize((414,181),Image.Resampling.LANCZOS),(416*x,184*y))
        t+=sh[1]
    sheet.save(P/'checks/cine.jpg',quality=94)
def gallery():
    d=open_city(2992,1309)
    for name in B:
        view=Image.fromarray(d(B[name]))
        view.resize((2560,1120),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=94,subsampling=0)
        print(name,flush=True)
def movie():
    w,h=1792,784
    d=open_city(w,h)
    cfg=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','demo/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','2','-maxrate','11800k','-bufsize','15000k','-af','volume=-1dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=京杭大运河全图 · 一水通京','Canal.mp4']
    enc=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    start=time.time();j=0
    for sh in shots:
        n=sh[1]*24
        for k in range(n):
            cam=lens(*sh,(k+.5)/n,j/24)
            if j%48==0:print(j,round(time.time()-start,2),sh[0],flush=True)
            img=d(cam,lens(*sh,(k+1)/n,(j+.5)/24))
            enc.stdin.write(img.tobytes());j+=1
    enc.stdin.close()
    assert enc.wait()==0 and j==960
    print('film',time.time()-start,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
