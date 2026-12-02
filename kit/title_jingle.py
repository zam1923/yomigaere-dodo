"""アニメの頭で毎回流す、同じタイトル曲（約5秒）を作る。とりおの指示(2026-12-02): 声はやめて、最初はいつも同じBGM。
python3 kit/title_jingle.py → anime/title_jingle.wav（毎話これを使い回す。作り直すときだけ実行）
音は kit/sound.py と同じく、自作の曲をサウンドフォント FluidR3_GM（MIT）で鳴らしている。
ほんわか: ヘ長調、チェレスタとオルゴールのメロディ、ハープのアルペジオ、ピチカートの低音、最後にグロッケンのキラキラ。"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sound
from sound import Song, p, SR
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TEMPO_SCALE = 84/108   # sound.py は BPM84 固定なので、拍の長さを縮めて 108 相当にする

def main():
    sound.ensure_tools()
    k = TEMPO_SCALE
    s = Song()
    s.prog(0, 8, 110)    # チェレスタ（メロディ）
    s.prog(1, 10, 70)    # オルゴール（メロディを1オクターブ上で薄く）
    s.prog(2, 46, 85)    # ハープ
    s.prog(3, 45, 80)    # ピチカート
    s.prog(4, 9, 75)     # グロッケン（最後のキラキラ）
    s.prog(5, 48, 40)    # うしろの弦
    mel = [('C', 5, .5), ('F', 5, .5), ('A', 5, 1), ('G', 5, .5), ('F', 5, .5), ('D', 5, 1), ('E', 5, .5), ('G', 5, .5), ('F', 5, 2.5)]
    t = 0.25
    for nm, o, d in mel:
        s.note(0, p(nm, o), t*k, d*k*.95, 78); s.note(1, p(nm, o)+12, t*k, d*k*.9, 40); t += d
    # はじめのハープのグリッサンド（下から上へ）
    for i, (nm, o) in enumerate([('F', 3), ('A', 3), ('C', 4), ('F', 4), ('A', 4), ('C', 5)]):
        s.note(2, p(nm, o), i*0.04, 1.2*k, 55)
    chords = [(0.25, 2, 'F', ['F', 'A', 'C']), (2.25, 2, 'Bb', ['Bb', 'D', 'F']), (4.25, 1, 'C', ['C', 'E', 'G']), (5.25, 2.5, 'F', ['F', 'A', 'C'])]
    for b, d, root, ch in chords:
        arp = [p(ch[0], 3), p(ch[1], 3), p(ch[2], 3), p(ch[0], 4)]
        for i in range(int(d*2)):
            s.note(2, arp[i % 4], (b+i*.5)*k, .5*k, 48)
        s.note(3, p(root, 2), b*k, .6*k, 72)
        for n in ch: s.note(5, p(n, 4), b*k, d*k, 34)
    # 最後のキラキラ
    for i, (nm, o) in enumerate([('F', 6), ('A', 6), ('C', 7), ('F', 7)]):
        s.note(4, p(nm, o), (5.25+i*.12)*k, 1.5*k, 60-i*6)
    x = sound.render(s.build())
    n = int((7.75*60/108+1.0)*SR)
    x = x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n-len(x))])
    x = x/np.max(np.abs(x))*0.8
    fo = int(0.6*SR); x[-fo:] *= np.linspace(1, 0, fo)
    os.makedirs(os.path.join(ROOT, 'anime'), exist_ok=True)
    out = os.path.join(ROOT, 'anime', 'title_jingle.wav')
    sf.write(out, x, SR, subtype='PCM_16')
    print('ok', out, f'{len(x)/SR:.2f}秒')

if __name__ == '__main__':
    main()
