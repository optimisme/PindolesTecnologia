"""Direcció de veu, música breu i efectes de la lliçó 9."""
from pathlib import Path
import json
import os

import numpy as np
from parselmouth import Sound
from parselmouth.praat import call
from scipy.io.wavfile import read, write
from scipy.signal import butter, sosfilt, resample

os.chdir(Path(__file__).parent)
B = Path('build')
out = Path('output')
out.mkdir(exist_ok=True)
sr = 24000
clips = json.loads((B/'clips.json').read_text())
# Variació melòdica en semitons al llarg de la frase.
curves = {
    'viatge': [.6, 2.8, .2, 1.6, -.2, 0], 'alto': [3.4,.4,0,.8,1.3,-.4,0], 'pregunta':[1.9,0,1.7,-.3,1.2,3.8,3.5],
    'tria': [0,3.5,1.8,.4,-1,0], 'sorpresa':[1.5,3.6,4.6,.2,0,1.6,.1,1,-.4,0,0],
    'separa':[1,0,0,1.4,0], 'rep':[0,1.6,0,0,1,0], 'junt':[0,0,1,0,1.3],
    'una':[1,2.4,0,.8,-.4], 'fora':[.6,0,1.8,0], 'opcio':[0,1.7,2,0,-.5],
    'resposta':[.5,2,0,.4,0,1,0], 'cd':[0,.3,.2,0,1.8,0], 'drecera':[.3,0,.4,1,1.7],
    'torna':[1.6,1,0,0,-.5], 'barra':[2.3,.1,1,0,0], 'simples':[0,0,.4,1.3,1.8],
    'variable':[0,.7,.2,1.2,0], 'literal':[0,1,0,-.4,1.8,0], 'repte':[2,1,0,.7,1,0],
    'final':[0,1,0,1,1,0,2], 'solucio':[.5,1.8,.5,1.3,0], 'regla':[1.6,0,.6,0,1.3,0]
}

def locucio(c):
    k = c['key']
    rate, y = read(c['file'])
    assert rate == sr
    y = y.astype(float) / 32768
    if k in curves:
        a = curves[k]
        m = call(Sound(y, sr), 'To Manipulation', .01, 75, 420)
        tier = call(m, 'Extract pitch tier')
        n = call(tier,'Get number of points')
        for i in range(1,n+1):
            t = call(tier,'Get time from index',i)
            semi = np.interp(t*sr/len(y), np.linspace(0,1,len(a)), a)
            call(tier,'Multiply frequencies',t-.0001,t+.0001,2**(semi/12))
        call([tier,m], 'Replace pitch tier')
        y = call(m,'Get resynthesis (overlap-add)').values[0]
    # Respirs abans d'una pregunta, una resposta o una reacció.
    pauses = {'sorpresa':(.53,.235), 'tria':(.47,.19), 'alto':(.25,.135), 'una':(.65,.12)}
    if k in pauses:
        pos, gap = (round(a*sr) for a in pauses[k])
        y[pos-100:pos] *= np.linspace(1,0,100)
        y[pos:pos+100] *= np.linspace(0,1,100)
        y = np.concatenate((y[:pos],np.zeros(gap),y[pos:-gap]))
        y[-200:] *= np.linspace(1,0,200)
    speed = {'viatge':1.045,'sorpresa':1.035,'tria':.97,'opcio':.98,'regla':1.,'junt':1.03,
             'separa':1.,'tab':1.,'resposta':1.038,'repte':1.04}.get(k,1.017)
    y = resample(y, round(len(y)/speed))
    y = sosfilt(butter(2, 72, 'highpass',fs=sr,output='sos'), y)
    y *= .088 / np.sqrt(np.mean(y*y))
    return np.tanh(y*1.25)*.83

cursor = .32
S = {}
speech = []
for c in clips:
    y = locucio(c)
    c.update(start=cursor, end=cursor+len(y)/sr)
    S[c['key']] = cursor
    speech.append((cursor,y))
    cursor = c['end'] + c['pause']
duration = cursor+.72
(B/'pla.json').write_text(json.dumps(dict(clips=clips,S=S,duration=duration),ensure_ascii=False))
print({k:round(v,2) for k,v in S.items()},duration)
mix = np.zeros((round(sr*duration),2))
rng = np.random.default_rng(42)

def place(start,y,pan=0):
    i=round(start*sr)
    mix[i:i+len(y)] += y[:,None]*np.array([1-pan,1+pan])

for t,y in speech:
    place(t,y)
write(out/'dialeg.wav',sr,(mix[:,0]*32767).astype(np.int16))
tau=2*np.pi

def note(t,midi,vol=.053,pan=0,d=.72):
    x=np.arange(int(d*sr))/sr
    phase=tau*440*2**((midi-69)/12)*x
    y=(np.sin(phase)+.35*np.sin(phase*2.003)*np.exp(-11*x)+.13*np.sin(phase*4.02))
    y*=np.exp(-6*x/d)*(1-np.exp(-420*x))
    place(t,vol*y,pan)
    place(t+.123,vol*.11*y,-pan)

def click(t,vol=.043,pan=0):
    x=np.arange(2500)/sr
    y=rng.normal(size=len(x))
    y=sosfilt(butter(2,[900,5800],'bandpass',fs=sr,output='sos'),y)
    y=y*np.exp(-124*x)+np.sin(tau*x*rng.uniform(300,480))*np.exp(-68*x)
    place(t,vol*y,pan)

def ripple(t,notes,step=.115,vol=.054):
    for i,n in enumerate(notes):
        note(t+step*i,n,vol,(i-len(notes)/2)*.11)

def pop(t,freq,pan=0):
    x=np.arange(4000)/sr
    place(t,.08*np.sin(tau*freq*(x-.027*np.exp(-75*x)))*np.sin(np.pi*x/.17)**.4*np.exp(-26*x),pan)

def sweep(t):
    x=np.arange(8500)/sr
    y=sosfilt(butter(2,[280,2200],'bandpass',fs=sr,output='sos'),rng.normal(size=len(x)))
    place(t-.17,.04*y*np.sin(np.pi*x*sr/len(x))**3)

# El so de l'obturador, els caràcters, la tecla de retorn i les respostes.
click(.1,.088)
click(.18,.062)
ripple(.2,[74,81,85],.115,.034)
for k,offset,n,step in [('nom',.45,16,.094),('tab',.25,6,.22),('torna',1.18,5,.12)]:
    for i in range(n):
        click(S[k]+offset+i*step,.026,rng.uniform(-.25,.25))
for k in ['tria','opcio','final']:
    c=next(c for c in clips if c['key']==k)
    for i in range(3):
        note(c['end']+i*c['pause']/3,74+i*2,.031,0,.25)
for k in ['sorpresa','una','barra']:
    click(S[k]-.18,.07)
for k in ['sorpresa','rep','solucio']:
    t=S[k] + {'sorpresa':-.13,'rep':1.98,'solucio':.36}[k]
    pop(t,435,-.21)
    pop(t+.22,575,.21)
for k in ['espai','cometes','entrada','torna','simples','variable','repte']:
    sweep(S[k])
for t in [S['cometes']+3.46,S['cometes']+3.82]:
    note(t,86,.048,0,.36)
ripple(S['una']-.13,[69,74,78])
ripple(S['resposta'],[74,81])
ripple(S['cd']+2.55,[74,78,81],.084,.036)
ripple(S['barra']-.14,[81,85],.067,.042)
note(S['dobles']+1.6,78)
note(S['literal']+1.35,81)
ripple(S['repte'],[62,69,74],.09,.043)
ripple(cursor-1.3,[62,69,74,78,81,86],.137,.07)
note(cursor-.63,50,.088,0,1.06)
assert np.max(np.abs(mix)) < 1
write(B/'mix.wav',sr,(mix*32767).astype(np.int16))

def stamp(t):
    s,ms=divmod(round(t*1000),1000)
    return f'00:{s//60:02}:{s%60:02},{ms:03}'
with open(out/'espais-i-cometes.srt','w') as f:
    for i,c in enumerate(clips,1):
        txt=c['text']
        if len(txt)>40:
            ix=min((j for j,x in enumerate(txt) if x==' '),key=lambda j: abs(len(txt)/2-j)-(6 if txt[j-1] in '.,!?' else 0))
            txt=txt[:ix]+'\n'+txt[ix+1:]
        f.write(f"{i}\n{stamp(c['start'])} --> {stamp(c['end']+min(.18,c['pause']*.7))}\n{txt}\n\n")
