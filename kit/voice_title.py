"""アニメの頭に入れる「よみがえれ、ドードー。」の声（1人・ほんわか）を作る。
python3 kit/voice_title.py → anime/voice/title.wav（毎話これを使い回す。作り直すときだけ実行）

声の元（どちらも無料・クレジット表記で使える）:
- HTS voice「メイ」 (c) Nagoya Institute of Technology, MMDAgent Project Team — CC BY 3.0
- HTS voice「tohoku-f01」 (c) Tohoku University, Intelligent Communication Network Lab — CC BY 4.0
→ 使った動画の投稿文か最後の画面に、CREDITS.md の「声」の行を出すこと。
- HTS voice「タクミ」 (c) Nagoya Institute of Technology, MMDAgent Project Team — CC BY 3.0
しくみ: Open JTalk（pyopenjtalk）で4つの声の元に読ませ、ぜんぶを「メイ」の言い方のタイミングに
1音ずつ合わせる（DTW）。そこから WORLD（pyworld）で声の高さと声の太さ（フォルマント）を変えて
タイプのちがう子ども6人を作り、口をそろえて同時に言わせる。"""
import os, sys, subprocess, zipfile, urllib.request, wave
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CACHE = '/tmp/dodo_voices'
TEXT = 'よみがえれー、ドードー！'
SR = 48000

def fetch():
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(f'{CACHE}/tohoku'):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/icn-lab/htsvoice-tohoku-f01', f'{CACHE}/tohoku'], check=True)
    if not os.path.exists(f'{CACHE}/mei_happy.htsvoice'):
        z = f'{CACHE}/mmd.zip'
        urllib.request.urlretrieve('https://sourceforge.net/projects/mmdagent/files/MMDAgent_Example/MMDAgent_Example-1.8/MMDAgent_Example-1.8.zip/download', z)
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if n.endswith(('mei_happy.htsvoice', 'mei_angry.htsvoice', 'mei_normal.htsvoice', 'takumi_happy.htsvoice', 'takumi_angry.htsvoice')):
                    open(f'{CACHE}/'+os.path.basename(n), 'wb').write(zf.read(n))

def tts(voice):
    import pyopenjtalk
    from pyopenjtalk.htsengine import HTSEngine
    e = HTSEngine(voice.encode())
    x = np.asarray(e.synthesize(pyopenjtalk.extract_fullcontext(TEXT)), dtype=np.float64)
    sr = e.get_sampling_frequency()
    x = np.interp(np.linspace(0, len(x)-1, int(len(x)*SR/sr)), np.arange(len(x)), x)
    th = 0.02*np.max(np.abs(x)); i = np.argmax(np.abs(x) > th); j = len(x)-np.argmax(np.abs(x[::-1]) > th)
    return x[i:j]

def analyze(x):
    import pyworld as pw
    f0, t = pw.harvest(x, SR, f0_floor=70, f0_ceil=800, frame_period=5)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    return f0, sp, ap

def feat(sp):
    import pyworld as pw
    mc = pw.code_spectral_envelope(sp, SR, 24)[:, 1:]
    return (mc-mc.mean(0))/(mc.std(0)+1e-6)

def dtw_path(A, B):
    """A の各フレームに対応する B のフレーム番号"""
    n, m = len(A), len(B)
    d = ((A[:, None, :]-B[None, :, :])**2).sum(-1)
    D = np.full((n+1, m+1), np.inf); D[0, 0] = 0
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i, j] = d[i-1, j-1]+min(D[i-1, j], D[i, j-1], D[i-1, j-1])
    i, j, idx = n, m, {}
    while i > 0 and j > 0:
        idx.setdefault(i-1, j-1)
        k = np.argmin([D[i-1, j-1], D[i-1, j], D[i, j-1]])
        if k == 0: i, j = i-1, j-1
        elif k == 1: i -= 1
        else: j -= 1
    return np.array([idx.get(k, 0) for k in range(n)])

def warp_formant(sp, a):
    n = sp.shape[1]; k = np.arange(n)
    return np.array([np.interp(k/a, k, row) for row in sp])

def voice(f0, sp, ap, pitch, formant, swing=1.0):
    """pitch: 高さの倍率、formant: 声の細さ（>1で幼く）、swing: 抑揚の大きさ"""
    import pyworld as pw
    v = f0 > 0; f = f0.copy()
    if v.any():
        lm = np.exp(np.log(f[v]).mean()); f[v] = np.exp(np.log(lm)+(np.log(f[v])-np.log(lm))*swing)*pitch
    y = pw.synthesize(f, warp_formant(sp, formant), ap, SR, 5)
    return y/np.max(np.abs(y))

def main():
    """とりおの指示(12-02): 声は1人、ほんわかした感じで。加工はほとんどせず、ゆっくり・やわらかく"""
    import pyopenjtalk
    from pyopenjtalk.htsengine import HTSEngine
    fetch()
    e = HTSEngine(f'{CACHE}/mei_happy.htsvoice'.encode())
    e.set_speed(0.86); e.add_half_tone(1.5)
    x = np.asarray(e.synthesize(pyopenjtalk.extract_fullcontext('よみがえれ、ドードー。')), dtype=np.float64)
    sr = e.get_sampling_frequency()
    x = np.interp(np.linspace(0, len(x)-1, int(len(x)*SR/sr)), np.arange(len(x)), x)
    th = 0.02*np.max(np.abs(x)); i = np.argmax(np.abs(x) > th); j = len(x)-np.argmax(np.abs(x[::-1]) > th)
    x = x[i:j]
    # やわらかく: 高い音を少し丸める（ゆるい低域通過）
    k = np.exp(-np.arange(-24, 25)**2/(2*3.0**2)); k /= k.sum(); x = np.convolve(x, k, 'same')*.6+x*.4
    lead = int(0.05*SR); out = np.concatenate([np.zeros(lead), x, np.zeros(int(0.25*SR))])
    out = out/np.max(np.abs(out))*0.8
    fi = int(0.02*SR); out[lead:lead+fi] *= np.linspace(0, 1, fi)
    fo = int(0.08*SR); out[lead+len(x)-fo:lead+len(x)] *= np.linspace(1, 0, fo)
    os.makedirs(os.path.join(ROOT, 'anime', 'voice'), exist_ok=True)
    p = os.path.join(ROOT, 'anime', 'voice', 'title.wav')
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out*32767).astype('<i2').tobytes())
    print('ok', p, f'{len(out)/SR:.2f}秒')

if __name__ == '__main__':
    main()
