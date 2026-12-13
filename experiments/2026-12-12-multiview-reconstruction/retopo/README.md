# Retopology of body B (clean quad cage + Multires)

Body B is the Hunyuan3D-2mv three-view mesh, seed 7, octree 384 (`../raw/full_s7_o384.glb`,
largest piece, 698k triangles). It is soft and clay-like, with no hand-made edge loops. This folder
turns it into a light, editable all-quad cage. Multires on top of the cage brings the detail back.

![before and after the flip fix](RETOPO-FIXED.jpg)

## What's here

| File | What it is |
|---|---|
| `B_quadwild_creases_fixed.blend` | The result. The cage (`B_quad_cage`) carries a live Multires modifier: viewport level 2, render and sculpt level 4. The original mesh is hidden in the same file. |
| `B_quadwild_creases_fixed.obj` | The bare cage: 6,580 quads and 2 triangles, Y up, face toward +Z |
| `creases/B_creases_base.obj`, `creases/B_creases.sharp` | The rebuilt crease lines: a QuadWild `.sharp` file on the triangle mesh it refers to |
| `RETOPO-QUADWILD-2.jpg` | How the crease-guided cage compares with QuadWild without crease lines, and the lines themselves |
| `RETOPO-FIXED.jpg` | The worst flip spots before and after the fix, and the full fixed cage |

The Multires result exported as an OBJ is 112 MB, which is over GitHub's file limit. It lives in
the `.blend` instead; `multires.py` writes the OBJ when you rebuild.

## Numbers

Gaps are distances to the original surface, as a share of the figure's height (2.0 units). The
measurements are symmetric and sampled (`distance.py`).

| Mesh | Faces | Mean gap | 95% within | Flipped | Folded |
|---|---|---|---|---|---|
| Crease-guided cage, straight from QuadWild | 6,580 quads + 2 tris | 0.14% | 0.33% | 57 | 26 |
| The same cage after `fix_flips.py` | 6,580 quads + 2 tris | 0.13% | 0.31% | 0 | 0 |
| Fixed cage + Multires level 4 | 1.68M quads | 0.05% | 0.09% | | |

Checks on the fixed cage (`cage_check.py`): no holes, no non-manifold edges, no sliver faces, and no
face further than 1% of the height from the surface. The flip test was repeated against five other
random samplings of the original surface, and as a majority vote of the 15 nearest surface points.
Every face agrees with the surface each time.

## How it was made

1. **Remesh:** QuadWild's isotropic remesh of a 100k-triangle copy of B, with no crease detection
   (`quadwild_config/remesh_setup.txt`).
2. **Rebuild crease lines** (`rebuild_creases.py`, with `curvature.py`):
   - QuadWild's own detector looks at the angle between neighbouring triangles. On this soft mesh it
     finds only broken dashes.
   - Instead, the principal curvatures are fitted over 2.5% of the height, and only the strongest
     point across each crease is kept.
   - From the end of each strong dash, the line is traced forward along the strongest crease in the
     same direction, across weak stretches of up to 3% of the height. If no crease comes back, the
     tail is dropped. A trace that meets another line joins it.
   - Short spurs are pruned, only runs longer than 12% of the height are kept, and the zig-zag is
     straightened.
   - The result is 34 lines: the cap rim, beard-to-shirt edge, shirt hem and folds, sleeve cuff,
     trouser rolls, boot tops, and the plinth's top and bottom edges.
3. **QuadWild Bi-MDF** traces patches along those lines, then quantizes and extracts quads with quad
   size `scaleFact 1.9` (`quadwild_config/flow_s1.9.txt`).
4. **Patch holes:** `fill_quad_holes.py` closes the two tiny holes QuadWild leaves between the legs:
   a 5-sided and a 3-sided one, so one triangle each.
5. **Fix flips** (`fix_flips.py`):
   - All the bad faces were shape problems (vertex positions), not wiring: no valence-2 vertices,
     no doublets, and nothing non-manifold.
   - Three faces were tiny slivers in knots where QuadWild packed patches tightly.
   - Each vertex of a bad face, and its neighbours, moves to the spot nearby where its worst
     surrounding face is most open and faces the surface. Trial spots are kept on the original
     surface.
   - Vertices on a crease line may only slide along it. 91% of them are still on their line;
     27 were freed where a spot would not untangle otherwise.
   - Moves are capped at two edge lengths. The area is then relaxed, taking only steps that keep
     every face good, and untangled again, for four rounds.
6. **Detail back:** `multires.py` subdivides the cage 4 times with Multires. A subdivided copy is
   shrinkwrapped to the original, and Multires Reshape takes its shape. `compact_blend.py` drops the
   comparison copy and saves the file compressed.

The two triangles stay: the only strip of quads that joins them runs 7,866 faces around the body.
Catmull-Clark turns them into quads at the first subdivision level.

## Rebuild

`run_quadwild.sh` runs every step from `../raw/full_s7_o384.glb` into `work/`. Steps 1–6 were
checked to reproduce the unfixed cage byte for byte. The paths at the top of the script point to the
tools (`QW`, `PY`, `BPY`).

To build QuadWild-BiMDF on Apple Silicon (no Homebrew packages beyond cmake):

```bash
git clone --recursive https://github.com/cgg-bern/quadwild-bimdf.git
```

The gmm download mirror in its CMakeLists timed out. The same tarball is at
`https://download-mirror.savannah.gnu.org/releases/getfem/stable/gmm-5.4.2.tar.gz`; its SHA-224
matches the one pinned in the project. Unpack it into `libs/gmm` and point CMake at it:

```bash
cmake . -B build -DSATSUMA_ENABLE_BLOSSOM5=0 -DCMAKE_BUILD_TYPE=Release -DFETCHCONTENT_SOURCE_DIR_GMM=$PWD/libs/gmm
```

```bash
cmake --build build -j 14
```

Other scripts: `cage_check.py` (holes, flips, folds, slivers, distance), `distance.py`, and
`../render_wire.py` (clay plus wireframe renders, crease lines, close-ups).
