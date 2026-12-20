# Open-Brief Short Film & Workprint Loop (Proof-First Method)

Distilled from Apache-2.0 **`JamesDimachkie/make-the-film`** (pairs with the optional local `make-the-film` skill). Use when given a **1-line or open brief** for an end-to-end code-driven short film, showreel, or launch piece with synced picture and sound.

---

## 1. Five-Step Workprint-First Loop
Make the film about something **animate** (things act, react, and change one another — a handsome static turntable is not a film):

1. **Find What Happens (First Minutes):** Describe the film in 2 sentences as *"this happens, so that happens"* — an unshuffleable causal order with one recognizable before/after change. Open a real rendered frame immediately on whatever route runs on this machine.
2. **Proof Your Biggest Doubt:** Run the smallest test that settles the hardest moment (especially where two objects/scenes meet or morph). Place both sides side by side, inspect, and keep or restage.
3. **Build to a Workprint (Same Clock):** Draw the subject first; extract shared helpers only from two working shots. Reach a **complete end-to-end workprint with sound on the exact same clock** ASAP and keep it frozen as the baseline to measure every later pass against.
4. **Look, Name, Change:** Inspect where films break — **first frame, last frame, both sides of every cut/join, fastest motion at full size, smallest readable text**. Name what a viewer would miss/misread, fix the root cause (pose/hold/shot/route), and re-inspect that exact spot.
5. **Deliver What You Saw:** Check the final encoded MP4 **two ways**:
   - *By measurement:* full decode check (`ffmpeg -v error -xerror -i film.mp4 -map 0:v:0 -map 0:a:0 -f null -`), exact duration, A/V sync, loudness & true peak (`ebur128=peak=true`).
   - *By eye:* decode frames directly from the **delivered MP4** at the exact step-4 checkpoints. Report audio balance/feel honestly as un-listened if you cannot play audio.

---

## 2. Field-Tested Rendering & Delivery Facts
- **Headless Linux NVIDIA EGL Fix (`0.39 ms` vs `66 ms` CPU):** Default headless EGL can silently fall back to `llvmpipe` even when `nvidia-smi` sees the GPU. Write a JSON ICD file pointing to `libEGL_nvidia.so.0`, set `__EGL_VENDOR_LIBRARY_FILENAMES`, and prepend `/usr/lib64-nvidia` (on Colab) to `LD_LIBRARY_PATH`. Always print the live renderer/device string first.
- **AAC Encoded Peak Overshoot:** Final AAC tracks can peak **higher** than the WAV source — always measure true peak on the delivered MP4.
- **Sharp Stills Hide Motion Faults:** Doubled edges from too few shutter/subframe samples show up only in fast motion at delivery size.
- **Unused Shader Inputs Disappear:** A GLSL uniform declared and never read gets compiled away, causing name-binding errors.
- **Encoder Choice:** Use `h264_nvenc` on GPUs with NVENC (T4/L4/RTX); use `libx264` on CPU or compute-only GPUs (A100/H100).
- **Paginated Full-Clip Review Sheets:** `ffmpeg -i film.mp4 -vf "fps=2,scale=480:-1,tile=6x5" sheet-%03d.png`.
