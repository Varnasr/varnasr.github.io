# Varna Sri Raman, links page

A free, static, single-page site to replace the out-of-date Linktree (linktr.ee/Varnasr) as the Instagram link in bio. Nothing on this page has been published yet. Do not put it live, and do not change the Instagram bio, until Varna says yes.

The suggested GitHub Pages address, once she approves it, is <https://varnasr.github.io/>. Open Graph tags and the canonical URL in `index.html` already use that address. If the repo is given a different name, update those URLs to match.

## Files

- `index.html` is the whole site, with markup and CSS together. There is no external JavaScript, and there are no trackers. The Projects section sits just after Start here. To add a project, copy an existing `<li>` in the right group under `#projects`.
- `assets/avatar.jpg` is Varna's portrait, saved from the Linktree header.
- `assets/og-image.png` is the 1200 by 630 image used when the link is shared.
- `update-links.md` is the short procedure for adding a new PolicyGrounds essay at the top of Start here, after an Instagram post goes out.
- `notes.md` records the Linktree items that were left out and the URL checks. It also lists the questions for Varna.

## How to add a link

For the usual case, a new PolicyGrounds essay after its Instagram post, follow `update-links.md`.

For any other link (a new Work or Elsewhere item):

1. Open `index.html` and find the right section (`id="work"` or `id="elsewhere"`).
2. Copy an existing `<li>` in that section and paste it where the new link should sit.
3. Change the `href` and the title text. If the link has a source or a date, put that in the `<span class="meta">`. Otherwise omit that span, as the Work links do.
4. Change the "Last updated" line in the footer to today's date.
5. Check the page in a browser window about 390px wide, and confirm the new title wraps cleanly.

## How to publish, when Varna has said yes

These steps are written down so they are ready. Do not carry them out in this folder's first build.

1. Create a public repository named `links` under the GitHub account Varnasr.
2. Copy the contents of this folder into the repository (the `index.html` file should sit at the repo root, with `assets/` beside it).
3. In the repo settings, turn on GitHub Pages from the `main` branch, at the root.
4. Visit <https://varnasr.github.io/> and confirm the page loads, then try a couple of links.
5. Only after that looks right, and only after Varna's explicit yes, replace the Instagram bio link with that address. Leave Linktree untouched until she decides what to do with it.

If Open Graph previews look wrong after a first publish, the usual cause is that the absolute image URL in the `<meta property="og:image">` tag does not match the live address.
