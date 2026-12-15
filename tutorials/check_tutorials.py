"""Run the three notebooks and the Learn page exercises without changing published files."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import nbformat
import pandas as pd
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
GUIDES = json.loads((ROOT.parent / "src/lib/tutorial-guides.json").read_text(encoding="utf-8"))
CHECKS = {
    "social-reward-aging": """
assert len(trials) == 4545 and len(person) == 110
assert np.isclose(person.friend_effect.mean(), .278, atol=.001)
assert np.isclose(np.exp(gee.params['partner[T.friend]']), 3.92, atol=.01)
assert design.shape[0] == 280 and contrast['choice_stranger'] == -1
""",
    "naturalistic-isc": """
assert ts.shape == (10, 163, 400) and significant.sum() == 159
assert all(len(mask) == ts.shape[1] for mask in indicator.values())
assert np.isclose(t_, 4.82, atol=.01)
assert (RESULTS_DIR / "partly_cloudy_isc_map.png").is_file()
child, draws = matched_isc(ts, ts, repeats=2)
np.testing.assert_allclose(draws, np.stack([child, child]), atol=1e-6)
""",
    "harm-aversion-fmri": """
assert (len(narps), len(valid), len(fits)) == (27648, 27454, 108)
assert set(fits.loc[~identifiable, 'subject']) == {'sub-056'}
expected = {(g, l) for g in range(10, 21, 2) for l in range(5, 21)}
assert shared.group.nunique() == 2
for _, rows in shared.groupby('group'):
    assert set(zip(rows.gain, rows.loss)) == expected
np.testing.assert_allclose([m1s, m2s], [1.48, 1.02], atol=.005)
assert np.isclose(joint_cutoff, 2.996, atol=.001) and len(design) == 453
""",
}


def check_partial_download(work):
    """The optional one-run download must never replace the teaching tables."""
    data = work / "data"
    bids = work / "partial"
    bids.mkdir()
    if work.name == "social-reward-aging":
        script = "social_reward_trust.py"
        participants = pd.read_csv(data / "participants.csv")
        func = bids / "sub-10369/func"
        func.mkdir(parents=True)
        shutil.copy(next(data.glob("*events.tsv")), func)
        reason = "111 trust-task events files"
    elif work.name == "harm-aversion-fmri":
        script = "narps_behavioral_modeling.py"
        participants = pd.read_csv(data / "narps_participants.csv").rename(columns={"subject": "participant_id"})
        func = bids / "sub-001/func"
        func.mkdir(parents=True)
        trials = pd.read_csv(data / "narps_choices.csv.gz")
        trials.query("subject == 'sub-001' and run == 1").rename(
            columns={"response": "participant_response", "rt": "RT"}
        ).to_csv(func / "sub-001_task-MGT_run-01_events.tsv", sep="\t", index=False)
        reason = "431 of 432 NARPS events files"
    else:
        return
    participants.to_csv(bids / "participants.tsv", sep="\t", index=False)
    before = {p.name: p.read_bytes() for p in data.iterdir() if p.is_file()}
    result = subprocess.run(
        [sys.executable, str(work / "code" / script), "prepare", "--bids", str(bids)],
        capture_output=True, text=True, cwd=work,
    )
    assert result.returncode and reason in result.stderr, result.stderr
    assert before == {p.name: p.read_bytes() for p in data.iterdir() if p.is_file()}
    assert not (work / "results/prepared").exists()


def check(slug, assertions):
    folder = ROOT / slug
    path, = folder.glob("*.ipynb")
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    # Run each sidebar snippet at the point where the site says it is ready.
    exercises = GUIDES[slug]
    cells = []
    used = set()
    section = None
    for cell in notebook.cells:
        if cell.cell_type == "markdown":
            for heading in re.findall(r"^## (\d+\. |Summary$)", cell.source, re.MULTILINE):
                for item in exercises:
                    if item["section"] == section:
                        cells.append(nbformat.v4.new_code_cell(item["code"]))
                        used.add(item["id"])
                section = None if heading == "Summary" else int(heading.split(".")[0])
        cells.append(cell)
    assert len(used) == len(exercises), f"Missing exercise checkpoint in {path.name}"
    notebook.cells = cells + [nbformat.v4.new_code_cell(assertions)]

    # Omit saved results and optional raw scans so stale files cannot mask failures.
    with TemporaryDirectory() as tmp:
        work = Path(tmp) / "tutorials" / slug
        for name in ("code", "data"):
            shutil.copytree(folder / name, work / name)
        check_partial_download(work)
        if slug == "social-reward-aging":
            # A GitHub notebook opened in Colab has no neighboring code or data.
            subprocess.run([sys.executable, str(folder / "code/bundle_notebook.py"), "--check"], check=True)
            work = Path(tmp) / "standalone"
            work.mkdir()
        NotebookClient(notebook, timeout=300, kernel_name="python3").execute(cwd=str(work))
    print(f"PASS  {path.name} and {len(used)} code exercises", flush=True)


if __name__ == "__main__":
    for name, checks in CHECKS.items():
        check(name, checks)
