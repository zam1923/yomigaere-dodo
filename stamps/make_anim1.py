"""LINEアニメーションスタンプ第1弾: トトが「動きで」気持ちを伝える8種（文字なし）。
python3 stamps/make_anim1.py で stamps/anim1/ に APNG（01.png〜08.png, main.png）と tab.png、stamps/anim1_line.zip ができる。
仕様（LINE Creators Market アニメーションスタンプ）: 最大320×270・背景透過・5〜20フレーム・1本4秒以内（ループ込み）・1MB以下。
世界の決まり: 人間の言葉なし、人間の道具なし（寝床は葉っぱの巣、食べ物は木の実）。"""
import sys, os, math, asyncio, zipfile, subprocess, shutil
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import gen, turn
from gen import O, S, L, eye, cheek
from ep1b import heart, twinkle, bang

OUT = os.path.join(HERE, 'anim1')
W, H = 320, 270
N = 20                     # 1本20フレーム（LINEの上限）

def ease(t): return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
def seg(f, a, b): return max(0., min(1., (f-a)/(b-a))) if b > a else (1. if f >= a else 0.)

# ---------- トト（動かせる版） ----------
def wing(side, ang):
    # 肩(42,118)/(158,118)を軸に回す。ang>0で上へ
    if side == 'L':
        return f'<g transform="rotate({ang} 42 118)"><path d="M40 112 Q16 118 18 146 Q32 146 44 136Z" fill="#94aba3" {S}/></g>'
    return f'<g transform="rotate({-ang} 158 118)"><path d="M160 112 Q184 118 182 146 Q168 146 156 136Z" fill="#94aba3" {S}/></g>'

def feet(mode='stand', ph=0):
    g = '<g stroke="#b7862f" stroke-width="5" stroke-linecap="round" fill="none">{}</g>'
    if mode == 'none': return ''
    if mode == 'tuck':   # 跳んでいる時は足をちぢめる
        return g.format('<path d="M80 164 L74 182 M80 164 L84 182 M80 164 L68 178"/><path d="M120 164 L116 182 M120 164 L126 182 M120 164 L132 178"/>')
    if mode == 'walk':
        a = math.sin(ph)*10
        return g.format(f'<path d="M80 164 L{76+a} 190 M80 164 L{84+a} 190 M80 164 L{68+a} 186"/><path d="M120 164 L{116-a} 190 M120 164 L{124-a} 190 M120 164 L{132-a} 186"/>')
    return g.format('<path d="M80 164 L76 190 M80 164 L84 190 M80 164 L68 186"/><path d="M120 164 L116 190 M120 164 L124 190 M120 164 L132 186"/>')

def face(kind):
    if kind == 'yawn':
        return gen.CREST+gen.HEAD+f'<path d="M74 112 Q100 96 126 112 Q128 128 118 134 Q100 128 82 134 Q72 128 74 112Z" fill="#f2d98d" {S}/><path d="M80 140 Q100 132 120 140 Q118 166 100 170 Q82 166 80 140Z" fill="#f2d98d" {S}/><ellipse cx="100" cy="146" rx="10" ry="6" fill="#c0564a"/>'+f'<path d="M64 98 Q74 106 84 98" {L}/><path d="M116 98 Q126 106 136 98" {L}/>'+gen.CHEEKS
    if kind == 'chew':
        return gen.CREST+gen.HEAD+gen.BEAK+gen.BEAKLINE+f'<path d="M64 100 Q74 88 84 100" {L}/><path d="M116 100 Q126 88 136 100" {L}/>'+cheek(52,118,14,10,'.95')+cheek(148,118,14,10,'.95')
    if kind == 'dot':   # 目が点
        return gen.CREST+gen.HEAD+gen.BEAK+gen.BEAKLINE+f'<circle cx="74" cy="98" r="3" fill="{O}"/><circle cx="126" cy="98" r="3" fill="{O}"/>'+gen.CHEEKS
    return gen.face(kind)

def toto(kind='n', x=0, y=0, sx=1, sy=1, rot=0, wl=0, wr=0, fm='stand', ph=0):
    # 足もと(100,190)を基準に、のび・ちぢみ・かたむき
    inner = feet(fm, ph)+wing('L', wl)+wing('R', wr)+face(kind)
    return f'<g transform="translate({x} {y}) translate(100 190) rotate({rot}) scale({sx} {sy}) translate(-100 -190)">{inner}</g>'

def squash(t):   # 着地のつぶれ 0..1
    return 1+0.18*t, 1-0.2*t

# ---------- 小物（人間の道具は使わない） ----------
NEST_BACK = f'<ellipse cx="100" cy="196" rx="96" ry="26" fill="#a5834f" {S}/>'
def nest_front():
    tw = ''.join(f'<path d="M{x} {y} q{dx} -8 {dx*2} 0" fill="none" stroke="#7a5a33" stroke-width="3.5" stroke-linecap="round"/>' for x, y, dx in [(16,206,14),(52,214,16),(96,216,14),(136,212,16),(170,204,10)])
    lv = ''.join(f'<path transform="translate({x} {y}) rotate({r})" d="M0 0 Q14 -14 30 0 Q14 12 0 0Z" fill="#8fbf7a" {S}/>' for x, y, r in [(0,190,-20),(150,186,10),(60,206,-6),(110,208,8)])
    return f'<path d="M4 196 Q8 232 100 232 Q192 232 196 196 Q150 214 100 214 Q50 214 4 196Z" fill="#b8925a" {S}/>'+tw+lv
def fruit(x, y, bites=0, s=1):
    b = ''.join(f'<circle cx="{14-i*9}" cy="{-16+i*4}" r="9" fill="#000"/>' for i in range(bites))
    m = f'<mask id="bm{bites}{int(x)}"><rect x="-40" y="-40" width="80" height="80" fill="#fff"/>{b}</mask>'
    return f'<g transform="translate({x} {y}) scale({s})"><defs>{m}</defs><g mask="url(#bm{bites}{int(x)})"><circle r="20" fill="#e2664f" {S}/><ellipse cx="-7" cy="-7" rx="5" ry="3.5" fill="#fff" opacity=".6"/></g><path d="M0 -20 Q2 -30 8 -34" fill="none" stroke="#7a5a33" stroke-width="4" stroke-linecap="round"/><path d="M6 -30 Q20 -38 26 -26 Q14 -22 6 -30Z" fill="#8fbf7a" stroke="{O}" stroke-width="3"/></g>'
def crumbs(t, x, y):
    return ''.join(f'<circle cx="{x+dx*t*30}" cy="{y-10+(t*t*40)-dy*t*20}" r="3.5" fill="#e2664f" opacity="{1-t}"/>' for dx, dy in [(-1,1),(1,1.2),(.4,1.6)]) if 0 < t < 1 else ''
def zz(f, x, y):
    out = ''
    for i in range(3):
        t = ((f - i*6) % 18)/18
        if f >= i*6:
            out += f'<text x="{x+i*14+t*20}" y="{y-t*60}" font-family="Zen Maru Gothic, sans-serif" font-weight="900" font-size="{22+t*14}" fill="{O}" opacity="{1-t*t}">Z</text>'
    return out
def lines(x, y, n=3, s=1, op=1):
    return ''.join(f'<path d="M{x} {y+i*16*s} l{-34*s} 0" stroke="{O}" stroke-width="4" stroke-linecap="round" opacity="{op}"/>' for i in range(n))
def confetti(f):
    cs = ['#e2664f', '#f2d98d', '#8fbf7a', '#9fd0ec', '#f2879a']
    return ''.join(f'<rect x="{x+math.sin(f*.6+i)*8}" y="{-10+((f*9+i*37) % 220)}" width="10" height="6" rx="2" fill="{cs[i%5]}" stroke="{O}" stroke-width="1.5" transform="rotate({f*30+i*50} {x} {(f*9+i*37) % 220})"/>' for i, x in enumerate([10, 40, 72, 130, 160, 190, -10, 210]))
def drop(x, y, s=1):
    return f'<path transform="translate({x} {y}) scale({s})" d="M0 -14 Q10 2 0 10 Q-10 2 0 -14Z" fill="#9fd0ec" stroke="{O}" stroke-width="2.5"/>'
def cloud(x, y, f):
    rain = ''.join(f'<path d="M{x-30+i*20} {y+24+((f*6+i*11) % 40)} l-3 10" stroke="#7fb0d0" stroke-width="3.5" stroke-linecap="round"/>' for i in range(4))
    return rain+f'<path transform="translate({x} {y})" d="M-46 14 Q-56 -6 -34 -10 Q-30 -30 -8 -24 Q4 -38 22 -24 Q46 -28 44 -4 Q60 6 44 16Z" fill="#9aa6ad" {S}/>'

# ---------- 8種（各20フレーム） ----------
def s_ohayo(f):   # おはよう: 巣で寝ている → ぱちっ → 飛び起きる → 巣のふちで「ばんざい」
    sink = 64
    if f < 5:
        b = 0.04*math.sin(f*1.4)
        return NEST_BACK+toto('sleep', y=sink, sx=1+b, sy=1-b, fm='none')+nest_front()+zz(f+6, 150, 90)
    if f < 7:
        return NEST_BACK+toto('wow', y=sink-4*(f-4), fm='none')+nest_front()+bang(170, 60, .7)
    if f < 9:   # ためる
        t = (f-6)/2; sx, sy = squash(t)
        return NEST_BACK+toto('wow', y=sink, sx=sx, sy=sy, fm='none')+nest_front()
    if f < 14:  # 飛ぶ
        t = ease((f-8)/5); y = lerp(sink, -60, math.sin(t*math.pi/2))
        return NEST_BACK+nest_front()+toto('smile', y=y, sx=.9, sy=1.12, wl=70, wr=70, fm='tuck')
    t = (f-14)/5
    y = lerp(-60, -16, ease(min(1, t*2.2)))
    land = max(0, 1-abs(t-0.5)*4)
    sx, sy = squash(land)
    return NEST_BACK+nest_front()+toto('smile', y=y, sx=sx, sy=sy, wl=80, wr=80)+twinkle(26, 30, .8+.3*math.sin(f))+twinkle(178, 50, .6+.3*math.cos(f))

def s_oyasumi(f):   # おやすみ: あくび → 巣でまるくなって、すやすや
    if f < 6:
        t = ease(f/5)
        return NEST_BACK+toto('yawn', y=lerp(0, 20, t), sx=1-0.06*t, sy=1+0.08*t, wl=40*t, wr=40*t)+nest_front()
    if f < 10:
        t = ease((f-6)/4)
        return NEST_BACK+toto('sleep', y=lerp(20, 60, t), rot=lerp(0, -8, t), fm='none' if t > .4 else 'stand')+nest_front()
    b = math.sin((f-10)/10*2*math.pi)
    return NEST_BACK+toto('sleep', y=60-2*b, rot=-8, sx=1+0.04*b, sy=1-0.04*b, fm='none')+nest_front()+zz(f-10, 150, 110)

def s_mogumogu(f):   # いただきます: 木の実をつついて、もぐもぐ
    base = '<ellipse cx="100" cy="194" rx="88" ry="10" fill="#000" opacity=".08"/>'
    peck = [(2, 5), (8, 11)]
    bites = sum(1 for a, b in peck if f >= b-1)
    if f < 12:
        r = 0
        for a, b in peck:
            if a <= f < b: r = 28*math.sin((f-a)/(b-a)*math.pi)
        k = 'n' if r < 8 else 'smile'
        c = crumbs((f-4)/5, 160, 160) if f >= 4 else ''
        return base+fruit(170, 168, bites)+toto(k, x=-26, rot=r, wl=10, wr=-10)+c
    t = f-12; ch = math.sin(t/8*4*math.pi)
    return base+fruit(170, 168, 2)+toto('chew', x=-26, y=-3*abs(ch), sx=1+0.05*ch, sy=1-0.05*ch, wl=20+10*ch, wr=20-10*ch)+heart(150, 40+(-t*2), .6, 10)

def s_arigato(f):   # ありがとう: ぺこり（2回）→ ハート
    if f < 12:
        r = 34*math.sin((f % 6)/6*math.pi)
        sx, sy = 1+0.06*r/34, 1-0.06*r/34
        return toto('smile', rot=-r*0.0, sx=sx, sy=sy, y=r*0.4, wl=-10-10*r/34, wr=-10-10*r/34) if False else \
               f'<g transform="rotate({0} 100 190)">'+toto('smile', sx=sx+0.04*r/34, sy=sy-0.08*r/34, y=r*0.9, wl=-r*0.8, wr=-r*0.8)+'</g>'
    t = (f-12)/7
    return toto('smile', y=-6*math.sin(t*math.pi), wl=30*math.sin(t*math.pi), wr=30*math.sin(t*math.pi))+heart(158, 46-t*30, .7+t*.5, 12)+heart(38, 60-t*20, .5+t*.4, -14)

def s_yatta(f):   # やったー: ぴょんぴょん＋紙ふぶき
    p = (f % 10)/10
    y = -70*math.sin(p*math.pi)
    land = max(0, 1-p*6) if p < .17 else 0
    sx, sy = squash(land) if land else (0.94, 1.08)
    flap = 60+30*math.sin(f*1.2)
    return confetti(f)+toto('smile', y=y, sx=sx, sy=sy, wl=flap, wr=flap, fm='tuck' if y < -20 else 'stand')

def s_e(f):   # えっ！？: びくっと跳ねて、目が点、ぷるぷる
    if f < 3:
        return toto('n', y=f)
    if f < 8:
        t = (f-3)/5; y = -50*math.sin(t*math.pi)
        return toto('wow', y=y, sx=.88, sy=1.16, wl=80, wr=80, fm='tuck')+bang(170, 40, .4+t*.5, 10)
    sh = 4 if f % 2 else -4
    return toto('dot', x=sh, wl=50, wr=50)+bang(170, 40, .9, 10)+f'<text x="12" y="70" font-family="Zen Maru Gothic, sans-serif" font-weight="900" font-size="64" fill="{O}" transform="rotate(-12 12 70)">?</text>'

def s_shonbori(f):   # しょんぼり: しおれて、雨雲、なみだ
    t = ease(min(1, f/7))
    return cloud(100, -10-6*math.sin(f*.5), f)+toto('sad', y=14*t, sx=1+0.08*t, sy=1-0.1*t, wl=-30*t, wr=-30*t)+(drop(64, 140+((f-8)*6), .8) if f >= 8 else '')

def s_imaiku(f):   # いまいく！: 横向きで全力ダッシュ（土けむり）
    ph = f/20*4*2*math.pi
    y = -10*abs(math.sin(ph))
    legs = ''
    a = math.sin(ph)*14
    legs = f'<g stroke="#b7862f" stroke-width="5" stroke-linecap="round" fill="none"><path d="M96 164 L{96+a} 190 L{84+a} 190"/><path d="M116 164 L{116-a} 190 L{104-a} 190"/></g>'
    body = turn.side().split('<g stroke="#b7862f"')[0]
    rest = turn.side()[turn.side().index('</g>')+4:]
    dust = ''.join(f'<circle cx="{170+((f*7+i*13) % 50)}" cy="{186-i*6}" r="{10-((f*7+i*13) % 50)/6}" fill="#d9c9a8" stroke="{O}" stroke-width="2" opacity=".8"/>' for i in range(3))
    return dust+f'<g transform="translate(0 {y}) rotate(-8 100 190)">{legs}{rest}</g>'+lines(230, 90+y, 3, 1, .8)

SET = [('01', s_ohayo, 2, 'おはよう'), ('02', s_oyasumi, 1, 'おやすみ'), ('03', s_mogumogu, 2, 'いただきます'), ('04', s_arigato, 2, 'ありがとう'),
       ('05', s_yatta, 3, 'やったー'), ('06', s_e, 2, 'えっ！？'), ('07', s_shonbori, 2, 'しょんぼり'), ('08', s_imaiku, 3, 'いまいく')]
FPS = {'01': 10, '02': 8, '03': 10, '04': 10, '05': 14, '06': 12, '07': 10, '08': 15}

def svg(inner): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-160 -200 520 520" width="1040" height="1040">{inner}</svg>'

async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1040, 'height': 1040})
        await pg.set_content('<html><head><link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@900&display=swap" rel="stylesheet"></head><body style="margin:0;background:transparent"><div id="s"></div></body></html>')
        await pg.wait_for_timeout(800)
        raw = {}
        for sid, fn, plays, _ in SET:
            fr = []
            for f in range(N):
                await pg.evaluate('h=>document.getElementById("s").innerHTML=h', svg(fn(f)))
                path = f'{OUT}/_raw_{sid}_{f:02d}.png'
                await pg.screenshot(path=path, omit_background=True); fr.append(path)
            raw[sid] = fr
        await b.close()
    return raw

def build(raw):
    for sid, fn, plays, _ in SET:
        ims = [Image.open(p).convert('RGBA') for p in raw[sid]]
        box = None
        for im in ims:
            bb = im.getchannel('A').getbbox()
            box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
        cw, ch = box[2]-box[0], box[3]-box[1]
        for size, name in [((W, H), sid), ((240, 240), 'main')] if sid == '01' else [((W, H), sid)]:
            k = min(size[0]/cw, size[1]/ch)
            tw, th = round(cw*k), round(ch*k)
            # 余白なし: 絵の外枠ぎりぎりのサイズにする（片方の辺は上限いっぱい）
            fw, fh = (tw, th) if name != 'main' else size
            d = f'{OUT}/_f_{name}'; os.makedirs(d, exist_ok=True)
            for i, im in enumerate(ims):
                c = Image.new('RGBA', (fw, fh), (0, 0, 0, 0))
                r = im.crop(box).resize((tw, th), Image.LANCZOS)
                c.paste(r, ((fw-tw)//2, (fh-th)//2), r); c.save(f'{d}/{i:02d}.png')
            fps = FPS[sid]
            pl = plays
            while N/fps*pl > 4.0: pl -= 1
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{d}/%02d.png', '-plays', str(max(1, pl)), '-f', 'apng', f'{OUT}/{name}.png'], check=True)
            shutil.rmtree(d)
        for p in raw[sid]: os.remove(p)

def tab():
    # タブ 96×74（静止画）
    import asyncio
    async def go():
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 960, 'height': 740})
            await pg.set_content(f'<html><body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 24 228 176" width="960" height="740">{toto("smile")}</svg></body></html>')
            await pg.screenshot(path=f'{OUT}/_tab.png', omit_background=True); await b.close()
    asyncio.run(go())
    im = Image.open(f'{OUT}/_tab.png').convert('RGBA'); im = im.crop(im.getchannel('A').getbbox())
    k = min(92/im.width, 70/im.height); im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    c = Image.new('RGBA', (96, 74), (0, 0, 0, 0)); c.paste(im, ((96-im.width)//2, (74-im.height)//2), im); c.save(f'{OUT}/tab.png'); os.remove(f'{OUT}/_tab.png')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    build(asyncio.run(render()))
    tab()
    with zipfile.ZipFile(os.path.join(HERE, 'anim1_line.zip'), 'w') as z:
        for sid, *_ in SET: z.write(f'{OUT}/{sid}.png', f'{sid}.png')
        z.write(f'{OUT}/main.png', 'main.png'); z.write(f'{OUT}/tab.png', 'tab.png')
    print('ok')
