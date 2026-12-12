# Sharper image-to-3D pass (no hand-built parts)

Back to generated meshes only: newer/higher-resolution models run locally (M5 Max, 128 GB, MPS).
Every mesh is put in the 2mv frame (Y up, face +Z, height -1..1, largest component, at most
1.5M faces) by `normalize.py`, then rendered with `hybrid/run_render.sh` (clay views + head
close-ups) into `sharper/<name>/` with `compare_full.jpg` and `compare_head.jpg`.
`summary_full.jpg` and `summary_heads.jpg` put every candidate side by side.

| Name | Model | Input | Settings | Time | Faces | Peak mem |
|---|---|---|---|---|---|---|
| mv_s12345_o640.glb | Hunyuan3D-2mv | front+left+back | seed 12345, 50 steps, octree 640 | 18 min | 1.92M | 26 GB |
| mv_s12345_o768.glb | Hunyuan3D-2mv | front+left+back | seed 12345, 50 steps, octree 768 | 29 min | 2.77M | 32 GB |
| h21_front_s12345_o512.glb | Hunyuan3D-2.1 | front.png | seed 12345, 50 steps, octree 512 | 11 min | 1.04M | |
| h21_front_s7_o512.glb | Hunyuan3D-2.1 | front.png | seed 7 | 12 min | 1.01M | |
| h21_left_s12345_o512.glb | Hunyuan3D-2.1 | left.png | seed 12345 | 15 min | 1.62M | |
| h21_left_s7_o512.glb | Hunyuan3D-2.1 | left.png | seed 7 | 12 min | 1.77M | |
| trellis_front_clean.glb | TRELLIS.2-4B (trellis-mac port) | front.png | seed 42, 1024_cascade, no texture | 7 min | 4.05M raw | 21 GB |
| trellis_left_clean.glb | TRELLIS.2-4B (trellis-mac port) | left.png | seed 42, 1024_cascade, no texture | 10 min | 6.86M raw | 27 GB |

Scripts: `../gen_21.py` (2.1 shape stage, runs in the Hunyuan3D-2 venv plus `timm`),
`run_h21.sh`, `run_trellis.sh`, `normalize.py` (24-way axis rotation picked by silhouette IoU
against the sheet; front-only meshes need it forced since front/back look alike), `largest.py`,
`voxel_remesh.py`.

Notes:
- 640/768 decode only resamples the same latent: same shapes as octree 512, smoother.
- Hunyuan3D-2.1 needs nothing CUDA-only for the shape stage; it ran on MPS in float32 unchanged.
- TRELLIS.2 runs through github.com/shivampkumar/trellis-mac (`SKIP_METAL=1` setup, own venv in
  `_tools/trellis-mac`). Needs Hugging Face access to the gated facebook/dinov3-vitl16-pretrain-lvd1689m
  and briaai/RMBG-2.0. With transformers 5.x, `TRELLIS.2/trellis2/modules/image_feature_extractor.py`
  needs `rope_embeddings` -> `rotary_emb` (patched locally).
- TRELLIS.2's raw mesh is non-manifold with mixed winding (9.7k pieces; renders speckled), so the
  committed `trellis_*_clean.glb` are voxel remeshes at 2 mm (`voxel_remesh.py`). A few black specks
  remain along one horizontal seam from that fill. Raw .glb/.obj are kept locally, not committed (73-277 MB).
- Single-image runs only see one side, so the hidden side is guessed: front-only runs stand upright
  (no bend, no bare seat); side-only runs get the pose but guess width.
