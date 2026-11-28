#!/usr/bin/env python3
"""Navigation for the "extra" series (notes on outside videos, split into pages).

For every series below it fills:
  - index.html             <!-- <MARKER>:START --> ... <!-- <MARKER>:END -->   (the hub table)
  - <prefix>NN.html        <!-- PARTNAV:START --> ... <!-- PARTNAV:END -->
                           <!-- PAGER:START --> ... <!-- PAGER:END -->

Called from sync_nav.py. A page counts as ready when its file exists. To publish only
some pages, pass --extra-ready once per series, e.g.  --extra-ready asp-:1,2,3
(a spec without "prefix:" applies to every series).
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YT = "https://www.youtube.com/watch?v="

# A page's segments: (video id, start second, end second, short label or None, video title or None).
# A single unlabelled segment shows as a time range of one long video; labelled ones as V1 · V2 links.
KRISH = "JxgmHe2NyeY"
ASP = [  # (video id, title, length in seconds), in playlist order
    ("iCwMQJnKk2c", "Audio Signal Processing for Machine Learning", 577),
    ("bnHHVo3j124", "Sound and Waveforms", 1613),
    ("Jkoysm1fHUw", "Intensity, Loudness, and Timbre", 2233),
    ("daB9naGBVv4", "Understanding Audio Signals for Machine Learning", 1516),
    ("ZZ9u1vUtcIA", "Types of Audio Features for Machine Learning", 1361),
    ("8A-W1xk7qs8", "How to Extract Audio Features", 1338),
    ("SRrQ_v-OOSg", "Understanding Time Domain Audio Features", 1181),
    ("rlypsap6Wow", "Extracting the amplitude envelope feature from scratch in Python", 2019),
    ("EycaSbIRx-0", "How to Extract Root-Mean Square Energy and Zero-Crossing Rate from Audio", 1935),
    ("XQ45IgG6rJ4", "Demystifying the Fourier Transform: The Intuition", 2237),
    ("DgF4m0AWCgA", "Complex Numbers for Audio Signal Processing", 1540),
    ("KxRmbtJWUzI", "Defining the Fourier Transform with Complex Numbers", 2671),
    ("ZUi_jdOyxIQ", "Discrete Fourier Transform Explained Easily", 1546),
    ("R-5uxKTRjzM", "How to Extract the Fourier Transform with Python", 1704),
    ("-Yxj3yfvY-4", "Short-Time Fourier Transform Explained Easily", 2086),
    ("3gzI4Z2OFgY", "How to Extract Spectrograms from Audio with Python", 1405),
    ("9GHCiiDLHQ4", "Mel Spectrograms Explained Easily", 1831),
    ("TdnVE5m3o_0", "Extracting Mel Spectrograms with Python", 779),
    ("4_SH2nfbQZ8", "Mel-Frequency Cepstral Coefficients Explained Easily", 3462),
    ("WJI-17MNpdE", "Extracting Mel-Frequency Cepstral Coefficients with Python", 652),
    ("3-bjAoAxQ9o", "Frequency-Domain Audio Features", 1011),
    ("8UJ8ZDR7yUs", "Implementing Band Energy Ratio in Python from Scratch", 1699),
    ("j6NTatoi928", "Extracting Spectral Centroid and Bandwidth with Python and Librosa", 1005),
]


def vids(first: int, last: int) -> list[tuple]:
    """Videos first..last (1-based, inclusive) of the audio playlist as page segments."""
    return [(v, 0, n, f"V{i}", t) for i, (v, t, n) in enumerate(ASP, 1) if first <= i <= last]


SERIES = [
    {
        "prefix": "krish-ml-", "title": "Complete Machine Learning in 6 Hours", "label": "ML in 6 hours",
        "anchor": "extra", "marker": "EXTRA-MAP",
        "pages": [
            (1, "Introduction, regression vs classification, linear regression", [(KRISH, 0, 4034, None, None)]),
            (2, "Ridge, Lasso and logistic regression", [(KRISH, 4034, 8032, None, None)]),
            (3, "Practical: linear, ridge and lasso regression", [(KRISH, 8032, 10461, None, None)]),
            (4, "Naive Bayes and KNN", [(KRISH, 10461, 12227, None, None)]),
            (5, "Decision trees", [(KRISH, 12227, 14954, None, None)]),
            (6, "Ensembles: bagging, random forest, AdaBoost", [(KRISH, 14954, 17250, None, None)]),
            (7, "Clustering: K-means, hierarchical, silhouette, DBSCAN", [(KRISH, 17250, 20151, None, None)]),
            (8, "Bias–variance, XGBoost and SVM", [(KRISH, 20151, 23872, None, None)]),
        ],
    },
    {
        "prefix": "asp-", "title": "Audio Signal Processing for Machine Learning", "label": "Audio for ML",
        "anchor": "audio", "marker": "AUDIO-MAP",
        "cheat": ("asp-cheatsheet.html", "Cheat sheet: the whole course on one page", "The whole course on one page"),
        "pages": [
            (1, "Sound, waveforms, intensity, loudness and timbre", vids(1, 3)),
            (2, "Digital audio, and the audio features ML uses", vids(4, 6)),
            (3, "Time-domain features: amplitude envelope, RMS energy, zero-crossing rate", vids(7, 9)),
            (4, "The Fourier transform: intuition and complex numbers", vids(10, 12)),
            (5, "The discrete Fourier transform, in theory and in Python", vids(13, 14)),
            (6, "Short-time Fourier transform and spectrograms", vids(15, 16)),
            (7, "Mel spectrograms", vids(17, 18)),
            (8, "Mel-frequency cepstral coefficients (MFCCs)", vids(19, 20)),
            (9, "Frequency-domain features: band energy ratio, spectral centroid, bandwidth", vids(21, 23)),
        ],
    },
]


def hms(s: int) -> str:
    h, m, sec = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def replace_region(text: str, name: str, content: str) -> str:
    pat = re.compile(rf"(<!-- {name}:START -->)(.*?)(<!-- {name}:END -->)", re.S)
    return pat.sub(lambda m: m.group(1) + content + m.group(3), text) if pat.search(text) else text


def write_if_changed(path: Path, text: str) -> None:
    if path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


class Series:
    def __init__(self, cfg: dict, only: set[int] | None):
        self.cheat = None  # optional (file, hub title, pager blurb) of a one-page summary, linked after the last part
        self.__dict__.update(cfg)
        self.only = only
        self.last = len(self.pages)
        self.by_n = {p[0]: p for p in self.pages}

    def fname(self, n: int) -> str:
        return f"{self.prefix}{n:02d}.html"

    def ready(self, n: int) -> bool:
        if self.only is not None and n not in self.only:
            return False
        return (ROOT / self.fname(n)).exists()

    def video_cell(self, segs: list[tuple]) -> str:
        if len(segs) == 1 and segs[0][3] is None:
            v, a, b, _, _ = segs[0]
            return f'<a href="{YT}{v}&amp;t={a}s" target="_blank" rel="noopener">{hms(a)}–{hms(b)}</a>'
        links = " · ".join(f'<a href="{YT}{v}" target="_blank" rel="noopener" title="{html.escape(t or "")}">{lab}</a>' for v, a, b, lab, t in segs)
        mins = round(sum(b - a for _, a, b, _, _ in segs) / 60)
        return f'{links}<span class="sub">{mins} min</span>'

    def hub_map(self) -> str:
        rows = []
        for n, title, segs in self.pages:
            t = html.escape(title)
            cell = f'<a href="{self.fname(n)}">{t}</a>' if self.ready(n) else t
            chip = '<span class="chip ready">Ready</span>' if self.ready(n) else '<span class="chip planned">Coming</span>'
            rows.append(f"<tr><td>{n:02d}</td><td>{cell}</td><td>{self.video_cell(segs)}</td><td>{chip}</td></tr>")
        if self.cheat_ready():
            f, title, _ = self.cheat
            first, last = self.pages[0][2][0][3] or "", self.pages[-1][2][-1][3] or ""
            span = f"{first}–{last}" if first and last else ""
            rows.append(f'<tr><td>All</td><td><a href="{f}">{html.escape(title)}</a></td><td>{span}</td><td><span class="chip ready">Ready</span></td></tr>')
        return "\n" + "\n".join(rows) + "\n"

    def cheat_ready(self) -> bool:
        return bool(self.cheat) and (ROOT / self.cheat[0]).exists()

    def neighbours(self, n: int):
        prev = next((m for m in range(n - 1, 0, -1) if self.ready(m)), None)
        nxt = next((m for m in range(n + 1, self.last + 1) if self.ready(m)), None)
        return prev, nxt

    def partnav(self, n: int) -> str:
        prev, nxt = self.neighbours(n)
        bits = [f'<a href="index.html#{self.anchor}">All notes</a>', '<span class="sep">/</span>', f"<span>{html.escape(self.label)} · Part {n} of {self.last}</span>"]
        if prev:
            bits += ['<span class="sep">·</span>', f'<a href="{self.fname(prev)}">← Part {prev}</a>']
        if nxt:
            bits += ['<span class="sep">·</span>', f'<a href="{self.fname(nxt)}">Part {nxt} →</a>']
        if self.cheat_ready():
            bits += ['<span class="sep">·</span>', f'<a href="{self.cheat[0]}">Cheat sheet</a>']
        return '<nav class="partnav" aria-label="Parts">' + "".join(bits) + "</nav>"

    def pager(self, n: int) -> str:
        prev, nxt = self.neighbours(n)
        home = f"index.html#{self.anchor}"
        out = ['<nav class="pager" aria-label="Previous and next part">']
        if prev:
            out.append(f'<a href="{self.fname(prev)}"><span class="dir">← Part {prev}</span><span class="nm">{html.escape(self.by_n[prev][1])}</span></a>')
        else:
            out.append(f'<a href="{home}"><span class="dir">← All notes</span><span class="nm">{html.escape(self.title)}</span></a>')
        if nxt:
            out.append(f'<a class="next" href="{self.fname(nxt)}"><span class="dir">Part {nxt} →</span><span class="nm">{html.escape(self.by_n[nxt][1])}</span></a>')
        elif n < self.last:
            out.append(f'<a class="next" href="{home}"><span class="dir">Part {n + 1} · coming</span><span class="nm">{html.escape(self.by_n[n + 1][1])}</span></a>')
        elif self.cheat_ready():
            out.append(f'<a class="next" href="{self.cheat[0]}"><span class="dir">Cheat sheet →</span><span class="nm">{html.escape(self.cheat[2])}</span></a>')
        else:
            out.append(f'<a class="next" href="{home}"><span class="dir">Finished →</span><span class="nm">Back to all notes</span></a>')
        out.append("</nav>")
        return "".join(out)


def parse_only(argv: list[str]) -> dict[str, set[int]]:
    """--extra-ready asp-:1,2  ->  {"asp-": {1, 2}};  --extra-ready 1,2  ->  {"*": {1, 2}}."""
    only: dict[str, set[int]] = {}
    for i, a in enumerate(argv):
        if a == "--extra-ready" and i + 1 < len(argv):
            spec = argv[i + 1]
            key, _, nums = spec.rpartition(":")
            only[key or "*"] = {int(x) for x in nums.split(",") if x.strip()}
    return only


def run(argv: list[str]) -> None:
    only = parse_only(argv)
    idx = ROOT / "index.html"
    hub = idx.read_text(encoding="utf-8") if idx.exists() else None
    for cfg in SERIES:
        s = Series(cfg, only.get(cfg["prefix"], only.get("*")))
        if hub is not None:
            hub = replace_region(hub, s.marker, s.hub_map())
        done = []
        for n, *_ in s.pages:
            f = ROOT / s.fname(n)
            if not f.exists() or (s.only is not None and n not in s.only):
                continue
            t = f.read_text(encoding="utf-8")
            write_if_changed(f, replace_region(replace_region(t, "PARTNAV", s.partnav(n)), "PAGER", s.pager(n)))
            done.append(n)
        print(f"ready {s.prefix}* pages:", done)
    if hub is not None:
        write_if_changed(idx, hub)


if __name__ == "__main__":
    run(sys.argv[1:])
