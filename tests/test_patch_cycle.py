from pathlib import Path
import pytest
from conda.patch_cycle import pins, relax, select

SOURCE = Path("environment.yml").read_text()
IMAGE = Path("Dockerfile").read_text()


def inventory():
    return {name: dict(version=v, build=b, build_number=0,
                       url="https://conda.anaconda.org/conda-forge/linux-64/test.conda")
            for name, (v, b) in pins(SOURCE).items()}


def test_current_build_and_rebuild():
    rows = inventory()
    assert select(SOURCE, IMAGE, rows) == (SOURCE, IMAGE)
    rows["libsqlite"].update(build="trial_9999", build_number=9999)
    assert "trial_9999" in select(SOURCE, IMAGE, rows)[0]
    assert "libzlib=1.3.2=hc0fcb76_4" in relax(SOURCE)


def test_python_patch_changes_both_pins():
    rows = inventory()
    rows["python"]["version"] = "3.15.999"
    env, docker = select(SOURCE, IMAGE, rows)
    assert "python=3.15.999=" in env and "python:3.15.999-slim" in docker


@pytest.mark.parametrize("value", ["3.15.2", "3.15.999rc1", "3.16.0"])
def test_reject_invalid_versions(value):
    rows = inventory()
    rows["python"]["version"] = value
    with pytest.raises(ValueError):
        select(SOURCE, IMAGE, rows)


def test_reject_non_channel():
    rows = inventory()
    rows["libsqlite"]["url"] = "https://example.invalid/test.conda"
    with pytest.raises(ValueError):
        select(SOURCE, IMAGE, rows)
