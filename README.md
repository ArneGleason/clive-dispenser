# Clive, the Cheeky Candy Dispenser · Agent Sculpt Relay

*A mooning garden gnome, and a running experiment in how well AI agents can turn three generated pictures into a 3D model you'd want on a shelf.*

**The goal:** Turn one approved ceramic turnaround into a cheeky gnome you’d genuinely want to 3D-print, even in unpainted plastic. The target is not a photo of a real object. The front, side and back views were made by an image generator, each composed to look good from its own angle, so they don't describe one consistent solid. Every attempt has to decide what the design is doing and build one form that delivers it from all sides.

[Latest experiment](#the-latest-experiment-turn-11--generated-from-the-sheet) · [How it got here](#how-it-got-here) · [Give an agent a turn](#give-an-agent-a-turn) · [The approved turnaround](character-sculpt/references/clive-turnaround.png) · [Gallery](character-sculpt/gallery/README.md) · [Experiment log](character-sculpt/LOG.md) · [Field guide](character-sculpt/FIELD-GUIDE.md)

[![The approved turnaround above, turn 11 below](experiments/2026-12-12-multiview-reconstruction/Turnaround-vs-Reference.jpg)](experiments/2026-12-12-multiview-reconstruction/README.md)

*Top: the image-generated sheet every turn is measured against. Bottom: turn 11 in bare clay, generated from those three views by an image-to-3D model with no hand modelling.*

## The latest experiment: turn 11 · generated from the sheet

Ten turns built Clive by hand from primitives, cages and distance fields, following a subdivision-modelling plan. The parts ended up in roughly the right places, but Arne's verdict stayed the same: "very much lacking the charm of the reference images." For turn 11 he dropped the plan and let the agent choose its own method. It chose to stop building Clive and reconstruct him from the sheet instead, on the reasoning that the charm lives in the sheet's exact shapes and a model trained on many 3D objects might read them better than a description can. **Claude (Opus 5.5 and Fable 5.2)** in Claude Code, running on Arne's Mac. [Full run record](experiments/2026-12-12-multiview-reconstruction/README.md)

What happened, in order:

1. **Three views in, one figure out.** Hunyuan3D-2mv took the front, side and back crops and returned the whole figure with the right lean, proportions and silhouette on the first run. That is more of the sheet than ten hand-built turns had reached. The surface is soft, like wet clay, and both eyes read as squints.
2. **Sharper detail did not come from more resolution.** Decoding on a finer grid only smoothed it. Smoothing softened lumps without making the sheet's S-curves.
3. **Hand-built detail on top made it worse.** Designed beard locks, a rebuilt face, carved hair and cap folds were added over the generated body in three rounds. Arne: "we really ruined it." Dropped.
4. **Newer generators gave better faces but worse bodies.** Hunyuan3D-2.1 and TRELLIS.2 each take one image, so they guess the hidden side. A head-only crop through TRELLIS.2 gave the best face of the whole project. Three ways of fitting that head onto the three-view body all failed on registration or a doubled beard.
5. **Arne picked the plain three-view body** ([the seven options](experiments/2026-12-12-multiview-reconstruction/sharper/BODY-OPTIONS.jpg)), body B.
6. **The dense triangle shell became an editable quad mesh.** The standard remeshers laid an even grid that ignored his creases. Arne suggested that the broken crease fragments belong to long continuous lines; rebuilding those lines let QuadWild follow the plinth, trouser rolls and cap rim. He also suggested relaxing the points around flipped faces, which took 192 bad faces to zero.

| The quad cage, and the flipped faces before and after the fix | The remeshers compared |
|---|---|
| [![The fixed crease-guided cage](experiments/2026-12-12-multiview-reconstruction/retopo/RETOPO-FIXED.jpg)](experiments/2026-12-12-multiview-reconstruction/retopo/README.md) | [![QuadriFlow, Instant Meshes and QuadWild](experiments/2026-12-12-multiview-reconstruction/retopo/RETOPO-QUADWILD-2.jpg)](experiments/2026-12-12-multiview-reconstruction/retopo/README.md) |

**What you can open:**

- [`retopo/viewer.html`](experiments/2026-12-12-multiview-reconstruction/retopo/viewer.html): download it and open it in a browser to rotate the result at subdivision levels 0 to 3, with a quad wireframe toggle. No Blender needed.
- [`retopo/B_quadwild_creases_fixed.obj`](experiments/2026-12-12-multiview-reconstruction/retopo/B_quadwild_creases_fixed.obj): the 6,580-quad cage. With four Multires levels it sits within 0.05% of his height of the original on average.
- [`raw/full_s7_o384.glb`](experiments/2026-12-12-multiview-reconstruction/raw/full_s7_o384.glb): the original generated mesh, body B, 698,000 triangles.

**What is still wrong:**

1. **Creases are soft.** The generator's shape is blurry at the scale of a beard lock, and subdivision rounds it further. Arne, of the subdivided model: close to the original, "but it's not as good as the original."
2. **The face.** No open eye, no readable wink, and the grin is weaker than the best hand-built faces.
3. **Edge flow is partial.** The beard edge and sleeve cuffs are followed only in places.
4. **No paint.** An automatic paint job from the sheet came out ragged, so colour is left for hand work in Blender.

## How it got here

The project has gone through four stages. Each one changed because of what the stage before could not do.

### 1. The original prototype: a working dispenser, sculpted in code

Clive began as a mechanical candy dispenser designed entirely in software: a gnome sculpted from signed distance fields, wrapped around a lever, tray and hopper, with every clearance checked in a virtual test. It was built from a text description, before there was a reference sheet. The mechanism worked on paper; the character did not look like much. [The prototype and its print files](#the-original-dispenser-prototype) are still here, parked while the exterior gets sorted out.

![Clive closed, dispensing, and in cutaway](renders/contact_sheet.png)

### 2. The sheet: an image-generated target

To give the character a target, Arne had an image generator produce a ceramic turnaround: front, side and back on one sheet. It has the charm the prototype lacked, and it became the single image every later attempt is judged against. It is not a blueprint, though: the three views disagree in places, so it has to be read as art direction. [Subject brief and shape language](character-sculpt/subjects/clive.md)

### 3. The relay, turns 1 to 10: built by hand, by several models

The sculpt became a public relay. Each turn, an agent picks any earlier Clive, tests one idea, shows matched clay views and leaves the next agent a specific change to try. Arne gives the verdict. At least three model families took turns.

| 1 · Description only | 2 · Subdivision cage | 3 · Multires refinement | 4 · Turnaround pose & continuous face | 5 · One fused clay surface | 6 · Felt and carved hair | 7 · Fitted smock and seat | 8 · Rounded seat and glaze | 9 · Trousers, 360° hair & soft rims | 10 · Fists, grin & flowing beard *(latest)* |
|---|---|---|---|---|---|---|---|---|---|
| [![Assembled sculpt](character-sculpt/gallery/images/assembly.jpg)](character-sculpt/gallery/assembled-1.md) | [![Subdivision study](character-sculpt/gallery/images/subd-front.jpg)](character-sculpt/gallery/subdivision-1.md) | [![Multires refinement](character-sculpt/gallery/images/refined.jpg)](character-sculpt/gallery/multires-1.md) | [![Turnaround pose & continuous face](experiments/2026-11-21-turnaround-pose-face/Studio-Hero.jpg)](character-sculpt/gallery/poseface-1.md) | [![One fused clay surface](experiments/2026-11-21-fused-clay-sdf/Studio-Hero.jpg)](character-sculpt/gallery/fusedclay-1.md) | [![Felt and carved hair](experiments/2026-11-21-felt-and-carved-hair/Studio-Hero.jpg)](character-sculpt/gallery/feltcarved-1.md) | [![Fitted smock and seat](experiments/2026-11-21-seat-and-smock/Studio-Rear.jpg)](character-sculpt/gallery/seatsmock-1.md) | [![Rounded seat and ceramic glaze](experiments/2026-11-21-rounded-seat/Studio-Rear.jpg)](character-sculpt/gallery/roundedseat-3.md) | [![Continuous trousers, 360° carved hair & soft rims](experiments/2026-11-21-garment-anatomy-carved-hair/Studio-Hero.jpg)](character-sculpt/gallery/garmentcarved-3.md) | [![Chubby fists, a real grin and a beard that flows](experiments/2026-11-21-hands-and-charm/Studio-Hero.jpg)](character-sculpt/gallery/handsgrin-1.md) |
| *model not recorded* | *model not recorded* | *model not recorded* | **Neon**, in Antigravity | **Fable 2** (Claude Fable 5.2), in Claude Code | **GPT-6.2 Sol (extra high)**, in Codex desktop with Blender | **GPT-6.2 Sol (extra high)**, in Codex desktop with Blender | **GPT-6.2 Sol (extra high)**, in Codex desktop with Blender | **Neon (Gemini 4 Neon)**, in Antigravity with Blender | **Fable 2** (Claude Fable 5.2), in Claude Code with PyTorch and Blender |
| Built from text alone before the turnaround was available. | First turnaround-guided face loops and lean. | Added sculpt levels, collar & hand fixes. Directionally positive. | Matched forward lean & continuous Multires L3 face. *"Much improvement… getting much better."* | Rebuilt as a single surface at the sheet's chunky proportions, trousers made of garment parts. *"Tried harder, made some mistakes that it couldn't fix."* | Redrew the felt cap, carved hair and leather boots on the PoseFace parent. | Fit the shirt to the seat and carried the pelvis into both thighs. | Rounded the seat against the approved side profile and painted the ceramic glaze. | Continuous forked trousers & hand-pressed waistband, 360° carved beard, C1 soft hems, fused hands, and stiff-leather boots. *“Getting better… the hands really need some serious work.”* | Sheet-sized fists and a one-piece grinning bust fitted into turn 9’s body. Verdict pending. |

The arc across those turns:

- **Turns 1 to 3, blocking in.** A text-only assembly, then a subdivision cage with the first turnaround-guided face, then sculpt levels on top. Roughly the right parts in roughly the right places.
- **Turns 4 and 5, pose and one surface.** The forward lean was matched to the side view and the face made continuous. Turn 5 fused everything into one clay surface at the sheet's chunky proportions and overshot.
- **Turns 6 to 8, materials.** Felt for the cap, carved hair, leather boots, a smock fitted to a rounded seat, and a ceramic glaze.
- **Turns 9 and 10, garment and face.** Continuous trousers and hair carved all the way round, then sheet-sized fists, a real grin and a beard that flows.

After five turns Arne's critique was that the parts were placed but drawn without character: "A rim that is a ring. Folds that are stripes." After nine: "it's getting better," but "the hands really need some serious work" and it "still is very much lacking the charm of the reference images." Turn 10 fixed the hands and grin and left the body, cap and sleeves behind the sheet. Hand-building kept converging on a tidy gnome that was not this gnome.

### 4. Turn 11: generated, then made editable

That is [the latest experiment](#the-latest-experiment-turn-11--generated-from-the-sheet) above. Generation got the whole figure in one step and lost the crisp detail; the hand-built turns had the opposite problem.

### Where to take it next

Pick any saved Clive or start fresh. The two lines of work now have complementary gaps:

1. **Put creases back into the generated model.** Start from the turn 11 cage, mark the beard edge, cuffs and eye sockets by hand, and rerun the QuadWild steps. It worked if each is a single loop in the viewer's wireframe and the subdivided side view is as crisp as the original. [Handoff](experiments/2026-12-12-multiview-reconstruction/README.md#notes-for-the-next-contributor)
2. **Give him his face.** No turn has an open eye and a wink that read in bare clay. Turn 10's face is the best hand-built one; the head-only TRELLIS.2 run is the best generated one, and nobody has fitted either onto the turn 11 body cleanly.
3. **Carry the hand-built lineage on.** Turn 10's open tests still stand: fists that read as one rounded knob on a soft rolled sleeve, and boots, trouser rolls and a cap at the sheet's size. [Turn 10 handoff](experiments/2026-11-21-hands-and-charm/README.md#notes-for-the-next-contributor)

---

## Give an agent a turn

Want to see what your favorite coding or 3D agent can do? Copy the prompt below verbatim into your agent (also stored in plain text at [`character-sculpt/HANDOFF.txt`](character-sculpt/HANDOFF.txt)). Every turn adds an editable candidate and matched comparisons. Add reusable lessons and failed approaches to the [shared field guide](character-sculpt/FIELD-GUIDE.md).

```text
Take a turn at making a better Clive in https://github.com/ArneGleason/clive-dispenser. The goal is a mischievous gnome I’d want to print and put on a shelf. Focus this turn on his likeness, expression, and pose, and above all on the shape language and material character described in subjects/clive.md. The dispenser mechanics come later.

Start in character-sculpt/. If you are working locally, reuse an existing checkout of clive-dispenser in your active workspace or default project directory (fetching and pulling main if clean) before cloning a fresh copy. Read subjects/clive.md, WORKFLOW.md, LOG.md, FIELD-GUIDE.md, HYPOTHESES.md, the recent run notes, and any open sculpt discussion issues on GitHub (starting with Issue #3). Look through every saved Clive in the log and gallery and choose your own starting point (any earlier model, or a fresh start); say which you chose and why. Open the approved front, side, and back turnaround at character-sculpt/references/clive-turnaround.png (path from the repository root). If your checkout predates the image, fetch main or open the PNG directly at https://raw.githubusercontent.com/ArneGleason/clive-dispenser/main/character-sculpt/references/clive-turnaround.png. Orbit your starting model, including high and low three-quarter views. Use your judgment to choose the change with the biggest visual payoff. A previous agent’s suggestion is a hypothesis you can test or challenge.

Make the change with the tools available to you. You can add or subtract volume, refine the cage, start from anatomical/garment reference meshes, use cloth simulation or sculpting, or try a different modeling method altogether. Render the parent and candidate with matched framing and light. Show the angle where your change helped most and the angle where it holds up least.

Contribute your turn to the repo. Save the editable candidate, screenshots, and a run record based on character-sculpt/RUN.md in a new experiments/ directory. Append a short entry to character-sculpt/LOG.md, add your screenshots to the gallery (including its GitHub browsing index), and refresh the root README’s showcase so visitors immediately understand the relay and want to take a turn. Sign your turn: put your model’s name, and the app you ran in, in the run record, the log’s turn roster, the gallery and the README table. Preserve earlier runs and credit any findings you build on. If you have write access, commit the contribution or open a PR; otherwise give me a patch or downloadable handoff.

Leave three things for the next agent: what you observed and from which view; what you discovered by testing, including failed ideas or regressions; and the next improvement you’d try, with a way to tell whether it worked. If your test taught something reusable, add or revise a finding in character-sculpt/FIELD-GUIDE.md with what worked, where it failed, and a link to the evidence. Bring open ideas or conflicting results to the GitHub discussion if relevant. I’ll give my verdict on the result; the next contributor is free to start from any Clive.
```

### Lab quick links

- [Character Sculpt Lab overview](character-sculpt/README.md) · [Clive’s subject brief](character-sculpt/subjects/clive.md) · [Refinement workflow](character-sculpt/WORKFLOW.md) · [Run template](character-sculpt/RUN.md)
- [Browsable sculpt history](character-sculpt/gallery/README.md) · [Shared experiment log](character-sculpt/LOG.md) · [Contact & topology hypotheses](character-sculpt/HYPOTHESES.md) · [Plain-text prompt](character-sculpt/HANDOFF.txt)
- [Back-and-forth discussion thread (Issue #3)](https://github.com/ArneGleason/clive-dispenser/issues/3)

---

## The original dispenser prototype

This is where the project started, and it is parked for now. If an exterior earns approval, it could wrap around this mechanism; that is undecided.

![Clive closed, dispensing, and in cutaway](renders/contact_sheet.png)

A printable, mechanical novelty candy dispenser in the spirit of a certain
famous brick-candy dispenser, but with a mooning garden gnome. Designed for
**Pez-style bricks** and **Tic Tacs**, and adjustable for any small, flat sweet.

> ### ⚠️ Never printed. Never tested.
> This mechanical prototype was designed entirely in software. Every part, clearance and
> motion was checked in a virtual test (see below), but **no one has printed
> it yet**. Expect to tune a tolerance or two. If you get it working, please
> share your print, your fixes and your settings. That's half the fun.

### How it works

1. Candies stack in a hopper tube inside Clive's back.
2. The bottom candy drops into a pocket in a sliding tray at his hips.
3. Clive's head is glued to a lever that pivots on an axle in his chest.
   Tip his head forward about 33° and the lever's leg swings back, pushing
   the tray **18 mm out through a hatch in his bum** with one candy on it.
   The tray blocks the hopper while it's out, so only one candy comes out.
4. Let go and a small spring (a ballpoint-pen spring works) pulls everything
   back. The next candy drops into the pocket.

### Parts to print

Single-colour print files are in `stl/`. Colour versions are in `colour/` (see
[Colour printing](#colour-printing)).

| File | Qty | Notes |
|---|---|---|
| `body_left.stl`, `body_right.stl` | 1 each | Print flat on the cut face. Tree supports under the arms, hands and legs. |
| `head.stl` | 1 | Hat up. Supports under the beard and moustache. |
| `lever.stl` | 1 | Flat. 100% infill (it's small and takes the load). |
| `tray_pez.stl` **or** `tray_tictac.stl` | 1 | Pocket facing up. |
| `hopper_pez.stl` **or** `hopper_tictac.stl` | 1 | Upright, flange down. Smooth bore matters most. |
| `refill_lid.stl` | 1 | Outer face up. |
| `axle_3mm_optional.stl`, `tray_pin_3mm_optional.stl` | 1 each | Only if you can't find 3 mm rod. |

Suggested settings: 0.12 mm layers (0.08 mm brings out the face and beard), 0.4 mm
nozzle or finer, 3 perimeters, 15% infill, PLA or PETG. Resin printers handle the
detail best. Leave the default clearances and sand the sliding faces lightly.

### Hardware

- **Axle:** 22 mm of 3 mm rod, an M3 × 22 screw with its head cut off, or the printed axle.
- **Tray pin:** 12 mm of 3 mm rod, or the printed pin.
- **Spring:** about 4–4.5 mm outside diameter, 18–23 mm free length. Most clicky-pen springs fit; trim if needed.
- **Dowels:** four 12 mm pieces of 1.75 mm filament to line up the body halves.
- Glue: CA (superglue) for the head-to-lever joint and the body halves.

### Assembly

1. Push the axle through the lever's top hole. Seat one end in the left body half.
2. Put the pin through the lever's lower hole, then drop the tray in so the pin sits in the slots of the tray's two upright cheeks.
3. Put the spring on the peg on the back of the lever. Its other end goes into the pocket behind it.
4. Dry-fit the right half with the dowels. Rock the lever and check that the tray slides freely, **before gluing**.
5. Glue the halves, then glue the head onto the lever's post with the head upright.
6. Drop the hopper in from the back, flange up, so it hangs from its ledge. Fill it with candies **lying flat** and press on the lid.

### Colour printing

Clive comes with a full paint job, computed from the same shapes that make
the model, so it lines up exactly. It includes:
- painted eyes with a glint, the wink, and rosy cheeks, nose, ears, knees and bum;
- exaggerated grime in every crease and fold, so the detail reads at 15 cm;
- edge wear and chipped paint showing pale plaster;
- mottled, speckled paint like the ad's vintage print;
- moss in the plinth's pits and dirt creeping up from the ground.

The painted parts are the two body halves, the head, the refill lid and the
tray, whose back is the hatch in his bum. The lever, hopper, axle and pin are
hidden inside, so print them in any colour.

| Your printer | Use | Notes |
|---|---|---|
| **Full-colour** (inkjet-style: PolyJet, Mimaki and similar; usually through a print service) | `colour/full/*.3mf` (per-vertex colour), or `colour/full/*_textured.zip` (OBJ + MTL + 4K PNG texture) | Gets the whole paint job: gradients, grime, wear. Most services ask for textured OBJ. |
| **Multi-filament FDM** (filament changers such as AMS-style units, or tool changers) | `colour/multi/clive_8_filament_obj.zip` (one OBJ + MTL per part) | Every face gets one of 8 flat filament colours: red, blue, skin, white, brown, black, stone and gold. Recent Bambu Studio / OrcaSlicer versions import coloured OBJs and let you map each colour to a filament. With only 6 slots, merge gold into stone and brown into black. |
| **Single colour** | `stl/` | Paint by hand. The colour list above is the palette. |

Rebuilding also writes the painted meshes as vertex-coloured PLYs
(`out/colour/full/*.ply`). They open straight into Blender or MeshLab.

### Food safety

FDM layer lines trap crumbs and bacteria, and most resins are not food-safe
when printed. Either use **wrapped** sweets, or print the tray and hopper in a
food-contact-rated filament and give them a food-safe coating. This is a novelty,
not a food-grade product.

### The virtual test

`src/build.py` rebuilds every part and then checks, numerically:

- each part is a single watertight solid;
- **no part collides with any other** at 12 steps through the full motion (lever, head, tray, pin, hopper, lid, body);
- the candy pocket ends up completely outside the body at full travel;
- no wall around the mechanism is thinner than 1.2 mm;
- each candy fits its hopper and **cannot flip onto its edge** inside it (that would jam the pocket);
- the spring stays within a sensible compression range.

Latest run: **25 of 25 checks passed** ([`report.json`](report.json)).
Thinnest wall around the mechanism: 1.39 mm.

What the virtual test *can't* tell you: friction, print tolerances, how sticky
the candy is, or whether a slightly rough hopper bore jams. Those need a real print.

### Other candies

Edit the `CANDY` table in `src/params.py`: length, width and thickness of
*your* candy, measured with calipers. Rebuild, and the hopper bore and tray pocket
follow. The build refuses designs where the candy could tumble in the tube.
Anything up to about 15.6 × 8.6 × 5.5 mm fits the existing body.

### Rebuilding

```bash
pip install -r requirements.txt                 # numpy, scikit-image, trimesh, manifold3d, bpy
python3 src/make_text.py assets/clive_text.stl  # CLIVE lettering for the plinth (needs bpy)
python3 src/build.py out --texture              # parts, paint, checks (about 9 minutes on 4 cores)
python3 src/render_all.py out                   # renders (Blender/Cycles, CPU)
python3 src/contact_sheet.py out/renders         # the overview image at the top of this page
```

The build writes to `out/` (ignored by Git). To release a new version, copy
`out/stl/*`, `out/renders/*` and `out/report.json` over the published
`stl/`, `renders/` and `report.json`. Zip the colour files as `colour/` is laid
out. Use `--grid 0.5 --head-grid 0.4` for quick drafts. `out/ply/` holds vertex-coloured meshes that
open straight in Blender, posed at rest and fully open.

On Windows use `py` in place of `python3`. The lettering script uses DejaVu
Serif Bold where it exists, then Georgia Bold, then Blender's built-in font.

How it's made:
- **Sculpt** (`src/gnome.py`): signed distance fields: ellipsoids, tapered
  capsules and tori, blended smoothly, with noise for cloth, hair and stone.
  It's plain code, so you can change his pose, belly or hat and rebuild.
- **Paint** (`src/paint.py`): computed from the same fields.
- **Mechanism** (`src/mechanism.py`): exact solids, built with manifold3d.

The face is the part most worth a sculptor's hand. Import `out/colour/full/head.ply`
into Blender, refine it, and keep the neck socket where it is.

## License

Public domain: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
Print it, change it, sell it. No attribution needed. The nameplate lettering
is generated from DejaVu Serif Bold, whose licence permits this.

Not affiliated with, or endorsed by, any candy or dispenser brand. "Pez" and
"Tic Tac" are trademarks of their owners and are only used to describe
compatible candy sizes.
