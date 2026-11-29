import sys,random,math,json
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','kit'))
from epkit import *
from ep1b import maro as MARO
TT=lambda k='n': ch('トト',k)
OP=lambda k='n': ch('オパ',k)
def trilo(x,y,s=1,col='#8a7a66'):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -22 Q24 -20 26 0 Q24 24 0 28 Q-24 24 -26 0 Q-24 -20 0 -22Z" fill="{col}" stroke="{O}" stroke-width="3"/><path d="M-20 -4 L20 -4 M-22 6 L22 6 M-18 16 L18 16 M0 -22 L0 28" stroke="{O}" stroke-width="2" opacity=".6"/><circle cx="-8" cy="-12" r="3" fill="{O}"/><circle cx="8" cy="-12" r="3" fill="{O}"/></g>'
def shadow(x,y,w,op=.18): return f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.18:.0f}" fill="#3a2f29" opacity="{op}"/>'
def snd(x,y,t,s=1,rot=-6,col=None): return f'<text x="{x}" y="{y}" font-family="{F}" font-weight="900" font-size="{38*s}" fill="{col or O}" transform="rotate({rot} {x} {y})">{t}</text>'
def growl(x,y,s=1): return snd(x,y,'ぐぅ…',s,-8)
def tally(x,y,n,s=1):  # 岩に刻んだ「回数」の線
    o=''
    for i in range(n):
        grp,k=divmod(i,5)
        gx=x+grp*70*s
        if k<4: o+=f'<path d="M{gx+k*13*s} {y} l0 {-40*s}" stroke="#5b4636" stroke-width="{5*s}" stroke-linecap="round"/>'
        else: o+=f'<path d="M{gx-6*s} {y-6*s} l{52*s} {-28*s}" stroke="#5b4636" stroke-width="{5*s}" stroke-linecap="round"/>'
    return o
def shore(u,c1='#cfd3c6',c2='#e8e6da',water='#8fa6a2'):
    o=sky(u,c1,c2)+sea(u,230,560,water,72)
    o+=wash(u,'M0 330 Q200 300 460 330 L520 560 L0 560Z','#9b9183')+pen(u,'M0 330 Q200 300 460 330 L520 560',2.6)
    return o
def tidepool_eyes(x,y,s=1):  # 潮だまりからのぞくオパの5つの目
    o=f'<ellipse cx="{x}" cy="{y}" rx="{70*s}" ry="{16*s}" fill="#7fa9a6" stroke="{O}" stroke-width="3"/>'
    for i,dx in enumerate([-36,-18,0,18,36]):
        h=(26+(10 if i==2 else 0))*s; ex=x+dx*s
        o+=f'<path d="M{ex} {y} l0 {-h}" stroke="{O}" stroke-width="{3.5*s}"/><circle cx="{ex}" cy="{y-h-7*s}" r="{8*s}" fill="#fff" stroke="{O}" stroke-width="{3*s}"/><circle cx="{ex}" cy="{y-h-7*s}" r="{3.5*s}" fill="{O}"/>'
    return o
P=[]
# 1 前の話の続き。オパは5つの目を残して、すっと水にもぐる。トトはのぞきこむ
u='s1'; bg=sky(u,'#e6dcc3','#f3ead4')+wash(u,'M0 330 Q300 300 620 320 Q860 330 1000 300 L1000 560 L0 560Z','#7fa9a6')+pen(u,'M0 330 Q300 300 620 320 Q860 330 1000 300',2.8)
fg=wash(u,'M0 330 Q120 210 330 250 L370 330Z','#9d9283')+g(TT('spark'),220,210,1.1,30)
fg+=''.join(f'<path d="M{640+dx} 380 l0 -{h}" stroke="{O}" stroke-width="7"/><circle cx="{640+dx}" cy="{380-h-16}" r="18" fill="#fff" stroke="{O}" stroke-width="5"/><circle cx="{640+dx}" cy="{380-h-16}" r="8" fill="{O}"/>' for dx,h in [(-90,20),(-45,40),(0,55),(45,36),(90,16)])
fg+=''.join(f'<ellipse cx="640" cy="385" rx="{r}" ry="{r*.25:.0f}" fill="none" stroke="#e8f2f4" stroke-width="3"/>' for r in (130,200))+snd(760,250,'ちゃぷん',1.0,0)
P.append(panel(bg,fg,1,u))
# 2 うしろの海から、マロ。はさみに三葉虫。したり顔
u='s2'; fg=shadow(230,470,80)+g(TT('spark'),230,380,1.2,-6)+g(MARO('smug','up',False),720,330,1.6)+trilo(783,178,1.2)+twinkle(640,120,.7)+twinkle(810,110,.7)+bang(330,230,.8)
P.append(panel(shore(u),fg,2,u))
# 3 とびつくトト。マロがひょいっと引く。ドボン
u='s3'; bg=shore(u)
fg=g(MARO('smug','up',False),800,330,1.3)+trilo(851,222,1.0)+motion(890,222,1,3,24)
fg+=g(TT('shut'),520,360,1.2,140)+''.join(f'<path d="M{x} 380 q{d*12} -50 {d*34} -64" fill="none" stroke="#e8f2f4" stroke-width="7" stroke-linecap="round"/>' for x,d in [(470,-1),(500,-1),(540,1),(570,1)])+snd(400,250,'ドボン',1.3,-10,'#3e6a70')
P.append(panel(bg,fg,3,u))
# 4 岩の上にぽいっと戻されたトト。マロはむしゃむしゃ
u='s4'; fg=shadow(250,440,80)+g(TT('dizzy'),250,350,1.15,-20)+''.join(star(x,y,s) for x,y,s in [(200,220,1),(290,200,1.2)])+sweat(330,250,1.1)
fg+=g(MARO('smug','eat',False),770,340,1.4)+trilo(770,390,.75)+snd(820,200,'もぐもぐ',.9,6)
P.append(panel(shore(u),fg,4,u))
# 5 こんどは、そーっと。岩には、だまされた1本目の線
u='s5'; fg=tally(120,470,1,1)+g(TT('shut'),330,370,1.1,8)+''.join(f'<path d="M{x} 470 q6 -8 12 0" fill="none" stroke="{O}" stroke-width="3"/>' for x in (250,290))+snd(220,230,'そーっ',.9,-4)
fg+=g(MARO('smug','up',False),760,330,1.4)+trilo(813,212,1.1)
P.append(panel(shore(u),fg,5,u))
# 6 何度やっても、ドボン。線がどんどん増えていく(マロはまんぷく)
u='s6'; fg=tally(60,500,9,1)+g(TT('dizzy'),330,360,1.1,-30)+snd(380,220,'ドボン',1.0,-8,'#3e6a70')+snd(560,170,'ドボン',.8,6,'#3e6a70')+snd(470,120,'ドボン',.6,-4,'#3e6a70')
fg+=g(MARO('happy' if False else 'smug','down',False),780,350,1.6)+''.join(f'<path d="M{x} {y} q8 -10 16 0" fill="none" stroke="{O}" stroke-width="3.5" stroke-linecap="round"/>' for x,y in [(900,250),(920,290)])
P.append(panel(shore(u),fg,6,u))
# 7 夕方。おなかの鳴るトトを、潮だまりから5つの目がそっと見ている
u='s7'; bg=shore(u,'#e8b78f','#f3d9b8','#9a8f8a')+dusk(u)
fg=tally(40,520,12,.8)+shadow(330,470,70)+g(TT('blank'),330,390,1.05)+growl(420,370,.9)+tidepool_eyes(800,470,1.1)
P.append(panel(bg,fg,7,u))
# 8 夜。眠るトト。地面がかすかにゆれ、小石が海へ落ちる。トトの片目があく
u='s8'; bg=shore(u)+night(u)+stars_(80,11,220)
fg=g(TT('n'),300,390,1.0,-6)+sweat(380,300,1.0)+''.join(f'<path d="M{x} {y} q6 -6 0 -12 q-6 -6 0 -12" fill="none" stroke="#d9d2c0" stroke-width="3"/>' for x,y in [(160,430),(440,440),(470,350)])+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#9b9183" stroke="{O}" stroke-width="2.5"/>' for x,y,r in [(500,360,8),(520,410,6),(540,460,7)])
fg+=''.join(f'<path d="M{x} {y} l6 -10 l6 10" fill="none" stroke="#d9d2c0" stroke-width="3"/>' for x,y in [(200,450),(400,460),(150,400)])+snd(620,300,'…ゴゴ',1.0,0,'#d9d2c0')
P.append(panel(bg,fg,8,u))
json.dump(P,open('ep04_panels.json','w'),ensure_ascii=False)
REEL={'mood':['light','light','light','light','light','light','dark','dark'],'sfx':{0:'pop',1:'sparkle',2:'splash',3:'gulp',5:'splash',7:'crack'}}
if __name__=='__main__':
    import asyncio, sheets, os
    os.makedirs('out',exist_ok=True)
    print(asyncio.run(sheets.render('第4話_えさ作戦',P,'第4話　えさ作戦','三葉虫は、約5億2100万年前に現れ、約2億5200万年前に姿を消した生き物。3億年近く海でくらし、何千もの種類に分かれた。',True)))
