import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "seeded_errors"))
import inject

def test_gates_on_catch_all_targeted_defects():
    rows = inject.run(str(pathlib.Path(__file__).resolve().parents[1] / "examples" / "corrected"))
    assert all(on for _, on, _ in rows)      # every targeted defect blocked
    assert all(not off for _, _, off in rows) # baseline blocks nothing
