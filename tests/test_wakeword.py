from pathlib import Path
import zipfile

import pytest

from gierekbot.wakeword import _safe_extract_model


def test_safe_extract_model(tmp_path):
    archive = tmp_path / "model.zip"
    root = tmp_path / "models"
    root.mkdir()
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("vosk-model/conf/model.conf", "ok")
    _safe_extract_model(archive, root)
    assert (root / "vosk-model/conf/model.conf").read_text() == "ok"


def test_rejects_zip_slip(tmp_path):
    archive = tmp_path / "model.zip"
    root = tmp_path / "models"
    root.mkdir()
    with zipfile.ZipFile(archive, "w") as zipped:
        zipped.writestr("../escaped.txt", "unsafe")
    with pytest.raises(RuntimeError, match="ścieżkę"):
        _safe_extract_model(archive, root)
    assert not (tmp_path / "escaped.txt").exists()
