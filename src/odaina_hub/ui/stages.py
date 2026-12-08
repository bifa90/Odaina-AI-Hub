"""Widgets for setup, JSON validation and manual execution."""

import json

from ..core.setup import build_prompt
from .qt import QtCore, QtWidgets


class StageMixin:
    """UI handlers for the three workflow stages."""

    def _build_setup(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        form = QtWidgets.QFormLayout()
        self.purpose = QtWidgets.QComboBox()
        self.purpose.addItem("Create", "create")
        self.purpose.addItem("Modify", "modify")
        self.connectivity = QtWidgets.QComboBox()
        for label, value in (("Unknown", "unknown"), ("Offline", "offline"), ("Online", "online")):
            self.connectivity.addItem(label, value)
        self.renderer = QtWidgets.QComboBox()
        self.renderer.setEditable(True)
        self.renderer.addItems(["Not specified", "V-Ray", "Arnold", "Corona", "Scanline"])
        self.renderer_version = QtWidgets.QLineEdit()
        self.renderer_version.setPlaceholderText("Enter the installed renderer version, if known")
        self.material_model = QtWidgets.QComboBox()
        for label, value in (("Not specified", "unspecified"), ("Physical", "physical"),
                             ("Standard", "standard"), ("Architectural", "architectural"),
                             ("Multi", "multi")):
            self.material_model.addItem(label, value)
        self.approve = QtWidgets.QCheckBox("I explicitly approve experimental inventory for this request")
        self.scope = QtWidgets.QComboBox()
        self.scope.addItem("Selection", "selection")
        self.scope.addItem("Whole scene", "scene")
        self.limit = QtWidgets.QSpinBox()
        self.limit.setRange(1, 300)
        self.limit.setValue(300)
        for label, widget in (("Purpose", self.purpose), ("Model connectivity", self.connectivity),
                              ("Renderer (type another if needed)", self.renderer), ("Renderer version", self.renderer_version),
                              ("Material model (adapter)", self.material_model),
                              ("Inventory (modify only)", self.approve), ("Scope", self.scope),
                              ("Maximum objects", self.limit)):
            form.addRow(label, widget)
        layout.addLayout(form)
        renderer_note = QtWidgets.QLabel(
            "Renderer and version are not detected or changed. Native V-Ray, Corona and Arnold "
            "materials are not implemented by this adapter; verify compatibility in Max."
        )
        renderer_note.setWordWrap(True)
        layout.addWidget(renderer_note)
        layout.addWidget(QtWidgets.QLabel("Request"))
        self.request = QtWidgets.QPlainTextEdit()
        self.request.setPlaceholderText("1. Enter your request after adjusting settings")
        self.request.setMaximumHeight(100)
        layout.addWidget(self.request)
        self.generate_button = QtWidgets.QPushButton("2. Generate prompt")
        self.generate_button.clicked.connect(self._generate)
        layout.addWidget(self.generate_button)
        self.setup_status = QtWidgets.QLabel("")
        self.setup_status.setWordWrap(True)
        layout.addWidget(self.setup_status)
        self.prompt = QtWidgets.QPlainTextEdit()
        self.prompt.setReadOnly(True)
        layout.addWidget(self.prompt)
        self.copy_prompt_button = QtWidgets.QPushButton("3. Copy prompt")
        self.copy_prompt_button.clicked.connect(lambda: QtWidgets.QApplication.clipboard().setText(self.prompt.toPlainText()))
        layout.addWidget(self.copy_prompt_button)
        self.tabs.addTab(page, "1 · Prompt")

    def _generate(self):
        self.prompt.clear()
        try:
            data, status = build_prompt(
                self.adapter, self.skills, "max", self.purpose.currentData(),
                self.request.toPlainText(), self.connectivity.currentData(),
                inventory_approved=self.approve.isChecked(), scope=self.scope.currentData(),
                limit=self.limit.value(),
                renderer=self.renderer.currentText(), renderer_version=self.renderer_version.text(),
                material_model=self.material_model.currentData(),
            )
            if self.connectivity.currentData() != "online" and not data["knowledge"]["inline_fallback"].strip():
                raise RuntimeError("Offline skill pack is missing; reinstall the Max skill pack and retry.")
            if not data["knowledge"]["examples"]:
                data["knowledge"]["examples"] = [self.skills.raw_base + "/skills/max/examples/chair.md"]
            self.prompt.setPlainText(json.dumps(data, ensure_ascii=False, indent=2))
            self.setup_status.setText(status)
            self.report.info("SETUP", "Prompt generated", {"purpose": self.purpose.currentData(),
                             "inventory_included": "existing_scene" in data})
        except Exception as exc:
            self.setup_status.setText("Prompt was not generated.")
            self.report.error("SETUP", str(exc))
            self._message("Prompt", exc)
        self._refresh_log()

    def _build_validation(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        label = QtWidgets.QLabel("4. Review and approve the plan in the model conversation, then paste JSON here")
        label.setWordWrap(True)
        layout.addWidget(label)
        layout.addWidget(QtWidgets.QLabel("SCRIPT — paste the JSON code block or raw JSON (no executable code)"))
        self.script_text = QtWidgets.QPlainTextEdit()
        self.script_text.setPlaceholderText("4. Paste the JSON block here")
        layout.addWidget(self.script_text)
        row = QtWidgets.QHBoxLayout()
        self.validate_button = QtWidgets.QPushButton("5. Validate")
        self.validate_button.clicked.connect(self._validate)
        self.insert_button = QtWidgets.QPushButton("6. Insert")
        self.insert_button.setEnabled(False)
        self.insert_button.clicked.connect(self._insert)
        row.addWidget(self.validate_button)
        row.addWidget(self.insert_button)
        layout.addLayout(row)
        self.findings = QtWidgets.QPlainTextEdit()
        self.findings.setReadOnly(True)
        self.findings.setMaximumHeight(160)
        layout.addWidget(self.findings)
        self.copy_notes_button = QtWidgets.QPushButton("5a. Copy notes (if any)")
        self.copy_notes_button.clicked.connect(lambda: QtWidgets.QApplication.clipboard().setText(self.findings.toPlainText()))
        layout.addWidget(self.copy_notes_button)
        self.script_text.textChanged.connect(self._edited)
        self.tabs.addTab(page, "2 · Validate")

    def _edited(self):
        self.workflow.invalidate()
        self.insert_button.setEnabled(False)
        self.tree.clear()
        self.findings.setPlainText("Input changed. Validate again before insertion or execution.")
        self.report.info("EDIT", "Script changed; validation invalidated")
        self._refresh_log()

    def _validate(self):
        self.tree.clear()
        findings = self.workflow.check_script(self.script_text.toPlainText())
        text = "\n".join(f"{f['severity'].upper()} line {f['line']}: {f['message']} {f['hint']}" for f in findings)
        self.findings.setPlainText(text or "No findings. Review actions manually; this is not a safety guarantee.")
        self.insert_button.setEnabled(not any(f["severity"] == "critical" for f in findings))
        self._refresh_log()

    def _insert(self):
        try:
            plan = self.workflow.insert()
            self.tree.clear()
            for index, step in enumerate(plan["steps"]):
                item = QtWidgets.QTreeWidgetItem([f"{index + 1}. {step['title']}"])
                item.setFlags(item.flags() | QtCore.Qt.ItemIsUserCheckable)
                item.setCheckState(0, QtCore.Qt.Unchecked)
                for action in step["actions"]:
                    item.addChild(QtWidgets.QTreeWidgetItem([json.dumps(action, ensure_ascii=False)]))
                self.tree.addTopLevelItem(item)
            self.tree.expandAll()
            self.tabs.setCurrentIndex(2)
        except Exception as exc:
            self._message("Insert", exc)
        self._refresh_log()

    def _build_execution(self):
        page = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(page)
        layout.addWidget(QtWidgets.QLabel("7. Review actions and select steps"))
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderLabels(["Steps and actions"])
        layout.addWidget(self.tree)
        selection = QtWidgets.QHBoxLayout()
        select_all = QtWidgets.QPushButton("7. Select all remaining")
        select_all.clicked.connect(lambda: self._set_all_checked(True))
        clear_all = QtWidgets.QPushButton("7a. Clear selection")
        clear_all.clicked.connect(lambda: self._set_all_checked(False))
        selection.addWidget(select_all)
        selection.addWidget(clear_all)
        layout.addLayout(selection)
        row = QtWidgets.QHBoxLayout()
        for label, mode in (("8a. Next step", "next"), ("8b. Checked steps", "checked"),
                            ("8c. All remaining", "all")):
            btn = QtWidgets.QPushButton(label)
            btn.clicked.connect(lambda _checked=False, m=mode: self._run(m))
            row.addWidget(btn)
        layout.addLayout(row)
        self.stats = QtWidgets.QLabel("")
        layout.addWidget(self.stats)
        layout.addWidget(QtWidgets.QLabel("9. Review the log and result"))
        self.log = QtWidgets.QPlainTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)
        self.tabs.addTab(page, "3 · Execute")

    def _set_all_checked(self, checked):
        for index in range(self.tree.topLevelItemCount()):
            state = QtCore.Qt.Checked if checked and index not in self.workflow.completed else QtCore.Qt.Unchecked
            self.tree.topLevelItem(index).setCheckState(0, state)
        self.report.info("SELECTION", "Selected remaining steps" if checked else "Cleared selection")
        self._refresh_log()

    def _run(self, mode):
        indexes = [i for i in range(self.tree.topLevelItemCount()) if i not in self.workflow.completed]
        if mode == "next":
            indexes = indexes[:1]
        elif mode == "checked":
            indexes = [i for i in indexes if self.tree.topLevelItem(i).checkState(0) == QtCore.Qt.Checked]
        if not indexes:
            self._message("Execute", "No remaining steps selected. Validate and insert, or check a step.")
            return
        answer = QtWidgets.QMessageBox.question(
            self, "Confirm execution", f"Execute {len(indexes)} step(s) in the current scene?\n"
            "Review the actions and back up your scene first.",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No,
        )
        if answer != QtWidgets.QMessageBox.Yes:
            self.report.info("EXECUTION", "User cancelled execution")
            self._refresh_log()
            return
        for i in indexes:
            try:
                results = self.workflow.run_step(i)
                item = self.tree.topLevelItem(i)
                item.setText(0, item.text(0) + " — attempted")
                self._refresh_log()
                if any(isinstance(r, str) and r.startswith(("ERROR", "SKIP")) for r in results):
                    self._message("Execution stopped", "An action failed or was skipped. Review the log before continuing.")
                    break
            except Exception as exc:
                self.report.error("EXECUTION", str(exc))
                self._message("Execution stopped", exc)
                break
        self._refresh_log()
