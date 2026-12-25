# Duo Goals

A shared weekly goals list for two friends, with pixel-art gym animals that lift a weight each time a goal is ticked.

Live app: https://claude.ai/artifact/4c4uDpq5cnrb6wiz17zfSW (hosted as a Claude artifact; goals sync through the artifact's built-in database).

## What it does
- Two lists side by side, one per person. Each person edits only their own goals and sees the other's.
- Repeat goals: end a goal with `x5` (e.g. `Gym x5`) to get 5 tally boxes.
- Up to 3 starred priorities per week.
- Each person picks a lifter (bear, ape or cat). It does a rep per ticked goal, grows every 25% of the week, and sets a PR when the week is done.
- First to finish a week with at least 4 goals wins a trophy.
- Can be installed from Claude as a Mac app that floats the two lifters in the top-right corner; click one to open the lists.

## Files
- `app/index.html`: the whole app (HTML, CSS, JavaScript).
- `app/sprites/`: sprite sheets for the three animals.
- `app/fonts/`: Press Start 2P pixel font (SIL Open Font License).
- `art/make_sprites.py`: draws the sprite sheets (Python + Pillow). Run with `uv run --with pillow python art/make_sprites.py bear`.
- `art/previews/`: animated GIF previews of each animal.
- `Duo Goals - setup for Anders.md`: setup guide for the second user.

## Notes
The page relies on the Claude artifact runtime (`claude.use('db')`, `claude.use('desktop')`, `claude.use('user')`), so opening `index.html` straight from disk shows the layout but won't save or sync.
