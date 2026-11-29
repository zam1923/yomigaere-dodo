import sys,random,math,json
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','kit'))
from epkit import *
TT=lambda k='n': ch('トト',k)
OP=lambda k='n': ch('オパ',k)
# ---- 今週の描き込み: 足もとの影、朝の光、岩の陰影 ----
def shadow(x,y,w,op=.18): return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.18:.0f}" fill="#3a2f29" opacity="{op}"/>'
def morning(u): return f'<defs><radialGradient id="mo{u}" cx=".85" cy=".1" r=".9"><stop offset="0" stop-color="#fff2c4" stop-opacity=".75"/><stop offset=".5" stop-color="#ffe9b0" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><rect width="{W}" height="{H}" fill="url(#mo{u})"/>'
def boulder(u,x,y,w,h,col='#9d9283'):
    d=f'M{x-w} {y} Q{x-w*.9} {y-h} {x-w*.2} {y-h*1.05} Q{x+w*.6} {y-h*1.1} {x+w} {y-h*.2} L{x+w} {y}Z'
    return wash(u,d,col)+wash(u,f'M{x+w*.15} {y} Q{x+w*.5} {y-h*.8} {x+w} {y-h*.2} L{x+w} {y}Z','#6f665a',.35)+pen(u,d,2.4)
def land(u,top='#d9d2c0',bot='#efe6d0',hz=250):
    o=sky(u,top,bot)+sea(u,hz,hz+40,'#9fb3ad',74)
    o+=wash(u,f'M0 {hz+30} Q300 {hz+10} 600 {hz+28} Q820 {hz+40} 1000 {hz+24} L1000 560 L0 560Z','#b9ae9a')+pen(u,f'M0 {hz+30} Q300 {hz+10} 600 {hz+28} Q820 {hz+40} 1000 {hz+24}',2.4)
    r=random.Random(hz)
    for _ in range(40):
        x=r.uniform(0,1000); y=r.uniform(hz+40,560); o+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r.uniform(4,14):.0f}" ry="{r.uniform(2,5):.0f}" fill="#7d7363" opacity=".35"/>'
    return o
def pool(u,x,y,w,h,col='#7fa9a6'):
    d=f'M{x-w} {y} Q{x-w} {y-h} {x} {y-h} Q{x+w} {y-h} {x+w} {y} Q{x+w} {y+h} {x} {y+h} Q{x-w} {y+h} {x-w} {y}Z'
    return wash(u,d,col)+pen(u,d,2.6)+''.join(f'<path d="M{x-w*.5+i*w*.35:.0f} {y-6+i*5} q14 -4 28 0" fill="none" stroke="#e8f2f4" stroke-width="2.5" opacity=".8"/>' for i in range(3))
def growl(x,y,s=1): return f'<text x="{x}" y="{y}" font-family="{F}" font-weight="900" font-size="{40*s}" fill="{O}" transform="rotate(-8 {x} {y})">ぐぅ…</text>'
def snd(x,y,t,s=1,rot=-6): return f'<text x="{x}" y="{y}" font-family="{F}" font-weight="900" font-size="{38*s}" fill="{O}" transform="rotate({rot} {x} {y})">{t}</text>'
def fruit(x,y,s=1): return f'<g transform="translate({x} {y}) scale({s})"><circle r="26" fill="#e9a24a" stroke="{O}" stroke-width="3.5"/><path d="M2 -26 q6 -14 18 -14" fill="none" stroke="{O}" stroke-width="3.5"/><path d="M6 -30 q14 -6 22 4 q-12 4 -22 -4Z" fill="#8fb36a" stroke="{O}" stroke-width="3"/><circle cx="-9" cy="-8" r="6" fill="#fff" opacity=".6"/></g>'
def thought(x,y,w,h,inner):
    return ''.join(f'<circle cx="{x-w*.7+i*18}" cy="{y+h*.9+i*16}" r="{9-i*3}" fill="#fff" stroke="{O}" stroke-width="3"/>' for i in range(3))+f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="#fff" stroke="{O}" stroke-width="3.5"/>'+inner
def tiny(x,y,s=1,flip=False):  # 潮だまりの小さな影
    k=-1 if flip else 1
    return f'<g transform="translate({x} {y}) scale({s*k} {s})" fill="{SIL}"><ellipse rx="14" ry="6"/><path d="M12 0 l10 -6 l0 12Z"/></g>'
P=[]
# 1 朝。岩の上で目をさますトト。おなかが鳴る
u='r1'; bg=land(u,'#e8dcc0','#f4ead2',280)+morning(u)+boulder(u,330,470,230,90)
fg=shadow(330,392,90)+g(TT('n'),330,300,1.35)+growl(430,330,1.1)+''.join(f'<path d="M{x} {y} l12 -8" stroke="{O}" stroke-width="3.5" stroke-linecap="round"/>' for x,y in [(255,250),(245,280)])
P.append(panel(bg,fg,1,u))
# 2 引き。草も木もない岩の陸を歩くトト。何もない
u='r2'; bg=land(u,'#dcd6c6','#efe8d6',230)
for x,w,h in [(120,90,60),(520,140,70),(860,110,80)]: bg+=boulder(u,x,470,w,h)
fg=shadow(330,505,30)+g(TT('n'),330,470,.55,4)+qmark(370,420,.6)+''.join(f'<path d="M{x} {y} q30 -6 60 0" fill="none" stroke="#8a8172" stroke-width="3" stroke-linecap="round" opacity=".7"/>' for x,y in [(600,330),(680,360),(560,380)])
P.append(panel(bg,fg,2,u))
# 3 寄り。トトが岩をつつく。コツン。かたい
u='r3'; bg=land(u,'#e3dac4','#f2e9d4',200)+boulder(u,640,560,330,260,'#a59a89')
fg=g(TT('shut'),400,330,1.6,28)+snd(560,210,'コツン',1.2,-12)+sweat(310,170,1.3)+''.join(f'<path d="M{560+d*20} {290+d*8} l{18} {-14}" stroke="{O}" stroke-width="4" stroke-linecap="round"/>' for d in range(3))
P.append(panel(bg,fg,3,u))
# 4 岩にぺたんと伸びるトト。思い出すのは、島のくだもの
u='r4'; bg=land(u,'#e0d6be','#efe5cf',300)+boulder(u,420,560,360,120)
fg=shadow(330,470,120,.15)+g(TT('blank'),330,410,1.2,-22)+''.join(f'<path d="M{x} 470 q8 -6 16 0" fill="none" stroke="{O}" stroke-width="3"/>' for x in (240,410))+growl(480,470,.9)+thought(650,170,170,105,fruit(600,170,1.4)+fruit(700,180,1.1)+''.join(f'<path d="M{x} 110 q6 -10 0 -20" fill="none" stroke="{O}" stroke-width="2.5"/>' for x in (590,700)))
P.append(panel(bg,fg,4,u))
# 5 岩のあいだで、水たまりがきらっと光る。トトの目もきらっ
u='r5'; bg=land(u,'#e6dcc3','#f3ead4',220)+morning(u)+pool(u,640,440,230,70)+boulder(u,300,560,260,110)
fg=g(TT('spark'),300,380,1.15,-10)+twinkle(600,400,1.3)+twinkle(730,425,.8)+twinkle(200,240,.8)
P.append(panel(bg,fg,5,u))
# 6 のぞきこむと、小さな影たちがさっと逃げる(横から。岩のふちからのぞくトト)
def poolside(u):
    o=land(u,'#e6dcc3','#f3ead4',140)
    o+=wash(u,'M0 330 Q300 300 620 320 Q860 330 1000 300 L1000 560 L0 560Z','#7fa9a6')+pen(u,'M0 330 Q300 300 620 320 Q860 330 1000 300',2.8)
    o+=boulder(u,170,330,200,140)
    return o
u='r6'; bg=poolside(u)
fg=g(TT('spark'),250,200,1.15,38)+''.join(tiny(x,y,s,f)+motion(x+(40 if f else -40),y,1 if f else -1,2,22) for x,y,s,f in [(470,420,1.3,True),(560,480,1.0,True),(760,400,1.4,False),(860,470,1.0,False),(660,520,1.1,False)])
fg+=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.3:.0f}" fill="none" stroke="#e8f2f4" stroke-width="3"/>' for x,y,r in [(400,345,50),(400,345,95)])
P.append(panel(bg,fg,6,u))
# 7 みんな逃げて、水はしずか。…と思ったら、ぷくっ
u='r7'; bg=poolside(u)
fg=g(TT('n'),250,200,1.15,38)+qmark(330,110,.8)+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#dff0ef" stroke="{O}" stroke-width="2.5"/>' for x,y,r in [(640,470,12),(652,420,9),(645,380,6),(650,350,4)])+snd(690,400,'ぷくっ',1.0,0)
fg+=f'<ellipse cx="650" cy="335" rx="40" ry="10" fill="none" stroke="#e8f2f4" stroke-width="3"/>'
P.append(panel(bg,fg,7,u))
# 8 大ゴマ。水の中から、5つの目がぬっと出る(オパ初登場)
u='r8'; fg=cream()+burst(520,330,44,240,700)+f'<rect x="0" y="420" width="{W}" height="140" fill="#7fa9a6"/>'+pen(u,'M0 420 Q250 410 500 420 Q750 430 1000 420',3)
fg+=g(OP('n'),520,300,2.6)+''.join(f'<path d="M{x} 425 q12 -12 24 0" fill="none" stroke="#e8f2f4" stroke-width="5" stroke-linecap="round"/>' for x in (300,360,660,720))
fg+=boulder(u,120,470,150,70)+g(TT('spark'),120,370,.75,-6)+bang(190,250,.8)
P.append(panel('',fg,8,u))
json.dump(P,open('ep03_panels.json','w'),ensure_ascii=False)
REEL={'mood':['light','dark','light','dark','light','light','dark','light'],'sfx':{2:'crack',4:'sparkle',6:'gulp',7:'pop'}}
if __name__=='__main__':
    import asyncio, sheets, os
    os.makedirs('out',exist_ok=True)
    print(asyncio.run(sheets.render('第3話_からっぽの浜',P,'第3話　からっぽの浜','オパビニアは、カンブリア紀の海にいた体長7cmほどの生き物。頭に目が5つあり、先にツメのついた長い口先で、えさをつかんで口へ運んでいたと考えられている。',True)))
