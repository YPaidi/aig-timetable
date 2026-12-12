# AIG Timetable

Weekly class timetable for the AIG programme (Semester 1 and Semester 2, 2026/2027) and the
UM academic calendar for bachelor degree students, as a single HTML page and an installable app (PWA).

## Files

| File | What it is |
|---|---|
| `timetable.html` | The source page. Open it straight in a browser. The timetable data is stored inside it. |
| `build_pwa.py` | Builds the installable app version from `timetable.html` into `docs/` (needs Python and Pillow). |
| `docs/` | The app version. GitHub Pages hosts this folder. |

## Updating the timetable

1. Edit `timetable.html`.
2. Run `python build_pwa.py`.
3. Commit and push. GitHub Pages updates the app within a few minutes, and installed copies pick
   up the new version the next time they open while online.

## Hosting

Settings → Pages → Build and deployment → Deploy from a branch → `main`, folder `/docs`.
