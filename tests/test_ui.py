"""Test the Qt workflow using the mock adapter, not a real Max scene."""

import json
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from odaina_hub.ui.qt import QtWidgets
except ImportError:
    if os.environ.get("ODAINA_REQUIRE_QT") == "1":
        raise
    QtWidgets = None

pytestmark = pytest.mark.skipif(QtWidgets is None, reason="Qt runtime libraries unavailable")


def test_ui_validation_invalidation_and_execution(tmp_path, monkeypatch):
    from odaina_hub.adapters.max_adapter import MaxAdapter
    from odaina_hub.core.report import ReportManager
    from odaina_hub.ui.app import HubWindow

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    report = ReportManager(reports_dir=tmp_path / "logs", stats_file=tmp_path / "stats.json")
    adapter = MaxAdapter(mock_mode=True)
    window = HubWindow(adapter, report=report)
    assert window.request.placeholderText().startswith("1.")
    assert window.generate_button.text().startswith("2.")
    assert window.copy_prompt_button.text().startswith("3.")
    assert window.script_text.placeholderText().startswith("4.")
    assert window.validate_button.text().startswith("5.")
    assert window.insert_button.text().startswith("6.")
    assert window.request.placeholderText() == "1. Enter your request after adjusting settings"
    assert window.copy_notes_button.text() == "5a. Copy notes (if any)"
    window.renderer.setCurrentText("V-Ray")
    window.renderer_version.setText("6.2")
    window.material_model.setCurrentIndex(window.material_model.findData("standard"))
    window.request.setPlainText("Create a seat")
    window._generate()
    prompt = json.loads(window.prompt.toPlainText())
    assert prompt["context"]["material_preferences"]["renderer"] == "V-Ray"
    assert prompt["context"]["material_preferences"]["renderer_version"] == "6.2"
    assert prompt["context"]["material_preferences"]["material_model"] == "standard"
    assert "SCRIPT" in window.prompt.toPlainText()
    assert not hasattr(window, "plan_text")
    window.script_text.setPlainText("SCRIPT:\n```json\n" + json.dumps({"steps": [{"title": "Seat", "actions": [
        {"action": "create_primitive", "primitive": "box", "name": "Seat"}
    ]}]}) + "\n```")
    window._validate()
    assert window.insert_button.isEnabled()
    assert "outside the JSON code block was ignored" in window.findings.toPlainText()
    window._insert()
    assert window.tree.topLevelItemCount() == 1
    from odaina_hub.ui.qt import QtCore
    window._set_all_checked(True)
    assert window.tree.topLevelItem(0).checkState(0) == QtCore.Qt.Checked
    window._set_all_checked(False)
    assert window.tree.topLevelItem(0).checkState(0) == QtCore.Qt.Unchecked
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *args: QtWidgets.QMessageBox.Yes)
    window._run("next")
    assert "Seat" in adapter._scene
    assert window.workflow.completed == {0}
    window.script_text.setPlainText("{}")
    assert not window.insert_button.isEnabled()
    assert window.tree.topLevelItemCount() == 0
    window.close()
    assert report.session_json.exists()
    assert app is not None
