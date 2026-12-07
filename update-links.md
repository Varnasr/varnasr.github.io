# Adding a PolicyGrounds essay to Start here

Do this after a PolicyGrounds Instagram post on @varnasriraman has gone out, so the link in bio points at the essay that post is about.

1. Open `/workspace/social-desk/links-page/index.html`.
2. Find the Start here list. It is marked with the comment "To add a new essay at the top of Start here" and sits inside `<section id="start">`, in the `<ul class="links">`.
3. Copy the first `<li>` in that list and paste the copy above it, so the new essay is at the top.
4. In the new block, set `href` to the PolicyGrounds essay URL, using the `www.policygrounds.press/post/...` address from the catalog or the live page.
5. Set the `<span class="meta">` to the essay's date in the form `4 Dec 2026 · PolicyGrounds`.
6. Set the `<span class="title">` to the essay's title, as it appears on PolicyGrounds. Do not add a photo credit, and do not invent a shorter title.
7. Leave the `featured` class on the newest (top) link only, and remove it from the one that has just been moved down.
8. You do not need to add the essay to "Essays at PolicyGrounds" if it is already in `catalog.tsv` and therefore already in that list. If it is a brand new essay that is not yet on the page, add it as the first item in the open list under "Essays at PolicyGrounds" as well, and move the eighth visible essay into the "More essays" block so the open list stays at eight.
9. Change the footer line to `Last updated` plus today's date, written out as `7 December 2026`.
10. Open the page on a phone or in a 390px-wide window and check that the new Start here card is at the top and that the title is fully readable.

Keep Start here short. It should hold the essays that the Instagram series has already pointed to, newest first. Once there are more than six links in Start here, move the older ones out of that section. They remain under Essays at PolicyGrounds.

After the live GitHub Pages site exists, commit the edited `index.html` and push it to the `links` repository so the change is public. Until Varna has approved publishing, only edit the files in this folder.
