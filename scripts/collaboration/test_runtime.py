"""Behavioural checks in E-drive Git fixtures; never import product test fixtures."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import runtime as app

REPO = Path(__file__).resolve().parents[2]
TEMP = REPO / ".tmp/project-hardening-h2/tests"
TEMP.mkdir(parents=True, exist_ok=True)


class Behaviour(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="场景 ", dir=TEMP)
        self.root = Path(self.temporary.name).resolve()
        self.addCleanup(self.temporary.cleanup)
        self.git("init", "-q", "-b", "fixture")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@invalid.example",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "fixture",
        )
        head = self.git("rev-parse", "HEAD").strip()
        self.write("source.py", "RESULT = 1\n")  # intentionally untracked
        self.write("spec.md", "# 范围\n")
        self.write("handoff.md", "# 待测\n")
        self.write("run.log", "fixture command exited 0\n")
        self.write(
            "manifest.json",
            {
                "files": [
                    {"path": "source.py", "sha256": app.digest(self.root / "source.py")}
                ]
            },
        )
        actors = {}
        for name, family in (
            ("developer", "gpt"),
            ("tester", "glm"),
            ("reviewer", "gpt"),
            ("ds", "deepseek"),
            ("child", "gpt"),
        ):
            self.write(
                name + "-identity.json",
                {
                    "actor": name,
                    "session_id": "session-" + name,
                    "model_family": family,
                    "source": "host_record",
                    "evidence": self.ref("run.log"),
                },
            )
            actors[name] = {
                "model_family": family,
                "session_id": "session-" + name,
                "identity": "human_reviewed",
                "identity_evidence": self.ref(name + "-identity.json"),
            }
        self.raw = {
            "schema_version": 1,
            "state_revision": 1,
            "branch": "fixture",
            "head": head,
            "actors": actors,
            "tasks": [
                {
                    "stage": "H2",
                    "title": "隔离场景",
                    "state": "awaiting_glm",
                    "spec": self.ref("spec.md"),
                    "handoff": "handoff.md",
                    "candidate_id": "candidate-01",
                    "base": head,
                    "head": head,
                    "implementation": self.ref("manifest.json"),
                    "developers": ["developer"],
                    "required_checks": ["normal", "recovery"],
                    "next_action": "由 GLM 独立验收",
                }
            ],
            "milestones": [],
        }
        self.save(self.raw)

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        ).stdout

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(value, ensure_ascii=False, indent=2) + "\n"
            if not isinstance(value, str)
            else value,
            encoding="utf-8",
        )

    def ref(self, name):
        return {"path": name, "sha256": app.digest(self.root / name)}

    def save(self, raw):
        self.write(app.STATE, raw)
        state = app.State.model_validate(raw)
        self.write(app.PAGE, app.render(state))
        self.write(app.SCHEMA, app.State.model_json_schema())

    def passed(self, raw=None):
        raw = copy.deepcopy(raw or self.raw)
        task = raw["tasks"][0]
        self.write(
            "test-receipt.json",
            {
                "candidate_sha256": task["implementation"]["sha256"],
                "actor": "tester",
                "session_id": "session-tester",
                "checks": {"normal": 0, "recovery": 0},
                "evidence": [self.ref("run.log")],
            },
        )
        task["test"] = {
            "status": "passed",
            "actor": "tester",
            "receipt": self.ref("test-receipt.json"),
        }
        return raw

    def accepted(self):
        raw = self.passed()
        task = raw["tasks"][0]
        self.write(
            "review.json",
            {
                "candidate_sha256": task["implementation"]["sha256"],
                "actor": "reviewer",
                "session_id": "session-reviewer",
                "test_receipt_sha256": task["test"]["receipt"]["sha256"],
                "verdict": "passed",
                "evidence": [self.ref("run.log")],
            },
        )
        task["review"] = {
            "status": "passed",
            "actor": "reviewer",
            "receipt": self.ref("review.json"),
        }
        task["state"] = "accepted"
        return raw

    def validate(self, raw):
        app.validate(self.root, app.State.model_validate(raw))

    def command(self, *args, stdin=None):
        return subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                "-B",
                str(Path(app.__file__).resolve()),
                "--root",
                str(self.root),
                *args,
            ],
            check=False,
            input=stdin,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=os.environ.copy(),
        )

    def test_context_and_check(self):
        result = self.command("context")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("H2 awaiting_glm", result.stdout)
        self.assertIn("glm:not run", result.stdout)
        self.assertIn("项目 hooks 已停用", result.stdout)
        self.assertLess(len(result.stdout), 4500)
        self.assertEqual(self.command("check").returncode, 0)
        self.write(".codex/hooks.json", {})
        self.assertIn("项目 hooks 配置存在", self.command("context").stdout)

    def test_accepted_archive_still_verifies_every_manifest_member(self):
        accepted = self.accepted()
        task = accepted["tasks"][0]
        frozen = {task["candidate_id"]: (task["implementation"]["sha256"], "archive")}
        self.write("archive/source.py", "RESULT = 1\n")
        self.write("source.py", "RESULT = 2\n")
        with patch.dict(app.ARCHIVED_IMPLEMENTATIONS, frozen):
            self.validate(accepted)
            with self.assertRaisesRegex(app.GateError, "实现漂移"):
                self.validate(self.raw)
            self.write("archive/source.py", "RESULT = 2\n")
            with self.assertRaisesRegex(app.GateError, "实现漂移"):
                self.validate(accepted)

    @unittest.skipUnless(os.name == "nt", "Windows E-drive evidence")
    def test_absolute_evidence_accepts_old_storage_outside_project_parent(self):
        with tempfile.TemporaryDirectory(
            prefix="kei-evidence-", dir=app.EVIDENCE_STORAGE
        ) as dirname:
            path = Path(dirname) / "evidence.log"
            path.write_text("archived evidence\n", encoding="utf-8")
            self.assertFalse(path.resolve().is_relative_to(self.root.parent))
            proof = app.Ref(path=str(path), sha256=app.digest(path))
            self.assertEqual(app.referenced(self.root, proof), path.resolve())
            with (
                patch.object(app, "EVIDENCE_STORAGE", self.root.parent),
                patch.object(app, "RELOCATED_AUDITS", path.parent),
            ):
                self.assertEqual(app.referenced(self.root, proof), path.resolve())
            path.write_text("changed\n", encoding="utf-8")
            with self.assertRaisesRegex(app.GateError, "摘要不符"):
                app.referenced(self.root, proof)
        outside = app.Ref(path="C:/kei-evidence/outside.log", sha256="0" * 64)
        with self.assertRaisesRegex(app.GateError, "外部证据须位于"):
            app.referenced(self.root, outside)

    def test_unknown_schema_rejected(self):
        self.raw["schema_version"] = 2
        self.write(app.STATE, self.raw)
        self.assertNotEqual(self.command("context").returncode, 0)

    def test_untracked_implementation_is_checked(self):
        self.assertIn(
            "source.py", self.git("ls-files", "--others", "--exclude-standard")
        )
        self.validate(self.raw)
        self.write("source.py", "RESULT = 2\n")
        with self.assertRaisesRegex(app.GateError, "实现漂移"):
            self.validate(self.raw)

    def test_evidence_addition_does_not_change_candidate(self):
        original = self.raw["tasks"][0]["implementation"]
        self.write("new-report.md", "# 新报告\n")
        self.validate(self.raw)
        self.assertEqual(original, self.raw["tasks"][0]["implementation"])

    def test_missing_evidence_rejects_and_does_not_write(self):
        proposal = self.accepted()
        proposal["state_revision"] = 2
        original = (self.root / app.STATE).read_bytes()
        (self.root / "run.log").unlink()
        with self.assertRaises(app.GateError):
            app.update(self.root, app.State.model_validate(proposal), 1)
        self.assertEqual(original, (self.root / app.STATE).read_bytes())

    def test_old_candidate_receipt_rejected(self):
        raw = self.passed()
        receipt = app.json_read(self.root / "test-receipt.json")
        receipt["candidate_sha256"] = "0" * 64
        self.write("test-receipt.json", receipt)
        raw["tasks"][0]["test"]["receipt"] = self.ref("test-receipt.json")
        with self.assertRaisesRegex(app.GateError, "候选身份"):
            self.validate(raw)

    def test_developer_cannot_be_tester(self):
        raw = self.passed()
        raw["tasks"][0]["developers"].append("tester")
        with self.assertRaisesRegex(app.GateError, "独立验收栏"):
            self.validate(raw)

    def test_same_model_child_cannot_replace_glm(self):
        raw = self.passed()
        receipt = app.json_read(self.root / "test-receipt.json")
        receipt.update(actor="child", session_id="session-child")
        self.write("test-receipt.json", receipt)
        raw["tasks"][0]["test"].update(
            actor="child", receipt=self.ref("test-receipt.json")
        )
        with self.assertRaisesRegex(app.GateError, "同模型"):
            self.validate(raw)

    def test_declared_role_without_verified_identity_rejected(self):
        raw = self.passed()
        raw["actors"]["tester"]["identity"] = "unverified"
        with self.assertRaisesRegex(app.GateError, "身份尚未"):
            self.validate(raw)

    def test_identity_proof_for_other_session_rejected(self):
        raw = self.passed()
        proof = app.json_read(self.root / "tester-identity.json")
        proof["session_id"] = "unrelated"
        self.write("tester-identity.json", proof)
        raw["actors"]["tester"]["identity_evidence"] = self.ref("tester-identity.json")
        with self.assertRaisesRegex(app.GateError, "身份核实记录"):
            self.validate(raw)

    def test_incomplete_check_matrix_rejected(self):
        for checks in (
            {"normal": 0},
            {"normal": 0, "recovery": 1},
            {"normal": 0, "recovery": False},
        ):
            raw = self.passed()
            receipt = app.json_read(self.root / "test-receipt.json")
            receipt["checks"] = checks
            self.write("test-receipt.json", receipt)
            raw["tasks"][0]["test"]["receipt"] = self.ref("test-receipt.json")
            with self.assertRaisesRegex(app.GateError, "必测链路"):
                self.validate(raw)

    def test_blocked_and_not_run_remain_distinct(self):
        self.validate(self.raw)
        self.raw["tasks"][0]["test"] = {
            "status": "blocked",
            "reason": "fixture service unavailable",
            "receipt": self.ref("run.log"),
        }
        self.validate(self.raw)
        self.assertEqual(
            app.State.model_validate(self.raw).tasks[0].test.status, "blocked"
        )
        del self.raw["tasks"][0]["test"]["receipt"]
        with self.assertRaisesRegex(app.GateError, "blocked"):
            self.validate(self.raw)

    def test_not_run_or_blocked_cannot_be_accepted(self):
        for status in ("not run", "blocked", "failed"):
            raw = copy.deepcopy(self.raw)
            raw["tasks"][0].update(
                state="accepted",
                test={
                    "status": status,
                    "reason": "fixture",
                    "receipt": self.ref("run.log"),
                },
            )
            with self.assertRaises(app.GateError):
                self.validate(raw)

    def test_final_review_required(self):
        raw = self.passed()
        raw["tasks"][0]["state"] = "accepted"
        with self.assertRaisesRegex(app.GateError, "最终技术复核"):
            self.validate(raw)

    def test_accepted_requires_binding_to_test_receipt(self):
        raw = self.accepted()
        receipt = app.json_read(self.root / "review.json")
        receipt["test_receipt_sha256"] = "0" * 64
        self.write("review.json", receipt)
        raw["tasks"][0]["review"]["receipt"] = self.ref("review.json")
        with self.assertRaisesRegex(app.GateError, "绑定本次"):
            self.validate(raw)

    def test_valid_acceptance_does_not_authorize_git(self):
        raw = self.accepted()
        raw["state_revision"] = 2
        self.write("proposal.json", raw)
        result = self.command(
            "update",
            "--proposal",
            str(self.root / "proposal.json"),
            "--expected-revision",
            "1",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Git 操作未获授权", result.stdout)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "1")

    def test_stale_revision_does_not_write(self):
        proposal = copy.deepcopy(self.raw)
        proposal["state_revision"] = 2
        before = (self.root / app.STATE).read_bytes()
        with self.assertRaisesRegex(app.GateError, "revision"):
            app.update(self.root, app.State.model_validate(proposal), 0)
        self.assertEqual(before, (self.root / app.STATE).read_bytes())

    def test_developer_history_cannot_be_removed(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        raw["tasks"][0]["developers"] = ["ds"]
        with self.assertRaisesRegex(app.GateError, "历史只能追加"):
            app.update(self.root, app.State.model_validate(raw), 1)

    def test_actor_identity_cannot_be_relabelled(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        raw["actors"]["developer"]["model_family"] = "deepseek"
        with self.assertRaisesRegex(app.GateError, "身份不可重写"):
            app.update(self.root, app.State.model_validate(raw), 1)

    def test_matrix_cannot_be_reduced_on_update(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        raw["tasks"][0]["required_checks"] = ["normal"]
        with self.assertRaisesRegex(app.GateError, "必测矩阵"):
            app.update(self.root, app.State.model_validate(raw), 1)

    def test_two_concurrent_updates_only_one_wins(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        self.write("proposal.json", raw)
        args = [
            sys.executable,
            "-X",
            "utf8",
            "-B",
            str(Path(app.__file__).resolve()),
            "--root",
            str(self.root),
            "update",
            "--proposal",
            str(self.root / "proposal.json"),
            "--expected-revision",
            "1",
        ]
        first = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        second = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        first.communicate(timeout=30)
        second.communicate(timeout=30)
        self.assertEqual(sorted([first.returncode, second.returncode]), [0, 1])
        self.assertEqual(app.load(self.root).state_revision, 2)

    def test_live_lock_is_not_stolen(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        with app.lock(self.root):
            with self.assertRaises(FileExistsError):
                app.update(self.root, app.State.model_validate(raw), 1)
            self.assertTrue((self.root / ".tmp/collaboration/state.lock").exists())

    def test_projection_drift_and_recovery(self):
        self.write(app.PAGE, "# stale\n")
        self.assertNotEqual(self.command("check").returncode, 0)
        self.assertEqual(self.command("render", "--write").returncode, 0)
        self.assertEqual(self.command("check").returncode, 0)

    def test_projection_write_failure_keeps_committed_json_recoverable(self):
        raw = copy.deepcopy(self.raw)
        raw["state_revision"] = 2
        original_atomic = app.atomic

        def fail_page(path, data):
            if path == self.root / app.PAGE:
                raise OSError("fixture write failure")
            original_atomic(path, data)

        with (
            patch.object(app, "atomic", side_effect=fail_page),
            self.assertRaisesRegex(app.GateError, "JSON 已更新"),
        ):
            app.update(self.root, app.State.model_validate(raw), 1)
        self.assertEqual(app.load(self.root).state_revision, 2)
        self.assertEqual(self.command("render", "--write").returncode, 0)
        self.assertFalse((self.root / ".tmp/collaboration/state.lock").exists())

    def test_path_escape_and_duplicate_members_rejected(self):
        for files in (
            [{"path": "../escape.py", "sha256": "0" * 64}],
            [{"path": "source.py", "sha256": None}] * 2,
        ):
            self.write("manifest.json", {"files": files})
            self.raw["tasks"][0]["implementation"] = self.ref("manifest.json")
            with self.assertRaises(app.GateError):
                self.validate(self.raw)

    def test_expected_deleted_member_is_verified(self):
        self.write("manifest.json", {"files": [{"path": "removed.py", "sha256": None}]})
        self.raw["tasks"][0]["implementation"] = self.ref("manifest.json")
        self.validate(self.raw)
        self.write("removed.py", "unexpected")
        with self.assertRaisesRegex(app.GateError, "预期删除"):
            self.validate(self.raw)

    def test_hook_returns_bounded_context(self):
        result = self.command(
            "hook",
            stdin=json.dumps({"hook_event_name": "SessionStart", "source": "compact"}),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "H2 awaiting_glm",
            json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"],
        )
        self.assertNotEqual(self.command("context", "--limit", "10").returncode, 0)

    def test_deepseek_replacement_requires_explicit_authorization(self):
        raw = self.passed()
        task = raw["tasks"][0]
        receipt = app.json_read(self.root / "test-receipt.json")
        receipt.update(actor="ds", session_id="session-ds")
        self.write("test-receipt.json", receipt)
        task["test"].update(actor="ds", receipt=self.ref("test-receipt.json"))
        task["tester_family"] = "deepseek"
        with self.assertRaisesRegex(app.GateError, "用户明确指定"):
            self.validate(raw)
        self.write(
            "authorization.json",
            {
                "decision": "replace_glm",
                "stage": "H2",
                "model_family": "deepseek",
                "evidence": self.ref("run.log"),
            },
        )
        task["replacement_authorization"] = self.ref("authorization.json")
        self.validate(raw)

    def test_authorization_for_other_stage_cannot_be_reused(self):
        raw = self.passed()
        task = raw["tasks"][0]
        receipt = app.json_read(self.root / "test-receipt.json")
        receipt.update(actor="ds", session_id="session-ds")
        self.write("test-receipt.json", receipt)
        task["test"].update(actor="ds", receipt=self.ref("test-receipt.json"))
        task["tester_family"] = "deepseek"
        self.write(
            "authorization.json",
            {
                "decision": "replace_glm",
                "stage": "H1",
                "model_family": "deepseek",
                "evidence": self.ref("run.log"),
            },
        )
        task["replacement_authorization"] = self.ref("authorization.json")
        with self.assertRaisesRegex(app.GateError, "未指向本阶段"):
            self.validate(raw)

    def test_changing_candidate_clears_old_test_result(self):
        raw = self.passed()
        raw["state_revision"] = 2
        self.write(
            "new-manifest.json",
            {
                "files": [
                    {"path": "source.py", "sha256": app.digest(self.root / "source.py")}
                ]
            },
        )
        raw["tasks"][0]["implementation"] = self.ref("new-manifest.json")
        with self.assertRaisesRegex(app.GateError, "更换候选"):
            app.update(self.root, app.State.model_validate(raw), 1)
        raw["tasks"][0].update(
            state="in_progress",
            candidate_id="candidate-02",
            test={"status": "not run"},
            review={"status": "not run"},
        )
        app.update(self.root, app.State.model_validate(raw), 1)
        self.assertEqual(app.load(self.root).tasks[0].candidate_id, "candidate-02")


if __name__ == "__main__":
    unittest.main(verbosity=2)
