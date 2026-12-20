# World's Worst Guard Dog: The Snack Heist

A wordless comedy cartoon drawn entirely in code. A huge, dopey guard
dog beams at the viewer and gives a thumbs-up while holding its other
paw out as a step, so a tiny raccoon can stand on it and raid the
cookie jar on the kitchen counter — loot sack bulging, cheeks stuffed,
lid flying. No words, captions or lettering anywhere; the gag is all
faces, poses and staging.

## Run

```sh
python3 main.py
```

Writes a 1024×1024 PNG to `/output/entry.png` (override the directory
with `MAKEFUN_OUTPUT_DIR`). Python 3 standard library only — the scene
is rasterised by hand at 2× and box-downsampled for anti-aliasing, so
the output is deterministic and byte-identical on every run.

## License

MIT — see [LICENSE](LICENSE).
