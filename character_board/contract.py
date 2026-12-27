"""Validate declared metadata. No image analysis, rendering or model calls."""
from typing import Any

ANGLES = ("front", "back", "left_profile", "right_profile")
ROWS = ("head", "body")
ROLES = {"head_identity", "body_proportion", "wardrobe", "lighting_material"}

def validate(data: Any) -> dict:
    errors: list[str] = []
    def check(condition, field):
        if not condition: errors.append(field)
    def string(x): return isinstance(x, str) and bool(x.strip())
    def unique_strings(x): return isinstance(x, list) and all(string(v) for v in x) and len(set(x)) == len(x)
    def obj(x): return x if isinstance(x, dict) else {}
    def items(x): return x if isinstance(x, list) else []
    if not isinstance(data,dict):
        return {"status":"BLOCKED","errors":["root must be an object"],"visual_verified":False}
    check(type(data.get("schema")) is int and data["schema"]==1,"schema must be 1")
    character = obj(data.get("character"))
    identity = character.get("id")
    form = character.get("form")
    stage = character.get("stage")
    check(all(string(x) for x in (identity,form,stage)), "character identity, form, stage required")
    board = obj(data.get("board"))
    kind=board.get("kind")
    check(kind in ("combined","head_only","body_only"),"board.kind must be combined/head_only/body_only")
    rows=ROWS if kind=="combined" else ("head",) if kind=="head_only" else ("body",)
    route=board.get("mask_route")
    check(route in (("native","local_patch") if kind=="combined" else ("none",)),"mask_route incompatible with board kind")
    check(board.get("background")=="#FFFFFF" and board.get("opaque") is True,"opaque white background")
    check(board.get("format")=="PNG" and board.get("color_space")=="sRGB","lossless PNG sRGB target")
    check(board.get("unlabeled") is True and board.get("no_dividers") is True,"no labels/dividers")
    check(board.get("no_independent_props") is True,"independent props separate")
    check(board.get("preserve_lighting_material") is True,"preserve same-version light/material")
    refs=items(board.get("references"))
    refmap={}
    for i,r in enumerate(refs):
        r=obj(r); label=f"reference[{i}]"
        rid=r.get("id"); roles=r.get("roles")
        check(string(rid) and rid not in refmap,label+" unique id")
        check(r.get("character_id")==identity and r.get("form")==form,label+" identity/form mismatch")
        check(r.get("usable") is True and r.get("authorized") is True,label+" declared usable and authorized")
        check(unique_strings(roles) and bool(roles) and set(roles)<=ROLES,label+" reference roles")
        if string(rid): refmap[rid]=r
    if "head" in rows: check(any("head_identity" in items(r.get("roles")) for r in refmap.values()),"head reference role missing")
    if "body" in rows: check(any("body_proportion" in items(r.get("roles")) for r in refmap.values()),"body proportion reference role missing")
    cells=items(board.get("cells"))
    check(len(cells)==len(rows)*4,"exactly four views per requested row required")
    seen=set()
    for i,c in enumerate(cells):
        c=obj(c); row=c.get("row"); angle=c.get("angle"); label=f"cell[{i}]"
        expected=(rows[i//4],ANGLES[i%4]) if i<len(rows)*4 else ("invalid","invalid")
        check((row,angle)==expected,label+" order must front/back/left/right on both rows")
        if isinstance(row,str) and isinstance(angle,str):
            check((row,angle) not in seen,label+" duplicate view")
            seen.add((row,angle))
        check(c.get("character_id")==identity and c.get("form")==form,label+" identity/form mismatch")
        check(c.get("mirrored") is False,label+" no mirroring")
        check(c.get("mask") == ("white_head_interior" if kind=="combined" and row=="body" and angle!="back" else "none"),label+" mask responsibility")
        check(c.get("framing")==("head_short_neck" if row=="head" else "full_head_to_feet"),label+" framing")
        check(c.get("preserve_head_outline") is True,label+" head outline retained")
        check(c.get("whole_head_removed") is False,label+" whole head must never be removed/cropped")
        if row=="body":
            check(c.get("preserve_body_proportion") is True,label+" body proportions retained")
            check(c.get("preserve_body_silhouette") is True,label+" body silhouette retained")
            check(c.get("preserve_wardrobe") is True,label+" wardrobe retained")
            if angle=="back":
                check(c.get("preserve_rear_head_and_hair") is True,label+" original rear head and hair retained")
                check(c.get("preserve_hair_body_relation") is True,label+" rear hair length, endpoints and body relation retained")
        rr=c.get("reference_ids")
        check(unique_strings(rr) and bool(rr) and all(r in refmap for r in rr),label+" reference ids")
        if unique_strings(rr):
            role="head_identity" if row=="head" else "body_proportion"
            check(any(role in items(refmap.get(r,{}).get("roles")) for r in rr),label+" required reference role")
    if kind=="combined" and route=="local_patch":
        check(board.get("external_mask_instructions") is False,"local patch route sends clean base, not mask instructions")
        check(board.get("original_preserved") is True,"patch route preserves original")
        check(board.get("patch_scope")==["body/front","body/left_profile","body/right_profile"],"patch scope only three body heads")
    return {"status":"PREFLIGHT_READY" if not errors else "BLOCKED","errors":errors,"visual_verified":False,
        "next_step":"human review actual pixels, reference rights and visual consistency" if not errors else "resolve listed metadata failures"}
