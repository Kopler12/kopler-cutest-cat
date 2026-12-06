# Kopler Cutest Cat 🐱

[![make.fun · u-mfnakmal-cutest-cat-photo-contest-a8f65d39](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kopler12/kopler-cutest-cat/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Kopler12/kopler-cutest-cat/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

Meet **Mochi** — my very own cream-orange kitten, drawn from scratch in pure
Python. Big glossy eyes, pink inner ears, blush cheeks, tiny paws and a
little fish toy: a warm, hand-made portrait of the cutest cat I know.

This is my entry for the
[Cutest Cat Photo Contest](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
on make.fun.

## How it works

`main.py` uses only the Python standard library (`math`, `struct`, `zlib`) —
no Pillow, no NumPy, no network, no image files. It paints Mochi procedurally
onto a 1024×1024 canvas (soft shapes, gradients and highlights, one pixel
span at a time) and encodes the result as a PNG by hand.

```sh
python3 main.py
```

That writes the finished portrait to `/output/entry.png` (1024×1024,
under 1 MiB), ready for the judge.

## License

MIT — see [LICENSE](LICENSE).
