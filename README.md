# Machine Learning Techniques: lecture notes

Notes for the IIT Madras BS course **Machine Learning Techniques** (Prof. Arun Rajkumar), covering all 74 lectures of the [YouTube playlist](https://www.youtube.com/playlist?list=PLZ2ps__7DhBbA_e6_G3FI-BA1f7lCINUu), grouped into 18 parts. Each part has diagrams, the maths written out, timestamp links into the videos, and self-test questions.

Written from the lecture transcripts. Not an official IIT Madras resource.

## Structure

| Path | What it is |
| --- | --- |
| `index.html` | Hub page with the course map |
| `part-01.html` … `part-18.html` | One page per part |
| `krish-ml-01.html` … `krish-ml-08.html` | Extra: notes on Krish Naik's *Complete Machine Learning in 6 Hours* video |
| `asp-01.html` … `asp-09.html` | Extra: notes on Valerio Velardo's *Audio Signal Processing for Machine Learning* course (23 videos) |
| `asp-cheatsheet.html` | Extra: one-page cheat sheet for that course (formulas, numbers, shapes, traps, quick quiz) |
| `notes.css`, `notes.js` | Styles and behaviour shared by every page |
| `theme.js` | Light/dark theme switch (button in the top-right corner; remembers your choice) |
| `scripts/sync_nav.py` | Regenerates the course map and prev/next links |
| `scripts/sync_extra.py` | The same for the extra series (called by `sync_nav.py`) |
| `scripts/check_page.py` | Sanity-checks a page (tags, scripts, ids, colours, MathJax, timestamps) |

It is a plain static site: no build step, no dependencies. Maths is rendered by MathJax from a CDN.

## View locally

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Deploy on Vercel

Import the repository, choose the **Other** framework preset, and leave the build command and output directory empty. Vercel serves the files from the repository root.

## Adding or editing a part

After adding a `part-XX.html` file, run:

```bash
python3 scripts/sync_nav.py
```

It marks the part as ready on the hub and updates the previous/next links on every page.
