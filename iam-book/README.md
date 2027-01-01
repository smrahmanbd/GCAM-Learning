# Follow One Car

**Integrated assessment models, from the souq to the tower.** A short, visual graduate book on GCAM, its companion models and MESSAGEix.

- **Web book:** https://smrahmanbd.github.io/GCAM-Learning/iam-book/ (or open `index.html`)
- **Print edition:** [`follow-one-car.pdf`](follow-one-car.pdf), 121 pages including the cover

## What is inside

- 21 chapters in five parts, one chapter for every companion model: principles, GCAM core, GCAM companion models, MESSAGEix and its family, choosing and using
- 21 small interactive models and exercises
- A memory walk: 49 pictures for the core facts of 13 models, with a trainer that brings back the ones you miss
- A picture book (`pictures.html`) with almost no words, a recognition test after Standing, Conezio and Haber (1970), and `follow-one-car-pictures.pdf` for class
- An optional web page on neuro-linguistic programming (NLP), kept apart from the core book because it is not well tested
- 73 quiz questions, a project brief, an equation sheet, a glossary and references

One story runs through the book: Noura and Faisal choose a car. GCAM is taught as a souq, where many buyers settle prices. MESSAGEix is taught as a tower, where one planner looks for the cheapest plan. Five questions on the fingers of one hand help readers test any claim.

## Status

Stage 1, the core book, is complete. The optional deep dives for researchers (general methods, road transport, water resources, environment) are named in the chapters and are still to be written.

## Editing

Text is in `content/`, diagrams in `figs.py`, pictures in `assets/img/` (sketchnotes drawn in code: `sketch/pen.py` is the pen, `icons.py` the symbols, `mem.py` and `wide.py` the pictures), interactives in `assets/js/book.js`. Then run:

```
pip install markdown pypdf playwright
python3 build.py          # web pages
python3 build.py --slides # picture slides
python3 build.py --pdf    # web pages and PDF (uses Google Chrome)
```

## Notes

Worked examples and interactives use invented or rounded numbers for teaching. They are not forecasts. Full GCAM and MESSAGEix were not run for this book. Model facts follow the published documentation (GCAM core: version 9.1); check the current documentation before research use.

The Overpass typeface is included under the SIL Open Font License (`assets/fonts/OFL-LICENSE.txt`), and so is Patrick Hand (`assets/fonts/PATRICK-HAND-LICENSE.txt`); the lettering fonts in `sketch/fonts/` carry their own licences. This folder is self-contained inside [GCAM-Learning](https://github.com/smrahmanbd/GCAM-Learning). See also [MESSAGEix-Learning](https://github.com/smrahmanbd/MESSAGEix-Learning).
