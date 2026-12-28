# Animated Series Architecture, Crew Roles & Stylized Looks

Clean-room production patterns for building consistent multi-episode animated shorts & long-form series locally (distilled from real-world desktop animation-studio pipelines).

---

## 1. TV-Show Hierarchy (Persistent Identity Across Episodes)
Avoid regenerating characters, rooms, and style prompts from scratch per clip:
1. **Channel (Show):** audience, tone, language, default cadence, and persistent **channel instructions**.
2. **Series:** recurring format + shared defaults (aspect ratio, voice pace, look preset).
3. **World / Environment (Stage):** saved set, props at real scale, lighting mood, and resident cast — reused across episodes so scenes stay cohesive.
4. **Cast (Characters):** named silhouettes, locked wardrobe/props, voice ID — drawn/approved once, returned automatically when a story fits.
5. **Post-Export Lessons Loop:** whenever the user marks a fix, distill it into a short reusable rule under the channel/series **Lessons** list so future episodes avoid repeating the defect.

---

## 2. 9-Role Production Crew Split
| Role | Responsibility |
| :--- | :--- |
| **Manager** | Intake brief, clarify choices via option cards, manage batch queue, schedule approved exports |
| **Writer** | Propose 3 story angles, draft simple one-thought-per-line script (never alter user-supplied scripts unasked) |
| **Fact-Checker** | Verify factual claims once per unchanged text (skip redundant re-checks; resume if interrupted) |
| **Director** | Map shots, camera continuity, continuous one-take vs cuts, aspect ratio, asset reuse, style lock |
| **Voice** | Per-character casting, line-level incremental synthesis, storyteller pauses, non-spoken text tags |
| **Animator** | Build/reuse scene graph, IK grounding, lighting, weather, idle motion, partial-scene rebuilds |
| **Sound Designer** | Shot-driven SFX (foot-contact, props, ambience, weather), punchlines, silence holds, single-pass mix |
| **QA Checker** | Tier-1 fast text/spec checks (seconds) → Tier-2 visual/3D framing & clipping checks (pre-export) |
| **Publisher** | Multi-platform packaging, thumbnail frame choices, disclosure flags, license attribution credits |

---

## 3. Stylized Looks Taxonomy (Never Photorealistic Deepfakes)
- **2D Drawn / Explainer:** Ink-outline characters inside lit 3D rooms (ambient leaves/smoke/dust); jointed stickman with expressive gripping/pointing hands; paper cutout puppets; flat-vector science explainers; space/planet explainers; versus split-choice loops; step-by-step build-ups; crayon/picture-book sketch worlds.
- **Stylized 3D Worlds:** Paper diorama 3D (grain texture, real-scale props, flat signs, drizzle/rain/storm weather); Cartoon 2.5D (bold-outline flat actors in ink-lined 3D sets); warm cel-shaded cartoon casts; low-poly faceted worlds; voxel/blocky worlds with optional DoF/bloom/motion-blur; retro 90s PS1 low-res look; sunny toy-town rigs.
- **First-Person & Real-World:** Anime POV; **POV Survival Serial** (one-take, suspicious ally, 2 twists, *"Who do you trust?"* end card); **POV Dashcam** (fixed cabin camera, riders act every line, GPS voice + road ambience); **Real-City OSM 3D Flyover** (map-derived buildings, streets, traffic, day/night — pair with `ATELIER` OSM pipeline).
- **Special Camera Modes:**
  - **One-Take Continuous Shot:** camera tracks actors smoothly with zero hard cuts.
  - **Screen-in-3D-World:** play an attached clip on a TV, phone, or billboard mesh and dolly into it.

---

## 4. Format, Revision & Safety Guardrails
- **Length vs Aspect Ratio:** `<= 3 min` vertical `9:16` Shorts/Reels/TikTok; `3–20 min` `16:9` long-form (never post `> 3 min` as a Short). Build `16:9 → 9:16` reframes or compile multiple Shorts into long-form with title cards + auto-chapters.
- **Review-First Gate + Frame-Mark Revisions:** offer an optional pause after **script + first 3 keyframe stills**. On finished previews, let users **Mark** an exact timestamp + spot + 1-line note; batch all notes together and regenerate **only touched scenes** (preserve unchanged clips).
- **2-Tier Cheap QA Order:** run fast **text/spec/timing checks first** (seconds) and reserve heavy **3D/render visual checks** for pre-export — roughly **10× faster** feedback loops. Never block export solely on a stale optional fact-check; warn clearly instead.
- **Look-from-Reference Builder:** paste clip/images → decompose **Colour · Light · Line · Motion** → generate proof frames → iterate with plain-language edits (*"night, warm lamps"*) → save to Library.
- **3-Layer Synthetic & Platform Safety:** enforce no photorealistic deepfakes, voice clones, or non-consensual/sexualized imagery at (1) brief/script check, (2) Director/Writer instruction, and (3) pre-publish metadata gate. Stylize public/historical figures clearly as illustration; set **altered-or-synthetic content** and **made-for-kids** disclosures honestly before upload.
