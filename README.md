# Render 3D — Realistis, Fancy

Repo render Blender 3D. Scene ruang santai (interior lounge) yang realistis
dan fancy — sofa, meja marmer, lampu kuningan, karpet. Bukan cozy, bukan
cyberpunk, bukan nature, tanpa neon dan tanpa glow. Lampu dan warna netral/dingin.

Video vertikal 1080x1920 (rasio 9:16), 30 fps, 10 detik (300 frame).

## Cara pakai

1. Edit `scene.py` kalau mau ubah scene (teks, objek, material, cahaya).
2. Push ke GitHub. Workflow `Render 3D` jalan otomatis dan me-render
   5 frame (frame 1/75/150/225/300, 1080x1920, Cycles).
3. Unduh hasilnya di tab **Actions** → run yang selesai → **Artifacts** → `frames`.
4. Bisa juga jalan manual: tab **Actions** → **Render 3D** → **Run workflow**.

## Video 10 detik

Workflow `Render Video 10s` me-render 300 frame @ 30fps lalu encode jadi MP4
(1080x1920, h264). Jalankan manual dari tab **Actions** → **Render Video 10s** →
**Run workflow**. Hasilnya di **Artifacts** → `video-10s` (MP4) dan `frames-300`
(frame PNG cadangan).

## Render lokal (sebelum push)

```bash
./blender-4.5.0-linux-x64/blender -b --python scene.py
./blender-4.5.0-linux-x64/blender -b --python render_frames.py
```

Hasilnya ada di `frames/`. Butuh Blender 4.5.0 Linux x64.

## File

- `scene.py` — scene Blender (membangun `scene.blend`).
- `render_frames.py` — merender 5 frame preview ke `frames/`.
- `render_video.py` — merender 300 frame video ke `frames/`.
- `.github/workflows/render.yml` — workflow GitHub Actions (preview 5 frame).
- `.github/workflows/render-video.yml` — workflow GitHub Actions (video 10 detik).
- `preview-vertical-neutral.gif` — preview 5 frame terbaru (hasil render GitHub).
