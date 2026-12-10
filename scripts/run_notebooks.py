"""Execute the notebooks in order using this Python interpreter's environment."""

import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import nbformat
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = {
    1: "01_data_collection_eda.ipynb",
    2: "02_baseline_models.ipynb",
    3: "03_model_comparison.ipynb",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebooks", nargs="+", type=int, choices=NOTEBOOKS,
                        default=[1, 2, 3], help="Notebook numbers; executed in order.")
    args = parser.parse_args()
    # A temporary kernel spec avoids accidentally using another installed Python.
    with TemporaryDirectory(prefix="consumer-spending-kernel-") as temp:
        kernel_dir = Path(temp) / "project-python"
        kernel_dir.mkdir()
        (kernel_dir / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Consumer Spending (project environment)",
            "language": "python",
        }), encoding="utf-8")
        for number in sorted(set(args.notebooks)):
            path = ROOT / "notebooks" / NOTEBOOKS[number]
            print(f"Running {path.name} with {sys.executable}", flush=True)
            notebook = nbformat.read(path, as_version=4)
            manager = KernelManager(
                kernel_name="project-python",
                kernel_spec_manager=KernelSpecManager(kernel_dirs=[temp]),
            )
            NotebookClient(
                notebook, km=manager, timeout=600, allow_errors=False,
                record_timing=False, resources={"metadata": {"path": str(ROOT)}},
            ).execute(cleanup_kc=True)
            nbformat.validate(notebook)
            nbformat.write(notebook, path)
            print(f"Saved executed {path.name}", flush=True)
    print("All requested notebooks completed successfully.", flush=True)


if __name__ == "__main__":
    main()
