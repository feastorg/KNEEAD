"""Build the JupyterLite site and check what it ships."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from packaging.version import Version

ROOT = Path(__file__).resolve().parent.parent
CALCULATORS = ROOT / "calculators"

# GHSA-3jqq-pw4j-pqcj: XSS via a crafted language pack, fixed in 0.8.4.
PATCHED_JUPYTERLITE = Version("0.8.4")


@pytest.fixture(scope="session")
def site(tmp_path_factory):
    jupyter = shutil.which("jupyter")
    assert jupyter, "jupyter not on PATH: pip install -r requirements.txt"
    # Build from a copy: a warm .jupyterlite.doit.db in the repo makes a build
    # into a new output dir skip config merging and ship baseUrl "./".
    lite = tmp_path_factory.mktemp("lite")
    for name in ("jupyter_lite_config.json", "jupyter-lite.json"):
        shutil.copy(ROOT / name, lite)
    shutil.copytree(CALCULATORS, lite / "calculators")
    subprocess.run([jupyter, "lite", "build"], cwd=lite, check=True)
    return lite / "_output"


@pytest.fixture(scope="session")
def config(site):
    return json.loads((site / "jupyter-lite.json").read_text())["jupyter-config-data"]


def test_app_version_is_patched(config):
    assert Version(config["appVersion"]) >= PATCHED_JUPYTERLITE


def test_every_calculator_notebook_ships(site):
    notebooks = sorted(CALCULATORS.rglob("*.ipynb"))
    assert notebooks
    missing = [
        str(nb.relative_to(CALCULATORS))
        for nb in notebooks
        if not (site / "files" / nb.relative_to(CALCULATORS)).is_file()
    ]
    assert missing == []


def test_pyodide_kernel_ships(config):
    names = [ext["name"] for ext in config["federated_extensions"]]
    assert "@jupyterlite/pyodide-kernel-extension" in names


def test_site_config_is_kept(config):
    assert config["baseUrl"] == "/KNEEAD/lite/"
    assert "jupyterlab-tour" in config["disabledExtensions"]
