import copy, json, unittest
from pathlib import Path
from character_board import validate
BASE=json.loads((Path(__file__).parents[1]/"examples/combined_board.json").read_text())
class ContractTests(unittest.TestCase):
    def data(self): return copy.deepcopy(BASE)
    def block(self,d,key):
        r=validate(d);self.assertEqual(r["status"],"BLOCKED");self.assertTrue(any(key in x for x in r["errors"]),r)
        self.assertFalse(r["visual_verified"])
    def test_combined(self):
        r=validate(self.data()); self.assertEqual(r["status"],"PREFLIGHT_READY");self.assertFalse(r["visual_verified"])
    def test_native_route(self):
        d=self.data();d["board"]["mask_route"]="native";self.assertEqual(validate(d)["status"],"PREFLIGHT_READY")
    def test_independent_head(self):
        d=self.data();b=d["board"];b["kind"]="head_only";b["mask_route"]="none";b["cells"]=b["cells"][:4];b["references"]=b["references"][:1]
        self.assertEqual(validate(d)["status"],"PREFLIGHT_READY")
    def test_independent_body(self):
        d=self.data();b=d["board"];b["kind"]="body_only";b["mask_route"]="none";b["cells"]=b["cells"][4:];b["references"]=b["references"][1:]
        for x in b["cells"]: x["mask"]="none"
        self.assertEqual(validate(d)["status"],"PREFLIGHT_READY")
    def test_wrong_schema(self):
        d=self.data();d["schema"]=True;self.block(d,"schema")
    def test_missing_cell(self):
        d=self.data();d["board"]["cells"].pop();self.block(d,"exactly four")
    def test_swapped_angles(self):
        d=self.data();c=d["board"]["cells"];c[2],c[3]=c[3],c[2];self.block(d,"order")
    def test_mirrored(self):
        d=self.data();d["board"]["cells"][2]["mirrored"]=True;self.block(d,"mirroring")
    def test_mask_back(self):
        d=self.data();d["board"]["cells"][5]["mask"]="white_head_interior";self.block(d,"mask responsibility")
    def test_rear_hair_preserved(self):
        d=self.data();d["board"]["cells"][5]["preserve_rear_head_and_hair"]=False;self.block(d,"rear head and hair")
    def test_rear_hair_length_relation(self):
        d=self.data();d["board"]["cells"][5].pop("preserve_hair_body_relation");self.block(d,"rear hair length")
    def test_mask_head(self):
        d=self.data();d["board"]["cells"][0]["mask"]="white_head_interior";self.block(d,"mask responsibility")
    def test_missing_body_mask(self):
        d=self.data();d["board"]["cells"][4]["mask"]="none";self.block(d,"mask responsibility")
    def test_cropped_body(self):
        d=self.data();d["board"]["cells"][6]["framing"]="head_short_neck";self.block(d,"framing")
    def test_outline(self):
        d=self.data();d["board"]["cells"][7]["preserve_head_outline"]=False;self.block(d,"outline")
    def test_whole_head_removed(self):
        d=self.data();d["board"]["cells"][4]["whole_head_removed"]=True;self.block(d,"whole head")
    def test_no_proportion(self):
        d=self.data();d["board"]["cells"][4].pop("preserve_body_proportion");self.block(d,"body proportions")
    def test_no_silhouette(self):
        d=self.data();d["board"]["cells"][4]["preserve_body_silhouette"]=False;self.block(d,"body silhouette")
    def test_no_wardrobe(self):
        d=self.data();d["board"]["cells"][4]["preserve_wardrobe"]=False;self.block(d,"wardrobe retained")
    def test_wrong_ref_identity(self):
        d=self.data();d["board"]["references"][0]["character_id"]="other";self.block(d,"identity/form mismatch")
    def test_wrong_form(self):
        d=self.data();d["board"]["cells"][1]["form"]="other";self.block(d,"identity/form mismatch")
    def test_missing_ref(self):
        d=self.data();d["board"]["cells"][1]["reference_ids"]=["unknown"];self.block(d,"reference ids")
    def test_wrong_role(self):
        d=self.data();d["board"]["cells"][1]["reference_ids"]=["fictional-body-board"];self.block(d,"required reference role")
    def test_unapproved_ref(self):
        d=self.data();d["board"]["references"][0]["authorized"]=False;self.block(d,"authorized")
    def test_patch_wrong_scope(self):
        d=self.data();d["board"]["patch_scope"].append("body/back");self.block(d,"patch scope")
    def test_patch_outbound_instructions(self):
        d=self.data();d["board"]["external_mask_instructions"]=True;self.block(d,"clean base")
    def test_patch_original(self):
        d=self.data();d["board"]["original_preserved"]=False;self.block(d,"preserves original")
    def test_background(self):
        d=self.data();d["board"]["background"]="#EEEEEE";self.block(d,"white background")
    def test_labels(self):
        d=self.data();d["board"]["unlabeled"]=False;self.block(d,"no labels")
    def test_prop(self):
        d=self.data();d["board"]["no_independent_props"]=False;self.block(d,"props separate")
    def test_no_light_change(self):
        d=self.data();d["board"]["preserve_lighting_material"]=False;self.block(d,"light/material")
    def test_synthetic_pixel_diff(self):
        from examples.mask_diff import demonstrate
        rows=demonstrate()
        self.assertEqual(len(rows),8)
        for r in rows:
            expected=56 if r["row"]=="body" and r["view"]!="back" else 0
            self.assertEqual(r["changed_inside"],expected)
            self.assertEqual(r["changed_outside"],0)
            self.assertTrue(r["dimensions_unchanged"])
            self.assertTrue(r["contour_unchanged"])
    def test_invalid_root(self):
        self.block([],"root")
    def test_malformed_fields(self):
        d=self.data();d["board"]["references"][0]["roles"]=[{}];d["board"]["cells"][1]["angle"]={};self.block(d,"reference roles")
if __name__=="__main__":unittest.main()
