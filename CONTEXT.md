# Wallpaper - context

Read this first when resuming; add a dated entry to the log at the end of each session.

## What it is
12 tunes, 131 min, recorded live at Andrew Zolty's (BREAKFAST) holiday party: Michael Kramer (guitar), Jimmy Macbride
(drums), Eric Wheeler (bass), and Alan Ferber (trombone) on Invitation, Down, Ask Me Now, Speak Low.
Goals: 3-5 Shorts first, then a full video per tune in a YouTube playlist.

## Concept
**Calm centre, live edges.** Wallpaper = music at the edge of attention = peripheral vision = the view from a car.
If it gets stale, inject something more confrontational.

**The road ahead is the form ahead** (Claude's proposal, in the look study): time runs outward from the vanishing
point. A chord first shows small down the road and reaches the edge of the frame as it sounds, in its root's colour.
- Left edge: guitar / bass mic (Tr1), long swaying strands. Right edge: drum mic (Tr2), struck dashes.
- 9:16: footage full frame. 16:9: footage in the centre, the music on both sides.
- Dashboard always cropped out. Footage always treated, never raw. Other cars' plates: blur before publishing.

## Material
- **Footage** (local): 14 clips, 11.6 min, portrait 4K, ~30 fps. Best bridges: 11, 12 (Brooklyn, blue hour, same
  yellow taxi), 13 (Brooklyn, night), 5 (GW, day).
- **Raw audio** (local): Zoom H4essential. Tr1 = Oktava 1, guitar / bass side; Tr2 = Oktava 2, drums; TrMic = the
  built-in centre pair; TrLR = mix. (Michael remembered Tr1/Tr2 as the built-ins; the file naming and the extra
  cymbal energy on Tr2 say Oktavas. Michael to confirm.)
- **Changes to use:** On A Misty Night, Speak Low, Ask Me Now: bottom changes. Strollin': top changes.
- **Leadsheets** stay local.

## Pilot: Dysphunktional, one chorus, 2:26.0-3:37.8 of the master
- `charts/dysphunktional.yaml`: home F minor (Michael: "the key that has the most gravity"). His path: E minor, A major,
  F major, Db melodic minor (= C altered), F minor. All scales confirmed by Michael.
- `beatmaps/dysphunktional.json`: 160 beats, mean 133.7 bpm. The chart's harmony matches the recording best at 2:26.0
  and again every 160 beats. The chorus wanders up to 0.23 s from a steady click, so use the map, not a tempo.
- `tools/look.py`: look study (dusk / ink / wash). `tools/click_check.py`: click over the excerpt.
- 2:26.00 on the master = 202.10 s into raw recording 261218_194255.

## Layout
`charts/`, `beatmaps/`, `tools/`, `tests/`; `tdlive/` is a snapshot of td-live's harmony code and palette (edit there,
copy here); `private/` is local only.

## Open
- **Looks are switchable, not chosen yet:** a LOOK control in TouchDesigner (Dusk / Ink / Wash, plus a blend between
  them) so Michael can sample them against the music. He may want a more "affected" look: leave room for more.
- Michael to confirm which mics were Tr1 / Tr2.
- Then: TouchDesigner build (TDwallpaper.toe): beat-map clock, footage player, edge shader (port of look.py), export.
- TouchDesigner licence question to Derivative; Shorts over 1 min with a Content ID claim are blocked.

## Log
- **2026-12-22 - session 1.** Repo, Dysphunktional chart, beat map, mic signals aligned, look study over clip 12. Michael checked the
  click ("right on") and confirmed the scales.
