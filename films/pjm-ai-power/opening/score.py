"""Original opening underscore for AVERO's PJM report. No sampled recordings."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import sosfilt, butter
from pathlib import Path

rate = 48000
length = 105
mix = np.zeros((length * rate, 2), dtype=np.float32)
rng = np.random.default_rng(3829)
beat = 60 / 86

def place(start, signal, pan):
    first = int(start * rate)
    if first >= len(mix):
        return
    section = mix[first:first+len(signal)]
    section += signal[:len(section), None] * np.sqrt([1-pan, pan])

def note(start, midi, duration, gain, pan, soft=False):
    t = np.arange(int(duration*rate)) / rate
    freq = 440 * 2**((midi-69)/12)
    phase = 2*np.pi*freq*t
    if soft:
        env = (1-np.exp(-t/.75)) * np.minimum(1,(duration-t)/1.4)**2
        wave = np.sin(phase + .20*np.sin(2*np.pi*.23*t)) + .18*np.sin(phase*2.001)
    else:
        env = (1-np.exp(-t/.008))*np.exp(-t/.44)*np.minimum(1,(duration-t)/.15)
        wave = np.sin(phase) + .3*np.sin(2*phase)*np.exp(-t/.17) + .10*np.sin(phase*3.01)*np.exp(-t/.09)
    place(start, gain*env*wave, pan)

chords = [(50,57,64,65),(46,53,60,64),(48,55,62,65),(45,52,59,62)]
for bar in range(38):
    start = bar*4*beat
    chord = chords[(bar//2)%4]
    if bar%2 == 0:
        for i,pitch in enumerate(chord[:3]):
            note(start+i*.07,pitch,8*beat+1.1,.033 if i else .053,[.44,.28,.72][i],True)
    for offset,index in ((.5,1),(2,2),(3.5,3)) if bar%4 != 3 else ((1,2),):
        note(start+offset*beat,chord[index]+12,1.75,.061 if index==1 else .043,.38+.12*index)
    if 3 <= bar <= 28:
        for offset in (0,2.75):
            t=np.arange(int(.26*rate))/rate
            tap=sosfilt(butter(2,[180,850],btype='bandpass',fs=rate,output='sos'),rng.standard_normal(len(t)))
            place(start+offset*beat,.10*tap*np.exp(-t/.040)*np.minimum(1,t/.003),.52)
for channel,delay in ((0,.183),(1,.248)):
    n=int(delay*rate)
    mix[n:,channel]+=.13*mix[:-n,1-channel]
envelope=np.minimum(1,np.arange(len(mix))/(rate*1.4))*np.minimum(1,np.arange(len(mix))[::-1]/(rate*3))
mix*=envelope[:,None]
wavfile.write(Path(__file__).with_name('pjm-underscore.wav'), rate, (mix*32767).astype('int16'))
