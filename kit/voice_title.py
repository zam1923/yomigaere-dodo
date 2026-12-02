"""アニメの頭に入れる「よみがえれ、ドードー！」の声（子どもっぽい声が何人も重なる）を作る。
python3 kit/voice_title.py → anime/voice/title.wav（毎話これを使い回す。作り直すときだけ実行）

声の元（どちらも無料・クレジット表記で使える）:
- HTS voice「メイ」 (c) Nagoya Institute of Technology, MMDAgent Project Team — CC BY 3.0
- HTS voice「tohoku-f01」 (c) Tohoku University, Intelligent Communication Network Lab — CC BY 4.0
→ 使った動画の投稿文か最後の画面に、CREDITS.md の「声」の行を出すこと。
しくみ: Open JTalk（pyopenjtalk）で読ませ、少しゆっくり生成してから速く再生し直して声を高く・幼くし、
5人ぶんを少しずつずらして左右に散らして重ねる。"""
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
                if n.endswith(('mei_happy.htsvoice', 'mei_bashful.htsvoice', 'mei_normal.htsvoice')):
                    open(f'{CACHE}/'+os.path.basename(n), 'wb').write(zf.read(n))

def kid(voice, half, speed, shift):
    """half: 音の高さ（半音）、shift: 速く再生し直す倍率（声が幼くなる）"""
    import pyopenjtalk
    from pyopenjtalk.htsengine import HTSEngine
    e = HTSEngine(voice.encode())
    e.set_speed(speed/shift); e.add_half_tone(half)
    labels = pyopenjtalk.extract_fullcontext(TEXT)
    x = np.asarray(e.synthesize(labels), dtype=np.float64)
    sr = e.get_sampling_frequency()
    n = int(len(x)/shift*SR/sr)
    return np.interp(np.linspace(0, len(x)-1, n), np.arange(len(x)), x)

def main():
    fetch()
    V = [  # (声, 半音, 話す速さ, 幼くする倍率, ずれ秒, 左右, 音量)
        (f'{CACHE}/mei_happy.htsvoice', 3, 1.05, 1.22, 0.00, -0.5, 1.0),
        (f'{CACHE}/tohoku/tohoku-f01-happy.htsvoice', 4, 1.0, 1.25, 0.05, 0.5, 1.0),
        (f'{CACHE}/mei_bashful.htsvoice', 5, 1.08, 1.18, 0.09, -0.2, .8),
        (f'{CACHE}/tohoku/tohoku-f01-neutral.htsvoice', 2, 0.97, 1.3, 0.03, 0.25, .85),
        (f'{CACHE}/mei_normal.htsvoice', 6, 1.02, 1.15, 0.12, 0.8, .7),
    ]
    tracks = []
    for v, h, sp, sh, d, pan, g in V:
        x = kid(v, h, sp, sh); x = x/np.max(np.abs(x))*g
        x = np.concatenate([np.zeros(int(d*SR)), x])
        tracks.append((x, pan))
    n = max(len(x) for x, _ in tracks)+int(0.3*SR)
    out = np.zeros((n, 2))
    for x, pan in tracks:
        l, r = np.sqrt((1-pan)/2), np.sqrt((1+pan)/2)
        out[:len(x), 0] += x*l; out[:len(x), 1] += x*r
    # 少しだけ広がり（小さな部屋のような短い反響）
    for dl, gain in [(0.023, .18), (0.041, .12)]:
        k = int(dl*SR); out[k:] += out[:-k][:, ::-1]*gain
    out = out/np.max(np.abs(out))*0.89
    fade = int(0.08*SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    os.makedirs(os.path.join(ROOT, 'anime', 'voice'), exist_ok=True)
    p = os.path.join(ROOT, 'anime', 'voice', 'title.wav')
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out*32767).astype('<i2').tobytes())
    print('ok', p, f'{n/SR:.2f}秒')

if __name__ == '__main__':
    main()
