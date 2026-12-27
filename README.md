# Character Board Skill

**Consistent visual reference boards for game and film characters.** A portable
text workflow plus a lightweight Python preflight for four-view character
reference plans. The checker does not generate images, edit pixels or approve
an identity.

[Quick start](#quick-start) · [Board types](#board-types) · [Contract](#contract) · [Workflow](#workflow) · [Limits](#limits) · [中文说明](#中文说明)

## Why this exists

| Problem | Contract |
|---|---|
| Changing faces, costumes or proportions between angles | One character/form and explicit reference roles |
| Missing or duplicated side views | Fixed four directions; no mirroring |
| Face reference noise in a full-body row | Combined-board-only head-interior isolation |
| A crop or patch destroys original reference | Full silhouette, original preservation and explicit edit scope |
| An image looks convincing but still breaks the brief | Deterministic metadata check followed by human pixel review |

For concept artists, character designers, storyboard teams and image-generation
workflows that need reusable identity references independent of image provider.

## Why selective interior masking?

For a multi-view image model, the high-detail upper row carries the intended
facial identity. The full-body row carries the head silhouette, head-to-body
ratio, overall silhouette, anatomy/proportions and wardrobe. A lower-resolution
face can compete with the upper close-up. Selectively replacing only the
designated interior pixels inside the lower head contour reduces that competing
facial information while preserving the full head geometry and body reference.
Do not erase the outer head, crop it away or alter the body. The upper row
remains unmasked. **The lower true-back view must remain completely unmasked:** the cropped upper head image cannot capture long hair or twin-tail length, the ends against shoulders/back/waist, or their relationship to overall body silhouette. Preserve the whole rear hairstyle, its length and endpoints, and rear-head details; never mask the lower back or cover its hair.

This is an author-developed reference design mechanism and practical workflow
experience, **not a guarantee of attention weighting or identity consistency
for every model**. The synthetic schematic illustrates the information roles;
the validator checks declarations, not model behavior or pixels.

## Board types

![Schematic of four orthogonal views on each row; only combined lower front, left and right head interiors are masked](docs/board-layout.svg)

The diagram marks green correct interior-only masking versus red whole-head removal and rear-hair masking, using callouts to show which information each mistake destroys. It is a **synthetic, annotated instructional diagram**, not an
accepted character asset. Actual delivery artwork has no visible labels or
dividers.

| Type | Columns | Mask |
|---|---|---|
| head_only | front, back, character-left profile, character-right profile | None |
| body_only | same four true orthogonal views, full head to feet | None |
| combined | head row then body row, identical column order | Only bottom front, left and right head interiors; bottom true back stays entirely original, preserving complete hairstyle and hair–body relationship |

Use independent full-body then head board when building a new complete set.
A combined board complements rather than replaces the source boards. If a
provider cannot reliably perform the mask, request the clean board without
mask-related instructions, then patch the three lower head interiors locally.

### Synthetic pixel-difference demonstration

Run a tiny, fully fictional 32×48 per-view pixel fixture:

```sh
python3 -B -m examples.mask_diff
```

Actual output summary (computed from in-memory RGB arrays; no image files):

| View | Changed inside designated interior | Changed outside | Contour and dimensions unchanged |
|---|---:|---:|---|
| Upper four (each) | 0 | 0 | Yes |
| Lower front | 56 | 0 | Yes |
| Lower left and right (each) | 56 | 0 | Yes |
| Lower rear, including fictional long hair | 0 | 0 | Yes |

The known 7×8 permitted interior is white-filled only on lower front and
profiles. The difference calculation demonstrates the preservation mechanism
when a correct explicit boundary is supplied, **not** automatic segmentation,
image editing of actual boards or model restoration accuracy. The core
validator remains metadata-only.

## Quick start

Python 3.10+, standard library only. From the repository root:

```sh
python3 -B -m character_board examples/combined_board.json
python3 -B -m unittest discover -s tests -v
```

Expected successful output:

```json
{
  "status": "PREFLIGHT_READY",
  "errors": [],
  "visual_verified": false,
  "next_step": "human review actual pixels, reference rights and visual consistency"
}
```

A malformed or conflicting plan returns exit 1 and BLOCKED, with the failed
field or invariant. A successful plan returns exit 0, never visual_verified=true.

## Contract

See the complete [fictional board input](examples/combined_board.json).
JSON schema version 1. Fields are caller declarations, not proof.

| Input | Main fields | Output/check |
|---|---|---|
| character | id, form, stage | Nonempty identity/version/stage |
| board | kind, mask_route, background, opaque, format, color_space | Valid board type, pure white opaque PNG sRGB target |
| board presentation | unlabeled, no_dividers, no_independent_props, preserve_lighting_material | All true |
| references[] | id, character_id, form, roles, usable, authorized | Unique same-form reference IDs; declared permission and suitability |
| cells[] | row, angle, character_id, form, mirrored, framing, mask, preserve_head_outline, whole_head_removed=false, body-row preserve_body_proportion/preserve_body_silhouette/preserve_wardrobe=true; rear body preserve_rear_head_and_hair/preserve_hair_body_relation=true; reference_ids | Four ordered views per row; same version; role match; correct intended framing/mask |
| local patch fields | external_mask_instructions=false, original_preserved=true, patch_scope | Exactly body/front, body/left_profile, body/right_profile |

Reference roles: head_identity, body_proportion, wardrobe, lighting_material.
Row-specific required reference roles are checked; additional role coverage
still needs a real reviewer. No image paths or input bytes are required.
Framing: head_short_neck or full_head_to_feet; mask: none or white_head_interior.
Combined board mask_route: native or local_patch; independent boards: none.

The validator exposes `character_board.validate(data)` and the CLI above.
Example refusal: if the body/back cell incorrectly requests mask
white_head_interior, errors include `cell[5] mask responsibility`.

```python
import copy, json
from pathlib import Path
from character_board import validate
plan = json.loads(Path("examples/combined_board.json").read_text())
assert validate(plan)["status"] == "PREFLIGHT_READY"
invalid = copy.deepcopy(plan)
invalid["board"]["cells"][5]["mask"] = "white_head_interior"
result = validate(invalid)
assert result["status"] == "BLOCKED"
assert "cell[5] mask responsibility" in result["errors"]
assert result["visual_verified"] is False
# Rear hair silhouette/length must be declared intact as well.
invalid = copy.deepcopy(plan)
invalid["board"]["cells"][5]["preserve_hair_body_relation"] = False
assert validate(invalid)["status"] == "BLOCKED"
```

## Workflow

1. **Choose** character/form and board type; reuse approved sources.
2. **Bind** identity, proportions, wardrobe and light/material roles from
   eligible, readable originals; mark gaps and do not invent missing views.
3. **Preflight** metadata before making the actual generation request.
4. **Generate clean or native-mask board** using an externally authorized
   workflow. For local patching, use a separate output copy and preserve original.
5. **Visually review** true orthogonal angles, pose/scale, cropped boundaries,
   actual pixels, original source consistency and mask-only pixel changes.
6. **Approve** only with the intended reviewer and preserve original + candidate.

[Portable visual workflow instructions](SKILL.md) contain framing, reference,
lighting/material, mask, pixel-review and approval details.

## Limits

This public edition is a new deterministic metadata validator abstracted from
an existing documented visual workflow. It does not render, call a model,
perform pixel-level mask operations, inspect images, verify actual uploaded
reference visibility, prove legal rights or establish visual quality. Input
booleans are declarations. Human review must independently verify actual
source rights, genuine orientation, consistency, and edit scope; a synthetic
test is not cross-IP visual validation. Never include private source images,
unreleased characters, copyrighted assets or credentials in public fixtures.

## 中文说明

角色板制作 Skill 的独立通用版，适用于头部四向、全身四向或上下双排头身合板。
固定正面、纯背、本人左真侧、本人右真侧；上排高细节承载面部身份，下排保留完整头部外轮廓、头身比例、体型和服装，减少低细节面部竞争信息。只允许合板下排正面和两侧的真实头
轮廓内部填白，背面和上排不遮罩。上排仅头部至短颈，不能显示长发或双马尾的实际长度及落于背部的位置；下排完整纯背必须保留头部与发束原状、长度、末端、背部和身体轮廓关系。先做结构预检，再由实际出图入口与人工核对
真实角色、像素和遮罩范围。预检通过不等于生图成功或视觉验收。

## License

MIT.
