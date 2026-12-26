import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import image_release as release


class McpGate(unittest.TestCase):
    def test_exact_attempt(self):
        with patch.object(release.subprocess, "check_output") as api:
            for attempt, sha, status, name, count, passed in [
                (2, "head", "success", "MCP compatibility", 1, True),
                (2, "other", "success", "MCP compatibility", 1, False),
                (2, "head", "skipped", "MCP compatibility", 1, False),
                (2, "head", "failure", "MCP compatibility", 1, False),
                (2, "head", "success", "unrelated", 1, False),
                (2, "head", "success", "MCP compatibility", 2, False),
                (None, "head", "success", "MCP compatibility", 1, False),
            ]:
                with self.subTest(sha=sha, status=status, name=name):
                    job = dict(
                        head_sha=sha,
                        conclusion="success",
                        steps=[dict(name=name, conclusion=status)],
                    )
                    api.return_value = json.dumps(dict(total_count=count, jobs=[job]))
                    if passed:
                        release.verify_mcp_step("org/repo", 123, "head", attempt)
                        self.assertIn(
                            "/runs/123/attempts/2/jobs", api.call_args[0][0][-1]
                        )
                    else:
                        with self.assertRaises(ValueError):
                            release.verify_mcp_step("org/repo", 123, "head", attempt)


class McpSmoke(unittest.TestCase):
    def test_result_identity_and_scope(self):
        from check_mcp import check, transport

        day = "2026-12-25"
        sample = dict(
            dataset="stage_high",
            requested_date=day,
            actual_date=day,
            quality="partial",
            rules_version="stage-high-rules-v2",
            count=0,
            availability="published",
        )
        calls = []
        detail = dict(sample, items=[])

        def call(name, **args):
            calls.append(name)
            return detail if name == "query_dataset" else dict(datasets=[sample])

        with self.assertRaises(ValueError):
            list(check(call, day, ["private"]))
        self.assertEqual(calls, ["list_datasets"])
        self.assertEqual(list(check(call, day, ["stage_high"]))[0]["count"], 0)
        for change in (
            dict(actual_date="2026-12-24"),
            dict(count=None),
            dict(count=2),
            dict(quality="unavailable"),
            dict(rules_version="other"),
        ):
            detail = dict(sample, items=[])
            detail.update(change)
            with self.assertRaises(ValueError):
                list(check(call, day, ["stage_high"]))
        with self.assertRaises(ValueError):
            transport("http://host/api/ai/v1/mcp", "fixture")
