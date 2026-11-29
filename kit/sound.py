"""リール用の音。BGMは自作の曲をサウンドフォント(FluidR3_GM, MIT)で鳴らし、効果音は Button Sounds(MIT)の録音を使う。
make(path, panel_sec, end_sec, moods, sfx): moods はコマごとに 'light' / 'dark'、sfx は {コマ番号: 種類}
種類: sparkle / stamp / crack / pop / splash / gulp
"""
import os, subprocess, tempfile, numpy as np, wave
import soundfile as sf
from scipy.signal import resample_poly
import mido
SR = 44100
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
HERE = os.path.dirname(os.path.abspath(__file__))
BPM = 84

def ensure_tools():
    if os.path.exists(SF2) and subprocess.call(["which", "fluidsynth"], stdout=subprocess.DEVNULL) == 0: return
    sudo = [] if os.geteuid() == 0 else ["sudo"]
    subprocess.run(sudo + ["apt-get", "install", "-y", "-q", "fluidsynth", "fluid-soundfont-gm"], check=False, stdout=subprocess.DEVNULL)
    if not os.path.exists(SF2):
        subprocess.run(sudo + ["apt-get", "update", "-q"], stdout=subprocess.DEVNULL)
        subprocess.run(sudo + ["apt-get", "install", "-y", "-q", "fluidsynth", "fluid-soundfont-gm"], check=True, stdout=subprocess.DEVNULL)

def render(mid):
    """MIDIをWAVにして、モノラルのnumpy配列で返す"""
    with tempfile.TemporaryDirectory() as d:
        m, w = f"{d}/a.mid", f"{d}/a.wav"; mid.save(m)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.7", "-r", str(SR), "-F", w, SF2, m], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, sr = sf.read(w); return x.mean(1) if x.ndim > 1 else x

class Song:
    def __init__(self):
        self.mid = mido.MidiFile(ticks_per_beat=480); self.ev = {}
        t = mido.MidiTrack(); t.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM))); self.mid.tracks.append(t)
    def prog(self, ch, p, vol=100): self.ev.setdefault(ch, []).extend([(0, mido.Message("program_change", channel=ch, program=p)), (0, mido.Message("control_change", channel=ch, control=7, value=vol)), (0, mido.Message("control_change", channel=ch, control=91, value=70))])
    def note(self, ch, n, beat, dur, vel=70):
        self.ev.setdefault(ch, []).extend([(beat, mido.Message("note_on", channel=ch, note=n, velocity=vel)), (beat + dur, mido.Message("note_off", channel=ch, note=n, velocity=0))])
    def build(self):
        for ch, evs in self.ev.items():
            tr = mido.MidiTrack(); last = 0
            for b, msg in sorted(evs, key=lambda e: (e[0], e[1].type == "note_on")):
                tk = int(round(b * 480)); tr.append(msg.copy(time=tk - last)); last = tk
            self.mid.tracks.append(tr)
        return self.mid

N = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11, "Bb": 10}
def p(name, octv): return 12 * (octv + 1) + N[name]

# あかるい曲(ヘ長調): F - Dm - Bb - C を2周。メロディはチェレスタ、伴奏はハープのアルペジオ、低音はピチカート、うしろに弦
LIGHT_CHORDS = [("F", ["F", "A", "C"]), ("D", ["D", "F", "A"]), ("Bb", ["Bb", "D", "F"]), ("C", ["C", "E", "G"])] * 2
LIGHT_MEL = [[("A",4,1),("C",5,1),("F",5,1.5),("E",5,.5)], [("D",5,1),("C",5,1),("A",4,2)], [("Bb",4,1),("D",5,1),("F",5,1),("D",5,1)], [("C",5,1.5),("Bb",4,.5),("G",4,2)],
             [("A",4,1),("C",5,1),("F",5,1),("G",5,1)], [("A",5,1.5),("G",5,.5),("F",5,2)], [("D",5,1),("F",5,1),("E",5,1),("D",5,1)], [("C",5,2),("A",4,2)]]
# くらい曲(ニ短調): Dm - Bb - Gm - A。弦とコントラバスの長い音、チェレスタがぽつぽつ
DARK_CHORDS = [("D", ["D", "F", "A"]), ("Bb", ["Bb", "D", "F"]), ("G", ["G", "Bb", "D"]), ("A", ["A", "C", "E"])] * 2

def light_song(beats):
    s = Song(); s.prog(0, 8, 105); s.prog(1, 46, 80); s.prog(2, 45, 85); s.prog(3, 48, 45)
    b = 0
    while b < beats:
        for (root, ch), mel in zip(LIGHT_CHORDS, LIGHT_MEL):
            if b >= beats: break
            t = b
            for nm, o, d in mel: s.note(0, p(nm, o), t, d * .95, 72); t += d
            arp = [p(ch[0], 3), p(ch[1], 3), p(ch[2], 3), p(ch[0], 4), p(ch[2], 3), p(ch[1], 3), p(ch[0], 4), p(ch[1], 4)]
            for i, n in enumerate(arp): s.note(1, n, b + i * .5, .5, 52)
            s.note(2, p(root, 2), b, .8, 70); s.note(2, p(root, 2), b + 2, .8, 60)
            for n in ch: s.note(3, p(n, 4), b, 4, 38)
            b += 4
    return s.build()

def dark_song(beats):
    s = Song(); s.prog(0, 8, 90); s.prog(1, 48, 75); s.prog(2, 43, 80)
    b = 0
    while b < beats:
        for root, ch in DARK_CHORDS:
            if b >= beats: break
            for n in ch: s.note(1, p(n, 3), b, 4, 46)
            s.note(2, p(root, 2), b, 4, 60)
            s.note(0, p(ch[2], 5), b + 1, 1.5, 40); s.note(0, p(ch[1], 5), b + 3, 1, 34)
            b += 4
    return s.build()

def sample(name, which=0, part="down"):
    """Button Sounds の1回分を取り出す(down=0.2秒, up=0.8秒)"""
    x, sr = sf.read(f"{HERE}/sfx/{name}.wav"); x = x.mean(1) if x.ndim > 1 else x
    s = 1.0 + which + (0 if part == "down" else 0.2); d = 0.2 if part == "down" else 0.8
    y = x[int(s * sr):int((s + d) * sr)]
    return resample_poly(y, SR, sr) if sr != SR else y

def midi_fx(kind):
    s = Song()
    if kind == "sparkle":
        s.prog(0, 9, 110); s.prog(1, 8, 100)
        for i, n in enumerate([84, 88, 91, 96, 100]): s.note(0, n, i * .12, .8, 80); s.note(1, n - 12, i * .12, .8, 55)
    elif kind == "splash":
        s.prog(0, 122, 120); s.note(0, 60, 0, 1.2, 110)
    return render(s.build())

def sfx(kind):
    if kind in ("sparkle", "splash"): return midi_fx(kind)
    if kind == "stamp": return np.concatenate([sample("lock-closed", 0, "down"), sample("lock-closed", 0, "up")])
    if kind == "pop": return sample("popper-dice", 1, "down")
    if kind == "gulp": return sample("popper-empty", 2, "down")
    if kind == "crack":  # パキ、パキ、パキッ
        out = np.zeros(int(.9 * SR))
        for i, (t, nm) in enumerate([(0, "ps5-snappy"), (.22, "ps5-snappy"), (.5, "treadmill-sharp")]):
            y = sample(nm, i, "down") * (0.6 + 0.2 * i); a = int(t * SR); out[a:a + len(y)] += y[:len(out) - a]
        return out
    return np.zeros(1)

def make(path, panel_sec, end_sec, moods, fx):
    ensure_tools()
    total = panel_sec * len(moods) + end_sec; n = int(total * SR)
    beats = total * BPM / 60 + 4
    lt = render(light_song(beats)); dk = render(dark_song(beats))
    def fit(x): y = np.zeros(n); y[:min(n, len(x))] = x[:n]; return y
    lt, dk = fit(lt), fit(dk)
    gl = np.zeros(n); gd = np.zeros(n)
    for i, m in enumerate(moods + [moods[-1] if moods else "light"]):
        s = int(i * panel_sec * SR); e = min(n, int((i + 1) * panel_sec * SR)) if i < len(moods) else n
        (gd if m == "dark" else gl)[s:e] = 1
    k = int(.8 * SR); kern = np.ones(k) / k; gl = np.convolve(gl, kern, "same"); gd = np.convolve(gd, kern, "same")
    bed = lt * gl + dk * gd
    bed = bed / max(1e-6, np.percentile(np.abs(bed), 99.5)) * 0.42
    mix = bed.copy()
    for i, kind in fx.items():
        s = int((i * panel_sec + 0.35) * SR); x = sfx(kind)
        x = x / max(1e-6, np.abs(x).max()) * (0.45 if kind in ("sparkle", "splash") else 0.6)
        e = min(n, s + len(x)); mix[s:e] += x[:e - s]
        # 効果音の間はBGMを少し下げる
        mix[s:e] -= bed[s:e] * 0.35
    # 音量をそろえる(スマホで聞きやすい大きさ: 平均 -15dB 前後)
    rms = np.sqrt((mix ** 2).mean()); mix = mix * (10 ** (-15 / 20) / max(rms, 1e-6))
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    fade = int(2.0 * SR); mix[-fade:] *= np.linspace(1, 0, fade); mix[:int(.3 * SR)] *= np.linspace(0, 1, int(.3 * SR))
    pcm = (np.clip(mix * 0.92, -1, 1) * 32767).astype(np.int16); st = np.stack([pcm, pcm], 1)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
