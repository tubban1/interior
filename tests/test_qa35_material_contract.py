"""Regression: QA35 materials must be present in every procedural branch, without importing bpy."""
import ast
import pathlib
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]

class QA35MaterialContractTests(unittest.TestCase):
    def test_mat_materials_are_registered_in_all_pbr_tables(self):
        tree=ast.parse((ROOT/"interior_engine/materials/pbr.py").read_text(encoding="utf-8"))
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="create")
        palette=next(n.value for n in fn.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="palette" for t in n.targets))
        names={"rubber_black","vinyl_charcoal","woven_binding_ink"}
        dictionaries=[palette]
        for node in ast.walk(fn):
            if isinstance(node,ast.Subscript) and isinstance(node.value,ast.Dict) and isinstance(node.slice,ast.Name) and node.slice.id=="name":
                keys={ast.literal_eval(k) for k in node.value.keys if k is not None}
                if keys & names: dictionaries.append(node.value)
        self.assertGreaterEqual(len(dictionaries),4,"palette plus scale/color/bump tables")
        for index,d in enumerate(dictionaries):
            keys={ast.literal_eval(k) for k in d.keys if k is not None}
            self.assertTrue(names<=keys,(index,sorted(names-keys)))

    def test_mat_contract_and_source_have_same_edge_enum(self):
        import json
        plan=json.loads((ROOT/"catalog/qa35_material_runtime_contract.v1.json").read_text(encoding="utf8"))
        tree=ast.parse((ROOT/"interior_engine/catalog/items/floor_mat.py").read_text(encoding="utf-8"))
        enum=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                  for t in n.targets if isinstance(t,ast.Name) and t.id=="EDGES")
        self.assertEqual(list(enum),plan["binding"]["enum"])
        self.assertEqual(plan["binding"]["default"],"rubber_black")
        self.assertFalse(plan["backing"]["certified_non_slip"])

if __name__=="__main__": unittest.main()
