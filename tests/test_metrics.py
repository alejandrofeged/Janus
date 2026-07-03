import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from janus_validator.metrics import cohen_kappa, krippendorff_alpha_nominal, reproducibility_report

def test_cohen_kappa_known_value():
    x = ["a","a","b","b","c"]; y = ["a","b","b","b","c"]
    assert abs(cohen_kappa(x, y) - 0.6875) < 1e-6

def test_perfect_agreement():
    x = ["a","b","c","a"]
    assert cohen_kappa(x, x) == 1.0
    assert abs(krippendorff_alpha_nominal([x, x]) - 1.0) < 1e-9

def test_reproducibility_detects_nondeterminism():
    logs = [
        {"input_hash":"h","llm_model":"m","temperature":0,"top_p":1,"seed":1,"output_hash":"o1"},
        {"input_hash":"h","llm_model":"m","temperature":0,"top_p":1,"seed":1,"output_hash":"o2"},
    ]
    rep = reproducibility_report(logs)
    assert rep["all_bit_reproducible"] is False

def test_iaa_perfect_and_partial():
    import pathlib, sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
    from janus_validator.iaa import agreement
    same=[{"doc_id":"d1","codes":["C001"]}]
    assert agreement(same, same, ["C001","C002"])["cohen_kappa_overall"] == 1.0

def test_dunivin_benchmark_binarize_and_kappa(tmp_path):
    import pathlib, sys, pandas as pd
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
    from janus_validator.dunivin_benchmark import benchmark, CODES
    rows_gold, rows_llm = [], []
    for i in range(10):
        gr = {"id": i, "passage": "x"}; lr = {"id": i, "passage": "x"}
        for c in CODES:
            gr[c] = 1.0 if i % 2 == 0 else None
            lr[c] = 1 if i % 2 == 0 else 0
        rows_gold.append(gr); rows_llm.append(lr)
    gp = tmp_path/"g.csv"; lp = tmp_path/"l.csv"
    pd.DataFrame(rows_gold).to_csv(gp, index=False); pd.DataFrame(rows_llm).to_csv(lp, index=False)
    r = benchmark(str(gp), str(lp))
    assert r["overall_cell_kappa"] == 1.0  # perfect agreement
