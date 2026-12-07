# Varna Sri Raman, links page

The Instagram link in bio for @varnasriraman, served by GitHub Pages at <https://varnasr.github.io/> from the `main` branch. It also hosts the MEL 101 email course page at `/mel-101/`.

## Files

- `index.html` is the links page, with markup and CSS together.
- `data/essays.json` is the full list of PolicyGrounds essays and comics, newest first.
- `data/spotlight.json` is the pool of projects that "Today's pick" rotates through.
- `scripts/build.py` rewrites the parts of `index.html` that sit between `<!-- build:NAME -->` and `<!-- /build:NAME -->` markers: the Latest list, the essay archive, Today's pick and the footer date.
- `.github/workflows/update-links.yml` runs `scripts/build.py` four times a day, commits any change and asks GitHub Pages to rebuild.
- `mel-101/` is the course landing page and the lesson pages. The lesson pages are marked `noindex` and left out of the sitemap, so they stay reachable from the course emails without showing up in search.
- `assets/` holds the portrait and the image used when the link is shared.

## How the essay list updates

You do not need to do anything after a new PolicyGrounds post. The workflow reads <https://www.policygrounds.press/rss>, which holds only the 20 newest items, and adds anything new to `data/essays.json`. Older essays stay in the archive. The five newest appear under "Latest from PolicyGrounds" and the rest sit in the collapsed list below them. Comics from the feed are included and marked "Comic".

To run it by hand, open the Actions tab, choose "Update essays and today's pick" and press "Run workflow". On a computer, `python3 scripts/build.py` does the same, and `python3 scripts/build.py --no-fetch` rebuilds from `data/` without the network.

To fix an essay title or remove an item, edit `data/essays.json` and run the script. Do not edit the generated blocks in `index.html` by hand, because the next run overwrites them.

## Today's pick

One project from `data/spotlight.json` is shown each day. The choice depends only on the date in India, so every visitor sees the same pick that day, and it changes after the first workflow run after midnight IST. To add or remove a project from the rotation, edit `data/spotlight.json`. The four civic tech projects that are always visible are left out of the pool.

## Other links

The civic tech, projects, work and elsewhere sections are ordinary HTML in `index.html`. To add one, copy an existing `<li>` in that section and change the `href`, title and `<span class="meta">` text. Check the page in a window about 390px wide afterwards.

## The signup form

The MEL 101 form on the homepage and on `/mel-101/` is the same MailerLite embedded form (account 2852103, form 206179712146343741), with reCAPTCHA and double opt-in. If the form is changed in MailerLite, update both copies.
