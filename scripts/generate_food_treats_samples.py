#!/usr/bin/env python3
"""Generate one expected-valid Food & Treats sample workbook per Category Code branch.

Preserves VBA by loading/saving with openpyxl keep_vba=True and verifying
vbaProject.bin hash after save. Does NOT modify the immutable source.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "inputs/source/Blank_Chewy_PAF.xlsm"
OUT_DIR = ROOT / "generated/samples"
MAN_DIR = ROOT / "generated/manifests"
SUMMARY = json.loads((ROOT / "logs/analysis_summary.json").read_text())
BRANCHES = json.loads((ROOT / "truth/branch_catalog.json").read_text())["branches"]

# Validation Short Desc → Food & Treats row-4 key (OBSERVED mismatches)
SHORT_DESC_ALIASES = {
    "Packaging Type": "PackagingType",
    "Health Feature": "HealthFeature",
    "Caloric Content": "CaloricContent",
    "DentalFeatures": "Dental Features",
    "Dental Features": "Dental Features",
    "Food Texture": "FoodTexture",
    "Treat Type": "TreatType",
    "Treats Package Size": "TreatsPackageSize",
    "Package Count": "PackageCnt",
    "Veterinary Oral Health Council Approved?": "VOHC",
    "Product Weight Pounds": None,  # not on this sheet
    "ProductWeight": None,
    "Furniture Features": None,
    # All-rules for other sheets — ignored when not on Food & Treats
    "25B_Exempt": None,
    "ContainPyrethrins": None,
    "HPUS": None,
    "Herbal": None,
    "OM": None,
    "SDS": None,
    "RecyclingLimitation": None,
    "VetAuthorization": None,
    "Question9": None,
    "Question10": None,
    "Question11": None,
    "Question13": None,
    "Question14": None,
    "Question15": None,
    "Question16": None,
    "Question17": None,
    "Question18": None,
    "Question19": None,
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def vba_hash(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        return sha256_bytes(z.read("xl/vbaProject.bin"))


def pet_type_for(code: str) -> str:
    if "cat" in code:
        return "cat"
    if "dog" in code:
        return "dog"
    return "dog"


def product_type_for(code: str) -> str:
    """DERIVED from CategoryCode token patterns + Product Type Values list."""
    mapping = [
        ("catnip", "catnip"),
        ("pet-grass", "pet-grass"),
        ("crunchy-treats", "crunchy-treats"),
        ("biscuits-crunchy", "crunchy-treats"),
        ("dehydrated-food", "dehydrated-food"),
        ("dehydrated-treats", "dehydrated-treats"),
        ("dental", "dental-chew-treats"),
        ("dry-food", "dry-food"),
        ("food-toppings", "food-topping"),
        ("freeze-dried-food", "freeze-dried-food"),
        ("freeze-dried-treats", "freeze-dried-treats"),
        ("fresh", "fresh-food"),
        ("frozen", "frozen-food"),
        ("jerky", "jerky-treats"),
        ("lickable", "lickable-treats"),
        ("soft-chewy", "soft-and-chewy-treats"),
        ("wet-food", "wet-food"),
        ("antlers", "antler-treats"),
        ("bones", "bones"),
        ("bully", "bully-stick-treats"),
        ("hard-chews", "hard-chew-treats"),
        ("natural-chews", "natural-chew-treats"),
        ("rawhide", "rawhide-treats"),
    ]
    for token, pt in mapping:
        if token in code:
            return pt
    return "dry-food"


def food_form_for(code: str, product_type: str) -> str | None:
    if "treat" in code or product_type.endswith("treats") or product_type in {
        "catnip", "pet-grass", "bones", "bully-stick-treats", "antler-treats",
        "hard-chew-treats", "natural-chew-treats", "rawhide-treats", "dental-chew-treats",
        "yak-chew",
    }:
        return None
    # Prefer aligning FoodForm to product type tokens when food-like
    if product_type in SUMMARY["product_types"]:
        if "food" in product_type or product_type in {"food-topping"}:
            return product_type if product_type != "food-topping" else "dry-food"
    return "dry-food"


def synthetic_row(code: str, keys: dict[str, int]) -> dict[str, object]:
    """Build synthetic values for row 5. Provenance: synthetic-for-branch-coverage."""
    pt = product_type_for(code)
    pet = pet_type_for(code)
    is_treat = "treat" in code or pt.endswith("treats") or pt in {
        "catnip", "pet-grass", "bones", "bully-stick-treats", "antler-treats",
        "hard-chew-treats", "natural-chew-treats", "rawhide-treats", "dental-chew-treats",
    }
    is_wet = "wet-food" in code

    values: dict[str, object] = {
        "Brand": "Cursor Test Brand",
        "ProductName": f"Synthetic {code} Sample",
        "Size": "6-oz can, case of 12" if is_wet else ("12-oz bag" if is_treat else "5-lb bag"),
        "Count": 12 if is_wet else None,
        "Sellable_UOM": "Case" if is_wet else "Each",
        "CategoryCode": code,
        "ProductType": pt,
        "ManuNbr": "CT-1001",
        "UPC_Each": "012345678905",  # valid-format placeholder; check digit not verified here
        "Add_ProdPage": "No",
        "Tran_Repl": "No",
        "LongDesc": "Is a synthetic product description used only for workbook branch coverage testing.",
        "KeyBenefit1": "Provides a clear first benefit statement for validation length checks.",
        "KeyBenefit2": "Provides a clear second benefit statement for validation length checks.",
        "KeyBenefit3": "Provides a clear third benefit statement for validation length checks.",
        "KeyBenefit4": "Provides a clear fourth benefit statement for validation length checks.",
        "KeyBenefit5": "Provides a clear fifth benefit statement for validation length checks.",
        "PetType": pet,
        "BreedSize": "allbreeds",
        "LifeStage": "all-lifestages",
        "MadeIn": "united-states",
        "SourcedFrom": "united-states",
        "FoodForm": None if is_treat else ( "wet-food" if is_wet else food_form_for(code, pt) or "dry-food"),
        "TreatType": "soft-and-chewy-treats" if is_treat and "TreatType" in keys else None,
        "Ingredients": "Chicken, Rice, Water.",
        "GuarAnly": "|Guaranteed Analysis||\n|---|---:|\n|Crude Protein|30.0% min|\n|Crude Fat|12.0% min|",
        "CaloricContent": "3,500 kcal/kg, 350 kcal/cup",
        "FeedingInstr": "Feed according to your veterinarian's guidance and the feeding table on pack.",
        "TransitionIntru": "Gradually transition over seven days by mixing increasing amounts with the prior diet.",
        "Flavor_General": "poultry",
        "Flavor_Specific": "chicken",
        "SpecialDiet": "grain-free",
        "HealthFeature": "n-a",
        "Dental Features": "n-a" if "dental" not in code else "helps-reduce-plaque",
        "FoodTexture": "pate" if is_wet else None,
        "PackagingType": "can" if is_wet else None,
        "PackageCnt": 12 if is_wet else None,
        "TreatsPackageSize": "12 oz" if is_treat else None,
        "Occasion": "n-a",
        "ShelfLife": "180",
        "VOHC": "no",
        "CaliforniaList": "no",
        "CaliforniaReg": None,
        "Question1": "no",
        "Question2": "No",
        "Question3": "no",
        "Question4": "no",
        "Question5": "no",
        "Question6": "no",
        "Question7": "no",
        "Question8": "no",
        "PkgLength": 10,
        "PkgWidth": 6,
        "PkgHeight": 4,
        "PkgWeight": 2.5,
        "CaseQty": 12,
        "MasterCaseQty": 24,
        "LayerQty": 4,
        "PalletQty": 40,
        "MOQ": 24,
        "OrderMultiple": 12,
        "PurchaseUOM": "Case",
        "MSRP": 29.99,
        "MAP": 24.99,
        "Cost": 12.50,
        "ReadyToShip": "yes",
        "FirstShipDate": "2026-09-01",
        "ShortDesc": f"Synthetic {pt} for {pet}",
        "OTB": "no",
        "Dropship": "no",
    }

    # Only keep keys that exist on sheet
    return {k: v for k, v in values.items() if k in keys and v is not None}


def resolve_required_keys(code: str, sheet_keys: set[str]) -> list[str]:
    req = SUMMARY["required_by_code"][code]
    resolved = []
    for short in req:
        key = SHORT_DESC_ALIASES.get(short, short)
        if key is None:
            continue
        if key in sheet_keys:
            resolved.append(key)
    return resolved


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MAN_DIR.mkdir(parents=True, exist_ok=True)

    source_vba = vba_hash(SOURCE)
    source_sha = sha256_bytes(SOURCE.read_bytes())

    # Probe keys once
    wb0 = load_workbook(SOURCE, keep_vba=True, data_only=False)
    ws0 = wb0["Food & Treats"]
    keys = {ws0.cell(4, c).value: c for c in range(1, ws0.max_column + 1) if ws0.cell(4, c).value}
    # formulas on example row to replicate relative to row 5
    formula_cols = {}
    for c in range(1, ws0.max_column + 1):
        v = ws0.cell(5, c).value
        if isinstance(v, str) and v.startswith("="):
            formula_cols[c] = v  # already row-5 relative
    wb0.close()

    index = []
    for branch in BRANCHES:
        code = branch["triggering_selections"]["CategoryCode"]
        branch_id = branch["branch_id"]
        safe = re.sub(r"[^a-zA-Z0-9._-]+", "-", code)
        out_name = f"{branch_id}__food-treats__{safe}__expected-valid.xlsm"
        out_path = OUT_DIR / out_name
        shutil.copy2(SOURCE, out_path)

        wb = load_workbook(out_path, keep_vba=True, data_only=False)
        ws = wb["Food & Treats"]

        # Clear example rows 5-8
        for r in range(5, 9):
            for c in range(1, ws.max_column + 1):
                ws.cell(r, c).value = None

        values = synthetic_row(code, keys)
        # Ensure required sheet fields are populated
        for req_key in resolve_required_keys(code, set(keys)):
            if req_key not in values:
                # minimal filler
                if req_key in ("FoodForm",):
                    values[req_key] = food_form_for(code, product_type_for(code)) or "dry-food"
                elif req_key in ("TreatType",):
                    values[req_key] = "soft-and-chewy-treats"
                elif req_key in ("PackagingType",):
                    values[req_key] = "bag"
                elif req_key in ("FoodTexture",):
                    values[req_key] = "pate"
                elif req_key in ("TreatsPackageSize",):
                    values[req_key] = "12 oz"
                elif req_key in ("PackageCnt",):
                    values[req_key] = 12
                elif req_key in ("Dental Features",):
                    values[req_key] = "n-a"
                elif req_key in ("VOHC",):
                    values[req_key] = "no"
                else:
                    values[req_key] = "synthetic"

        inserted = {}
        for key, val in values.items():
            col = keys[key]
            ws.cell(5, col).value = val
            inserted[key] = {"cell": f"{ws.cell(5, col).coordinate}", "value": val, "provenance": "synthetic-branch-coverage"}

        # Restore formulas for row 5
        for c, formula in formula_cols.items():
            ws.cell(5, c).value = formula
            inserted[f"__formula_col_{c}"] = {"cell": ws.cell(5, c).coordinate, "value": formula, "provenance": "copied-from-source-row5-formula"}

        # Ensure Food & Treats visible; leave other sheets as in source
        ws.sheet_state = "visible"

        wb.save(out_path)
        wb.close()

        out_sha = sha256_bytes(out_path.read_bytes())
        out_vba = vba_hash(out_path)
        man = {
            "branch_id": branch_id,
            "category_code": code,
            "sheet": "Food & Treats",
            "data_row": 5,
            "source_sha256": source_sha,
            "source_vba_sha256": source_vba,
            "artifact_path": str(out_path.relative_to(ROOT)),
            "artifact_sha256": out_sha,
            "artifact_vba_sha256": out_vba,
            "vba_preserved": out_vba == source_vba,
            "expected_label": "expected-valid-workbook",
            "chewy_status": "not_submitted",
            "macro_executed": False,
            "inserted_values": inserted,
            "required_keys_targeted": resolve_required_keys(code, set(keys)),
            "notes": [
                "Example rows 5-8 cleared; single synthetic product written on row 5.",
                "ValidationCheck not executed (no desktop Excel).",
                "ProductType/FoodForm pairing is DERIVED from CategoryCode tokens — may need correction after Chewy feedback.",
                "openpyxl may drop data-validation extensions; VBA project hash compared post-save.",
            ],
        }
        man_path = MAN_DIR / f"{branch_id}__manifest.json"
        man_path.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        index.append({
            "branch_id": branch_id,
            "category_code": code,
            "artifact": out_name,
            "manifest": man_path.name,
            "artifact_sha256": out_sha,
            "vba_preserved": out_vba == source_vba,
        })
        print(f"Wrote {out_name} vba_ok={out_vba == source_vba}")

    (MAN_DIR / "sample_index.json").write_text(json.dumps({"samples": index, "count": len(index)}, indent=2) + "\n", encoding="utf-8")

    # Update branch catalog sample references
    catalog_path = ROOT / "truth/branch_catalog.json"
    catalog = json.loads(catalog_path.read_text())
    by_id = {s["branch_id"]: s for s in index}
    for b in catalog["branches"]:
        if b["branch_id"] in by_id:
            s = by_id[b["branch_id"]]
            b["sample_artifact"] = {
                "path": f"generated/samples/{s['artifact']}",
                "manifest": f"generated/manifests/{s['manifest']}",
                "sha256": s["artifact_sha256"],
            }
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Verify source unchanged
    assert sha256_bytes(SOURCE.read_bytes()) == source_sha
    print(f"DONE samples={len(index)} source_unchanged=True")


if __name__ == "__main__":
    main()
