# Dextr Games website

The studio site for Dextr Games, the studio name of Derrick Sandy (Del). Live at https://dextrgames.com once the domain is connected; Netlify project `dextrgames` (site id `b0481d07-6707-4737-afe9-16ac12a13380`) deploys every push to `main`.

- All text is in `build.py`. Edit it, run `python3 build.py`, and commit both the source and `public/`. Netlify runs no build: it publishes `public/` as committed.
- The game privacy policies are copied from the game repos (`../swarm-echo-repo/web/privacy.html`, `../hive-overdrive/web/privacy.html`), so change them there, then rebuild here.
- Store links: set `ios` / `android` per game at the top of `build.py` when the apps go live. The buttons and the `/get` smart links switch over automatically.
- Keep it original, fast and phone-first. No third-party fonts, analytics or trackers (the website privacy page promises this).
- After changes, check every page at iPhone size in a headless browser (no script errors, no broken links, nothing loaded from other sites) before saying it works.
- Explain things in plain language. Commits end with the Co-Authored-By and Claude-Session lines.
