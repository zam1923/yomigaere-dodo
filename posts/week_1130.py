"""2026-11-30〜12-04 の漫画以外の投稿画像(1080x1350)"""
import sys,os,json,asyncio
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kit'))
from epkit import *
from playwright.async_api import async_playwright
FONT='<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;900&display=swap" rel="stylesheet">'
def svgwrap(inner,w=1000,h=1000): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"><defs>{FILT}</defs><g filter="url(#hand)">{inner}</g></svg>'
def card(title,sub,art,body,tag):
    return f'''<html><head>{FONT}</head><body style="margin:0;width:1080px;height:1350px;background:#f6efe2;font-family:'Zen Maru Gothic';color:#5b4636;position:relative">
<div style="position:absolute;top:56px;left:70px;font-size:26px;font-weight:900;letter-spacing:4px;color:#9a8572">{tag}</div>
<div style="position:absolute;top:96px;left:70px;font-size:64px;font-weight:900">{title}</div>
<div style="position:absolute;top:186px;left:72px;font-size:30px;font-weight:500;color:#8a7562">{sub}</div>
<div style="position:absolute;top:250px;left:40px;width:1000px;height:760px;display:flex;align-items:center;justify-content:center">{art}</div>
<div style="position:absolute;top:1020px;left:70px;width:940px;padding:34px 40px;box-sizing:border-box;background:#fff8ee;border-radius:28px;font-size:31px;line-height:1.75">{body}</div>
<div style="position:absolute;bottom:26px;right:50px;font-size:24px;font-weight:900;color:#a9bdb6">よみがえれ、ドードー</div></body></html>'''
CARDS={}
# 11/30 図鑑メモ: ドードー
CARDS['zukan_dodo']=card('ドードー','Raphus cucullatus　｜　1662年ごろ 絶滅',svgwrap(f'<ellipse cx="500" cy="800" rx="230" ry="36" fill="#3a2f29" opacity=".12"/>'+g(ch("トト"),500,470,3.2)),
 'ハトのなかまの、飛べない大きな鳥。インド洋のモーリシャス島にだけすんでいた。最後に確かに見られた記録は1662年とされる。','図鑑メモ')
# 12/01 予告: 第3話
p=json.load(open('ep03_panels.json'))
CARDS['yokoku_ep03']=card('第3話　からっぽの浜','12月2日(水) 21時',f'<div style="width:960px;transform:scale(.96);border-radius:10px">{p[0]}</div>',
 'おなかがすいたトト。でも、この時代の陸には、草も木もない。','予告')
# 12/03 キャラ紹介: オパ
CARDS['chara_opa']=card('オパ','オパビニア　｜　約5億年前・カンブリア紀',svgwrap(f'<ellipse cx="500" cy="790" rx="260" ry="40" fill="#3a2f29" opacity=".12"/>'+g(ch("オパ"),500,470,3.2)),
 '目が5つ。長い口先でえさをつかむ。恥ずかしがりで、すぐ水にもぐる。','新しい子')
# 12/04 ラクガキ: ねむるトト
CARDS['rakugaki_sleep']=card('ラクガキ','おなかがすいても、ねむい',svgwrap(f'<ellipse cx="500" cy="700" rx="240" ry="40" fill="#3a2f29" opacity=".12"/>'+g(ch("トト","sleep"),500,470,2.9,-8)+zzz(680,330,1.6)),
 'きょうも、岩の上でまるくなる。','ラクガキ')
async def main():
    os.makedirs('episodes/pages',exist_ok=True)
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1350})
        for k,html in CARDS.items():
            await pg.set_content(html); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'episodes/pages/post_{k}.jpg',type='jpeg',quality=90); print(k)
        await b.close()
asyncio.run(main())
