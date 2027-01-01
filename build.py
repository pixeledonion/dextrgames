#!/usr/bin/env python3
"""Builds the Dextr Games website into public/.

Run:  python3 build.py
Then Netlify publishes the public/ folder (see netlify.toml).

Everything the site says lives in this file, so edit the text here and run it
again. The two game privacy policies are copied from each game's own repo
(web/privacy.html) so there is only ever one version of each policy.
"""
import os, re, shutil, json, html

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'public')
SITE = 'https://dextrgames.com'
EMAIL = 'derrick.sandy@icloud.com'
YEAR = '2026–2027'

# Store links. Leave '' until the app is live; the buttons then say
# "Coming soon" and the /get smart links send people to the game's page.
GAMES = {
    'swarm-echo': {
        'name': 'Swarm Echo',
        'genre': 'Neon rhythm game',
        'accent': '#3ff5ff',
        'accent2': '#ff4fd8',
        'web': 'https://swarm-echo.netlify.app',
        'play': False,   # 1 Jan 2027 (Del): no browser version, the game is sold in the app stores
        'ios': '', 'android': '',
        'privacy_src': '../swarm-echo/web/privacy.html',
        'tag': 'Hear the swarm. Play it back. Blow it up.',
        'blurb': 'An alien swarm sings you a riff, one ship per note. Play it back on the pads in time and every ship you hit explodes.',
    },
    'hive-overdrive': {
        'name': 'Hive Overdrive',
        'genre': 'Neon arcade shooter',
        'accent': '#ff4fd8',
        'accent2': '#ffd23f',
        'web': 'https://hive-overdrive.netlify.app',
        'play': True,
        'ios': '', 'android': '',
        'privacy_src': '../hive-overdrive/web/privacy.html',
        'tag': 'Drag to fly. Never stop shooting.',
        'blurb': 'A neon vertical shooter. Fly into formation-flying alien swarms, grab gems, upgrade between waves and take down giant creature bosses.',
    },
}

def esc(s): return html.escape(s, quote=True)

# The Dextr mark: a pixel "D" made of glowing squares, like a pad grid.
D_ROWS = ['11110', '11001', '11001', '11001', '11001', '11001', '11110']
def mark_svg(size=34, gid='dg'):
    cells = []
    for y, row in enumerate(D_ROWS):
        for x, c in enumerate(row):
            if c == '1':
                cells.append(f'<rect x="{x*12+1}" y="{y*12+1}" width="10" height="10" rx="2"/>')
    return (f'<svg class="mark" viewBox="0 0 60 84" width="{size*60//84}" height="{size}" aria-hidden="true">'
            f'<defs><linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="60" y2="84">'
            f'<stop offset="0" stop-color="#3ff5ff"/><stop offset="1" stop-color="#ff4fd8"/></linearGradient></defs>'
            f'<g fill="url(#{gid})">{"".join(cells)}</g></svg>')

def page(path, title, body, desc, accent='#3ff5ff', extra_head=''):
    """Write one page. path is like 'swarm-echo/' or '' for the home page."""
    url = SITE + '/' + path
    full_title = title if title.startswith('Dextr Games') else f'{title} · Dextr Games'
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/img/og.png">
<meta name="theme-color" content="#07040f">
<link rel="icon" href="/img/favicon-32.png" sizes="32x32">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css">
{extra_head}</head>
<body style="--accent:{accent}">
<header class="top">
  <a class="brand" href="/" aria-label="Dextr Games home">{mark_svg(30, 'dg-top')}<span class="wm">DEXTR<small>GAMES</small></span></a>
  <nav><a href="/#games">Games</a><a href="/support/">Support</a></nav>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="foot-brand">{mark_svg(22, 'dg-foot')}<span>Dextr Games</span></div>
  <p>Dextr Games is the studio name of Derrick Sandy, an independent game developer in Ireland.</p>
  <p class="links"><a href="/swarm-echo/">Swarm Echo</a><a href="/hive-overdrive/">Hive Overdrive</a><a href="/support/">Support</a><a href="/privacy/">Privacy</a><a href="mailto:{EMAIL}">Email</a></p>
  <p class="small">© {YEAR} Derrick Sandy. All rights reserved.</p>
</footer>
</body>
</html>
'''
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(doc)

def store_buttons(g, slug):
    b = []
    b.append(f'<a class="btn store{"" if g["ios"] else " soon"}" {"href=" + chr(34) + g["ios"] + chr(34) if g["ios"] else "aria-disabled=" + chr(34) + "true" + chr(34)}>'
             f'<small>{"Download on the" if g["ios"] else "Coming soon to the"}</small>App Store</a>')
    b.append(f'<a class="btn store{"" if g["android"] else " soon"}" {"href=" + chr(34) + g["android"] + chr(34) if g["android"] else "aria-disabled=" + chr(34) + "true" + chr(34)}>'
             f'<small>{"Get it on" if g["android"] else "Coming soon to"}</small>Google Play</a>')
    if g['play']: b.append(f'<a class="btn play" href="{g["web"]}"><small>Free preview</small>Play in your browser</a>')
    return '<div class="btns">' + ''.join(b) + '</div>'

# ---------------------------------------------------------------- pages

def build():
    # a game's policy file isn't on this computer (another branch, or not downloaded): keep the page already published
    kept = {}
    for slug, g in GAMES.items():
        page_now = os.path.join(OUT, slug, 'privacy', 'index.html')
        if not os.path.isfile(os.path.join(ROOT, g['privacy_src'])) and os.path.isfile(page_now):
            kept[slug] = open(page_now, encoding='utf-8').read(); print('kept the published policy:', slug)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
    for f in ('robots.txt', '_headers'):
        shutil.copy(os.path.join(ROOT, f), OUT)

    se, ho = GAMES['swarm-echo'], GAMES['hive-overdrive']

    # Home
    cards = ''
    for slug, g in GAMES.items():
        cards += f'''
  <a class="card" href="/{slug}/" style="--accent:{g['accent']};--accent2:{g['accent2']}">
    <img class="icon" src="/img/{slug}-icon.png" width="96" height="96" alt="">
    <div>
      <p class="kicker">{esc(g['genre'])}</p>
      <h3>{esc(g['name'])}</h3>
      <p>{esc(g['blurb'])}</p>
      <p class="chip">Coming to iPhone and Android</p>
    </div>
  </a>'''
    page('', 'Dextr Games — neon arcade games', f'''
<section class="hero home">
  {mark_svg(96, 'dg-hero')}
  <h1 class="wm big">DEXTR<small>GAMES</small></h1>
  <p class="lede">Neon arcade games for your phone. Big beats, bright lights, one more go.</p>
</section>
<section id="games" class="games">
  <h2 class="sec">Games</h2>
  <div class="cards">{cards}
  </div>
</section>
<section class="about">
  <h2 class="sec">About</h2>
  <p>Dextr Games is a one-person studio run by Derrick Sandy in Ireland. Every game is made from scratch: original characters, art drawn in code, synthesised sound effects, and controls built for a phone first.</p>
  <p>Questions, bugs or ideas? <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</section>''', 'Dextr Games makes neon arcade games for iPhone and Android: Swarm Echo and Hive Overdrive.')

    # Swarm Echo
    bosses = open(os.path.join(ROOT, 'parts', 'swarm-echo-bosses.html'), encoding='utf-8').read()
    title_art = open(os.path.join(ROOT, 'parts', 'swarm-echo-title.svg'), encoding='utf-8').read()
    # 29 Dec: the logo as in the game (Y9): the boss and pads, then SWARM ECHO in Orbitron with two echo outlines, drawn as
    # shapes (parts/swarm-echo-wordmark.svg) so the site still loads no fonts from anywhere
    wordmark = open(os.path.join(ROOT, 'parts', 'swarm-echo-wordmark.svg'), encoding='utf-8').read()
    page('swarm-echo/', 'Swarm Echo', f'''
<section class="hero game" style="--accent2:{se['accent2']}">
  <div class="art se-art">{title_art}</div>
  <h1 class="gt se-wm">{wordmark}</h1>
  <p class="kicker">{esc(se['genre'])}</p>
  <p class="lede">{esc(se['tag'])}</p>
  {store_buttons(se, 'swarm-echo')}
</section>
<section class="prose">
  <h2 class="sec">How it plays</h2>
  <p>An alien swarm slides into formation and sings you a phrase, one ship per note, firing at you as it plays. Then it's your turn: echo the phrase back on the coloured pads, in time with the beat, and every ship you hit blows up.</p>
  <p>Each level teaches you a 32-bar song in stages. Get through them and the boss dances in, and you play the whole song to take it down.</p>
  <ul class="feat">
    <li><b>12 bosses, 12 original songs</b>, from electro hip hop to thrash metal.</li>
    <li><b>Free to download.</b> Bosses 1–4 are free. One purchase opens the other 8 bosses and songs.</li>
    <li><b>Tap, hold and chord.</b> Short notes, long notes and two-pad chords on the later bosses.</li>
    <li><b>Daily Remix</b>: a new mix of riffs from the bosses you've beaten, every day. Clear it to win a Golden Heart.</li>
    <li><b>Boss Rush</b>: boss songs back to back in one run, with your hearts carrying over.</li>
    <li><b>World leaderboards</b>, only if you choose to join. No accounts, no ads.</li>
  </ul>
</section>
<section class="bosses">
  <h2 class="sec">The bosses</h2>
  <ol class="boss-grid">
{bosses}
  </ol>
</section>
<section class="prose links-row">
  <p><a href="/swarm-echo/privacy/">Privacy policy</a> · <a href="/support/#swarm-echo">Support</a></p>
</section>''', 'Swarm Echo is a neon call-and-response rhythm game: hear the alien swarm play a riff, echo it back in time and blow every ship away. 12 bosses, 12 original songs.',
        accent=se['accent'])

    # Hive Overdrive
    ships = ''.join(f'<li><img src="/img/ho-{s}.png" width="56" height="64" alt=""><span>{s.title()}</span></li>'
                    for s in ('hornet', 'bumble', 'dragonfly', 'nightwasp'))
    page('hive-overdrive/', 'Hive Overdrive', f'''
<section class="hero game" style="--accent2:{ho['accent2']}">
  <div class="art"><img src="/img/hive-overdrive-title.jpg" width="700" height="580" alt="The Hive Overdrive title: a neon sunset planet with a fighter ship flying past"></div>
  <p class="kicker">{esc(ho['genre'])}</p>
  <h1 class="gt">Hive Overdrive</h1>
  <p class="lede">{esc(ho['tag'])}</p>
  {store_buttons(ho, 'hive-overdrive')}
</section>
<section class="prose">
  <h2 class="sec">How it plays</h2>
  <p>Drag anywhere to fly. Your guns fire on their own, so all you have to think about is where to be. Swarms of alien bugs fly in formation, dive at you and fill the screen with bullets.</p>
  <p>Grab the gems they drop and spend them between waves on upgrades. Halfway through each level a mini boss turns up, and at the end a giant creature boss is waiting.</p>
  <ul class="feat">
    <li><b>12 levels</b> with six creature bosses, then their tougher Elite versions.</li>
    <li><b>Four ships</b>, each with its own weapon and feel.</li>
    <li><b>Upgrade shop</b> between waves, paid for with gems.</li>
    <li><b>Nova bomb</b> for when it all gets too much.</li>
    <li><b>World leaderboard</b>, only if you choose to post. No accounts, no ads.</li>
  </ul>
</section>
<section class="ships">
  <h2 class="sec">The ships</h2>
  <ul class="ship-row">{ships}</ul>
</section>
<section class="prose links-row">
  <p><a href="/hive-overdrive/privacy/">Privacy policy</a> · <a href="/support/#hive-overdrive">Support</a></p>
</section>''', 'Hive Overdrive is a neon vertical shooter for your phone: drag to fly, auto-fire, upgrade between waves and take down giant creature bosses.',
        accent=ho['accent'])

    # Support
    page('support/', 'Support', f'''
<section class="prose top-pad">
  <h1 class="gt">Support</h1>
  <p class="lede">Something not working, or got an idea? Email <a href="mailto:{EMAIL}">{EMAIL}</a> and you'll get a reply from the person who made the game.</p>
  <p>It helps to include which game, your phone model, and what happened just before the problem.</p>

  <h2 id="swarm-echo" class="sec">Swarm Echo</h2>
  <h3>Where is my progress saved?</h3>
  <p>On your device. There are no accounts, so deleting the app (or clearing the website's data in your browser) also deletes your progress.</p>
  <h3>The notes feel late or early</h3>
  <p>Bluetooth headphones and speakers add a delay. For the best timing play with the phone's own speaker or wired headphones, or open Settings and raise <b>Audio delay</b> until your taps feel on time.</p>
  <h3>Remove my leaderboard score</h3>
  <p>In the game, open Settings and tap <b>Reset progress</b>. Your scores come off the leaderboard straight away, and your progress in the game starts again from boss 1. To keep your progress, email your initials, the scores and roughly when you played, and the scores will be removed for you.</p>

  <h2 id="hive-overdrive" class="sec">Hive Overdrive</h2>
  <h3>Where is my progress saved?</h3>
  <p>On your device. Deleting the app (or clearing the website's data in your browser) deletes it.</p>
  <h3>Remove my leaderboard score</h3>
  <p>Email your initials, the score and roughly when you played, and it'll be removed.</p>

  <h2 class="sec">Privacy</h2>
  <p>Read the <a href="/swarm-echo/privacy/">Swarm Echo</a> and <a href="/hive-overdrive/privacy/">Hive Overdrive</a> privacy policies, or the <a href="/privacy/">policy for this website</a>.</p>
</section>''', 'Get help with Swarm Echo and Hive Overdrive from Dextr Games.')

    # Website privacy
    page('privacy/', 'Website privacy', f'''
<section class="prose top-pad">
  <h1 class="gt">Website privacy</h1>
  <p>Last updated: 18 December 2026</p>
  <p>This covers the Dextr Games website (dextrgames.com). Each game has its own policy: <a href="/swarm-echo/privacy/">Swarm Echo</a> and <a href="/hive-overdrive/privacy/">Hive Overdrive</a>.</p>
  <h2 class="sec">In short</h2>
  <ul class="feat">
    <li>No cookies, no analytics, no ads and no tracking.</li>
    <li>No forms and no accounts. Fonts and images come from this site, not from other companies.</li>
  </ul>
  <h2 class="sec">Hosting</h2>
  <p>The site is hosted by Netlify, Inc. Like any web host, Netlify handles your internet address and basic device details to deliver the pages, and may keep them for a short time in its server logs under its own privacy policy.</p>
  <h2 class="sec">Who is responsible</h2>
  <p>Derrick Sandy, trading as Dextr Games, an independent developer in Ireland. Contact: <a href="mailto:{EMAIL}">{EMAIL}</a>. If you're unhappy with how your information is handled, you can complain to the Data Protection Commission: <a href="https://www.dataprotection.ie">www.dataprotection.ie</a>.</p>
</section>''', 'How the Dextr Games website handles your information: no cookies, no analytics, no tracking.')

    # Game privacy policies, copied from each game's repo
    for slug, g in GAMES.items():
        d = os.path.join(OUT, slug, 'privacy'); os.makedirs(d, exist_ok=True)
        if slug in kept:
            open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(kept[slug]); continue
        src = os.path.join(ROOT, g['privacy_src'])
        s = open(src, encoding='utf-8').read()
        s = re.sub(r'<link rel="canonical"[^>]*>', '', s)
        s = re.sub(r'<!--.*?-->\n?', '', s, flags=re.S)   # notes to ourselves stay in the game's repo
        s = s.replace('</head>', f'<link rel="canonical" href="{SITE}/{slug}/privacy/">\n<link rel="icon" href="/img/favicon-32.png" sizes="32x32">\n</head>', 1)
        s = s.replace(g['web'] + '/privacy', f'{SITE}/{slug}/privacy/')
        s = s.replace('<main>', f'<main>\n<p><a href="/{slug}/">← {esc(g["name"])}</a> · <a href="/">Dextr Games</a></p>', 1)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(s)

    # Smart links: /swarm-echo/get sends iPhones to the App Store, Android
    # phones to Google Play, and everyone else to the game's page.
    for slug, g in GAMES.items():
        d = os.path.join(OUT, slug, 'get'); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Get {esc(g['name'])}</title><meta name="robots" content="noindex">
<link rel="canonical" href="{SITE}/{slug}/">
<meta property="og:title" content="{esc(g['name'])}"><meta property="og:description" content="{esc(g['tag'])}">
<meta property="og:image" content="{SITE}/img/og.png">
<script>
(function () {{
  var ios = {json.dumps(g['ios'])}, android = {json.dumps(g['android'])};
  var ua = navigator.userAgent || '';
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var to = (isIOS && ios) || (/Android/.test(ua) && android) || '/{slug}/';
  location.replace(to);
}})();
</script></head>
<body style="background:#07040f;color:#fff;font-family:system-ui,sans-serif;padding:24px">
<p><a style="color:#3ff5ff" href="/{slug}/">Go to {esc(g['name'])}</a></p>
</body></html>
''')

    # 404
    page('404-tmp/', 'Page not found', '''
<section class="prose top-pad center">
  <h1 class="gt">Lost in space</h1>
  <p class="lede">That page isn't here.</p>
  <p><a class="btn play" href="/">Back to Dextr Games</a></p>
</section>''', 'Page not found.')
    os.replace(os.path.join(OUT, '404-tmp', 'index.html'), os.path.join(OUT, '404.html'))
    os.rmdir(os.path.join(OUT, '404-tmp'))

    # Sitemap
    urls = ['', 'swarm-echo/', 'hive-overdrive/', 'support/', 'privacy/', 'swarm-echo/privacy/', 'hive-overdrive/privacy/']
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        ''.join(f'  <url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    fingerprint()
    print('built', OUT)

def fingerprint():
    """29 Dec: phones keep /img and /assets files for 7 days (_headers), so after an update a returning visitor could still
    see the old Swarm Echo icon. Every page's links to those files get ?v=<first 8 characters of the file's hash>: when a
    file changes, its link changes, and phones fetch the new one straight away."""
    import hashlib, re
    pat = re.compile(r'((?:src|href|content)=")(' + re.escape(SITE) + r')?(/(?:img|assets)/[^"?#]+)(")')
    def stamp(m):
        f = os.path.join(OUT, m.group(3).lstrip('/'))
        if not os.path.isfile(f): return m.group(0)
        v = hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8]
        return f'{m.group(1)}{m.group(2) or ""}{m.group(3)}?v={v}{m.group(4)}'
    for d, _, files in os.walk(OUT):
        for name in files:
            if not name.endswith('.html'): continue
            path = os.path.join(d, name); html = open(path, encoding='utf-8').read()
            new = pat.sub(stamp, html)
            if new != html: open(path, 'w', encoding='utf-8').write(new)

if __name__ == '__main__':
    build()
