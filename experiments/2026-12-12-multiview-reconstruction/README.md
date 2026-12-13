# Run record · Turn 11 · Clive rebuilt from the sheet by image-to-3D, then retopologized

- **Turn and model:** Turn 11, Claude Opus 5.5 in Claude Code, running on Arne's Mac over Remote Control. The project's coordinator thread ran Claude Opus 5.5 and Claude Fable 5.2.
- **Date, tools, time:** 2026-12-12 to 2026-12-13. Everything ran locally on an Apple M5 Max with 128 GB of memory, using the GPU through PyTorch MPS. Tools used:
  - Hunyuan3D-2mv and Hunyuan3D-2.1 for shape only (Tencent).
  - TRELLIS.2-4B through the community port trellis-mac.
  - QuadriFlow, Instant Meshes (pynanoinstantmeshes) and QuadWild-BiMDF, built from source.
  - Blender's Python module `bpy` 5.3.1, trimesh and fast_simplification.
  - Generation runs took 6–29 minutes each. The whole retopology step runs in a few minutes.
- **Subject, parent, start:** Clive from `references/clive-turnaround.png`. This is a fresh start: no earlier `.blend` was used. Turns 1–10 are the hand-built lineage this departs from.
- **References used:** Only the three sheet views: front, side and back, cut out as `inputs/front.png`, `left.png` and `back.png`. No other views were generated or inferred by hand. Each model made its own guess at the parts none of the views show.
- **Hypothesis:** Most of Clive's charm is in the exact shapes the sheet draws. A model trained on many 3D objects may reproduce those shapes from the sheet more faithfully than ten turns of building him from primitives. If it does, the remaining work is making the result usable: a light, editable mesh whose edges follow his creases.
- **What should improve, and what to keep:** Likeness and silhouette from every side should improve. Nothing from turns 1–10 was kept; this run is a separate branch to compare against them.

## The change of direction

Turns 1–10 followed the project's subdivision-modelling plan: primitives, cages and distance fields, built and adjusted by hand against the sheet. After turn 10, Arne opened this turn to whatever approach the model thought best. I chose to rebuild Clive directly from the sheet with image-to-3D models instead of building him from parts. The hand-built turns kept getting the proportions and the main features roughly right, but the shapes never matched what the sheet draws: the slouch of the cap, the flow of the beard, the lean of the body. Image-to-3D takes those shapes straight from the drawing.

The rest of this record is what that led to, in order, including what failed.

## What was tried, chosen and why

| Step | What was done | Result | Decision |
|---|---|---|---|
| 1. Three-view generation | Hunyuan3D-2mv from the front, side and back views: four seeds at octree 384, and seed 12345 at 512. See [`raw/RUNS.md`](raw/RUNS.md). | The whole figure, lean and proportions came out right on the first try. The surface is soft and lumpy, like wet clay. | Keep: this is the base of everything after it. [Seeds](renders/Raw-Seeds.jpg) · [512 run against the sheet](renders/Raw-o512-vs-Sheet.jpg) |
| 2. Finer decoding | The same model decoded at octree 640 (18 min) and 768 (29 min, 32 GB peak) | The same shapes as at 512, only smoother. A finer grid doesn't add the S-curves. | Dropped |
| 3. Smoothing, then hand-built parts on top | Smoothed the raw mesh. Added a beard, face, hair locks and cap folds built by hand over it, in three rounds. | Smoothing softened the lumps but added no S-curves. The hand-built parts changed the figure away from the sheet. | Arne asked to go back to the raw model and try sharper generators instead. These rounds are kept only on a local branch and are not in this PR. |
| 4. Sharper generators | Hunyuan3D-2.1 from the front and from the side, two seeds each. TRELLIS.2 from the front and from the side. Full figure first, then head-only crops. See [`sharper/README.md`](sharper/README.md). | Each saw only one image, so each guessed the hidden side. Front-image runs stand upright; side-image runs get the pose but guess the width. TRELLIS.2 gave the sharpest face. Arne's favourite was TRELLIS.2's head-only front-crop run: a crooked grin with teeth, curled moustache ends and an ear. | The full-figure runs are kept as comparisons. [All candidates](sharper/summary_full.jpg) · [Heads](sharper/summary_heads.jpg) |
| 5. Head swap, mid-torso merge, face graft | Three ways to fit the generated head onto a three-view body: an ICP fit on the head and cap, a mid-torso blend, and a graft lined up by facial landmarks. | All three were rejected. The head was placed wrongly: about 7% too big, with the face about 5% of the height (≈10 cm in model units) too far back. That happened because the fit leaned on the shirt and shoulders, which the front-crop mesh had only guessed. Lining it up on the face alone fixed the placement, but the side view still showed a lumpy, doubled beard where the two beards met. | Dropped. Arne chose plain body B. |
| 6. Pick the body | Rendered seven bodies we already had side by side ([`sharper/BODY-OPTIONS.jpg`](sharper/BODY-OPTIONS.jpg)) | Arne picked **B**: Hunyuan3D-2mv, seed 7, octree 384 (`raw/full_s7_o384.glb`) | **Chosen** |
| 7. Paint from the sheet | Each spot took its colour from the sheet view that faces it most directly, snapped to seven glaze colours | Messy: a ragged shirt hem and a patchy face. | Dropped. Arne will colour it himself. |
| 8. Retopology, standard tools | QuadriFlow (in Blender) and Instant Meshes, each at about 3k and 12k quads, plus Multires fitted back onto the original. See [`retopo/RETOPO-QUADWILD.jpg`](retopo/RETOPO-QUADWILD.jpg). | Both make an even grid that ignores the cap rim, beard and trouser rolls. Instant Meshes left flat "chips": 59 of its 61 faces more than 1% off the surface sit inside it, where the cage cuts across bumps. It also had 19 flipped faces. | QuadriFlow was the better of the two, but neither was kept. |
| 9. QuadWild-BiMDF | Built from source, with no Homebrew packages. Its own crease detection measures the angle between neighbouring triangles. | It found only broken dashes on B's soft surface. Forcing the 10 longest dashes twisted the grid. With no creases at all, it gave the best cage so far: 3,231 quads, 0.21% average gap. | Kept as the remesher. |
| 10. Rebuilt crease lines (Arne's idea) | Arne suggested that the dashes belong to long, continuous lines, so small gaps should be bridged. Curvature was measured over 2.5% of the height, only the strongest point across each crease was kept, gaps up to 3% were traced across, and runs shorter than 12% were dropped. See [`retopo/README.md`](retopo/README.md). | 34 continuous lines. QuadWild guided by them gave 6,580 quads plus 2 triangles, with clean loops around the plinth and trouser rolls and most of the cap rim. It came with 57 flipped faces. | **Chosen** |
| 11. Fix the flips (Arne's idea) | Arne asked whether these were truly unsolvable knots, and suggested relaxing the points around them. `fix_flips.py` moves each bad vertex to the nearby spot on the surface where its worst face is most open. Crease vertices may only slide along their line. It alternates with a guarded relax, for four rounds. | 192 bad faces in all: flipped, folded and slivers. Every one was a shape problem, not a wiring problem. Now 0. | **Chosen** |
| 12. Viewer | A self-contained WebGL page: Multires levels 0–3 and the original, quad wireframe, flat or smooth shading. No Blender needed. | [`retopo/viewer.html`](retopo/viewer.html) (12 MB) · [screenshot](retopo/VIEWER.jpg) | Added because Arne asked for a way to look at it without Blender |

![the fixed crease-guided cage](retopo/RETOPO-FIXED.jpg)

## Evidence

**Final result:** the cage [`retopo/B_quadwild_creases_fixed.obj`](retopo/B_quadwild_creases_fixed.obj) and the original body B [`raw/full_s7_o384.glb`](raw/full_s7_o384.glb).

- Open [`retopo/viewer.html`](retopo/viewer.html) in a browser to rotate the result at each level.
- To edit it in Blender, rebuild the `.blend` with the cage carrying a live Multires modifier fitted to the original. Run this from `retopo/`, with the bpy environment's Python:

```bash
python multires.py ../raw/full_s7_o384.glb B_quadwild_creases_fixed.obj B_quadwild_creases_fixed 4
```

The `.blend` was in an earlier commit of this PR. It is no longer at the branch tip, because it stores baked subdivision levels.

Gaps are distances to the original surface, as a share of his height. 0.1% is about 0.3 mm on a 30 cm figure.

| Mesh | Faces | Mean gap | 95% within | Flipped / folded |
|---|---|---|---|---|
| QuadriFlow cage | 2,675 quads | 0.19% | | not measured |
| Instant Meshes cage | 2,924 quads | 0.32% | | 19 flipped |
| QuadWild, no creases | 3,231 quads | 0.21% | | |
| QuadWild, no creases, double density | 6,420 quads | 0.15% | | 17 flipped |
| QuadWild with the rebuilt crease lines | 6,580 quads + 2 tris | 0.14% | 0.33% | 57 / 26 |
| The same cage after `fix_flips.py` | 6,580 quads + 2 tris | 0.13% | 0.31% | 0 / 0 |
| Fixed cage + Multires level 1 | 26k quads | 0.06% | 0.13% | |
| Fixed cage + Multires level 2 | 105k quads | 0.05% | 0.10% | |
| Fixed cage + Multires level 3 | 421k quads | 0.05% | 0.09% | |
| Fixed cage + Multires level 4 | 1.68M quads | 0.05% | 0.09% | |

| Criterion | Compared with turns 1–10 | Evidence |
|---|---|---|
| Character likeness and appeal | Improved in pose, proportions and the overall read. The face is weaker than the best hand-built faces. | [512 run against the sheet](renders/Raw-o512-vs-Sheet.jpg), [body options](sharper/BODY-OPTIONS.jpg) |
| Silhouette and off-axis volume | Improved: one model made all four sides together, from the three views | [Body options](sharper/BODY-OPTIONS.jpg) |
| Expression and gesture | Gesture improved. Expression is uncertain: both eyes read as squints, and there is no clear open eye or wink. | [Heads](sharper/summary_heads.jpg) |
| Readability at print scale | Uncertain: the creases are soft | [Viewer](retopo/viewer.html) at levels 2–3 |

- **Mesh checks** (`retopo/cage_check.py`): no holes and nothing non-manifold. No flipped, folded or sliver faces, checked against five other samplings of the original surface and by a 15-nearest-point majority vote. The worst vertex is 0.60% of the height off the surface. Not printed.
- **Still weak:**
  - Creases go soft after subdivision. At level 3 the surface sits within 0.09% for 95% of it, but Catmull-Clark rounds everything between cage edges, so sharp creases and the fine beard curls lose crispness. Arne saw this in the viewer: close to the original at level 3, "but it's not as good as the original."
  - The beard edge and the sleeve cuffs are followed only in places, not as single loops.
  - The eyes and wink were never resolved in any generated body.
  - Two triangles remain, between the legs. The only quad strip that would pair them runs 7,866 faces around the body.
- **Why the full figure is softer than the head-only runs:** the three-view model stores its shape on a fixed grid, 384 steps tall for body B. The face gets about a tenth of that height. The head-only crops filled the whole image with the head, so the face got many more grid steps.
- **Credit:** Arne chose body B and every pick along the way. Bridging the crease dashes into continuous lines, and relaxing the points around flipped faces, were his ideas.
- **Owner verdict:** pending. On 2026-12-13 Arne said of the viewer: "the subdivision model is not bad."

## Notes for the next contributor

- **Observations.**
  - In the viewer at level 3, look from the front and the 3/4 view. The cap rim, the trouser rolls and the plinth have clean loops of edges.
  - The beard edge and the cuffs do not, and the creases are softer than on the original ("O" in the viewer).
  - [`retopo/RETOPO-QUADWILD-2.jpg`](retopo/RETOPO-QUADWILD-2.jpg) shows the crease lines in red.
- **Discoveries.**
  - Image-to-3D from the three sheet views gave the right figure on the first run, which ten hand-built turns had not.
  - The detail it lacks is limited by its grid size, not by smoothing. A finer decode only smooths it more.
  - On a soft generated mesh, creases found from the angle between triangles break into dashes. Curvature measured over a wider patch, with the gaps bridged, gives continuous lines.
  - Flipped quads in the cage were shape problems that can be relaxed away, not knots in the wiring.
  - Fitting a separately generated head failed every time, because of registration.
- **Suggested improvement.** Start from `retopo/B_quadwild_creases_fixed.obj` and mark the remaining creases by hand in Blender: the beard edge, the cuffs and the eye sockets. Add those lines to the crease file that step 3 of `run_quadwild.sh` writes, then rerun steps 4–8. It worked if, in the viewer's level-3 wireframe, the beard edge and each cuff are single loops and the level-3 side view looks as crisp as the original.

---

Claude Code with Claude Opus 5.5 (this run). The coordinator thread also used Claude Opus 5.5 and Claude Fable 5.2. Directed by Arne. Tools: Hunyuan3D-2mv and Hunyuan3D-2.1, TRELLIS.2 through trellis-mac, QuadriFlow, Instant Meshes, QuadWild-BiMDF, and Blender `bpy`.
