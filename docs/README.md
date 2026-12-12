# AIG Timetable — PWA version

This folder is the installable (PWA) version of the timetable. It works offline once opened.

## Put it online (HTTPS is required for installing)
Easiest: Netlify Drop
1. Go to https://app.netlify.com/drop
2. Drag this whole folder onto the page.
3. Open the link Netlify gives you.

Or GitHub Pages: push the repository, then turn on
Settings → Pages → Deploy from branch → main → /docs.

## Install
- Chrome / Edge (Windows, Android): click "Install app" on the page, or the install icon in the address bar.
- iPhone / iPad: open in Safari → Share → "Add to Home Screen".

## Update
Edit timetable.html, run `python build_pwa.py`, then commit and push (or upload this folder again).
Installed copies pick up the new version the next time they open while online.
