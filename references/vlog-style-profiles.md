# Vlog Style Profiles (9 Measured Direction Packs)

Direction-only pacing, typography, motion-graphic density, SFX, and loudness profiles distilled from 11 measured 75-second YouTube samples (see `presets/vlog_style_profiles.json` for machine-readable fields). Use these profiles to pick pacing and visual grammar before authoring `timeline.json`, `scene_spec.json`, or a `STUDIO` HTML render.

## Prompt Invocation Syntax

Single profile (JSON field in a treatment, `timeline.json`, or `scene_spec.json` metadata):

```json
{ "style_profile": "jerome-variety" }
```

Inline prompt shorthand (same meaning):

```text
style: jerome-variety
```

Two-profile blend (first profile sets pacing, cut rhythm, SFX weight, and loudness character; second profile supplies typography, motion-graphic language, and layer styling):

```json
{ "style_profile": ["jerome-variety", "ali-minimalist"] }
```

Inline blend shorthand:

```text
jerome-variety + ali-minimalist
```

Blend rules:
- Always name the pacing profile first: `pacing-profile + graphic-profile`.
- Never blend more than two profiles. If a third is needed, pick the closest pacing profile and borrow one graphic motif only.
- Common blends: `jerome-variety + gawx-kinetic` (comedy energy with kinetic type), `ryan-story-hud + leo-travel-card` (HUD + travel cards), `ali-minimalist + ryan-story-hud` (long calm takes with a light HUD), `agung-cinematic + johnny-editorial` (slow scenery with map annotations), `ria-cozy-doodle + leo-travel-card` (cozy long shots with destination cards).
- Defaults when unspecified: `ali-minimalist` for talking-head advice, `leo-travel-card` for travel, `gawx-kinetic` for fast art/energy, `collage-essay` for narrated essays.

## Measured Pacing & Audio Snapshot

All timing values below are measured medians/ranges from 75-second samples per source clip; "shot min/median/max" is the practical target derived from the measured distribution (p25 to p75) with the median shown explicitly.

| Profile | Sources | Shot min / median / max (s) | Target cuts/min | Visual reset | J-cut / L-cut (ms) | Motion graphics | Loudness / LRA |
|---|---|---:|---:|---:|---|---|---|
| jerome-variety | jerome_1 + jerome_2 | 0.6 / 1.52 / 2.5 | 13.6 (measured 10.4-16.8) | 3-5s crop, reaction, caption | 150-400 / 200-500 | High: ~14/min comedy cards, arrows, stamps | -18.0 LUFS, LRA 12.8 (11.7-13.8) |
| ryan-story-hud | ryan_trahan | 1.2 / 2.54 / 3.9 | 21.6 | 3-5s HUD tick or counter | 120-300 / 150-350 | Very high: ~20/min persistent HUD, money/map | -14.3 LUFS, LRA 8.2 |
| ria-cozy-doodle | ria_sw | 2.8 / 4.28 / 6.0 | 10.4 | 3-5s 12fps doodle boil/label | 200-450 / 250-600 | Medium-low: ~9/min hand-drawn accents | -15.9 LUFS, LRA 19.3 |
| ali-minimalist | ali_abdaal | 7.5 / 13.68 / 22.0 | 2.4 | 3-5s pill caption or slow push | 250-500 / 300-650 | Low: ~3/min clean note cards | -15.6 LUFS, LRA 3.2 |
| agung-cinematic | agung_hapsah | 1.8 / 2.76 / 4.4 | 13.6 | 3-5s reframe or wide title | 180-420 / 350-800 | Low-medium: ~6/min minimal titles | -17.2 LUFS, LRA 5.7 |
| leo-travel-card | leonardo_edwin | 3.1 / 6.93 / 11.0 | 4.8 | 3-5s map pin or info card | 200-450 / 300-600 | Medium: ~10/min route pins, travel cards | -15.3 LUFS, LRA 9.4 |
| johnny-editorial | johnny_harris | 1.1 / 1.71 / 3.2 | 16.0 | 3-5s map zoom or arrow draw | 150-350 / 220-450 | Medium-high: ~15/min map/annotation | -18.8 LUFS, LRA 6.7 |
| collage-essay | nathaniel_drew + answer_in_progress | 1.0 / 1.72 / 2.8 | 19.2 (measured 12.8-25.5) | 3-5s paper layer swap | 100-300 / 180-400 | High: ~18/min paper cutouts, tape, notes | -16.1 LUFS avg (-17.4 to -14.8), LRA 4.25 |
| gawx-kinetic | gawx_art | 1.5 / 2.31 / 3.0 | 21.6 | 3-5s stroke-on type reset | 80-220 / 120-300 | Very high: ~22/min kinetic type strokes | -12.0 LUFS, LRA 7.9 |

## Direction Cards

### jerome-variety
- Shot duration: min 0.6s, median 1.52s, max 2.5s target; measured p75 up to 7.36s with locked wide shots (static up to 26.5-29.5s), so enforce a visual reset every 3-5s.
- Cuts/min target: 13.6 (measured 10.39 and 16.80 across two clips).
- J-cut 150-400ms before the cut; L-cut 200-500ms after.
- Comedy dead-air rule: hold 250-450ms of intentional silence before the punchline, cut music hard or drop to zero on the setup, then slam the punchline with a boing/record scratch/pop.
- Motion graphic density: high, around 14 accents/min; cluster keyword cards and arrows around the joke, strip graphics during the dead-air setup.
- Typography tone: variety telop with heavy white/black bold sans, thick stroke or drop shadow, yellow highlight boxes, oversized meme keywords, slight bounce or tilt.
- SFX profile: pop, comedy, whoosh, UI; primary patches `pop_bubble`, `boing_comedy`, `whoosh_fast`, `record_scratch`, `wrong_buzz`.
- Loudness character: measured -18.0 LUFS, wide LRA 11.7-13.8 LU, 180 onsets/min, ~0.7% silence. Preserve loud/quiet contrast instead of squashing to constant loudness.

### ryan-story-hud
- Shot duration: min 1.2s, median 2.54s, max 3.9s target; measured max static only 5.87s, so never let a shot sit longer than about 6s.
- Cuts/min target: 21.6; measured onset rate 260.7/min and 0% silence.
- J-cut 120-300ms; L-cut 150-350ms; cut on action or HUD state change.
- Motion graphic density: very high, around 20 updates/min; persistent HUD for money, time, distance, or objective plus chapter stamps.
- Typography tone: condensed bold sans with tabular-nums digits, white/yellow on dark translucent plates, large numbers with small uppercase labels.
- SFX profile: UI, impact, whoosh, riser; primary patches `ui_click`, `bass_hit`, `whoosh_fast`, `riser_tension`, `chime_success`.
- Loudness character: measured -14.3 LUFS, LRA 8.2 LU, 0% silence; dense, forward, continuous energy.

### ria-cozy-doodle
- Shot duration: min 2.8s, median 4.28s, max 6.0s target; measured max static 14.6s, so add doodle motion or a label every 3-5s.
- Cuts/min target: 10.4; measured onset rate only 118.3/min (calmest cadence).
- J-cut 200-450ms; L-cut 250-600ms; let reactions land softly.
- Motion graphic density: medium-low, around 9 accents/min; one 12fps hand-drawn accent at a time (circles, speech bubbles, ingredient labels, stars).
- Typography tone: cozy hand-lettered rounded marker/brush sans, warm cream paper, terracotta accent, gentle rotation.
- SFX profile: foley, paper, pop, whoosh; primary patches `scribble_pencil`, `paper_flip`, `pop_bubble`, `whoosh_soft`.
- Loudness character: measured -15.9 LUFS, LRA 19.3 LU (widest in corpus: quiet ambience vs expressive reaction peaks), 0% silence. Keep warm dynamics; avoid heavy compression.

### ali-minimalist
- Shot duration: min 7.5s, median 13.68s, max 22.0s target; measured max static 43.84s, so the 3-5s reset must be a subtle caption pill swap or 2-4% slow push rather than a hard cut.
- Cuts/min target: 2.4 (lowest measured); yet speech is quick at 288.8 onsets/min.
- J-cut 250-500ms; L-cut 300-650ms; cut only on idea boundaries.
- Motion graphic density: low, around 3/min; one clean note card or pill caption at a time with generous negative space.
- Typography tone: clean geometric sans + rounded pill backing, one highlight word, generous padding and tracking, high contrast black/white.
- SFX profile: UI, whoosh; primary patches `ui_click`, `whoosh_soft` only, sparse.
- Loudness character: measured -15.6 LUFS, very tight LRA 3.2 LU, 0.46% silence. Smooth, controlled, speech-first.

### agung-cinematic
- Shot duration: min 1.8s, median 2.76s, max 4.4s target; measured max static 27.16s with long scenic holds, so use slow push-ins and 3-5s reframe resets.
- Cuts/min target: 13.6; measured onset rate 227.9/min.
- J-cut 180-420ms; L-cut 350-800ms for emotional/cinematic holds.
- Motion graphic density: low-medium, around 6/min; restrained wide-tracked location titles and thin lower-thirds that leave scenery visible.
- Typography tone: wide-tracked uppercase sans or refined serif, white/ivory, thin rules, lower-third placement, subtle fade.
- SFX profile: impact, riser, whoosh; primary patches `bass_hit`, `whoosh_soft`, `riser_tension`; leave ambience and silence intact.
- Loudness character: measured -17.2 LUFS, LRA 5.7 LU, 6.64% silence (4.98s per 75s), true peak -3.3 dBTP. Spacious and dynamic.

### leo-travel-card
- Shot duration: min 3.1s, median 6.93s, max 11.0s target; measured max static 22.23s, so insert a map pin, route draw, or location card every 3-5s.
- Cuts/min target: 4.8; measured onset rate 199.9/min.
- J-cut 200-450ms; L-cut 300-600ms.
- Motion graphic density: medium, around 10 cards/graphics per minute; floating travel card with icon badge + 2-3 key-value rows, map route pin, curved arrow.
- Typography tone: rounded friendly sans title with mono coordinates/meta, warm paper card, colored icon badge, soft shadow, clear hierarchy.
- SFX profile: paper, UI, pop, whoosh; primary patches `paper_flip`, `ui_click`, `whoosh_soft`, `pop_bubble`.
- Loudness character: measured -15.3 LUFS, LRA 9.4 LU, 0% silence. Friendly dynamics with lively card accents.

### johnny-editorial
- Shot duration: min 1.1s, median 1.71s, max 3.2s target; measured p75 4.42s and max static 12.39s, so keep diagrams moving with map zoom/annotation resets.
- Cuts/min target: 16.0; measured onset rate 197.4/min.
- J-cut 150-350ms; L-cut 220-450ms.
- Motion graphic density: medium-high, around 15/min; tactile paper maps, curved SVG arrows, pin drops, bordered callouts, small label cards.
- Typography tone: editorial serif display paired with small monospace caps for coordinates/dates/labels; paper-and-ink palette with thin rules.
- SFX profile: paper, UI, whoosh, foley; primary patches `paper_flip`, `ui_click`, `whoosh_fast`, `scribble_pencil`.
- Loudness character: measured -18.8 LUFS (quietest sample), LRA 6.7 LU, 1.21% silence. Speech-forward and restrained.

### collage-essay
- Shot duration: min 1.0s, median 1.72s, max 2.8s target; measured across two essays at 12.8 and 25.54 cuts/min with max static 17.3-18.0s, so break long holds with paper layers.
- Cuts/min target: 19.2 (average of the two measured essays); onset average 225/min.
- J-cut 100-300ms; L-cut 180-400ms; snap on narration beats.
- Motion graphic density: high, around 18/min; torn-edge paper reveals, cutout slides, tape strips, typed notes, numbered stamps, maximum 2-3 stacked layers for legibility.
- Typography tone: mixed-media collage with cut-paper serif/sans headlines, typewriter or mono notes, highlighter strips, modest rotation.
- SFX profile: paper, UI, whoosh, foley; primary patches `paper_flip`, `ui_click`, `whoosh_fast`, `pop_bubble`, `scribble_pencil`.
- Loudness character: measured -17.4 and -14.8 LUFS (average -16.1), tight LRA 3.7-4.8 LU (average 4.25), near-zero silence. Controlled, dense essay mix.

### gawx-kinetic
- Shot duration: min 1.5s, median 2.31s, max 3.0s target; measured p75 2.67s and max static 9.68s, so keep stroke-on motion continuous and reset every 3-5s.
- Cuts/min target: 21.6; highest measured onset rate 274.3/min and 0% silence.
- J-cut 80-220ms; L-cut 120-300ms; cut on beats or brush strokes.
- Motion graphic density: very high, around 22/min; kinetic hand-drawn type, stroke draw-ons, arrows, brush scribbles, stamps, animated highlight blocks synced to narration.
- Typography tone: bold brush/hand-lettered display, thick marker strokes, high-contrast accent color, bounce or stretch-settle motion.
- SFX profile: whoosh, pop, impact, riser, foley; primary patches `chime_success`, `whoosh_fast`, `pop_bubble`, `bass_hit`, `riser_tension`.
- Loudness character: measured -12.0 LUFS (loudest sample), LRA 7.9 LU, true peak 0.8 dBTP. Loud, punchy, energetic.

## Visual Layer Trigger Matrix

Use this matrix to decide which layer owns the frame. Every 3-5s at least one visual reset must occur, whichever layer is active.

| Trigger / condition | Talking Head (A-roll) | Overlay Card / Telop | Full-Screen Motion Graphic | Full-Screen B-Roll |
|---|---|---|---|---|
| Direct address, opinion, intimate reaction, emotional beat | Primary: full-frame or floating cutout; hold natural eye line | Lower-third name/role or short pill caption only; never cover face or hands | No: keep speaker visible | No: only as a quick reaction insert |
| Named amount, key term, quote, punchline, place name, date | Background or picture-in-picture if explanation needs a face | Primary: kinetic telop, travel card, pill caption, editorial label, or stamp synced to the word | Optional full-screen card if the number/diagram is the whole beat | No for text emphasis |
| Process, route, comparison, map, causal link, list, metric change | Cut away or shrink to corner; audio continues as J/L-cut | Secondary micro-labels on the diagram | Primary: animated map route + pin, info card, paper-cut reveal, progress/money/time counter HUD | Only as texture under a graphic, never as the explanation |
| Real location, action detail, object texture, sensory atmosphere, establishing beat | No: use voiceover over footage | Minimal location title, coordinate, or route card | Optional map inset or chapter stamp | Primary: full-bleed scenic or action shot with natural sound |
| Silent comedy dead-air setup (Jerome rule) | Hold reaction face with no graphic; 250-450ms dead air | No new telop; clear existing text if it steals focus | No | No: keep the pause clean before the punchline |
| Transition / section change | Cut or whip between A-roll angles | Small chapter stamp or location card | Map/route wipe, paper-cut layer swap, or kinetic type reset | Match-cut or whip to new B-roll |

Layer priority by profile (first = preferred owner of the frame): jerome-variety `talking_head > overlay_telop > full_motion_graphic > broll`; ryan-story-hud `talking_head > overlay_hud > full_motion_graphic > broll`; ria-cozy-doodle `talking_head > overlay_doodle > broll > full_motion_graphic`; ali-minimalist `talking_head > overlay_caption_pill > full_motion_graphic > broll`; agung-cinematic `broll > talking_head > overlay_title > full_motion_graphic`; leo-travel-card `broll > overlay_card > talking_head > full_motion_graphic`; johnny-editorial `full_motion_graphic > talking_head > overlay_label > broll`; collage-essay `full_motion_graphic > overlay_caption > broll > talking_head`; gawx-kinetic `talking_head > overlay_kinetic_type > full_motion_graphic > broll`.

## Pacing Guardrails

- Hold cuts within each profile's target `cuts_per_min` and `median_shot_sec`; when narration is continuous in a long-shot profile, obey `visual_reset_sec` (3-5s) with a crop, caption, doodle boil, map move, or card swap.
- J-cuts are measured from the incoming audio start to the visual cut; L-cuts are measured from the visual cut to the outgoing audio end. Use the profile's `j_cut_ms` / `l_cut_ms` ranges.
- Never stack more than three simultaneous graphic layers; one primary message, one supporting label, one accent.
- Keep SFX below narration (`SONIC` matrix: 8-16 dB under VO) and duck BGM 18-22 dB under speech with the 3-5s reset rhythm as the visual cue clock.
