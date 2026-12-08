"""Experimental window hosted by 3ds Max, using JSON actions only."""

from pathlib import Path

from ..core.report import ReportManager
from ..core.skills_loader import SkillsLoader
from ..core.workflow import Workflow
from .qt import QtWidgets
from .stages import StageMixin


class HubWindow(StageMixin, QtWidgets.QDialog):
    """Three-stage manual prompt, validation and execution workflow."""

    def __init__(self, adapter, skills_root=None, report=None, parent=None):
        super().__init__(parent)
        self.adapter = adapter
        self.report = report or ReportManager(adapter_name=adapter.name, version="0.1.0r1-experimental")
        root = Path(skills_root) if skills_root else Path(__file__).resolve().parents[3] / "skills"
        self.skills = SkillsLoader(skills_root=root)
        self.workflow = Workflow(adapter, self.report)
        self.setWindowTitle("Odaina AI Hub — Experimental 0.1.0r1")
        self.resize(1000, 750)
        layout = QtWidgets.QVBoxLayout(self)
        warning = QtWidgets.QLabel("Experimental: review actions and back up the scene. Reports may contain sensitive details.")
        warning.setWordWrap(True)
        layout.addWidget(warning)
        self.tabs = QtWidgets.QTabWidget()
        layout.addWidget(self.tabs)
        self._build_setup()
        self._build_validation()
        self._build_execution()
        self._refresh_log()

    def _message(self, title, text):
        QtWidgets.QMessageBox.warning(self, title, str(text))

    def _refresh_log(self):
        self.log.setPlainText("\n".join(
            f"[{e['time']}] {e['level'].upper()} {e['category']}: {e['message']}"
            for e in self.report.entries
        ))
        summary = self.report.summary()
        self.stats.setText(f"Actions: {summary['total_actions']} | Success: {summary['total_success']} | Failed: {summary['total_fail']}")

    def closeEvent(self, event):
        self.report.save()
        super().closeEvent(event)


_window = None


def show_in_max():
    """Launch with real pymxs only, without a mock fallback."""
    from ..adapters.max_adapter import MaxAdapter

    global _window
    if QtWidgets.QApplication.instance() is None:
        raise RuntimeError("No Qt application found; launch inside 3ds Max and retry.")
    if _window is not None:
        _window.close()
    _window = HubWindow(MaxAdapter(mock_mode=False))
    _window.show()
    return _window
