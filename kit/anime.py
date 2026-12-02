"""アニメ版（うごき机）の部品。各話は episodes/epNN_anime.py に書いて、リポジトリの直下から
`python3 episodes/epNN_anime.py` を実行すると、次の4つができる:

- anime/epNN.json   … うごき机の作品ファイル（うごき机の「作品」→「作品ファイルを読み込む」で開ける。とりおが直せる）
- anime/epNN.mp4    … 横 1280×720 の動画（X用）
- reels/epNN.mp4    … 縦 1080×1920 のリール（Instagram用。上にタイトル、まん中にアニメ、最後に図鑑メモ）
- anime/epNN_sheet.jpg … 3秒ごとのコマを並べた確認用の一覧

しくみ: カットの絵は kit/ のSVG部品で描き（1000×560の座標）、PNGにしてうごき机の層に「画像」として入れる。
タイムシート（どの絵を何コマ目から出すか）、層のスライド、カメラ（PAN・T.U.・ブレ）、音（効果音・BGM・鳴き声）は
うごき机の作品データの形で書く。音はうごき机の中の音づくり機能で作り、動画もうごき机の「全カットを動画に」で書き出す。
うごき机の本体は kit/ugoki/index.html（公開中のツールの写し）。

書き方（episodes/ep01_anime.py が見本）:
    from anime import *
    cut(len=96, scene='1　1662年', memo='…', camNote='PAN →', se='BGM しんみり IN', serif='',
        layers=[('BG', {1: img('c2bg', BG(bg,u), False)}, [(0,1)], []),
                ('A',  {1: img('c2a1', FG(a1,u), True), 2: img('c2a2', FG(a2,u), True)},
                       [(0,1),(4,2),(8,1)],                          # タイムシート: (何コマ目から, 絵の番号)。0の絵は「出さない」
                       [dict(f=0,x=-220,y=0,r=0,sc=1,o=1,e='linear'), dict(f=72,x=0,y=0,r=0,sc=1,o=1,e='out')])],  # 層のスライド
        cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='inout'), …],      # カメラ: 中心x,y（1280×720）、z=寄り、s=ブレ
        sounds=[('bgm','shin:14.5',0), ('se','pon',2), ('voice','ぽっ！',12)])
    make('ep01', 'よみがえれ、ドードー 第1話（アニメ）', '第1話　よみがえれ、ドードー', '図鑑メモの文')

動きのつけ方の目安（「コマを増やして、もっと動かす」）:
- 歩き・走りは2枚の交互にしない。最低4枚（接地→沈み→蹴り→浮き）を2〜3コマ打ちで回す
- 跳ぶ・驚く・着地は、ため（つぶれ）→伸び→戻りの3段を別の絵で描く。スライドだけで済ませない
- 顔のアップは、まばたき（目を閉じた絵を2コマ）と口の開閉を入れる
- 1カットに「止まっている層」しかないカットを作らない（背景だけでも風・波・光を1層動かす）
効果音: pyon pon shu kira don ashi piko bubu kotsun fuwa ／ BGM: 'shin|waku|hono|fushi:秒数' ／ 鳴き声: 'ぽっ！' など（16体は人間の言葉を話さない）
"""
import sys, os, io, json, base64, random, subprocess, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, os.path.join(ROOT, 'episodes'))
from epkit import FILT, W, H
import logos2 as Lg

def M(x, y):
    """1000×560 の座標を、うごき机の 1280×720 の座標にする（層の回転の中心などに使う）"""
    return (round(x*1.28571 - 2.86, 1), round(y*1.28571, 1))
def doc(content, us):
    d = ''.join(Lg.defs(u) for u in us)
    return f'<svg viewBox="0 0 1000 560" width="1280" height="720" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg"><defs>{FILT}{d}</defs>{content}</svg>'
def BG(bg, u): return doc(bg + f'<rect width="{W}" height="{H}" filter="url(#gr{u})" opacity=".5"/>', [u])
def FG(fg, u): return doc(f'<g filter="url(#hand)">{fg}</g>', [u])

jobs = []   # (key, svg, 透明か)
cuts = []
def img(key, svg, alpha):
    jobs.append((key, svg, alpha)); return key
def cut(**k):
    cuts.append(k); return k

USED_TITLE_VOICE = False
VOICE_CREDIT = '声: HTS voice「メイ」「タクミ」名古屋工業大学 (CC BY 3.0)、「tohoku-f01」東北大学 (CC BY 4.0)'
TITLE = ('file', 'anime/voice/title.wav', 6)   # タイトルのカットの sounds にこれを入れると、頭に子どもたちの「よみがえれー、ドードー！」が入る
SE_NAME = {'don': 'ドン', 'kira': 'キラーン', 'kotsun': 'コツン', 'pon': 'ポン', 'fuwa': 'ふわっ', 'pyon': 'ぴょん', 'shu': 'シュッ', 'ashi': 'あしおと', 'piko': 'ピコッ', 'bubu': 'ブブー'}
MOOD_NAME = {'shin': 'しんみり', 'waku': 'わくわく', 'hono': 'ほのぼの', 'fushi': 'ふしぎ'}
HEAD = '<html><head><link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@700;900&display=swap" rel="stylesheet"><style>html,body{margin:0;background:transparent}</style></head><body>'

def _render(pw):
    from PIL import Image
    out = {}
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 720})
    first = True
    for key, svg, alpha in jobs:
        pg.set_content(HEAD + svg + '</body></html>')
        pg.wait_for_timeout(1500 if first else 120); first = False
        png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': 1280, 'height': 720}, omit_background=alpha)
        im = Image.open(io.BytesIO(png)); buf = io.BytesIO()
        (im.convert('RGBA') if alpha else im.convert('RGB')).save(buf, 'WEBP', quality=86 if alpha else 84, method=5)
        out[key] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    b.close()
    return out

def _project(pid, name, srcs):
    rnd = random.Random(42)
    nid = lambda: ''.join(rnd.choice('abcdefghijklmnopqrstuvwxyz0123456789') for _ in range(9))
    proj = {'v': 2, 'id': pid, 'name': name, 'fps': 24, 'updated': 0, 'cuts': []}
    reqs = []
    for c in cuts:
        layers = []
        for spec in c['layers']:
            lname, draws, sheet, keys = spec[:4]
            piv = spec[4] if len(spec) > 4 else (640, 360)
            lay = {'id': nid(), 'name': lname, 'drawings': {}, 'sheet': [{'f': f, 'd': d} for f, d in sheet], 'keys': keys, 'px': piv[0], 'py': piv[1]}
            for n, key in draws.items():
                lay['drawings'][str(n)] = {'els': [{'t': 'img', 'src': srcs[key], 'x': 640, 'y': 360, 'w': 1280, 'h': 720}]}
            layers.append(lay)
        snds = []
        for kind, what, f in c.get('sounds', []):
            s = {'id': nid(), 'f': f, 'kind': {'se': 'se', 'bgm': 'bgm', 'voice': 'serif', 'file': 'serif'}[kind], 'vol': 1, 'span': kind == 'bgm'}
            if kind == 'file':   # 録った・作った音声ファイル（例: anime/voice/title.wav）
                import wave
                fp = os.path.join(ROOT, what); wv = wave.open(fp)
                s.update(name=os.path.basename(what), src='data:audio/wav;base64,'+base64.b64encode(open(fp, 'rb').read()).decode(), dur=wv.getnframes()/wv.getframerate())
                if what.endswith('title.wav'): s['name'] = '「よみがえれ、ドードー！」（子どもたちの声）'; global USED_TITLE_VOICE; USED_TITLE_VOICE = True
                snds.append(s); continue
            if kind == 'se':
                s['name'] = SE_NAME.get(what, what); s['vol'] = 1 if what == 'don' else .8; g = {'type': 'se', 'kind': what}
            elif kind == 'bgm':
                mood, sec = what.split(':'); s['name'] = MOOD_NAME.get(mood, mood)+'のBGM'; s['vol'] = .55; g = {'type': 'bgm', 'mood': mood, 'sec': float(sec), 'seed': 3}
            else:
                s['name'] = 'トト「'+what+'」'; g = {'type': 'voice', 'text': what, 'preset': 'hiyoko', 'pitch': 2, 'speed': 1.1, 'seed': 5}
            snds.append(s); reqs.append((s, g))
        proj['cuts'].append({'id': nid(), 'len': c['len'], 'memo': c['memo'], 'serif': c.get('serif', ''), 'scene': c.get('scene', ''), 'camNote': c.get('camNote', ''), 'se': c.get('se', ''),
            'in': c.get('inn', 'cut'), 'out': c.get('out', 'cut'), 'layers': layers,
            'cam': {'keys': c.get('cam') or [{'f': 0, 'x': 640, 'y': 360, 'z': 1, 'r': 0, 's': 0, 'e': 'inout'}]}, 'sounds': snds, 'panels': []})
    return proj, reqs

def _synth_page(tmp):
    """うごき机の音づくり（const SR〜genName の手前）だけを取り出したページ。うごき机と同じ音になる"""
    s = open(os.path.join(ROOT, 'kit', 'ugoki', 'index.html'), encoding='utf-8').read()
    code = s[s.index('const SR = 22050;'):s.index('function genName(')]
    p = os.path.join(tmp, 'synth.html')
    open(p, 'w', encoding='utf-8').write('<html><body><script>const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));\n'+code+'\nwindow.makeWav=async g=>{const buf=await genBuffer(g);return [URL.createObjectURL(wavBlob(buf)),buf.duration];};</script></body></html>')
    return 'file://'+p

def _tool_page(tmp):
    s = open(os.path.join(ROOT, 'kit', 'ugoki', 'index.html'), encoding='utf-8').read()
    p = os.path.join(tmp, 'ugoki.html')
    open(p, 'w', encoding='utf-8').write('<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0;font-size:14px;font-family:system-ui,sans-serif}[hidden]{display:none!important}</style></head><body>'+s+'</body></html>')
    return 'file://'+p

FETCH_B64 = '''async (u)=>{const bl=await (await fetch(u)).blob();const a=new Uint8Array(await bl.arrayBuffer());let s='';for(let i=0;i<a.length;i+=0x8000)s+=String.fromCharCode.apply(null,a.subarray(i,i+0x8000));return [bl.type,btoa(s)];}'''

def _reel(pw, title, memo, hvideo, out, tmp):
    """横のアニメを、縦 1080×1920 のリールにする（上にタイトル、最後に図鑑メモ3秒）"""
    F = '<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@700;900&display=swap" rel="stylesheet">'
    head = f'<div style="position:absolute;top:250px;width:1080px;text-align:center"><div style="font-size:66px;font-weight:900;color:#a9bdb6;-webkit-text-stroke:8px #5b4636;paint-order:stroke fill;letter-spacing:6px">よみがえれ、ドードー</div><div style="margin-top:26px;font-size:44px;font-weight:900;color:#5b4636">{title}</div></div>'
    body = 'margin:0;width:1080px;height:1920px;background:#f6efe2;font-family:Zen Maru Gothic;position:relative;color:#5b4636'
    credit = f'<div style="position:absolute;top:1700px;width:1080px;text-align:center;font-size:22px;color:#9a8572">{VOICE_CREDIT}</div>' if USED_TITLE_VOICE else ''
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    frame = '<div style="position:absolute;top:640px;left:0;width:1080px;height:608px;background:#5b4636"></div>'
    pg.set_content(f'<html><head>{F}</head><body style="{body}">{head}{frame}</body></html>'); pg.wait_for_timeout(1500); pg.screenshot(path=f'{tmp}/base.png')
    pg.set_content(f'<html><head>{F}</head><body style="{body}">{head}<div style="position:absolute;top:760px;left:80px;width:840px;padding:40px;background:#fff8ee;border-radius:30px;font-size:42px;line-height:1.65"><b>図鑑メモ</b><br>{memo}</div><div style="position:absolute;top:1400px;width:1080px;text-align:center;font-size:58px;font-weight:900;color:#9a8572">つづく</div>{credit}</body></html>')
    pg.wait_for_timeout(1500); pg.screenshot(path=f'{tmp}/end.png'); b.close()
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', hvideo], capture_output=True, text=True).stdout.strip())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', f'{dur:.3f}', '-i', f'{tmp}/base.png', '-i', hvideo, '-loop', '1', '-t', '3', '-i', f'{tmp}/end.png',
        '-filter_complex', '[1:v]scale=1080:608,setsar=1,fps=30[a];[0:v]fps=30,setsar=1[bg];[bg][a]overlay=0:640:shortest=1,format=yuv420p[m];[2:v]fps=30,setsar=1,format=yuv420p[e];[m][e]concat=n=2:v=1:a=0[v];[1:a]apad=pad_dur=3[au]',
        '-map', '[v]', '-map', '[au]', '-t', f'{dur+3:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)

def make(ep, name, title, memo, reel=True, reel_name=None):
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(ROOT, 'anime'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'reels'), exist_ok=True)
    jpath, hpath = os.path.join(ROOT, 'anime', ep+'.json'), os.path.join(ROOT, 'anime', ep+'.mp4')
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        srcs = _render(pw)
        proj, reqs = _project('dodo-'+ep+'-anime', name, srcs)
        b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # 音: うごき机の音づくりで作る
        pg.goto(_synth_page(tmp))
        for s, g in reqs:
            u = pg.evaluate('g=>window.makeWav(g)', g)
            s['src'] = 'data:audio/wav;base64,'+pg.evaluate(FETCH_B64, u[0])[1]; s['dur'] = u[1]; s['gen'] = g
        pg.goto(_tool_page(tmp)); pg.wait_for_timeout(800)
        json.dump(proj, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False)
        # うごき机で開いて、「全カットを動画に」で書き出す
        pg.click('#bProj'); pg.wait_for_timeout(300); pg.set_input_files('#mIn', jpath); pg.wait_for_timeout(1500)
        pg.click('#bExport'); pg.wait_for_timeout(300); pg.click('#xFilm')
        pg.wait_for_selector('#xOut video', timeout=600000)
        typ, data = pg.evaluate(FETCH_B64, pg.eval_on_selector('#xOut video', 'v=>v.src'))
        b.close()
        if errs: raise SystemExit('うごき机でエラー: '+' / '.join(errs))
        raw = os.path.join(tmp, 'raw.'+('mp4' if 'mp4' in typ else 'webm')); open(raw, 'wb').write(base64.b64decode(data))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', hpath], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', hpath, '-vf', 'fps=1/3,scale=320:-1,tile=5x4', '-frames:v', '1', os.path.join(ROOT, 'anime', ep+'_sheet.jpg')], check=True)
        if reel:
            _reel(pw, title, memo, hpath, os.path.join(ROOT, 'reels', (reel_name or ep)+'.mp4'), tmp)
    if USED_TITLE_VOICE: print('この動画には子どもたちの声が入っています。投稿文に次の1行を入れること →', VOICE_CREDIT)
    print('ok', jpath, hpath, f'{len(proj["cuts"])}カット', f'{sum(c["len"] for c in proj["cuts"])}コマ', f'{os.path.getsize(hpath)//1024}KB')
