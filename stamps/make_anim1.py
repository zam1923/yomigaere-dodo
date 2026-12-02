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
from epkit import sweat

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

# ---------- もっと崩せる部品（カオス用） ----------
BEAK_OPEN = f'<path d="M74 112 Q100 96 126 112 Q128 128 118 134 Q100 128 82 134 Q72 128 74 112Z" fill="#f2d98d" {S}/><path d="M80 140 Q100 132 120 140 Q118 172 100 176 Q82 172 80 140Z" fill="#f2d98d" {S}/><ellipse cx="100" cy="150" rx="13" ry="9" fill="#c0564a"/>'
EYES = {
    'n': eye(74, 98)+eye(126, 98),
    'smile': f'<path d="M64 100 Q74 88 84 100" {L}/><path d="M116 100 Q126 88 136 100" {L}/>',
    'shut': f'<path d="M64 98 Q74 106 84 98" {L}/><path d="M116 98 Q126 106 136 98" {L}/>',
    'xx': f'<path d="M64 88 L84 98 L64 108" {L}/><path d="M136 88 L116 98 L136 108" {L}/>',
    'bulge': f'<circle cx="72" cy="96" r="15" fill="#fff" {S}/><circle cx="72" cy="96" r="3" fill="{O}"/><circle cx="128" cy="96" r="15" fill="#fff" {S}/><circle cx="128" cy="96" r="3" fill="{O}"/>',
    'dot': f'<circle cx="74" cy="98" r="2.6" fill="{O}"/><circle cx="126" cy="98" r="2.6" fill="{O}"/>',
    'swirl': f'<path d="M74 98 m-10 0 a10 10 0 1 1 10 10 a6 6 0 1 1 -6 -6 a2 2 0 1 1 2 2" {L}/><path d="M126 98 m-10 0 a10 10 0 1 1 10 10 a6 6 0 1 1 -6 -6 a2 2 0 1 1 2 2" {L}/>',
    'sad': eye(76, 100)+eye(124, 100)+f'<path d="M62 88 L84 82" {L}/><path d="M138 88 L116 82" {L}/>',
    'mad': eye(76, 100)+eye(124, 100)+f'<path d="M60 82 L86 94" {L}/><path d="M140 82 L114 94" {L}/>',
}
def face2(eyes='n', beak='n', crest=True, blush=1.0):
    bk = BEAK_OPEN if beak == 'open' else gen.BEAK+gen.BEAKLINE
    ch = cheek(56, 116, 9*blush, 6*blush, '.75')+cheek(144, 116, 9*blush, 6*blush, '.75')
    return (gen.CREST if crest else '')+gen.HEAD+bk+EYES[eyes]+ch
def toto2(eyes='n', beak='n', x=0, y=0, sx=1, sy=1, rot=0, wl=0, wr=0, fm='stand', ph=0, crest=True, blush=1.0, pivot=(100, 190)):
    px, py = pivot
    inner = feet(fm, ph)+wing('L', wl)+wing('R', wr)+face2(eyes, beak, crest, blush)
    return f'<g transform="translate({x} {y}) translate({px} {py}) rotate({rot}) scale({sx} {sy}) translate({-px} {-py})">{inner}</g>'
def kick_feet(ph):   # さかさまで空をける足（体の上側に出る）
    a = math.sin(ph)*16
    return f'<g stroke="#b7862f" stroke-width="5" stroke-linecap="round" fill="none"><path d="M80 52 L{72+a} 22 M{72+a} 22 L{62+a} 18 M{72+a} 22 L{78+a} 12"/><path d="M120 52 L{128-a} 22 M{128-a} 22 L{138-a} 18 M{128-a} 22 L{122-a} 12"/></g>'
SIDE = turn.side()
SIDE_BODY = SIDE[SIDE.index('</g>')+4:]
SIDE_EYE = '<circle cx="62" cy="94" r="5.5" fill="#5b4636"/><circle cx="63.8" cy="92.2" r="1.70" fill="#fff"/>'
def side(eye='n', brow=False):
    e = {'n': SIDE_EYE, 'shut': f'<path d="M54 94 Q62 100 70 94" {L}/>', 'bulge': f'<circle cx="62" cy="92" r="13" fill="#fff" {S}/><circle cx="58" cy="92" r="3" fill="{O}"/>'}[eye]
    b = SIDE_BODY.replace(SIDE_EYE, e)
    return b+(f'<path d="M50 80 L76 88" {L}/>' if brow else '')
def legs_side(ph, up=False):
    a = math.sin(ph)*14
    if up:
        return f'<g stroke="#b7862f" stroke-width="5" stroke-linecap="round" fill="none"><path d="M96 164 L{96+a} 190 L{84+a} 194"/><path d="M116 164 L{116-a} 190 L{104-a} 194"/></g>'
    return f'<g stroke="#b7862f" stroke-width="5" stroke-linecap="round" fill="none"><path d="M96 164 L{96+a} 190 L{84+a} 190"/><path d="M116 164 L{116-a} 190 L{104-a} 190"/></g>'
def bubble(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#cfe9f7" fill-opacity=".55" stroke="{O}" stroke-width="3"/><ellipse cx="{x-r*.35}" cy="{y-r*.35}" rx="{r*.22}" ry="{r*.14}" fill="#fff"/>' if r > 0 else ''
def pop(x, y, t):
    return ''.join(f'<path d="M{x+math.cos(k)*(10+t*22)} {y+math.sin(k)*(10+t*22)} l{math.cos(k)*10} {math.sin(k)*10}" stroke="{O}" stroke-width="4" stroke-linecap="round"/>' for k in [i*math.pi/4 for i in range(8)])
def dust(x, y, t, n=4):
    return ''.join(f'<circle cx="{x+(i-n/2)*26*(.6+t)}" cy="{y-12*t-(i%2)*10}" r="{14*(1-t*.6)}" fill="#e6d8bb" stroke="{O}" stroke-width="2.5" opacity="{1-t*.7}"/>' for i in range(n))
GROUND = f'<path d="M-30 190 Q100 180 230 190 L230 240 L-30 240Z" fill="#b8925a" {S}/><path d="M20 206 l14 4 M150 210 l16 -2 M90 222 l12 2" stroke="#7a5a33" stroke-width="3.5" stroke-linecap="round"/>'
def puff(x, y, s):
    return f'<path transform="translate({x} {y}) scale({s})" d="M-20 6 Q-30 -8 -16 -14 Q-12 -28 2 -22 Q14 -32 22 -16 Q36 -12 28 4 Q30 16 14 14 Q4 24 -8 14 Q-24 18 -20 6Z" fill="#fff" {S}/>'

# ---------- 8種（各20フレーム。姿勢・向き・顔を全部ちがえる） ----------
def s_ohayo(f):   # おはよう: 巣でさかさまに寝てる → ぱちっ → 宙返りして巣のふちに着地、大口でごあいさつ
    if f < 8:
        jolt = -10 if f in (6, 7) else 0
        e = 'shut' if f < 6 else 'bulge'
        body = f'<g transform="translate(0 {56+jolt}) rotate(180 100 108)">'+wing('L', 0)+wing('R', 0)+face2(e, 'open' if f >= 6 else 'n')+'</g>'
        return NEST_BACK+body+kick_feet(f*1.3)+nest_front()+(zz(f+6, 160, 70) if f < 6 else bang(170, 30, .7))
    if f < 14:
        t = (f-8)/5
        return NEST_BACK+nest_front()+toto2('xx', rot=180+180*ease(t), y=-110*math.sin(t*math.pi), fm='tuck', pivot=(100, 108))
    t = (f-14)/5; land = max(0, 1-t*3); sx, sy = squash(land)
    return NEST_BACK+nest_front()+toto2('smile', 'open', y=-18, sx=sx, sy=sy, wl=90, wr=90, blush=1.4)+twinkle(10, 10, .9)+twinkle(190, 30, .7)

def s_oyasumi(f):   # おやすみ: 立ったまま鼻ちょうちん → ばたーん → 倒れたまま、ちょうちんぱちん
    if f < 10:
        r = 14+10*math.sin(f/10*2*math.pi*1.5)
        return GROUND+legs_side(0)+f'<g transform="rotate({2*math.sin(f)} 100 190)">'+side('shut')+'</g>'+bubble(6, 126, r)+zz(f, 150, 40)
    if f < 15:
        t = ease((f-10)/4)
        return GROUND+f'<g transform="rotate({-88*t} 100 190)">'+legs_side(0)+side('shut')+'</g>'+bubble(6-60*t, 126+40*t, 20)
    t = (f-15)/4
    tumble = f'<g transform="translate(0 4) rotate(-88 100 190)">'+legs_side(f)+side('shut')+'</g>'
    return GROUND+tumble+(bubble(-52, 172, 22) if f == 15 else pop(-52, 172, t))+zz(f, 120, 120)

def s_mogumogu(f):   # いただきます: 木の実を投げて丸のみ → おなかがパンパン → げっぷ
    if f < 6:
        t = f/5; fx = lerp(220, 100, t); fy = lerp(120, 40, t)-80*math.sin(t*math.pi)
        return toto2('bulge', 'open', wl=30, wr=30)+fruit(fx, fy, 0, 1-0.3*t)
    if f < 8:
        return toto2('bulge', 'open', wl=30, wr=30, sy=1.05)+fruit(100, 140, 0, .5)
    if f < 13:
        t = (f-8)/4; w = 1+0.35*math.sin(t*math.pi/2)
        belly = f'<circle cx="100" cy="150" r="{18+14*t}" fill="#e2664f" opacity=".55"/>'
        return toto2('xx', x=0, sx=w, sy=1+0.12*math.sin(t*math.pi/2), wl=-10, wr=-10, blush=1.6)+f'<g transform="translate(100 190) scale({w} 1) translate(-100 -190)">{belly}</g>'
    if f < 16:
        wob = math.sin((f-13)*2.4)*0.08
        return toto2('swirl', sx=1.25+wob, sy=1.1-wob, blush=1.6)
    t = (f-16)/3
    return toto2('smile', 'open', sx=1.1, blush=1.3, wl=40, wr=40)+puff(40-30*t, 150-50*t, .7+t*.8)

def s_arigato(f):   # ありがとう: おじぎが深すぎて頭が地面にめりこむ → 足じたばた → 土からハート
    if f < 7:
        t = ease(f/6)
        return GROUND+f'<g transform="rotate({-110*t} 100 190)">'+legs_side(0)+side('shut')+'</g>'
    if f < 9:
        return f'<g transform="translate(0 30) rotate(-150 100 190)">'+legs_side(0)+side('shut')+'</g>'+GROUND+dust(60, 190, (f-7)/2)
    up = f'<g transform="translate(0 30) rotate(-150 100 190)">'+legs_side(f*1.5)+side('shut')+'</g>'
    hb = heart(60, 160-(f-9)*9, .5+(f-9)*.05, -10) if f >= 12 else ''
    return up+GROUND+hb+(pop(60, 186, (f-9)/10) if f < 11 else '')

def s_yatta(f):   # やったー: ぐるぐる回って空へ → 星になってキラーン
    if f < 4:
        sx, sy = squash(f/3)
        return toto2('xx', sx=sx, sy=sy, wl=-20, wr=-20)
    if f < 14:
        t = (f-4)/9
        trail = ''.join(twinkle(100+math.cos(k)*50, 150-t*110+i*26, .5) for i, k in enumerate([f, f+2, f+4]))
        return trail+toto2('smile', 'open', rot=720*t, y=-110*t, sx=1-0.3*t, sy=1-0.3*t, wl=90, wr=90, fm='tuck', pivot=(100, 108))
    t = (f-14)/5
    return twinkle(100, 40, 3.4+math.sin(f*1.7)*.7)+toto2('smile', 'open', y=-110, sx=.7, sy=.7, wl=90, wr=90, fm='tuck', pivot=(100, 108))+twinkle(10, 0, .6+t*.4)+twinkle(190, 10, .8-t*.3)

def s_e(f):   # えっ！？: びよーんと伸びて冠が飛んでいく → ぷるぷる → 冠がさかさまに落ちてくる
    if f < 2:
        return f'<g transform="translate(14 0)">'+turn.three()+'</g>'
    cy = -150*math.sin(min(1, (f-2)/12)*math.pi) if f < 14 else 0
    cr = (f-2)*40 if f < 14 else 180
    crest = f'<g transform="translate(0 {cy}) rotate({cr} 100 44)">{gen.CREST}</g>'
    if f < 6:
        k = 1+0.4*math.sin((f-2)/4*math.pi)
        return toto2('bulge', 'open', sx=1/k**.5, sy=k, wl=60, wr=60, crest=False)+crest+bang(176, 30, .8, 12)
    sh = 5 if f % 2 else -5
    e = 'dot' if f < 14 else 'swirl'
    return toto2(e, x=sh, wl=45, wr=45, crest=False)+crest+(f'<text x="0" y="60" font-family="Zen Maru Gothic, sans-serif" font-weight="900" font-size="60" fill="{O}" transform="rotate(-14 0 60)">?</text>' if f >= 8 else '')+(sweat(170, 80, 1) if f >= 14 else '')

def s_shonbori(f):   # しょんぼり: どろどろに溶けて水たまりになる（目だけ残る）
    if f < 4:
        return toto2('sad', y=f*2, wl=-20, wr=-20)
    if f < 14:
        t = ease((f-4)/9)
        drips = ''.join(f'<path transform="translate({x} {176+t*10}) scale({.4+t*.8})" d="M0 -10 Q10 4 0 12 Q-10 4 0 -10Z" fill="#a9bdb6" stroke="{O}" stroke-width="3"/>' for x in (54, 100, 148))
        return f'<ellipse cx="100" cy="190" rx="{60+50*t}" ry="{8+10*t}" fill="#a9bdb6" {S}/>'+drips+toto2('sad', sx=1+0.6*t, sy=1-0.7*t, wl=-40*t, wr=-40*t, fm='none' if t > .2 else 'stand')
    b = math.sin(f)*2
    return (f'<ellipse cx="100" cy="186" rx="112" ry="22" fill="#a9bdb6" {S}/><ellipse cx="80" cy="182" rx="40" ry="7" fill="#c7d6d0"/>'
            + eye(82, 182+b, 5)+eye(118, 182+b, 5)+f'<path d="M70 172 L90 168" {L}/><path d="M130 172 L110 168" {L}/>'
            + f'<g transform="translate(0 {150+b}) scale(.6) translate(60 -60)">{gen.CREST}</g>'+bubble(150, 160-(f-14)*8, 6))

def s_imaiku(f):   # いまいく！: 足がぐるぐる車輪になって全力ダッシュ、汗が後ろへ飛ぶ
    y = -6*abs(math.sin(f*1.2))
    wheel = f'<g transform="translate(106 182) rotate({f*72})"><circle r="24" fill="none" stroke="#b7862f" stroke-width="5" stroke-dasharray="14 8"/><path d="M-20 0 L20 0 M0 -20 L0 20" stroke="#b7862f" stroke-width="4" stroke-linecap="round"/></g>'
    sw = ''.join(sweat(170+((f*12+i*30) % 70), 70+i*20, .7) for i in range(2))
    return dust(200, 200, (f % 5)/5, 3)+lines(250, 80+y, 4, 1, .9)+sw+f'<g transform="translate(0 {y}) rotate(-16 100 190)">{wheel}{side("bulge", True)}</g>'

SET = [('01', s_ohayo, 2, 'おはよう'), ('02', s_oyasumi, 1, 'おやすみ'), ('03', s_mogumogu, 2, 'いただきます'), ('04', s_arigato, 2, 'ありがとう'),
       ('05', s_yatta, 2, 'やったー'), ('06', s_e, 2, 'えっ！？'), ('07', s_shonbori, 1, 'しょんぼり'), ('08', s_imaiku, 3, 'いまいく')]
FPS = {'01': 10, '02': 8, '03': 10, '04': 10, '05': 12, '06': 12, '07': 8, '08': 16}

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
