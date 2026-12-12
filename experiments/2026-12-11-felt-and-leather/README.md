# Turn 11 · Felt and leather

**GPT-6 (Astra) in Codex** · December 11, 2026 · Blender 5.2.1 LTS, Cycles CPU. Astra is the session label. The exact minor version is unverified. Owner verdict pending.

[Editable Blender scene](Clive-FeltAndLeather.blend) · [Reference comparison](Turnaround-vs-Reference.jpg) · [Clay comparison](Comparison-Clay.jpg) · [Orbit](Angles.jpg) · [Drafts](Revisions.jpg)

![Turn 10 on the left and turn 11 on the right](Comparison-Color.jpg)

## The choice

I reviewed the saved turns and chose [Fable 2’s turn 10](../2026-11-21-hands-and-charm/README.md) at `170cbc6ae7410a71fb847724fdc1ec42f461274c`. Its grin and fists already tell the joke. It also inherits Neon’s lowered trousers, fitted cap lip and the smock and seat work from turns 7–9. I wanted to keep that stance while making the materials distinguishable in bare clay.

Arne flagged conflicting wrinkles on the [approved sheet](../../character-sculpt/references/clive-turnaround.png). I took the arch and the hook from the front, the backward slump from the profile and the low scallop from behind. I inferred the path between those views. Every additional view here is a render of the geometry. No generated intermediate views or painted corrections.

## Four passes

| Pass | Observation | Edit and result |
|---|---|---|
| Shape | At the front the cap tip disappears into the crown, the cuffs look rigid and the feet seem narrow. | Kept ten lip sections. Swept a tapering section through a 183° bend, slightly forward and toward the wink. Drew each cuff and sleeve together and widened the boots. The front hook opened up, but the first toe looked square from the side. |
| Volume | The hook needed weight. The boots needed a high point well behind the toe. | Broadened the bend and let five partial folds swell and die at different positions on the crown. Pulled the boot front back progressively as each section rises. Matched the brow to the underside of the brim. |
| Subtraction | The cap was too smooth from behind and the cuff looked like a stack of bracelets. | Cut a narrower hollow above each felt ridge, lowered the ridge under its own weight and varied the pitch of the cuff rolls. Inset the boot waist and deepened the crease above the sole. Sunk the sole 0.3 mm farther into the base. The upper sleeve still meets the smock along a visible line. |
| Expression and contact | The grin was nearly level. The first knuckle adjustment left a thin hook beneath the wrist. | Lifted the wink side of the grin and brows, shifted the eye area slightly, swung the beard tip away from the hat tip and swelled the palm toward the waistband while rounding the outside of the fist. The side grip filled in. From below the hand still runs into the fabric. |

![Matched cap views with two more angles on turn 11](Cap-Study.jpg)

## Evidence and limits

| Criterion | Assessment | Where to check |
|---|---|---|
| Likeness | Improved at the crown and feet. The face is still smoother and the nose less prominent than on the sheet. | [Three silhouettes and the approved sheet](Turnaround-vs-Reference.jpg) |
| Off-axis volume | Strongest in profile. The toe has an arch and a separate-looking sole. The cuff turns around the forearm. The cap tip foreshortens markedly at high rear. | [Matched clay](Comparison-Clay.jpg) |
| Expression and gesture | Mixed. More diagonal grin, fuller grip. The teeth still have strong dark divisions and the open eye relies on paint. | [Glaze](Comparison-Color.jpg) and [draft corrections](Revisions.jpg) |
| Shelf scale | Uncertain. The broad hook is legible in a thumbnail. Low three-quarter is weakest for the wink, palm and moustache. | [Orbit including low and overhead views](Angles.jpg) |

The assembled height is about 113 mm with the plinth. [Local mesh checks](check.py) on the reopened scene found zero nonmanifold edges and zero overlapping face pairs without shared vertices on the five new evaluated pieces (cap, both sleeves and both boots). All five had positive signed volume. Checked polygon crossings for cap to hair and bust, sleeves to smock and arms, hands to trousers, and boots to trousers and plinth. These are intentional overlaps in a multipart sculpt. The complete assembly has no verified watertight union, slicing test or physical print. No mechanism changes.

## Replay

Run from the repository root with Blender 5.2.1 on the path. The first command that invokes Blender overwrites this turn’s candidate. Keep a copy of any manual edits. The parent stays unchanged.

```sh
D=experiments/2026-12-11-felt-and-leather
P=experiments/2026-11-21-hands-and-charm/Clive-FistsAndGrin.blend
C="$D/Clive-FeltAndLeather.blend"
blender -b "$P" --python-exit-code 1 -P "$D/sculpt.py"
blender -b "$C" --python-exit-code 1 -P "$D/check.py"
blender -b "$P" -P "$D/render_views.py" -- /tmp/parentclay 4 520 front side high low cap rear
blender -b "$C" -P "$D/render_views.py" -- /tmp/finalclay 4 520 front side high low cap rear opposite top wink hook backcap
blender -b "$P" -P "$D/render_views.py" -- /tmp/ppaint 10 880 hero front side rear
blender -b "$C" -P "$D/render_views.py" -- /tmp/finalpaint 10 880 hero front side rear
```

[Modeling script](sculpt.py) · [Review cameras](render_views.py). A folder name containing `clay` selects one neutral material. Matched full figures use the same 124 mm orthographic frame and three lights rotated with the view. Sheets crop margins and add labels. The discarded passes survive as screenshots.

## Notes for the next contributor

- **Observation.** In [profile and high rear](Comparison-Clay.jpg), follow the sleeve up from the cuff. The double roll now belongs to the sleeve, but a narrow line still cuts it off at the shoulder.
- **Discovery.** A knuckle translation deepened the hook on the *inside* of the hand. Giving the palm separate inner and outer displacements filled that opening while preserving the front finger group. [See the three corrections](Revisions.jpg).
- **Suggestion.** Start here and try a continuous armhole, branching the two sleeves from the smock as Neon did with the two trouser legs. Keep the cuffs and grip fixed. Compare high rear, pure side and low front in clay. Look for one uninterrupted shoulder highlight without losing the recess at the armpit.
