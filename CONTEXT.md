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
  drums shake loose), veil (see Fall). Look + Blend toward + Blend; Affect 0 = near-real, .6 = the full look, 1 = the music bends the picture.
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

## The Shorts (excerpts chosen by Michael, 2026-12-23)
| Tune | Excerpt (master time) | Footage | Status |
|---|---|---|---|
| Dysphunktional | 2:26.0, one chorus, 72 s | 12, Brooklyn Bridge, blue hour | posted to YouTube and Instagram, 2026-12-23 |
| Lazy Bird | 2:01.7, from a bridge through two choruses of blowing to the end of the next bridge, 59.4 s | 13, Brooklyn Bridge, night | exported |
| Strollin' | 2:59.8, one chorus, 58 s | 5, GW Bridge, day | exported |
| Fall | 7:27.2, last 2 bars of Jimmy's drum solo, the melody out, last 2 bars x 8, 82 s | 3, bare trees, Palisades | exported; over 60 s, so check for a claim as a private upload first |
| Down | 7:25.5, letter C bar 9, D, next chorus's A, with Alan Ferber, 53 s | 7, Harlem River Parkway (Michael's request) | exported |

Shorts over 60 s with an active Content ID claim are blocked: a risk for standards only.

## Full tunes
**Dysphunktional (full)**, 16:9, 0:00-10:57. Form as played: eight choruses, letter C's four chords for 32 bars (9:39-10:36), the
opening bars again, a long E minor (10:48). The drive runs once, in order, 13 clips with 2 s crossfades (clip 8, stuck in
traffic with the windscreen pillar in shot, is left out), at about natural speed.
**Arc** (Claude's proposal): Ink; during the two quieter choruses (6:02-8:27) the real dusk comes through; Ink again for the melody out;
Points and more Affect build over the letter C vamp; dusk and a fade on the last E minor.

**Status: approved by Michael, 2026-12-23 ("I wouldn't change a SINGLE THING"). Don't re-render or alter it.** Export:
`Dysphunktional_full_ink_wide_20261223_153359.mp4`. His form notes: melody, many choruses of guitar until about 6:00, Eric Wheeler's bass
solo, the melody out at 8:27, the F minor section as a vamp to the end, a ritard, and a coda of the first four bars (he calls it out
on the recording). What it does to him: "slow down and get pulled in".

**Fall (full)**, 16:9, 0:01-8:51. The melody opens rubato (0:01-1:08, followed chord by chord with `tools/rubato.py`: both opening
phrases broaden in the same way), eight choruses in time, two of drums (Jimmy Macbride, 6:20-7:32), the melody out, the last two bars x 8.
Made for how he hears it: colour, melody, phrases, textures. Colours melt over seconds (`linger`), the calm centre breathes with every
four-bar phrase (`breathe`), new look **Veil** (ink lines stay in the air in the colour of the chord they were drawn in, drift and
fade). Only the Palisades trees (clips 04, 01, 02, 03: the densest last), at about half speed. Points for the drums; the vamp's hits (1 and
the and of 2) strike harder each time (`hits`). `ends`: the road ahead holds the last chord instead of wrapping round.

## How a piece is described
- `beatmaps/<id>.json`: every beat in master time, plus `segments`: a walk through the chart's form, `[first beat, beats]` or
  `{"hold": bar, "beats": n}`. So excerpts can start anywhere, and vamps, endings and repeats are exact.
- `tunes.json`: title, `drive` (clip ids in order), `crossfade`, `max_seconds`, `fade_out`, `arc` ([beat, {setting: value}]; pin a
  setting at 0 and again just before it moves, or it creeps).
- `clips.json`: per clip, how much height is kept (dashboard), crop centre, vanishing point, aspect.
- `private/clips/reel.mp4` + `reel.json`: all clips in one file (19,454 frames), read by two players that crossfade.
- **Adding a tune:** `tools/make_charts.py` -> `tools/beatmap.py` -> `tools/slips.py` -> `beatmaps/<id>.json` -> `tunes.json` ->
  `tools/cut_media.py` (sound + mic signals; raw offsets are in the beat maps).
- Fast chords (median under 1.2 s): the centre glides between colours; the edges keep every chord.
- Writing big files to the computer through the sandbox is slow (~10 MB/s): let TouchDesigner start ffmpeg on Windows instead.

## Layout
`charts/`, `beatmaps/`, `tools/`, `tests/`; `tdlive/` is a snapshot of td-live's harmony code and palette (edit there,
copy here); `private/` is local only.

## Open
- **Looks are switchable, not chosen yet:** a LOOK control in TouchDesigner (Dusk / Ink / Wash, plus a blend between
  them) so Michael can sample them against the music. He may want a more "affected" look: leave room for more.
- Michael to confirm which mics were Tr1 / Tr2.
- Michael to review the full Fall.
- Next: the other full tunes. The drive is 10.8 min at natural speed.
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
- **2026-12-23 - session 2b.** Michael chose the excerpts for the four Shorts (his times matched the beat maps within half a
  second) and Harlem River Parkway for Down. Fall: home E, but he thinks of it in colour, melody, phrases and textures. All drive
  footage prepared as one reel; first full film (Dysphunktional, widescreen) with crossfades and an arc.
- **2026-12-23 - session 2c.** Michael heard radio-like static under every export. The exports were clean (sample-aligned with the
  masters, difference -56 to -62 dB: AAC only). Cause found: TouchDesigner paused with Audio Device Out still active, holding the last
  1/30 s of sound. The speakers are now on only while the tune plays live (`export.speakers()`). `python` check: compare an export
  with its master before blaming a render.
- **2026-12-23 - session 3.** Full Dysphunktional approved. Full Fall built: rubato map, Veil, lingering colour, breathing phrases, hits.
