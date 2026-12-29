# Reference frames

The four `ref_*.png` files are the frames used for scoring: captain, hangar, flight and explosion. The captain, hangar and flight originals contained JPEG data despite their `.png` names; they were converted to PNG here without changing their pixels.

These are the old reference grabs. The owner pointed out that the captain grab is low quality, so its softness is not part of PulpSnip's style. Don't add blur to imitate it.

- `initial/`: frames used by the first scoring script, `scripts/score_iter.py`.
- `comparisons/`: v2 best (iteration 7), v2 highest judge score (iteration 5), and v3 best (iteration 6).
- `scores/`: saved scorecards.
- `shot_list.md` and `shot_list.json`: breakdown of the full Short.

Source videos are not stored here. `scripts/analyze_ref.py` expects one at `reference/RmxkjitYDWY_hd.mp4` when run through the wrapper.
