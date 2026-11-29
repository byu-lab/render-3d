# Render 3D — Realistis, Cozy, Fancy

Repo render Blender 3D. Scene ruang santai (interior lounge) yang realistis,
cozy, fancy — sofa krem, meja marmer, lampu kuningan, karpet. Bukan cyberpunk,
bukan nature, tanpa neon dan tanpa glow.

## Cara pakai

1. Edit `scene.py` kalau mau ubah scene (teks, objek, material, cahaya).
2. Push ke GitHub. Workflow `Render 3D` jalan otomatis dan me-render
   5 frame (frame 1/25/50/75/100, 960x540, Cycles).
3. Unduh hasilnya di tab **Actions** → run yang selesai → **Artifacts** → `frames`.
4. Bisa juga jalan manual: tab **Actions** → **Render 3D** → **Run workflow**.

## Render lokal (sebelum push)

```bash
./blender-4.5.0-linux-x64/blender -b --python scene.py
./blender-4.5.0-linux-x64/blender -b --python render_frames.py
```

Hasilnya ada di `frames/`. Butuh Blender 4.5.0 Linux x64.

## File

- `scene.py` — scene Blender (membangun `scene.blend`).
- `render_frames.py` — merender 5 frame ke `frames/`.
- `.github/workflows/render.yml` — workflow GitHub Actions.
- `preview.gif` — preview 5 frame (dibuat lokal, bukan hasil GitHub).
