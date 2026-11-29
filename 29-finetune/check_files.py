# /// script
# requires-python = ">=3.11"
# dependencies = ["nbformat>=5.10"]
# ///
"""Build with Me 29: check the fine-tuning files without a GPU.

Training needs a Colab T4, so this script checks everything else:
the notebook is valid Jupyter JSON, its code cells are valid Python,
and every line of the dataset is a well-formed chat example.
Run: uv run 29-finetune/check_files.py
"""
import ast, json, re, sys
from pathlib import Path
import nbformat

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).parent
NOTEBOOK = HERE / "echo_finetune.ipynb"
DATASET = HERE / "dataset" / "echo_style.jsonl"
README = HERE / "README.md"
ROLES = {"system", "user", "assistant"}
DASHES = re.compile("[–—]")          # en dash and em dash, banned in our text

problems = []

def check_notebook():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(nb)                          # raises if the notebook structure is wrong
    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    for i, cell in enumerate(code_cells, 1):
        # Colab shell and magic lines (!pip, %%time) are not Python, so skip them before parsing.
        lines = [l for l in cell.source.splitlines() if not l.strip().startswith(("!", "%"))]
        try:
            ast.parse("\n".join(lines))
        except SyntaxError as e:
            problems.append(f"notebook code cell {i}: {e}")
    print(f"notebook: valid nbformat, {len(nb.cells)} cells, {len(code_cells)} code cells parse")
    if "T4" not in "".join(c.source for c in nb.cells if c.cell_type == "markdown"):
        problems.append("notebook: no mention of the T4 GPU in the intro")

def check_dataset():
    rows = DATASET.read_text(encoding="utf-8").splitlines()
    good = 0
    for n, line in enumerate(rows, 1):
        try:
            row = json.loads(line)
            msgs = row["messages"]
            assert isinstance(msgs, list) and len(msgs) >= 2, "needs at least user and assistant"
            for m in msgs:
                assert set(m) == {"role", "content"}, "each message needs exactly role and content"
                assert m["role"] in ROLES, f"unknown role {m['role']!r}"
                assert isinstance(m["content"], str) and m["content"].strip(), "empty content"
                assert not DASHES.search(m["content"]), "en or em dash found"
            assert msgs[-1]["role"] == "assistant", "last message must be the assistant's answer"
            assert msgs[1]["role"] == "user", "second message must be the user's question"
            good += 1
        except Exception as e:
            problems.append(f"dataset line {n}: {e}")
    print(f"dataset: {good}/{len(rows)} lines are valid chat examples")
    if good < 20:
        problems.append(f"dataset: only {good} examples, aim for at least 20")

def check_wiring():
    text = NOTEBOOK.read_text(encoding="utf-8")
    if "echo_style.jsonl" not in text:
        problems.append("notebook does not mention echo_style.jsonl")
    if not README.exists():
        problems.append("README.md is missing")

check_notebook()
check_dataset()
check_wiring()
if problems:
    print("\nPROBLEMS:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("all checks passed (training itself was NOT run here: it needs a Colab T4)")
