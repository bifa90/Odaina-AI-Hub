"""ReportManager — session reports (TXT + JSON) and cumulative stats.

Restructured from the original tool's ReportManager. Program-agnostic: the
caller supplies tool/adapter metadata instead of reading 3ds Max state.
Sessions are written under ~/.odaina_hub/logs/ with a cumulative stats.json.
"""

from __future__ import annotations

import datetime
import json
import logging
import os
import time
import uuid
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_REPORTS_DIR = Path.home() / ".odaina_hub" / "logs"
DEFAULT_STATS_FILE = Path.home() / ".odaina_hub" / "stats.json"


class ReportManager:
    """Collects execution events and writes per-session reports."""

    def __init__(
        self,
        tool_name="Odaina AI Hub",
        version="0.01.0",
        adapter_name=None,
        qt_version=None,
        reports_dir=None,
        stats_file=None,
    ):
        self.tool_name = tool_name
        self.version = version
        self.adapter_name = adapter_name
        self.qt_version = qt_version
        self.reports_dir = Path(reports_dir) if reports_dir else DEFAULT_REPORTS_DIR
        self.stats_file = Path(stats_file) if stats_file else DEFAULT_STATS_FILE

        self.session_id = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_" + uuid.uuid4().hex[:8]
        self.session_start = time.time()
        self.entries: list[dict] = []
        self.errors: list[dict] = []
        self.warnings: list[dict] = []
        self.hints: list[dict] = []
        self.diagnostics: list[dict] = []
        self.step_times: list[dict] = []
        self.action_stats: dict[str, dict] = {}
        self._ensure_dirs()
        self.session_txt = self.reports_dir / f"session_{self.session_id}.txt"
        self.session_json = self.reports_dir / f"session_{self.session_id}.json"
        self.event_log = self.reports_dir / f"session_{self.session_id}.jsonl"
        self.info(
            "SESSION",
            f"Started | {tool_name} v{version} | adapter={adapter_name or 'none'}",
        )

    # -- logging primitives -------------------------------------------------
    def _log(self, category, message, level="info", extra=None):
        entry = {
            "time": datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "category": category,
            "level": level,
            "message": str(message),
        }
        if extra:
            entry["extra"] = extra
        self.entries.append(entry)
        try:
            with self.event_log.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
        except OSError as exc:
            logger.warning("Live event log write failed: %s", exc)
        if level == "error":
            self.errors.append(entry)
        elif level == "warning":
            self.warnings.append(entry)
        elif level == "hint":
            self.hints.append(entry)
        elif level == "diagnostic":
            self.diagnostics.append(entry)

    def info(self, cat, msg, extra=None):
        self._log(cat, msg, "info", extra)

    def warn(self, cat, msg, extra=None):
        self._log(cat, msg, "warning", extra)

    def error(self, cat, msg, extra=None):
        self._log(cat, msg, "error", extra)

    def hint(self, cat, msg, extra=None):
        self._log(cat, msg, "hint", extra)

    def diagnostic(self, cat, msg, extra=None):
        self._log(cat, msg, "diagnostic", extra)

    # -- structured events --------------------------------------------------
    def log_action(self, action_name, status, duration, error_msg=None):
        stat = self.action_stats.setdefault(
            action_name,
            {"count": 0, "success": 0, "fail": 0, "total_time": 0.0, "errors": []},
        )
        stat["count"] += 1
        stat["total_time"] += duration
        if status == "success":
            stat["success"] += 1
            self.info("ACTION", f"{action_name} succeeded", {
                "action": action_name, "status": status,
                "duration_ms": round(duration * 1000, 2),
            })
        else:
            stat["fail"] += 1
            if error_msg and len(stat["errors"]) < 5:
                stat["errors"].append(str(error_msg)[:200])
            self.error(
                "ACTION",
                f"{action_name} failed: {error_msg}",
                {"duration_ms": round(duration * 1000, 2)},
            )

    def log_step(self, step_index, title, duration, success_count, fail_count):
        self.step_times.append(
            {
                "index": step_index,
                "title": title,
                "duration_ms": round(duration * 1000, 2),
                "success": success_count,
                "fail": fail_count,
            }
        )
        level = "info" if fail_count == 0 else "warning"
        self._log(
            "STEP",
            f"#{step_index + 1} '{title}' — {success_count} OK / {fail_count} FAIL — "
            f"{round(duration * 1000, 2)}ms",
            level,
        )

    def summary(self) -> dict:
        total_time = time.time() - self.session_start
        total_actions = sum(s["count"] for s in self.action_stats.values())
        total_success = sum(s["success"] for s in self.action_stats.values())
        total_fail = sum(s["fail"] for s in self.action_stats.values())
        return {
            "session_id": self.session_id,
            "tool": self.tool_name,
            "version": self.version,
            "adapter": self.adapter_name,
            "qt_version": self.qt_version,
            "duration_sec": round(total_time, 2),
            "total_actions": total_actions,
            "total_success": total_success,
            "total_fail": total_fail,
            "success_rate": round(total_success / total_actions * 100, 2) if total_actions else 0.0,
            "total_steps": len(self.step_times),
            "total_errors": len(self.errors),
            "total_warnings": len(self.warnings),
            "total_hints": len(self.hints),
            "total_diagnostics": len(self.diagnostics),
        }

    # -- persistence --------------------------------------------------------
    def _ensure_dirs(self):
        try:
            self.reports_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            logger.warning("Could not create reports dir %s: %s", self.reports_dir, exc)

    def save(self):
        self._ensure_dirs()
        s = self.summary()
        self._log(
            "SESSION",
            f"Ended | {s['total_actions']} actions | {s['success_rate']}% success | "
            f"{s['duration_sec']}s",
        )
        self._write_txt(s)
        self._write_json(s)
        self._update_stats(s)
        return str(self.session_txt)

    def _write_txt(self, s):
        try:
            self.session_txt.write_text(self._render_txt(s), encoding="utf-8")
        except OSError as exc:
            logger.warning("TXT report write failed: %s", exc)

    def _write_json(self, s):
        try:
            payload = {
                "meta": {
                    "tool": self.tool_name,
                    "version": self.version,
                    "adapter": self.adapter_name,
                    "qt_version": self.qt_version,
                    "session_id": self.session_id,
                    "generated_at": datetime.datetime.now().isoformat(),
                },
                "summary": s,
                "steps": self.step_times,
                "action_stats": self.action_stats,
                "errors": self.errors,
                "warnings": self.warnings,
                "hints": self.hints,
                "diagnostics": self.diagnostics,
                "full_log": self.entries,
            }
            self.session_json.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            logger.warning("JSON report write failed: %s", exc)

    def _update_stats(self, s):
        try:
            stats = {}
            if self.stats_file.exists():
                stats = json.loads(self.stats_file.read_text(encoding="utf-8"))
            stats.setdefault("total_sessions", 0)
            stats.setdefault("total_actions", 0)
            stats.setdefault("total_success", 0)
            stats.setdefault("total_fail", 0)
            stats.setdefault("total_time_sec", 0)
            stats.setdefault("actions_by_name", {})
            stats.setdefault("recent_sessions", [])
            stats["total_sessions"] += 1
            stats["total_actions"] += s["total_actions"]
            stats["total_success"] += s["total_success"]
            stats["total_fail"] += s["total_fail"]
            stats["total_time_sec"] += s["duration_sec"]
            for name, stat in self.action_stats.items():
                agg = stats["actions_by_name"].setdefault(
                    name, {"count": 0, "success": 0, "fail": 0}
                )
                agg["count"] += stat["count"]
                agg["success"] += stat["success"]
                agg["fail"] += stat["fail"]
            stats["recent_sessions"].insert(
                0,
                {
                    "id": self.session_id,
                    "when": datetime.datetime.now().isoformat(),
                    "actions": s["total_actions"],
                    "success_rate": s["success_rate"],
                    "duration_sec": s["duration_sec"],
                    "errors": s["total_errors"],
                    "warnings": s["total_warnings"],
                },
            )
            stats["recent_sessions"] = stats["recent_sessions"][:30]
            self.stats_file.parent.mkdir(parents=True, exist_ok=True)
            self.stats_file.write_text(
                json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except (OSError, ValueError) as exc:
            logger.warning("Stats update failed: %s", exc)

    def _render_txt(self, s) -> str:
        sep = "=" * 78
        lines = [
            sep,
            f"  {self.tool_name} — Session Report",
            f"  Version: {self.version}",
            f"  Adapter: {self.adapter_name or 'none'}",
            f"  Session: {self.session_id}",
            sep,
            "",
        ]
        lines += self._section("SUMMARY", [f"  {k:<25}: {v}" for k, v in s.items()])
        lines += self._section(
            "STEPS",
            [
                f"  {'✓' if st['fail'] == 0 else '✗'} #{st['index'] + 1:<3} "
                f"{st['title'][:48]:<48} ok={st['success']:<3} fail={st['fail']:<3} "
                f"{st['duration_ms']}ms"
                for st in self.step_times
            ],
        )
        lines += self._section(
            "ACTION STATISTICS",
            [
                f"  {'✓' if stat['fail'] == 0 else '✗'} {name:<30} "
                f"count={stat['count']:<4} ok={stat['success']:<4} fail={stat['fail']:<4} "
                f"avg={round(stat['total_time'] / stat['count'] * 1000, 2) if stat['count'] else 0:>7}ms"
                for name, stat in sorted(self.action_stats.items())
            ],
        )
        lines += self._section(
            "ERRORS", [f"  [{e['time']}] [{e['category']}] {e['message']}" for e in self.errors]
        )
        lines += self._section(
            "WARNINGS",
            [f"  [{w['time']}] [{w['category']}] {w['message']}" for w in self.warnings],
        )
        lines += self._section(
            "HINTS (suggested fixes)",
            [f"  [{h['time']}] {h['message']}" for h in self.hints],
        )
        lines += self._section(
            "DIAGNOSTICS",
            [f"  [{d['time']}] [{d['category']}] {d['message']}" for d in self.diagnostics],
        )
        lines += self._section(
            "TIMELINE",
            [
                f"  [{e['time']}] [{e['level'].upper():<10}] [{e['category']:<10}] {e['message']}"
                for e in self.entries
            ],
        )
        lines += [
            sep,
            f"  Report generated at {datetime.datetime.now().isoformat()}",
            sep,
            "",
        ]
        return "\n".join(lines)

    @staticmethod
    def _section(title, rows):
        if not rows:
            return []
        return [
            "┌" + "─" * 76 + "┐",
            f"│ {title}" + " " * max(0, 75 - len(title)) + "│",
            "└" + "─" * 76 + "┘",
            *rows,
            "",
        ]

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def open_reports_folder(reports_dir=None):
        folder = Path(reports_dir) if reports_dir else DEFAULT_REPORTS_DIR
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if hasattr(os, "startfile"):
                os.startfile(folder)
            elif os.uname().sysname == "Darwin":
                os.system(f'open "{folder}"')
            else:
                os.system(f'xdg-open "{folder}"')
            return True
        except Exception:
            return False

    @staticmethod
    def latest_report_path(reports_dir=None):
        folder = Path(reports_dir) if reports_dir else DEFAULT_REPORTS_DIR
        try:
            files = list(folder.glob("session_*.txt"))
            if not files:
                return None
            files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return str(files[0])
        except OSError:
            return None
