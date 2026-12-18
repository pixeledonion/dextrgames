# Renders the site's icon and share images with a headless browser.
import asyncio, sys
sys.path.insert(0, '.')
from build import mark_svg
from playwright.async_api import async_playwright
FONT = "@font-face{font-family:Ox;font-weight:700;src:url(file:///home/claude/dextr-site/assets/oxanium-700.woff2)}@font-face{font-family:Ox;font-weight:500;src:url(file:///home/claude/dextr-site/assets/oxanium-500.woff2)}"
icon = f"""<style>{FONT}body{{margin:0}}div{{width:512px;height:512px;display:grid;place-items:center;
background:radial-gradient(circle at 50% 40%,#1d1038,#07040f 70%)}}.mark{{filter:drop-shadow(0 0 14px rgba(63,245,255,.7)) drop-shadow(0 0 30px rgba(255,79,216,.45))}}</style>
<div>{mark_svg(300,'i')}</div>"""
og = f"""<style>{FONT}body{{margin:0}}.w{{width:1200px;height:630px;position:relative;overflow:hidden;font-family:Ox;color:#fff;
background:radial-gradient(800px 420px at 50% -80px,rgba(63,245,255,.25),transparent 70%),radial-gradient(700px 400px at 50% 760px,rgba(255,79,216,.22),transparent 70%),#07040f;
display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px}}
.mark{{filter:drop-shadow(0 0 16px rgba(63,245,255,.7)) drop-shadow(0 0 30px rgba(255,79,216,.4))}}
h1{{margin:0;font-weight:700;font-size:120px;letter-spacing:.1em;padding-left:.1em;background:linear-gradient(90deg,#3ff5ff,#ff4fd8);-webkit-background-clip:text;color:transparent;line-height:1}}
p{{margin:0;font-weight:500;font-size:26px;letter-spacing:.9em;padding-left:.9em}}
.g{{display:flex;gap:28px;margin-top:22px;align-items:center;font-size:28px;font-weight:700}}
.g img{{width:72px;height:72px;border-radius:18px;vertical-align:middle;margin-right:14px}}
.g span{{display:flex;align-items:center}}</style>
<div class="w">{mark_svg(120,'o')}<h1>DEXTR</h1><p>GAMES</p>
<div class="g"><span><img src="file:///home/claude/dextr-site/img/swarm-echo-icon.png">Swarm Echo</span><span><img src="file:///home/claude/dextr-site/img/hive-overdrive-icon.png">Hive Overdrive</span></div></div>"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':512,'height':512})
        open('/tmp/icon.html','w').write(icon); await pg.goto('file:///tmp/icon.html'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='/tmp/icon512.png')
        pg2 = await b.new_page(viewport={'width':1200,'height':630})
        open('/tmp/og.html','w').write(og); await pg2.goto('file:///tmp/og.html'); await pg2.wait_for_timeout(800)
        await pg2.screenshot(path='img/og.png')
        await b.close()
asyncio.run(main())
from PIL import Image
im = Image.open('/tmp/icon512.png').convert('RGB')
im.resize((180,180), Image.LANCZOS).save('img/apple-touch-icon.png')
im.resize((32,32), Image.LANCZOS).save('img/favicon-32.png')
im.save('img/dextr-icon-512.png')
print('ok')
