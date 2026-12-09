# AstroBrowse

A photo gallery for showing my astrophotography online.

## Adding photos

1. Copy the full-resolution JPGs into the `originals/` folder.
   This folder is never uploaded; it stays on this computer only.
2. Run:

   ```
   python build.py
   ```

   This makes a smaller copy of each new photo in `photos/`
   and adds it to `photos.json`. Photos already in the gallery are skipped.
3. Optional: open `photos.json` and change the `title` or add a `description`.
4. Commit and push the changes. The site updates within a minute or two.

## Changing the image size

The photos already carry my own watermark, so `build.py` adds none.
To change the size (or add an extra watermark), edit the settings at the top
of `build.py`, then run `python build.py --rebuild`.

## Removing a photo

Delete its entry from `photos.json` and its file from both `photos/` and
`photos/thumbs/`, then commit and push.

## Previewing locally

```
python -m http.server
```

Then open http://localhost:8000.

## About copy protection

The site blocks right-click, dragging, Save/Print shortcuts and printing, and
shows images as backgrounds rather than normal image files. It only ever serves
reduced-size copies (carrying my own watermark) with metadata removed. No website can stop
someone taking a screenshot; the watermark and the reduced size are what make
such a copy unsuitable for printing or reuse.
