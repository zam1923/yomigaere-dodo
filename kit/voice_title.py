"""アニメの頭に入れる「よみがえれ、ドードー！」の声（子どもっぽい声が何人も重なる）を作る。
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
    fetch()
    src = {k: analyze(tts(v)) for k, v in {
        'mei': f'{CACHE}/mei_happy.htsvoice', 'mei_a': f'{CACHE}/mei_angry.htsvoice',
        'takumi': f'{CACHE}/takumi_happy.htsvoice', 'tohoku': f'{CACHE}/tohoku/tohoku-f01-happy.htsvoice'}.items()}
    base = feat(src['mei'][1])
    al = {}
    for k, (f0, sp, ap) in src.items():   # みんなを「メイ」のタイミングに合わせる
        ix = np.arange(len(base)) if k == 'mei' else dtw_path(base, feat(sp))
        al[k] = (f0[ix], sp[ix], ap[ix])
    V = [  # (元の声, 高さ, 声の細さ, 抑揚, 左右, 音量)
        ('mei', 1.45, 1.16, 1.2, -0.6, 1.0),     # 高い女の子
        ('mei', 1.8, 1.27, 1.4, 0.75, .7),       # 小さい子
        ('mei_a', 1.35, 1.12, 1.5, 0.1, .85),    # 張り上げる子
        ('takumi', 2.0, 1.14, 1.2, -0.3, .95),   # 男の子
        ('takumi', 2.3, 1.22, 1.6, 0.4, .75),    # 元気な男の子
        ('tohoku', 1.4, 1.2, 1.3, 0.55, .9),     # ちがう声の女の子
    ]
    ys = [(voice(*al[k], p, fm, sw)*g, pan) for k, p, fm, sw, pan, g in V]
    n = min(len(y) for y, _ in ys); lead = int(0.05*SR)
    out = np.zeros((n+lead+int(0.25*SR), 2))
    for y, pan in ys:
        l, r = np.sqrt((1-pan)/2), np.sqrt((1+pan)/2)
        out[lead:lead+n, 0] += y[:n]*l; out[lead:lead+n, 1] += y[:n]*r
    out = out/np.max(np.abs(out))*0.89
    fade = int(0.06*SR); out[lead+n-fade:lead+n] *= np.linspace(1, 0, fade)[:, None]
    os.makedirs(os.path.join(ROOT, 'anime', 'voice'), exist_ok=True)
    p = os.path.join(ROOT, 'anime', 'voice', 'title.wav')
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out*32767).astype('<i2').tobytes())
    print('ok', p, f'{len(out)/SR:.2f}秒')

if __name__ == '__main__':
    main()
