# Varna Sri Raman, links page

The Instagram link in bio for @varnasriraman, served by GitHub Pages at <https://varnasr.github.io/> from the `main` branch. It also hosts the MEL 101 email course page at `/mel-101/`.

## Files

- `index.html` is the links page, with markup and CSS together.
- `data/essays.json` is the full list of PolicyGrounds essays and comics, newest first.
- `data/featured.json` picks the featured essay by its `id` in `data/essays.json`, with the label and description on its card. That essay is left out of the lists below it. To feature another one, change all three fields.
- `data/projects.json` lists every project by category (civic tech, research tools, books, shops and studios). The Projects section is built from it.
- `scripts/build.py` rewrites the parts of `index.html` that sit between `<!-- build:NAME -->` and `<!-- /build:NAME -->` markers: the Latest list, the essay archive, the Projects section and the footer date. When the essay list changes it also updates the homepage date in `sitemap.xml`.
- `.github/workflows/update-links.yml` runs `scripts/build.py` every two hours, commits any change and asks GitHub Pages to rebuild.
- `mel-101/` is the course landing page and the lesson pages. The lesson pages are marked `noindex` and left out of the sitemap, so they stay reachable from the course emails without showing up in search.
- `assets/` holds the portrait and the image used when the link is shared.

## How the essay list updates

You do not need to do anything after a new PolicyGrounds post. The workflow reads <https://www.policygrounds.press/rss>, which holds only the 20 newest items, and adds anything new to `data/essays.json`. PolicyGrounds rebuilds that feed only about once a day, so the workflow also reads the PolicyGrounds homepage, which shows a new essay at once. Comics come only from the feed and can take a day to appear. Older essays stay in the archive. The five newest appear under "Latest from PolicyGrounds" and the rest sit in the collapsed list below them. Comics from the feed are included and marked "Comic".

To run it by hand, open the Actions tab, choose "Update essays and today's pick" and press "Run workflow". On a computer, `python3 scripts/build.py` does the same, and `python3 scripts/build.py --no-fetch` rebuilds from `data/` without the network.

To fix an essay title or remove an item, edit `data/essays.json` and run the script. Do not edit the generated blocks in `index.html` by hand, because the next run overwrites them.

## Projects and today's pick

Every project lives in `data/projects.json`, under one category. The first card in the Projects section is today's pick, chosen by the date in India, so every visitor sees the same pick that day. The pick is left out of its own category list, so no project appears twice on the page. Visitors can filter the list with the buttons under the pick; the page opens on Civic tech. Without JavaScript every category shows, each under its own heading.

To add, rename or remove a project, edit `data/projects.json` and run `python3 scripts/build.py --no-fetch`, or wait for the next workflow run.

## Analytics

The page has no analytics until a GoatCounter code is set. GoatCounter is free and sets no cookies. Make an account at <https://www.goatcounter.com/signup>, choose a code (for example `varnasr`), then put that code in `<meta name="goatcounter" content="">` in `index.html`. The page then counts visits, and counts clicks on outgoing links under `out/` plus the destination.

Signups are counted in MailerLite, under the form's statistics, which also records form views.

## Other links

The Work and Elsewhere sections are ordinary HTML in `index.html`. To add one, copy an existing `<li>` in that section and change the `href`, title and `<span class="meta">` text. Check the page in a window about 390px wide afterwards.

## The signup form

The MEL 101 form on the homepage and on `/mel-101/` is the same MailerLite embedded form (account 2852103, form 206179712146343741), with reCAPTCHA and double opt-in. If the form is changed in MailerLite, update both copies.
