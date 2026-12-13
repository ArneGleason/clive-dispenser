# Hunyuan3D-2mv runs (local, Apple M5 Max, 128 GB, MPS)

Inputs: `inputs/front.png`, `left.png`, `back.png` (RGBA). Script: `gen_mv.py` at commit 128d1ce.
Environment: Tencent/Hunyuan3D-2 (shape gen only), Python 3.12 venv, torch on MPS with
`PYTORCH_ENABLE_MPS_FALLBACK=1`, transformers<4.50, diffusers<0.33. Guidance 5.0 for all runs.
Load time excludes the first-run weight download (~95 s).

| File | Model | Seed | Steps | Octree | Load s | Generate s | Verts | Faces | Size |
|---|---|---|---|---|---|---|---|---|---|
| turbo_s12345.glb | mv-turbo (FlashVDM) | 12345 | 5 | 256 | 11 | 13 | 151,102 | 302,204 | 5.4 MB |
| full_s12345_o384.glb | mv | 12345 | 50 | 384 | 12 | 353 | 346,057 | 692,108 | 12.5 MB |
| full_s7_o384.glb | mv | 7 | 50 | 384 | 12 | 383 | 349,232 | 698,480 | 12.6 MB |
| full_s2024_o384.glb | mv | 2024 | 50 | 384 | 12 | 378 | 359,890 | 719,748 | 13.0 MB |
| full_s31337_o384.glb | mv | 31337 | 50 | 384 | 12 | 375 | 341,820 | 683,604 | 12.3 MB |
| full_s12345_o512.glb | mv | 12345 | 50 | 512 | 11 | 661 | 614,497 | 1,228,996 | 22.1 MB |

Mesh sanity (trimesh), o384 runs: all ~0.90 x 2.00 x 1.30 extents. Components / largest share:
s12345 11 / 100%, s7 9 / 100%, s2024 17 / 96.1%, s31337 12 / 99.2% (the only watertight one).
Small stray components are floaters; drop them before remeshing. Seed 12345 was used for octree 512.
