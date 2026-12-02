"""第1話「よみがえれ、ドードー」のアニメ版（うごき机）。リポジトリの直下から python3 episodes/ep01_anime.py
→ anime/ep01.json（うごき机の作品ファイル）、anime/ep01.mp4（横・X用）、reels/ep01_anime.mp4（縦・リール）
漫画の第1話（episodes/ep01.py）の絵の部品を使い、12カット・約40秒にしたもの。"""
import sys, os, io, re, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from anime import *
with contextlib.redirect_stdout(io.StringIO()):
    import ep01 as E
from epkit import *
import envs, turn, logoIntact
TT = lambda k='n': ch('トト', k)

# ---- C1 タイトル
logo = logoIntact.B3i('t1').replace('rx="28"','rx="0"',1)
logo = re.sub(r'<rect x="12" y="12"[^>]*/><rect x="20" y="20"[^>]*/>','',logo)
logo = logo.replace('<svg viewBox="0 0 900 440" width="900" height="440"','<svg viewBox="0 0 900 440" x="0" y="0" width="1000" height="560" preserveAspectRatio="xMidYMid slice"',1)
cut(len=120, scene='タイトル', memo='タイトル。割れる前のたまごのロゴ。', camNote='T.U.（ゆっくり寄る）', se='', serif='', inn='FI', out='cut',
    layers=[('BG', {1: img('c1bg', doc(logo, ['t1']), False)}, [(0,1)], [])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='linear'), dict(f=119,x=640,y=360,z=1.08,r=0,s=0,e='linear')],
    sounds=[TITLE])

# ---- C2 1662年 浜
u='p2'; bg = envs.island(u)+dusk(u)+'<circle cx="160" cy="250" r="40" fill="#f6d38a" opacity=".85"/>'+ship(u,760,256,1.0)+''.join(E.footprint(x,y,.8,90) for x,y in [(300,470),(350,478),(400,470)])
a1 = g(turn.three(),470,410,0.75,0,True); a2 = g(turn.three(),470,404,0.75,3,True)
cut(len=96, scene='1　1662年 モーリシャス島', memo='夕暮れの浜。トトが1羽、のんびり歩いてくる。', camNote='PAN →（ゆっくり）', se='BGM しんみり IN', serif='',
    layers=[('BG', {1: img('c2bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c2a1', FG(a1,u), True), 2: img('c2a2', FG(a2,u), True)}, [(f, 1 if (f//6)%2==0 else 2) for f in range(0,96,6)], [dict(f=0,x=-220,y=0,r=0,sc=1,o=1,e='linear'), dict(f=72,x=0,y=0,r=0,sc=1,o=1,e='out')]),
            ('B', {1: img('c2b1', FG(cap(90,56,'1662年　モーリシャス島'),u), True)}, [(0,0),(12,1)], [])],
    cam=[dict(f=0,x=600,y=370,z=1.06,r=0,s=0,e='inout'), dict(f=95,x=680,y=370,z=1.06,r=0,s=0,e='inout')],
    sounds=[('bgm','shin:14.5',0)])

# ---- C3 船乗りが棒を振り上げる
u='p3'; bg = envs.island(u)+dusk(u)+f'<rect width="{W}" height="{H}" fill="#3b2a3a" opacity=".22"/>'
man_dn = E.sailor(0,0,1.0)
man_up = E.sailor(0,0,1.0).replace('<path d="M96 -340 L118 -326 L-188 -12 L-206 -26Z"/>','<path d="M84 -330 L104 -318 L-262 -484 L-272 -464Z"/>')
tt1 = g(TT('spark'),360,380,1.3,-14)+twinkle(240,250,1)+twinkle(470,230,.8)
tt2 = g(TT('spark'),360,380,1.3,-14)+twinkle(240,250,.7)+twinkle(470,230,1.1)
tension = f'<path d="M470 120 l-22 -8 M480 150 l-26 2" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
cut(len=84, scene='1　1662年 モーリシャス島', memo='人間（影）が近づき、棒を振り上げる。トトはこわがらず、キラキラした目で見上げる。振り下ろす前で切る。', camNote='FIX → 振り上げで画面ブレ、T.U.', se='', serif='',
    layers=[('BG', {1: img('c3bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c3a1', FG(tt1,u), True), 2: img('c3a2', FG(tt2,u), True)}, [(f, 1 if (f//8)%2==0 else 2) for f in range(0,84,8)], []),
            ('B', {1: img('c3b1', FG(f'<g transform="translate(780 560)">{man_dn}</g>',u), True), 2: img('c3b2', FG(f'<g transform="translate(780 560)">{man_up}</g>'+tension,u), True)}, [(0,1),(36,2)], [dict(f=0,x=60,y=0,r=0,sc=1,o=1,e='out'), dict(f=30,x=0,y=0,r=0,sc=1,o=1,e='inout')])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='hold'), dict(f=36,x=640,y=360,z=1,r=0,s=7,e='hold'), dict(f=44,x=640,y=360,z=1,r=0,s=0,e='out'), dict(f=80,x=560,y=330,z=1.18,r=0,s=0,e='inout')])

# ---- C4 袋をかついで船へ
u='p4'; bg = envs.island(u)+dusk(u)+f'<rect width="{W}" height="{H}" fill="#2e2440" opacity=".25"/>'+ship(u,330,252,1.2)
bg += ''.join(E.footprint(x,y,.9,90) for x,y in [(820,480),(870,488),(920,480)])
bg += ''.join(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="9" transform="rotate(8 {x} {y})" fill="#6f5a46" opacity=".45"/>' for x,y in [(860,500),(790,488),(720,500),(650,486)])
man = E.sailor(0,0,1.0).replace('<path d="M96 -340 L118 -326 L-188 -12 L-206 -26Z"/>','')
sack = f'<path d="M570 150 Q660 110 740 150 Q780 220 740 290 Q660 330 600 290 Q550 230 570 150Z" fill="{SIL}" stroke="#1c1512" stroke-width="3"/><path d="M640 154 Q690 128 730 140" stroke="#1c1512" stroke-width="6" fill="none"/>'
crown = f'<g transform="translate(690 128) scale(1.3)"><path d="M-10 6 Q-14 -10 -4 -16 Q-2 -6 2 -2 Q4 -16 12 -18 Q12 -6 8 4Z" fill="#a9bdb6" stroke="{O}" stroke-width="2.5" stroke-linejoin="round"/></g>'
walker = lambda dy: f'<g transform="translate(0 {dy})"><g transform="translate(560 540) scale(-.66 .66)">{man}</g>{sack}{crown}</g>'
cut(len=96, scene='1　1662年 モーリシャス島', memo='人間は袋をかついで船へ戻る。袋の口からトトの冠がのぞく。羽根が1枚、ひらひら落ちる。トトの足あとはそこで途切れている。', camNote='FIX（少し引く）', se='', serif='',
    layers=[('BG', {1: img('c4bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c4a1', FG(walker(0),u), True), 2: img('c4a2', FG(walker(-6),u), True)}, [(f, 1 if (f//8)%2==0 else 2) for f in range(0,96,8)], [dict(f=0,x=80,y=0,r=0,sc=1,o=1,e='linear'), dict(f=95,x=-170,y=0,r=0,sc=1,o=1,e='linear')]),
            ('B', {1: img('c4b1', FG(E.feather(u,800,380,.6,20)+f'<path d="M750 280 Q790 320 800 370" fill="none" stroke="{O}" stroke-width="2.5" stroke-dasharray="3 8"/>',u), True)}, [(0,0),(20,1)], [dict(f=20,x=-60,y=-230,r=-25,sc=1,o=1,e='inout'), dict(f=48,x=30,y=-110,r=15,sc=1,o=1,e='inout'), dict(f=76,x=0,y=0,r=0,sc=1,o=1,e='out')], (1029,486))],
    cam=[dict(f=0,x=640,y=360,z=1.08,r=0,s=0,e='inout'), dict(f=95,x=640,y=360,z=1,r=0,s=0,e='inout')])

# ---- C5 絶滅のハンコ
u='p5'; bg = f'<rect width="{W}" height="{H}" fill="#241e1b"/><radialGradient id="lp{u}" cx=".45" cy=".6" r=".55"><stop offset="0" stop-color="#e9d9b0" stop-opacity=".55"/><stop offset="1" stop-color="#241e1b" stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#lp{u})"/>'
page = 'M180 300 L700 270 L760 520 L200 560Z'
bg += wash(u,page,'#efe2c3')+pen(u,page,2)+''.join(pen(u,f'M{230+i*4} {330+i*24} L{520+i*4} {316+i*24}',1.4,INK,op=.5) for i in range(6))
bg += f'<g transform="translate(330 440) rotate(-6) scale(.62)" opacity=".55">{sil(turn.side())}</g>'
mark = f'<g filter="url(#ink{u})" opacity=".92"><g transform="rotate(-10 600 440)"><circle cx="600" cy="440" r="52" fill="none" stroke="#c4473a" stroke-width="7"/><circle cx="600" cy="440" r="41" fill="none" stroke="#c4473a" stroke-width="2.6"/><text x="600" y="457" text-anchor="middle" font-family="{F}" font-weight="900" font-size="40" fill="#c4473a">絶滅</text></g></g>'
hand = '<path d="M560 0 L760 0 L730 150 L600 170Z" fill="#0e0b0a"/><path d="M590 160 Q600 120 650 118 Q720 116 742 150 Q760 196 730 226 Q690 250 640 240 Q596 228 590 190Z" fill="#0e0b0a"/>'
hand += ''.join(f'<path d="M{x} 150 q10 30 0 64" fill="none" stroke="#2a221d" stroke-width="3"/>' for x in (630,660,690,715))
hand += '<rect x="638" y="228" width="44" height="66" rx="8" fill="#3a2e27"/><rect x="600" y="290" width="120" height="26" rx="6" fill="#3a2e27"/><rect x="606" y="314" width="108" height="8" fill="#c4473a"/>'
cut(len=72, scene='1　1662年 モーリシャス島', memo='暗い机。手の影が、トトの絵の載ったページに「絶滅」のハンコを押す。', camNote='FIX → ハンコで画面ブレ', se='SE ドン（ハンコ）', serif='', out='FO',
    layers=[('BG', {1: img('c5bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c5a1', FG(mark,u), True)}, [(0,0),(22,1)], []),
            ('B', {1: img('c5b1', FG(hand,u), True)}, [(0,1)], [dict(f=0,x=0,y=-330,r=0,sc=1,o=1,e='in'), dict(f=22,x=0,y=0,r=0,sc=1,o=1,e='hold'), dict(f=34,x=0,y=0,r=0,sc=1,o=1,e='inout'), dict(f=54,x=0,y=-160,r=0,sc=1,o=1,e='inout')])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='hold'), dict(f=22,x=640,y=380,z=1.04,r=0,s=10,e='linear'), dict(f=32,x=640,y=380,z=1.04,r=0,s=0,e='hold')],
    sounds=[('se','don',22)])

# ---- C6 光が落ちる
u='p6'; bg = f'<rect width="{W}" height="{H}" fill="#0c0b10"/>'
beam = '<path d="M500 -10 L500 380" stroke="#fff3c4" stroke-width="12" stroke-linecap="round" opacity=".35"/><path d="M500 -10 L500 380" stroke="#fffbe8" stroke-width="3.5" stroke-linecap="round"/><circle cx="500" cy="390" r="26" fill="#fff6cf" opacity=".5"/>'
cut(len=60, scene='2　光', memo='真っ暗。上から光がひとつ、すっと落ちてくる。', camNote='FIX', se='SE キラーン', serif='', inn='FI', out='WO',
    layers=[('BG', {1: img('c6bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c6a1', FG(beam,u), True)}, [(0,1)], [dict(f=0,x=0,y=-520,r=0,sc=1,o=1,e='out'), dict(f=30,x=0,y=0,r=0,sc=1,o=1,e='inout')]),
            ('B', {1: img('c6b1', FG(twinkle(500,390,2.2),u), True), 2: img('c6b2', FG(twinkle(500,390,1.6),u), True)}, [(0,0)]+[(f, 1 if (f//4)%2==0 else 2) for f in range(28,60,4)], [])],
    sounds=[('se','kira',28)])

# ---- C7 約5億年前 たまごにひび
u='p7'; bg = E.barren(u)
egg = obj(u,'egg',560,370,0.9,6)+'<ellipse cx="560" cy="484" rx="90" ry="12" fill="#4a3f36" opacity=".35"/>'
crk = f'<path d="M-60 -20 L-30 -34 L-8 -10 L20 -36 L50 -14" fill="none" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
egg2 = obj(u,'egg',560,370,0.9,6).replace('</g>',crk+'</g>',1)+'<ellipse cx="560" cy="484" rx="90" ry="12" fill="#4a3f36" opacity=".35"/>'
shake = ''.join(f'<path d="M{x} {y} q{d*10} -6 {d*16} 0" fill="none" stroke="{O}" stroke-width="3.5" stroke-linecap="round"/>' for x,y,d in [(440,280,-1),(430,310,-1),(680,270,1),(690,300,1)])
light = '<path d="M560 0 L560 250" stroke="#fff3c4" stroke-width="10" stroke-linecap="round" opacity=".45"/><path d="M560 0 L560 250" stroke="#fffbe8" stroke-width="3" stroke-linecap="round"/>'+twinkle(560,256,1.4)
cut(len=84, scene='3　約5億年前 岩の浜', memo='約5億年前。草も木もない岩の浜。光が落ちたたまごが、ぐらっとゆれて、ひびが走る。', camNote='FIX → T.U.（たまごへ）', se='SE コツン×2　BGM ふしぎ IN', serif='', inn='WI',
    layers=[('BG', {1: img('c7bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c7a1', FG(egg,u), True), 2: img('c7a2', FG(egg2+shake,u), True)}, [(0,1),(44,2)], [dict(f=0,x=0,y=0,r=0,sc=1,o=1,e='hold'), dict(f=40,x=0,y=0,r=-3,sc=1,o=1,e='linear'), dict(f=44,x=0,y=0,r=3,sc=1,o=1,e='linear'), dict(f=48,x=0,y=0,r=-2,sc=1,o=1,e='linear'), dict(f=52,x=0,y=0,r=0,sc=1,o=1,e='hold'), dict(f=58,x=0,y=0,r=3,sc=1,o=1,e='linear'), dict(f=62,x=0,y=0,r=0,sc=1,o=1,e='hold')], M(560,480)),
            ('B', {1: img('c7b1', FG(light,u), True)}, [(0,1)], [dict(f=0,x=0,y=0,r=0,sc=1,o=1,e='inout'), dict(f=36,x=0,y=0,r=0,sc=1,o=0,e='hold')]),
            ('C', {1: img('c7c1', FG(cap(90,56,'約5億年前'),u), True)}, [(0,0),(8,1)], [])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='hold'), dict(f=40,x=640,y=360,z=1,r=0,s=0,e='inout'), dict(f=83,x=715,y=430,z=1.25,r=0,s=0,e='inout')],
    sounds=[('se','kotsun',44),('se','kotsun',58),('bgm','fushi:20',0)])

# ---- C8 トト、飛び出す
u='p8'; bg = cream()+burst(500,300,56,200,700)
shell = obj_open(u,'egg',500,470,1.5)
capfly = obj_cap(u,'egg',470,110,0.75,-24)+''.join(f'<path transform="translate({x} {y}) rotate({r})" d="M0 0 L22 -8 L16 14Z" fill="#f8f0de" stroke="{O}" stroke-width="3" stroke-linejoin="round"/>' for x,y,r in [(200,150,20),(820,140,-30),(160,330,60),(850,330,10),(300,80,-10),(700,70,40)])
toto = g(TT('blank'),500,330,2.3)+f'<g stroke="{O}" stroke-width="4" stroke-linecap="round" fill="none"><path d="M380 170 l-14 -26"/><path d="M620 170 l14 -26"/></g>'
cut(len=60, scene='3　約5億年前 岩の浜', memo='殻を破って、トトが飛び出す！（大きく）', camNote='FIX（大ゴマ）→ ブレ', se='SE ポン', serif='トト「ぽっ！」',
    layers=[('BG', {1: img('c8bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c8a1', FG(toto,u), True)}, [(0,1)], [dict(f=0,x=0,y=240,r=0,sc=.7,o=1,e='out'), dict(f=8,x=0,y=-30,r=0,sc=1.08,o=1,e='inout'), dict(f=14,x=0,y=0,r=0,sc=1,o=1,e='hold')], M(500,520)),
            ('B', {1: img('c8b1', FG(shell,u), True)}, [(0,1)], []),
            ('C', {1: img('c8c1', FG(capfly,u), True)}, [(0,0),(2,1)], [dict(f=2,x=40,y=200,r=30,sc=.8,o=1,e='out'), dict(f=12,x=0,y=0,r=0,sc=1,o=1,e='hold')])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=8,e='linear'), dict(f=10,x=640,y=360,z=1,r=0,s=0,e='hold')],
    sounds=[('se','pon',2),('voice','ぽっ！',12)])

# ---- C9 あたりを見回す
u='p9'; bg = E.barren(u)+E.wind(60,120,2,140)
lookL = g(turn.three(),420,360,1.15); lookR = g(turn.three(),420,360,1.15,0,True)
cut(len=84, scene='3　約5億年前 岩の浜', memo='あたりを見回す。岩と風だけ。', camNote='FIX', se='SE ふわっ（風）', serif='トト「ぽ？」',
    layers=[('BG', {1: img('c9bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c9a1', FG(lookL,u), True), 2: img('c9a2', FG(lookR,u), True)}, [(0,1),(20,2),(40,1),(56,2)], []),
            ('B', {1: img('c9b1', FG(qmark(560,190,1.1),u), True)}, [(0,0),(60,1)], [dict(f=60,x=0,y=20,r=0,sc=.6,o=1,e='out'), dict(f=66,x=0,y=0,r=0,sc=1,o=1,e='hold')]),
            ('C', {1: img('c9c1', FG(E.wind(640,150,3,180),u), True)}, [(0,1)], [dict(f=0,x=-120,y=0,r=0,sc=1,o=0,e='inout'), dict(f=30,x=0,y=0,r=0,sc=1,o=1,e='inout'), dict(f=70,x=120,y=0,r=0,sc=1,o=0,e='hold')])],
    sounds=[('se','fuwa',0),('voice','ぽ？',62)])

# ---- C10 潮だまりの影たち
u='p11'; bg = E.barren(u)
pool = 'M380 380 Q600 330 900 370 Q960 450 860 520 Q620 560 420 520 Q330 460 380 380Z'
bg += wash(u,pool,'#7fa6a6')+pen(u,pool,3)
shad = lambda dx: f'<clipPath id="pl{u}{dx}"><path d="{pool}"/></clipPath><g clip-path="url(#pl{u}{dx})" opacity=".85"><g transform="translate({dx} 0)">'+g(sil(ch('ハルル')),520,470,.6)+g(sil(ch('オパ')),760,440,.55,0,True)+''.join(f'<path transform="translate({x} {y}) scale(.8)" d="M0 -20 Q22 -18 24 0 Q22 22 0 26 Q-22 22 -24 0 Q-22 -18 0 -20Z" fill="{SIL}"/>' for x,y in [(640,500),(800,480),(460,420)])+'</g></g>'
ttS1 = g(TT('spark'),230,320,1.5,14)+twinkle(400,180,1)+twinkle(120,160,.8)
ttS2 = g(TT('spark'),230,320,1.5,14)+twinkle(400,180,.7)+twinkle(120,160,1.1)
cut(len=84, scene='3　約5億年前 岩の浜', memo='潮だまりをのぞくと、見たことのない形の影たちが泳いでいる。トトはキラキラ目。', camNote='T.U.（潮だまりへ）', se='SE キラーン', serif='トト「ぴぃ！」',
    layers=[('BG', {1: img('c10bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c10a1', FG(shad(0),u), True), 2: img('c10a2', FG(shad(-14),u), True), 3: img('c10a3', FG(shad(12),u), True)}, [(0,1),(16,2),(32,1),(48,3),(64,1)], []),
            ('B', {1: img('c10b1', FG(ttS1,u), True), 2: img('c10b2', FG(ttS2,u), True)}, [(f, 1 if (f//8)%2==0 else 2) for f in range(0,84,8)], [])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='inout'), dict(f=70,x=660,y=420,z=1.15,r=0,s=0,e='inout')],
    sounds=[('se','kira',18),('voice','ぴぃ！',40)])

# ---- C11 海へ飛び込む
u='p11b'; bg = sky(u,'#cfd3c6','#e8e6da')+sea(u,300,560,'#8fa6a2',81)+wash(u,'M0 330 Q160 300 340 340 L380 560 L0 560Z','#9b9183')+pen(u,'M0 330 Q160 300 340 340 L380 560',2.6)
jump = g(TT('happy'),560,230,1.2,0)
splash = ''.join(f'<path d="M{x} 330 q{d*12} -40 {d*34} -52" fill="none" stroke="#e8f2f4" stroke-width="6" stroke-linecap="round"/>' for x,d in [(600,-1),(630,-1),(660,1),(690,1)])+'<ellipse cx="645" cy="330" rx="70" ry="12" fill="none" stroke="#e8f2f4" stroke-width="4"/>'
cut(len=60, scene='3　約5億年前 岩の浜', memo='そのまま海へ、ぴょんと飛び込む。', camNote='FIX', se='SE ぴょん→シュッ（水しぶき）', serif='トト「ぽぽっ！」',
    layers=[('BG', {1: img('c11bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c11a1', FG(jump,u), True)}, [(0,1)], [dict(f=0,x=-330,y=120,r=-10,sc=1,o=1,e='out'), dict(f=18,x=0,y=0,r=40,sc=1,o=1,e='in'), dict(f=34,x=90,y=140,r=95,sc=.9,o=1,e='hold'), dict(f=36,x=90,y=140,r=95,sc=.9,o=0,e='hold')], M(560,230)),
            ('B', {1: img('c11b1', FG(splash,u), True)}, [(0,0),(34,1)], [dict(f=34,x=0,y=10,r=0,sc=.6,o=1,e='out'), dict(f=42,x=0,y=0,r=0,sc=1,o=1,e='inout'), dict(f=59,x=0,y=0,r=0,sc=1,o=.3,e='hold')], M(645,330))],
    sounds=[('se','pyon',0),('voice','ぽぽっ！',4),('se','shu',34)])

# ---- C12 沈む先に大きな2つの目
u='p12'; bg = sky(u,'#3f6f74','#16303a')
maro = f'<g opacity=".9">{g(sil(ch("マロ")),720,250,2.3)}</g>'
eyes = ''.join(f'<circle cx="{ex}" cy="{ey}" r="15" fill="#f6efd0"/><circle cx="{ex-3}" cy="{ey+2}" r="7" fill="#16303a"/>' for ex,ey in [(624,135),(816,135)])
sink = g(TT('blank'),280,380,1.1,25)+sweat(370,290,1.2)
cut(len=108, scene='3　約5億年前 岩の浜', memo='トトは泳げず、しずんでいく。泡の向こうに、大きな影と2つの目がひらく。', camNote='T.U.（目へ）', se='SE ふわっ（水中）', serif='', out='FO',
    layers=[('BG', {1: img('c12bg', BG(bg,u), False)}, [(0,1)], []),
            ('A', {1: img('c12a1', FG(maro,u), True), 2: img('c12a2', FG(maro+eyes,u), True)}, [(0,1),(56,2)], []),
            ('B', {1: img('c12b1', FG(sink,u), True)}, [(0,1)], [dict(f=0,x=0,y=-220,r=-10,sc=1,o=1,e='linear'), dict(f=107,x=40,y=80,r=15,sc=1,o=1,e='linear')], M(280,380)),
            ('C', {1: img('c12c1', FG(bubbles(u,22,180,420,40,330,21),u), True)}, [(0,1)], [dict(f=0,x=0,y=160,r=0,sc=1,o=1,e='linear'), dict(f=107,x=0,y=-220,r=0,sc=1,o=1,e='linear')]),
            ('D', {1: img('c12d1', FG(f'<text x="900" y="520" text-anchor="end" font-family="{F}" font-weight="900" font-size="40" fill="#fff8ee" stroke="#16303a" stroke-width="6" paint-order="stroke">つづく</text>',u), True)}, [(0,0),(84,1)], [])],
    cam=[dict(f=0,x=640,y=360,z=1,r=0,s=0,e='hold'), dict(f=56,x=640,y=360,z=1,r=0,s=0,e='inout'), dict(f=100,x=920,y=200,z=1.45,r=0,s=0,e='inout')],
    sounds=[('se','fuwa',20)])

make('ep01', 'よみがえれ、ドードー 第1話（アニメ）', '第1話　よみがえれ、ドードー',
     'ドードーは、インド洋のモーリシャス島にだけすんでいた飛べない鳥。近づいてくるものを、ほとんどこわがらなかったと言われている。',
     reel_name='ep01_anime')
