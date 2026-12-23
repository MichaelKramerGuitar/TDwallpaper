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

## The TouchDesigner build (TDwallpaper.toe)
`exec(open(project.folder + '/scripts/build_wallpaper.py', encoding='utf-8').read(), globals())` builds or rebuilds
everything in `/project1/wallpaper` (op.Wallpaper) and the window. Shaders: `modules/shaders/`; edit, then re-run.
- **Clock:** the timeline is the chorus (2154 frames, 30 fps, loops). `modules/tick.py` turns time into a beat through the
  beat map; sound, footage and visuals all follow the timeline, so pausing or scrubbing keeps them together.
- **Looks:** dusk, ink, wash, echo (trails that drift outward and take the chord's colour), points (grains of light the
  drums shake loose). Look + Blend toward + Blend; Affect 0 = near-real, .6 = the full look, 1 = the music bends the picture.
- **Tour:** a new look every 8 bars. Keys in the window: 1-5, shift+1-5, Space, T.
- **Export** (button in the window): warm-up, every frame of the chorus rendered in turn, then ffmpeg -> 1080p H.264 + the
  chorus sound in `Exports/` (local only). Picture and sound verified to start on the same frame. After recording, let
  Movie File Out cook ~45 frames before pausing the timeline, or its file stays unfinished.
- **Settings:** `presets/*.json`, Load / Save in the window. `ink_drive` = Michael's find: Ink, Affect .51, Edges .43,
  Calm .46, Bars ahead 3.39 (he likes 3 to 5).
- **Plates:** the strip of clip 12 where number plates sit is median-filtered in the footage itself. Checked in Ink; check
  Dusk and the wide format again before publishing those.
- **Media** in `private/pilot/`: chorus.wav (2:26.0-3:37.8), clip12_clean_hap.mov (clip 12 without the dashboard, stretched to the
  chorus; Hap because MJPEG took ~39 ms a frame to decode), mics.json.

## The Shorts
| Tune | Excerpt (master time) | bpm | Footage | Status |
|---|---|---|---|---|
| Dysphunktional | 2:26.0, one chorus, 72 s | 134 | 12, Brooklyn Bridge, blue hour | posted to YouTube and Instagram, 2026-12-23 |
| Lazy Bird | 0:00.8, melody + first solo chorus, 54 s | 286 | 13, Brooklyn Bridge, night | exported, for Michael to review |
| Strollin' | 8:45.0, closing melody, 59.4 s | 128 | 5, GW Bridge, day | exported, for review |
| Fall | 1:08.1, one chorus, 39 s | 97 | 3, bare trees on the Palisades | exported, for review |
| Down | 2:06.2, one chorus, 90 s | 107 | 11, Brooklyn Bridge, first blue-hour approach | exported, for review |

Standards stay under 60 s (Content ID rule above). Strollin' is 60.0 s long, so the export fades out at 59.4 (`max_seconds`).
Excerpts were picked by Claude from how well the chart fits the recording, not by ear: Michael may swap them.

**Adding a tune:** letter changes in `tools/make_charts.py` -> `tools/beatmap.py` (finds the choruses) -> `tools/slips.py`
(checks the grid 4 bars at a time) -> `beatmaps/<id>.json` -> `tunes.json` (clip, crop centre, vanishing point) ->
`private/tunes/<id>.wav` + `<id>_mics.json`. The Tune menu switches everything.
**Clips** in `private/clips/`: dashboard cropped, a 17 px median over the road area (plates), 1088x1280 H.264, ~1 ms to decode.
Any clip stretches to any excerpt (Movie File In interpolates). When chords pass faster than 1.2 s the centre glides
between colours; the edges keep every chord.
**Raw = master + offset (s):** Lazy Bird 1448.99, Fall 1915.59 (recording 261218_182002); Dysphunktional 56.10,
Strollin' 1251.80, Down 2866.29 (261218_194255). The offsets hold through each tune, so they serve the full videos too.

## Layout
`charts/`, `beatmaps/`, `tools/`, `tests/`; `tdlive/` is a snapshot of td-live's harmony code and palette (edit there,
copy here); `private/` is local only.

## Open
- **Looks are switchable, not chosen yet:** a LOOK control in TouchDesigner (Dusk / Ink / Wash, plus a blend between
  them) so Michael can sample them against the music. He may want a more "affected" look: leave room for more.
- Michael to confirm which mics were Tr1 / Tr2.
- Michael to review the four Shorts and their clicks, and to say what he hears as home in Fall (written as E for now).
- Next, full tunes: all 14 clips slowed as in the pilot make about 18 min; or join the bridge clips into one long drive (Michael's idea: a video loop of all the crossings), then Fall. More looks: fluid (from td-live's Harmony Galaxy).
- Shorts over 1 min with a Content ID claim are blocked.

## Log
- **2026-12-22 - session 1.** Repo, Dysphunktional chart, beat map, mic signals aligned, look study over clip 12. Michael checked the
  click ("right on") and confirmed the scales.
- **2026-12-22 - session 1b.** First TouchDesigner build: five looks, edges from the real mics, control window.
- **2026-12-22 - session 1c.** Michael found Ink with 3-5 bars ahead: "the music washing over me as I'm driving". Export and
  saved settings; first export of the pilot chorus.
- **2026-12-23 - session 2.** Dysphunktional posted. Michael: personal, unpaid posts, so the Non-Commercial licence stays.
  Four more Shorts (Lazy Bird, Strollin', Fall, Down): charts, beat maps, clips, Tune menu, exports.
  Next: the full-length videos.
