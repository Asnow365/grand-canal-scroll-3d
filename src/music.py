"""《一水通京》 · score for the Grand Canal handscroll.

Forty seconds, F gong. The five notes C D G A F travel north from
Gongchen Bridge. A qudi ornaments the tune in the market, an erhu
draws it out over the great river, and the xiao brings it home.
All instrumental and environmental sounds are synthesized here.
"""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
N = SR * 40
TAU = 2 * np.pi
rng = np.random.default_rng(806241)
clock = np.arange(N) / SR
score = np.zeros((N, 2))


def axis(sec):
    return np.arange(round(sec * SR)) / SR


def rise(x):
    a = np.clip(x, 0., 1.)
    return a * a * (3 - 2*a)


def gate(t, attack, release):
    return rise(t/attack) * rise((t[-1]-t)/release)


def tone(n):
    """Step zero is F3. The five strings repeat F G A C D in each octave."""
    octave, i = divmod(n, 5)
    return 174.6141 * 2.**octave * (1., 9/8, 5/4, 3/2, 5/3)[i]


def wind(t, lo, hi):
    filt = butter(2, [lo, hi], btype='bandpass', fs=SR, output='sos')
    data = sosfilt(filt, rng.normal(size=t.size))
    return data / max(1e-8, np.std(data))


def place(start, audio, pan):
    i = round(start*SR)
    n = min(len(audio), N-i)
    a = (pan+1.) * np.pi / 4
    score[i:i+n, 0] += audio[:n] * np.cos(a)
    score[i:i+n, 1] += audio[:n] * np.sin(a)


def zheng(start, key, gain, bend=0., fan=False):
    """Bridge string, with a left-hand press or a stopped harmonic."""
    freq = tone(key)
    t = axis(4.25 if freq < 200 else 3.3)
    motion = rise((t-.163)/.204) * (1-.89*rise((t-.642)/.327))
    yin = np.sin(TAU*(3.4*t+.23*t*t)) * rise((t-.49)/.52)
    cents = 6.7*np.exp(-32*t) + 100*bend*motion + bool(bend)*11.4*yin
    phi = TAU * freq * np.cumsum(2**(cents/1200)) / SR
    y = np.zeros_like(t)
    touch = rng.uniform(.088, .15)
    for h in range(1, 6 if fan else 15):
        ratio = h*np.sqrt(1+.000073*(h*h-1))
        a = np.sin(h*np.pi*touch)/(np.sin(np.pi*touch)*h**1.43)
        a *= 1+.31*np.exp(-((freq*h-403)/124)**2)
        decay = .72+.00156*freq+.126*h+.009*h*h
        if fan:
            decay *= .57
            if h > 1:
                a *= .14
        y += a * np.sin(ratio*phi + h*.18) * np.exp(-t*decay)
    y += .052*wind(t,1207,5020)*np.exp(-t*117)
    if bend:
        y += .009*wind(t,419,1881)*np.sin(motion*np.pi)
    place(start, gain*y*gate(t,.0031,.31), -.19 if fan else -.39+.014*key)


def pipa(start, key, gain, reverse=False):
    """Short fretted notes. Consecutive fingers strike at different points."""
    freq = tone(key)*2**rng.uniform(-.0019,.0019)
    t = axis(.94)
    ph = TAU*freq*(t+.000224*(1-np.exp(-48*t)))
    point = (.119 if reverse else .082) + rng.uniform(-.017,.014)
    y = np.zeros_like(ph)
    for h in range(1,13):
        partial = h*(1+.000093*(h*h-1))
        body = .81 + .62*np.exp(-((freq*h-1185)/569)**2)
        a = body*np.sin(h*np.pi*point)/(np.sin(np.pi*point)*h**1.37)
        y += a*np.sin(ph*partial+.094*h) * np.exp(-t*(4.8+.41*h+.068*h*h))
    y += .089*wind(t,1850,6890)*np.exp(-t*144)
    y += .163*np.cos(TAU*460*t)*np.exp(-t*49)
    place(start, gain*y*gate(t,.0017,.115), .318 if reverse else .232)


def roll(start, key, count, gain):
    for i in range(count):
        a = (.97,.74,.85,.63,1.03)[i%5]
        pipa(start+i*.056+rng.uniform(-.004,.004), key, a*gain, i%2)


def pipe(start, line, gain, dizi=False):
    """A single breath. Each pitch has a duration and, optionally, a
    tongue accent (0 for a slur). Quick finger turns stay connected.
    """
    t = axis(sum(event[1] for event in line))
    attack = .047 if dizi else .116
    release = min(.138 if dizi else .238, line[-1][1] * .65)
    env = gate(t, attack, release)
    note = np.full_like(t, np.log2(tone(line[0][0])))
    onset = np.exp(-t/attack)
    begin = line[0][1]
    for prev, event in zip(line, line[1:]):
        key, dur = event[:2]
        accent = event[2] if len(event)>2 else .27
        width = min(.044 if dizi else .087, .42*dur, .55*prev[1])
        # Tiny overlaps approximate the staggered lifting of fingers.
        s = t-begin
        note += np.log2(tone(key)/tone(prev[0]))*rise((s+.36*width)/width)
        env *= 1 - .68*accent*np.exp(-((s+.01)/.019)**2)
        onset += accent*np.exp(-((s-.026)/.033)**2)
        begin += dur
    pressure = wind(t,1.23,6.8)
    trill = np.sin(TAU*(4.49*t+.104*t*t) + .16*pressure)
    mod = (13 if dizi else 11)*trill*rise((t-.159)/.29) + 2.1*pressure
    mod -= 39*onset + 24*rise((t-t[-1]+release)/release)
    f = 2**(note + mod/1200.)
    ph = TAU*np.cumsum(f)/SR
    air = wind(t,860,3910)
    energy = .91+.067*np.sin(np.pi*t/t[-1])+.036*pressure+.096*onset
    pure = np.sin(ph)+.156*np.sin(2*ph+.37)+.097*np.sin(3*ph+.18)
    pure += .035*np.sin(4*ph+.72)+.02*np.sin(5*ph)
    if dizi:
        # The membrane gives the loud notes a little grain.
        buzz = .14*np.sin(2*ph+.46) + .111*np.sin(3*ph+.92)
        buzz += .062*np.sin(5*ph)+.033*np.sin(6*ph+.63)
        pure += buzz*(energy**3+.072*air)
    air *= .039+.048*onset+.019*(1-env)+.014*np.sin(ph)
    y = pure*env*energy*(440/f)**.32 + air*gate(t,attack*.61,release*.82)
    place(start, gain*y, -.136 if dizi else .091)


def wood(start, gain, pan):
    """Stick on the rim. The two sides answer at different pitches."""
    t = axis(.19)
    f = (772 + 97*pan)*rng.uniform(.97,1.03)
    a = TAU*t*f
    y = np.sin(a)*np.exp(-54*t)+.7*np.sin(a*1.37)*np.exp(-76*t)
    y += .45*wind(t,920,5700)*np.exp(-145*t)
    place(start,gain*y*gate(t,.001,.05),pan)


def bass(start, key, dur, gain):
    t = axis(dur)
    envelope = gate(t,.52,min(1.,dur*.5))
    for ch, detune in [(-.6,-.0024),(.61,.0021)]:
        a = TAU*tone(key)*t*(1+detune) + .021*np.sin(t*25+ch)
        y = np.sin(a)+.36*np.sin(2*a+.3)+.194*np.sin(3*a)+.085*np.sin(4*a+.19)
        place(start, gain*envelope*y*(.88+.12*np.sin(np.pi*t/dur)),ch)


def drum(start, gain, side=0.):
    t = axis(1.5)
    phase = TAU*((83.1+16*side)*t + 1.42*(1-np.exp(-24*t)))
    y = np.sin(phase)*np.exp(-t*5.9)
    for ratio, decay, amp in [(1.582,8.,.52),(2.19,11.,.32),(2.69,13.,.27),(3.35,16.,.13)]:
        y += amp*np.sin(ratio*phase)*np.exp(-t*decay)
    y += (.16*wind(t,143,510)+.064*wind(t,1150,4913))*np.exp(-t*82)
    place(start,gain*y*gate(t,.0019,.214),side*.23)


def bronze(start, key, gain):
    t = axis(6.)
    y = np.zeros_like(t)
    for ratio,amp in [(1.,1.),(1.505,.28),(2.008,.55),(2.85,.23),(4.17,.134),(5.11,.071)]:
        ph = TAU*tone(key)*ratio*t
        y += amp*np.sin(ph)*np.exp(-t*(.349+.154*ratio))
    place(start,gain*y*gate(t,.009,.78),.36)


def sweep(start, keys, dur, gain):
    """A thumbnail sweeps the bridges. Short strings ring over each other."""
    for i, k in enumerate(keys):
        a = i/(len(keys)-1)
        zheng(start+dur*(.7*a+.3*a*a), k, gain*(.68+.42*a))


def erhu(start, line, gain):
    """A slow bow with continuous pressure and sliding finger stops.
    A formant near 1.1 kHz gives the small resonator its nasal quality.
    """
    t = axis(sum(note[1] for note in line))
    note = np.full_like(t, np.log2(tone(line[0][0])))
    onset = np.exp(-t*14)
    begin = line[0][1]
    for old, new in zip(line,line[1:]):
        glide = min(.116, old[1]*.4, new[1]*.35)
        note += np.log2(tone(new[0])/tone(old[0]))*rise((t-begin+.65*glide)/glide)
        onset += np.exp(-((t-begin)/.061)**2)
        begin += new[1]
    arm = wind(t,.84,4.98)
    vib = np.sin(TAU*(4.82*t+.112*t*t)+.22*arm)
    cents = 22*vib*rise((t-.093)/.26)*(1-.71*onset) + 2.81*arm
    cents -= 61*np.exp(-t*16) + 27*rise((t-t[-1]+.179)/.179)
    f = 2**(note + cents/1200.)
    phase = TAU*np.cumsum(f)/SR
    env = gate(t,.108,.201) * (1-.18*onset) * (1+.047*arm-.038*vib)
    y = np.zeros_like(t)
    for h in range(1,13):
        level = (.74+.88*np.exp(-((f*h-1080)/416)**2)
                 +.34*np.exp(-((f*h-2730)/590)**2))/h**1.47
        y += level*np.sin(h*phase+.31*h**.62)
    y += .036*wind(t,1255,4560)*(.63+onset)
    place(start,gain*y*env,.24)


def lock(start, gain, pan):
    """Gate movement. A scraped beam, a hollow strike, a lighter rebound."""
    t = axis(.52)
    friction = .44*wind(t,164,426)+.14*wind(t,1220,2760)
    teeth = 1+.65*np.sin(TAU*(14*t-8*t*t))
    creak = np.sin(TAU*(266*t+84*t*t+.34*np.sin(t*42)))
    place(start-.53,gain*gate(t,.21,.048)*teeth*(.14*friction+.086*creak),pan)
    for lag, amp, pitch in ((0,1.,1.),(.083,.36,1.11),(.202,.21,.92)):
        t = axis(.49)
        f = (182+23*pan)*pitch
        y = .47*wind(t,288,1681)*np.exp(-t*78)
        for ratio, level, decay in [(1,1,17),(1.76,.66,22),(3.69,.38,29),(6.2,.24,61)]:
            y += level*np.sin(TAU*ratio*f*t)*np.exp(-t*decay)
        place(start+lag,gain*amp*gate(t,.0019,.129)*y,pan)


def oar(start, pan, gain):
    """The blade enters, draws through the water, then leaves a few drops."""
    t = axis(1.13)
    stroke = .56*wind(t,139,474)+.29*wind(t,731,1658)+.137*wind(t,1616,4560)
    stroke *= .17+.66*np.exp(-((t-.12)/.13)**2)+.52*np.exp(-((t-.78)/.17)**2)
    place(start,1.39*gain*stroke*gate(t,.093,.308),pan)
    for j in range(16):
        t = axis(.073)
        f = rng.uniform(583,2270)
        sound = np.sin(TAU*f*(t+1.29*t*t))*np.exp(-t*61)
        s = start+rng.uniform(.04,.23)+(j>6)*.621
        place(s,gain*rng.uniform(.113,.39)*sound*gate(t,.002,.041),pan*.8)


def birds(start, pan, factor, gain):
    """Two short, descending replies over the canal."""
    for lag,dur,scale in [(0,.259,1),(.314,.177,.86)]:
        t = axis(dur)
        f = np.interp(t/dur,[0,.16,.46,.72,1],[1360,1720,1930,1570,1260])
        f = factor*scale*(f+19*np.sin(133*t))
        phase = TAU/SR*np.cumsum(f)
        y = np.sin(phase)+.146*np.sin(phase*2+.4)+.047*wind(t,1500,3400)
        place(start+lag,gain*y*gate(t,.051,.098),pan)


def soundscape():
    # These close sounds have reflections from both canal walls.
    for event in [(.33,.69,1.09,.012), (1.22,-.61,.82,.008),
                  (7.31,-.53,1.19,.006), (15.09,.54,.68,.008),
                  (32.66,-.58,.87,.008), (33.41,.61,.78,.006)]:
        birds(*event)
    for event in [(.069,-.56,.017),(2.29,.58,.015),(4.65,-.62,.016),
                  (6.99,.54,.014),(12.89,-.57,.014),(16.03,.68,.023),
                  (18.11,-.56,.021),(21.99,.57,.022),(25.12,-.57,.024),
                  (29.74,.62,.021),(32.1,-.64,.018),(34.46,.61,.015),
                  (37.77,-.48,.016)]:
        oar(*event)
    for cue in [(20.175,.07,-.49),(21.661,.051,.45),(23.18,.069,-.37),
                (24.66,.058,.52),(25.472,.084,-.29)]:
        lock(*cue)


def water():
    # The open water is wider than the canal. Flow through a gate has a
    # short sharp onset and a longer decay as the two levels equalize.
    crossing = rise((clock-13.1)/1.76)*(1-rise((clock-18.3)/2.09))
    lockwash = rise((clock-20.22)/1.15)*(1-rise((clock-24.23)/2.18))
    night = rise((clock-35)/2.8)
    for ch in (0,1):
        wave = 1+.17*wind(clock,.48,2.11)
        current = .0021*wind(clock,147,440)+.00117*wind(clock,698,2591)
        current += .00046*wind(clock,2310,5770)
        score[:,ch] += wave*current*(.63+1.57*crossing+3.22*lockwash+.57*night)
        score[:,ch] += .0031*wind(clock,102,281)*crossing


def compose():
    # 0–8  Gongchen Bridge. The zheng previews the five-note phrase
    # before the xiao plays it in longer values with a finger turn.
    bronze(.061,-2,.017)
    for cue in [(.112,-5,.096),(.272,-2,.056),(.486,8,.057),
                (.72,9,.063),(1.061,6,.042),(1.277,7,.051),(1.57,5,.074),
                (2.014,-1,.079),(2.48,3,.037),(2.98,4,.056),
                (3.46,0,.076),(4.02,-2,.082),(4.503,1,.042,2),
                (5.27,3,.046),(5.741,4,.04),(6.016,-5,.098),
                (6.342,-2,.052),(6.737,0,.062),(7.22,3,.049)]:
        zheng(*cue)
    pipe(1.738,[(8,.262),(9,.497,.54),(10,.071,.03),(9,.183,.03),
                (6,.245,.66),(7,.496,.37),(5,.728)],.074)
    pipe(4.327,[(6,.331),(5,.313),(4,.199),(3,.323,.56),
                (5,.295),(6,.253),(7,.45,.48),(6,.137),(5,.696)],.07)
    for s,k in [(2.29,9),(3.7,8),(4.71,6),(6.86,10)]:
        zheng(s,k,.026,fan=True)
    sweep(7.437,[0,1,2,3,4,5,6,7,8],.365,.031)

    # 8–14  Market. Plucked answers occupy the spaces between the
    # quick flute ornaments. The clappers anticipate the next beat.
    for bar,(root,keys) in enumerate([
            (-1,[4,6,7,6,4,5]), (-2,[3,5,6,8,6,3]), (-5,[2,3,5,7,8,7])]):
        s = 8+2*bar
        zheng(s,root,.098)
        zheng(s+1.014,root+5,.059)
        for j,off in enumerate([.018,.256,.498,.872,1.245,1.493]):
            pipa(s+off+rng.uniform(-.006,.006),keys[j],
                 [.053,.036,.047,.027,.044,.039][j],j%2)
        for off,amp,side in [(0,.061,-.3),(.76,.031,.47),(1.01,.046,.6)]:
            drum(s+off,amp,side)
        for off,side in [(.491,.54),(1.381,.38),(1.738,-.36)]:
            wood(s+off,.021,side)
        if bar<2:
            roll(s+1.584,keys[-1],6,.024)
    pipe(7.74,[(8,.26),(9,.24,.46),(10,.084,0),(9,.167,0),(6,.253,.65),
               (7,.386,.41),(8,.118),(7,.127,0),(5,.32,.36)],.078,True)
    pipe(9.744,[(6,.253),(8,.367,.45),(9,.119),(8,.243,0),
                (6,.272,.63),(3,.48),(5,.253),(6,.255),
                (7,.258,.64),(8,.239),(9,.373),(8,.12,0),
                (7,.243,.47),(6,.257),(5,.419)],.079,True)
    roll(13.485,8,8,.031)

    # 14–20  Across the great river at Yangzhou. Two long bows,
    # with a lower flute answering over the water.
    bronze(14.021,-2,.04)
    for s,k,g in [(14,-5,.118),(14.37,-2,.053),(15.244,2,.044),
                  (16,-1,.091),(16.75,1,.057),(17.508,4,.047),
                  (18,-2,.111),(18.49,1,.038),(19.23,3,.067)]:
        zheng(s,k,g)
    for s,g,x in [(14,.103,-.46),(14.991,.058,.4),(16.01,.073,-.71),
                  (17.735,.046,.44),(18.011,.094,-.29),(19,.066,.66)]:
        drum(s,g,x)
    erhu(13.942,[(8,1.021),(9,.846),(6,.451),(7,.653),(5,.81)],.065)
    erhu(17.813,[(6,.603),(8,.734),(7,.319),(6,.537)],.064)
    pipe(16.644,[(4,.596),(5,.527),(3,.882)],.043)
    sweep(19.38,[10,9,8,7,6,5,4,3],.422,.032)

    # 20–26  Lock. The knocks come a dotted half-note apart. Leave
    # the upper range clear at first so the sluice is audible.
    for bar,(root,keys) in enumerate([
            (-4,[1,3,6]), (-2,[3,6,8]), (-1,[4,6,9]), (-2,[3,5,8])]):
        s = 20.175+1.5*bar
        zheng(s+.033,root,.089)
        for j,k in enumerate(keys):
            pipa(s+.252+j*.251,k,[.049,.034,.047][j],j%2)
        zheng(s+1.012,keys[1],.043,fan=True)
        if bar>0:
            drum(s+.76,.043+.011*bar,-.41)
    pipe(21.926,[(3,.448),(6,.545,.48),(5,.23),(4,.719),
                 (6,.293,.58),(8,.503),(6,.376)],.061)
    for j,k in enumerate([3,4,5,6,7,8]):
        pipa(25.161+j*.133,k,.031+j*.005,j%2)
        drum(25.184+j*.132,.041+j*.01,(-1)**j*.58)

    # 26–32  Full sails. The flute expands the head of the tune
    # above the bowed line. Low drum strokes mark the pulling rhythm.
    bronze(26.024,-5,.036)
    for bar,(root,keys) in enumerate([
            (-1,[4,7,9,6,7,5]), (-2,[3,6,8,9,10,11]), (-5,[5,8,10,7,6,5])]):
        s = 26+2*bar
        zheng(s,root,.116)
        zheng(s+1.003,root+5,.085)
        for j,off in enumerate([.037,.244,.501,.754,1.111,1.489]):
            pipa(s+off,keys[j],[.065,.039,.057,.043,.048,.056][j],j%2)
        for j,(off,gain) in enumerate([(0,.132),(.49,.079),(.749,.051),
                                       (1,.107),(1.368,.062),(1.506,.092)]):
            drum(s+off,gain,(-1)**(j+1)*.74)
        roll(s+1.609,keys[-1],6,.029)
    pipe(25.746,[(8,.254),(9,.49,.74),(10,.085,0),(9,.184,0),
                 (6,.249,.72),(7,.506,.53),(5,.274)],.091,True)
    pipe(27.858,[(7,.144),(8,.493,.64),(9,.245),(10,.264),
                 (11,.41,.48),(10,.081),(11,.241,0),(12,.759,.78),
                 (11,.241),(10,.369),(9,.135,.41),(8,.625)],.093,True)
    erhu(26.013,[(4,.737),(6,.256),(7,.594),(5,.523),(6,.748),
                 (8,.518),(9,.452),(8,.865),(7,.482),(5,.742)],.049)
    sweep(31.59,[3,4,5,6,7,8,9,10],.338,.033)

    # 32–40  Tongzhou at dusk. The first five notes return, now
    # spaced like the strokes of a disappearing oar. Bell and harmonics.
    for cue in [(32.03,-5,.097),(32.25,-2,.057),(32.56,8,.051),
                (32.91,9,.059),(33.48,6,.041),(33.733,7,.054),
                (34.119,5,.06),(34.611,-2,.071),(35.293,1,.049,2),
                (36.107,-5,.089),(36.421,-2,.041),(37.125,0,.054)]:
        zheng(*cue)
    pipe(33.69,[(3,.44),(4,.733),(1,.379),(2,.576),(0,.819)],.058)
    bronze(35.998,-2,.034)
    pipe(36.918,[(6,.431),(5,1.482)],.047)
    zheng(37.418,8,.029,fan=True)
    zheng(38.198,5,.026,fan=True)

    for cue in [
        (.014,-5,2.81,.016),(1.66,-1,2.85,.015),(3.73,-2,2.78,.016),
        (5.76,-5,2.89,.021),(7.66,-1,2.96,.017),(9.72,-2,2.92,.018),
        (11.64,-5,3.09,.02),(13.72,-5,3.01,.025),(15.68,-1,2.86,.021),
        (17.63,-2,2.77,.023),(20.03,-4,2.3,.016),(21.51,-2,2.27,.015),
        (22.99,-1,2.19,.018),(24.43,-2,2.23,.021),(25.64,-1,2.99,.024),
        (27.73,-2,2.94,.024),(29.65,-5,3.67,.029),(31.84,-5,3.07,.015),
        (34.08,-2,2.76,.017),(35.71,-5,4.11,.017)]:
        bass(*cue)
    soundscape()


def render():
    compose()
    dry = score.copy()
    for c in [0,1]:
        for dt,g in [(.026,.121),(.061,.089),(.136,.056),(.235,.035)]:
            delay = round(SR*(dt+c*.008))
            score[delay:,c] += dry[:-delay,1-c]*g
        t = axis(3.43)
        tail = (.74*wind(t,138,1960)*np.exp(-2.34*t)+wind(t,630,4600)*np.exp(-3.88*t))
        tail *= rise((t-.043)/.076)
        tail *= .103 / np.linalg.norm(tail)
        score[:,c] += fftconvolve(dry.mean(axis=1),tail)[:N]
    water()
    # Preserve the initial drum transients and leave headroom for AAC.
    swell = 1-.09*(1-rise((clock-5.5)/2.5))-.11*rise((clock-31.6)/2.4)
    swell -= .07*rise((clock-36)/2.2)
    out = np.tanh(2.16 * score * (swell*gate(clock,.2,1.26))[:,None])
    # Balance the different modal responses of the two canal walls.
    out /= out.std(axis=0)
    out *= .735 / np.max(np.abs(out))
    Path('demo').mkdir(exist_ok=True)
    write('demo/river.wav',SR,np.rint(out*32767).astype('<i2'))


if __name__ == '__main__':
    render()
