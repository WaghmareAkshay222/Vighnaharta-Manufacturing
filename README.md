# Vighnaharta Glass — Website

A static site of plain HTML, CSS and JS. Everything in `site/` is deployable as-is to any host (Hostinger, cPanel, Netlify, Vercel).

## Editing
All content and the shared header and footer live in `build.py`. Edit it, then run:

```
python3 build.py
```

This regenerates every page in `site/`. Styles are in `site/assets/css/style.css`.

To preview locally, run `npm run dev` (needs Node). Without Node, run:

```
python3 build.py && python3 -m http.server 8000 --directory site
```

Then open http://localhost:8000. Also available: `npm run build` (regenerate only) and `npm start` (serve without rebuilding).

## Before launch: fill in the CONFIG block at the top of `build.py`
- [ ] `PHONE`, `EMAIL`, `ADDRESS`: until these are set they show as orange "To be confirmed" badges.
- [ ] `WHATSAPP`: digits with country code. The floating WhatsApp button appears once it is set.
- [ ] `SITE_URL`: your real domain (used for canonical tags, `sitemap.xml` and `robots.txt`).
- [ ] `FORM_ACTION`: create a free form at formspree.io and paste its endpoint. Until then the form shows a "not connected" message.

## Content to supply
- [ ] Product specs on each product page: capacities, colours, exact MOQ, pack sizes ("To be confirmed" rows).
- [ ] Real product photos. Save them as `site/assets/img/products/<slug>.jpg`, landscape 4:3, about 1200×900, then run `python3 build.py`. A photo replaces the SVG illustration wherever the product appears. Slugs: `glass-bottles`, `whisky-glasses`, `juice-glasses`, `water-glasses`, `candle-glasses`, `glass-bowls`, `tumblers`, `drinkware`.
- [ ] Remaining photos: see "Photos: every photo is used only once" below.
- [ ] Blog articles (currently 12 topic cards marked "coming soon").
- [ ] Check these additions to the original copy: the "How We Work" process steps on Home, the "Remover of Obstacles" name story on About, and the product FAQs.
- [ ] A clean vector (SVG) version of the logo. `brand/logo-original.png` is the source raster.

## Photos: every photo is used only once
No image appears in two places. Each place has its own file in `site/assets/img/`. A place with no file shows an illustration (products) or an icon (services) instead of repeating a photo. Use 4:3, about 1200×900, in the warm neutral studio style.

- Products, 3 views each: `products/<slug>.jpg` (home page card), `products/<slug>-2.jpg` (Products page), `products/<slug>-3.jpg` (the product's own page). If fewer than 3 exist, they are handed out in that order.
- Services: `services/<id>.jpg`, where the IDs are `custom-manufacturing`, `oem-manufacturing`, `glass-printing`, `colouring-decoration`, `packaging` and `global-shipping`.
- Page photos: `hero-banner.jpg` (home "the art of CRYSTAL" banner, ultra-wide 2:1 with an empty dark left side for the lettering), `about-hero.jpg`, `products-hero.jpg`, `services-hero.jpg`, `blog-hero.jpg`, `contact-hero.jpg` (About / Products / Services / Blog / Contact page banners, wide with a dark left side for the heading), `home-about.jpg` (home "About" section) and `about.jpg` (About page).

Run `python3 build.py` after adding files.
