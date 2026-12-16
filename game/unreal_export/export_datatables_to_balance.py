"""Exports every Unreal DataTable under /Game to balance-manager/data/balance/ as JSON,
and adds each file to balance-manager/data/manifest.json.

Run headless from the repository root (close the project in the editor first, or use the -Cmd tool):

  "D:\\Program Files\\Unreal data\\UE_5.9\\Engine\\Binaries\\Win64\\UnrealEditor-Cmd.exe" "D:\\Projects\\atlantismashup\\unreal\\AtlantisMashUp\\AtlantisMashUp.uproject" -ExecutePythonScript="D:\\Projects\\atlantismashup\\game\\unreal_export\\export_datatables_to_balance.py" -unattended -nop4 -nosplash -NullRHI

A DataTable named DT_Monsters becomes balance/DT_Monsters.json (the file name is the table name in the page).
Nothing in the Unreal project is changed.
"""
import json
import os

import unreal

CONTENT_ROOT = "/Game"
REPO_ROOT = r"D:\Projects\atlantismashup"
BALANCE_DIR = os.path.join(REPO_ROOT, "balance-manager", "data", "balance")
MANIFEST = os.path.join(REPO_ROOT, "balance-manager", "data", "manifest.json")


def find_data_tables():
    tables = []
    for path in unreal.EditorAssetLibrary.list_assets(CONTENT_ROOT, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.DataTable):
            tables.append((asset.get_name(), asset))
    return tables


def export_table(name, table):
    out_path = os.path.join(BALANCE_DIR, f"{name}.json")
    ok = unreal.DataTableFunctionLibrary.export_data_table_to_json_file(table, out_path)
    if not ok:
        unreal.log_error(f"Export failed for {name}. Check the Output Log for details.")
        return None
    # Make sure the file is valid JSON before the page loads it.
    with open(out_path, encoding="utf-8") as f:
        json.load(f)
    return f"balance/{name}.json"


def update_manifest(new_entries):
    with open(MANIFEST, encoding="utf-8") as f:
        manifest = json.load(f)
    current = manifest.get("balance", [])
    for entry in new_entries:
        if entry not in current:
            current.append(entry)
    manifest["balance"] = current
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")


def main():
    os.makedirs(BALANCE_DIR, exist_ok=True)
    tables = find_data_tables()
    if not tables:
        unreal.log_warning(f"No DataTables found under {CONTENT_ROOT}. Nothing exported.")
        return

    exported = []
    for name, table in tables:
        entry = export_table(name, table)
        if entry:
            exported.append(entry)
            unreal.log(f"Exported {name}")

    if exported:
        update_manifest(exported)
    unreal.log(f"Exported {len(exported)} of {len(tables)} DataTable(s). Add a CHANGELOG.md entry for any number that changed.")


main()
