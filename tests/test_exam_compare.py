"""The exam comparison that resists luck: gain by buyer family, without the best buyer, seeded bootstrap interval, one plain verdict."""
import json

from coach import exam, import_tests, score

FAMILIES = ["template-twins", "budget-edges", "terms-trust", "composite-needs", "hard-conversations"]


def result(label, eur_of):
    """An exam result where buyer X-nn earned eur_of(nn) in each of 3 calls."""
    tests = {c: {"runs": 3, "errors": 0, "eur": 3.0 * eur_of(int(c[2:]))} for c in score.EXAM_BUYERS}
    return {"label": label, "tests": tests}


def test_every_exam_buyer_has_its_family_next_to_its_data():
    by_family = {}
    for code, b in score.EXAM_BUYERS.items():
        by_family.setdefault(b["family"], []).append(int(code[2:]))
    assert list(by_family) == FAMILIES
    assert all(sorted(ns) == list(range(8 * i + 1, 8 * i + 9)) for i, ns in enumerate(by_family.values()))


def test_the_import_reads_the_family_from_the_source_file(tmp_path):
    spec = {"id": "X-09", "name": "X-09 t", "adversarial_prompt": "p", "needs": {"lines": 1}, "budget_eur": 20}
    (tmp_path / "x09-16-budget-edges.json").write_text(json.dumps([spec]))
    (buyer,) = import_tests.buyers_from(import_tests.load_specs(tmp_path))
    assert buyer["family"] == "budget-edges"


def test_gain_by_family_and_without_the_best_buyer():
    before = result("old", lambda n: 100.0)
    after = result("new", lambda n: 100.0 + (900.0 if n == 1 else 10.0 if n <= 16 else -5.0 if n <= 24 else 0.0))
    c = exam.compare(before, after)
    assert c["buyers"] == 40 and c["gain_eur_per_rep"] == 900 + 15 * 10 - 8 * 5
    assert {f: v["gain"] for f, v in c["by_family"].items()} == dict(zip(FAMILIES, [970.0, 80.0, -40.0, 0.0, 0.0]))
    assert c["by_family"]["template-twins"] == {"buyers": 8, "from": 800.0, "to": 1770.0, "gain": 970.0}
    assert (c["best_buyer"], c["best_buyer_gain"], c["gain_without_best_buyer"]) == ("X-01", 900.0, 110.0)
    assert c["families_up"] == 2 and c["verdict"] == "The gain holds without the best buyer and in 2 of 5 families."


def test_a_gain_made_by_one_buyer_does_not_hold():
    c = exam.compare(result("old", lambda n: 100.0), result("new", lambda n: 1000.0 if n == 7 else 95.0))
    assert c["gain_eur_per_rep"] == 900 - 39 * 5 and c["gain_without_best_buyer"] == -195.0
    assert c["verdict"] == "The gain does not hold without the best buyer and in 1 of 5 families."
    assert c["interval_95"][0] < 0 < c["interval_95"][1] and "could still be luck" in exam.compare_md(c)
    worse = exam.compare(result("old", lambda n: 100.0), result("new", lambda n: 90.0))
    assert worse["verdict"] == "No gain: new sells -400 EUR per rep against old."


def test_the_interval_is_seeded_and_keeps_buyers_in_their_family():
    before, after = result("old", lambda n: 100.0), result("new", lambda n: 100.0 + n)
    c = exam.compare(before, after)
    assert c == exam.compare(before, after) and (c["draws"], c["seed"]) == (2000, 28)  # same exams, same interval
    assert c["interval_95"][0] < c["gain_eur_per_rep"] < c["interval_95"][1] and c["draws_above_zero"] == 1.0
    same = exam.compare(before, result("new", lambda n: 100.0 + 10 * ((n - 1) // 8)))  # every buyer of a family gains the same
    assert same["interval_95"] == [same["gain_eur_per_rep"]] * 2  # resampling within families cannot move the total
    assert "it excludes zero" in exam.compare_md(same)


def test_calls_that_errored_are_left_out_of_a_buyers_mean():
    before, after = result("old", lambda n: 0.0), result("new", lambda n: 0.0)
    after["tests"]["X-01"] = {"runs": 3, "errors": 1, "eur": 600.0}  # two real calls at 300, one error
    assert exam.compare(before, after)["by_family"]["template-twins"]["gain"] == 300.0


def test_the_two_saved_exams_compare(tmp_path, monkeypatch, capsys):
    a, b = exam.load("exam0-start"), exam.load("exam1-v2")
    c = exam.compare(a, b)
    assert c["buyers"] == 40 and list(c["by_family"]) == FAMILIES and all(v["buyers"] == 8 for v in c["by_family"].values())
    assert abs(sum(v["gain"] for v in c["by_family"].values()) - c["gain_eur_per_rep"]) < 0.05
    assert c["interval_95"][0] <= c["gain_eur_per_rep"] <= c["interval_95"][1]
    monkeypatch.setattr(exam, "EXAMS", tmp_path)  # the CLI prints and saves the comparison; no run is started
    for r in (a, b):
        (tmp_path / f"{r['label']}.json").write_text(json.dumps(r))
    assert exam.main(["--label", "exam1-v2", "--compare", "exam0-start"]) == 0
    assert json.loads((tmp_path / "exam0-start-vs-exam1-v2.json").read_text()) == c
    assert c["verdict"] in capsys.readouterr().out
