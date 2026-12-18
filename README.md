# Dextr Games website

The studio site for Dextr Games (Derrick Sandy): https://dextrgames.com

- `build.py` holds all the text and builds the site into `public/`. Edit it, then run `python3 build.py`.
- Store links: fill in `ios` and `android` for each game at the top of `build.py` once the apps are live. The buttons switch from "Coming soon" to real links, and the smart links (`/swarm-echo/get`, `/hive-overdrive/get`) start sending iPhones to the App Store and Android phones to Google Play.
- The two game privacy policies are copied from each game's repo (`web/privacy.html`), so edit them there and rebuild.
- `tools-images.py` redraws the icon and the share image (`img/og.png`).
- Netlify project: `dextrgames` (publishes `public/`).
