# Still checker (a fresh agent that did not plan or build)
Inputs: only `episodes/<id>/plan/` and the stills with their contact sheets. No build notes, no code.
For every shot, for every micro-beat row, write `PASS` or `FAIL` plus one line of evidence seen in the still.
Also check: the asked-for asset is on screen (interior, not exterior); expression matches the row; props are in the right hand;
nothing pops; faces and text are legible at quarter size. No visible evidence means FAIL. Never skip a row.
Write `docs/reviews/stills_<id>.md`, ending with the count of PASS and FAIL.
