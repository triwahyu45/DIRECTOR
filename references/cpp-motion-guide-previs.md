# C++ 3D Motion Guide Previs & AI Video Directing

Use a lightweight native 3D greybox renderer (Direct3D 11 on Windows / Metal on macOS, e.g., MIT `cth9191/cpp-motion-guide`) to lock camera blocking, lenses (mm), scale, and whole-frame cut timing **before** spending AI video credits.

## 1. When to Use This Workflow
- **Use** when directing multi-shot AI video films (15–30s, 6–12 shots) where camera path, focal length, screen direction, and exact cut frames must stay locked across shots.
- **Why not Blender/Three.js for pure previs:** Single-file `film.cpp` compiles in seconds and renders 1080p24 MP4 natively on GPU with zero scene-graph bloat, making 1-shot timing/lens revisions ~30–38% faster.
- **Skip** for 2D motion graphics/kinetic typography (use `SAMURAI` or `STUDIO`) or final PBR CAD/product renders (use `ATELIER` / `FORGE`).

## 2. The 5-Step Previs-to-AI-Video Loop

1. **Whole-Frame Shot Table (Lock Math First)**
   - Define `Length (s) × 24 fps = exact total frames` (e.g., `25s = 600 frames`).
   - Columns: `Shot | Start–End (s) | Frames | Lens (mm, 36mm gate) | Camera Move | Action & Viewer Reveal`.
   - Anchor giant subjects next to a familiar human-scale object; flag atmospheric elements the greybox cannot show (snow, smoke, reflections).

2. **Greybox `film.cpp` & Multi-Pass Inspection**
   - Build simple solid silhouettes (`box`, `tube`, `ball`, `beam`) with high-contrast color keys (subject vs ground vs FX) and distance fog.
   - Give body, head, and eyes/gaze separate timing (`t.u` progress `0..1`) so gaze leads head turn.
   - Watch silent at 1× speed; inspect first/middle/last frames of key shots and both sides of every cut.
   - Iterate **one shot at a time** (`--shot N`) before exporting the full guide.

3. **Independent Look Reference Sheets (No Blockout Leakage)**
   - Generate character/creature turnaround sheets (front / profile / close-up detail in one wide triptych) and empty location plates separately from the greybox.
   - Keep greybox shapes OUT of image-gen prompts so placeholder spheres become organic subjects.

4. **Role-Tagged Video Prompting (Model-Agnostic)**
   - Assign each input one explicit job:
     - `@video1` (greybox MP4): cuts, framing, camera travel, distances, major beats (shapes = position markers only).
     - `@image1..N`: subject identity, material/texture, location/weather/lighting.
   - Include `[CONTINUITY]`, `[TIMED SHOTS]`, `[VISUAL STYLE]`, `[AUDIO]`, and `[EXCLUSIONS]` (e.g., no extra cuts, no duplicated subjects).

5. **Low-Res Draft + Surgical 2-Frame Pickup (Never Reroll Whole Film)**
   - Generate a cheap 480p/draft pass first to verify cut points and reveal timing.
   - If a single beat breaks (e.g., reveal happens too early), extract 2 endpoint frames (`empty start` → `revealed end`), generate a 2–3s pickup clip on any First+Last Frame model, and splice it into the timeline with FFmpeg before final 1080p upscale.

## 3. Local CLI Reference (`~/.local/vendor/cpp-motion-guide`)

```powershell
# Verify Windows x64, MSVC, FFmpeg libx264, FFprobe
python -B doctor.py

# Create a new lowercase film from starter template
python -B guide.py --new my-film

# Inspect shot table / render single shot / frame range / full 1080p24 MP4
python -B guide.py my-film --info
python -B guide.py my-film --shot 4
python -B guide.py my-film --start 45 --frames 5
python -B guide.py my-film              # libx264 CRF 14 (default)
python -B guide.py my-film --nv         # h264_nvenc (NVIDIA GPU)

# Diagnostic passes
python -B guide.py my-film --pass wire  # triangle edges / overlap check
python -B guide.py my-film --pass depth # foreground-background separation
python -B guide.py my-film --pass ids   # flat color silhouettes by group
python -B guide.py my-film --pass clean # empty set (s.empty == true)
```

*(On macOS, replace `python -B guide.py` with `python3 mac_guide.py` for Metal GPU.)*

## 4. Minimal `scene.hpp` Authoring Cheat-Sheet
- Coordinates: **metres, Y-up**, right-handed `Frame` (`t.at(pos, rx/ry/rz)`).
- Timing struct `t`: `t.frame`, `t.seconds`, `t.shot`, `t.local`, `t.time`, `t.u` (`0..1` within shot). Compute every pose purely from `t` (order-independent).
- Camera: `s.camera(pos, target, lens_mm, roll_rad)` (36 mm full-frame gate); `s.farFog` controls distance fog.
- Primitives: `s.box(frame, pos, whd, hexColor, rot, topScale, shear)`, `s.tube(a, b, r1, r2, hexColor, segs, flat)`, `s.ball(frame, pos, size, hexColor, rot, segs)`, `s.beam(...)`.
- ID groups: `GROUND=0, SET=1, PROP=2, LEAD=4, SECOND=8, CROWD=9, FX=10, BACKDROP=11` via `s.group`.

## 5. Model-Agnostic AI Video Handoff Matrix
HappyWan is **not** required — the renderer outputs standard 1080p H.264 MP4 + extractable PNG stills usable with any video model:

| Target Backend | Cost | Supported Handoff |
| :--- | :--- | :--- |
| **Wan 2.2 / VACE (Colab via `NOVA`)** | Free (T4/L4) | V2V motion guide, I2V, First+Last Frame pickups |
| **Kling AI (`kling-ai-generate-video`)** | Credits | `motion_control` (MP4 guide), `omni_ref_video`, start/end keyframes |
| **Dreamina / Seedance (`dreamina-canvas-cli`)** | Credits | Image-to-video + start/end keyframe pickups |
| **Runway / HappyWan / Vidu / Hailuo** | Credits | Motion reference video + multi-image appearance lock |

## 6. Surgical Pickup Splice (FFmpeg)
When replacing `[t_start, t_end]` in `draft.mp4` with `pickup.mp4` (matched to 24 fps, 1920x1080):

```powershell
ffmpeg -loglevel error -nostats -y -i draft.mp4 -i pickup.mp4 -filter_complex `
  "[0:v]trim=0:6.67,setpts=PTS-STARTPTS[a];[1:v]fps=24,scale=1920:1080,setpts=PTS-STARTPTS[b];[0:v]trim=8.79,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]" `
  -map "[v]" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart patched_draft.mp4
```
