# prioritizing-grid

A lightweight local Python app for pairwise ranking of items using a flashcard-style GUI.

## What it does

- Loads items from `items.txt`
- Presents two items at a time
- Records the preferred item, ties, skips, and undo actions
- Saves progress automatically to `ranking_progress.json`
- Shows final ranking results with wins, losses, ties, skips, and score
- Supports a custom comparison prompt from `question.txt`

## Files

- `pairwise_ranker.py` — main Tkinter app script
- `items.txt` — list your items here, one per line
- `question.txt` — optional prompt for each comparison
- `ranking_progress.json` — saved session state (generated automatically)

## Usage

1. Open `items.txt` and add at least 2 unique items, one per line.
2. Optionally edit `question.txt` to set a custom comparison prompt.
3. Run:

```bash
python3 pairwise_ranker.py
```

4. Use the UI or keyboard shortcuts:
   - Left arrow = choose left item
   - Right arrow = choose right item
   - `T` = tie
   - `S` = skip
   - `Ctrl+Z` = undo

## Notes

- Blank lines and duplicate entries in `items.txt` are ignored.
- If `items.txt` is missing or invalid, the app falls back to a small sample list.
- Use `Restart` inside the app to clear saved progress and start over.

## Git ignore

Add files like `.venv/`, `__pycache__/`, `*.pyc`, and `ranking_progress.json` to `.gitignore` so local session state and virtual environments are not tracked.
