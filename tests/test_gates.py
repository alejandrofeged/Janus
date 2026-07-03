import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from janus_validator.validator import load_bundle, validate

EX = pathlib.Path(__file__).resolve().parents[1] / "examples"

def test_corrected_exports():
    d = validate(load_bundle(EX / "corrected"))
    assert d.allowed
    assert all(r.passed for r in d.results)

def test_as_published_blocked():
    d = validate(load_bundle(EX / "as_published"))
    assert not d.allowed
    failed = {r.gate for r in d.results if not r.passed}
    assert {"schema_conformance", "privacy", "reference", "disclosure"} <= failed

def test_traceability_flags_label_ambiguity():
    d = validate(load_bundle(EX / "as_published"))
    trace = next(r for r in d.results if r.gate == "traceability")
    assert any("AMBIGUITY" in f for f in trace.findings)
