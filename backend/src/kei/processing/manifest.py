"""M3.1基线：输入清单和完整性依据，不执行内容语义解析。"""

import json
from typing import Any

from kei.adapters.database import AssetVersion, ProcessingAttempt, ProcessingRun


def manifest_outputs(
    run: ProcessingRun,
    version: AssetVersion,
    attempt: ProcessingAttempt,
    report: dict[str, Any],
) -> dict[str, bytes]:
    input_info: dict[str, Any] = {
        "version_id": str(run.version_id),
        "asset_id": str(version.asset_id),
        "content_sha256": run.input_sha256,
        "byte_size": run.input_byte_size,
        "media_type": version.media_type,
    }
    if run.config["include_filename"]:
        input_info["original_filename"] = version.original_filename
    manifest = {
        "schema_version": "m3-input-manifest-1",
        "input": input_info,
        "processing": {
            "run_id": str(run.id),
            "attempt_id": str(attempt.id),
            "attempt_number": attempt.number,
            "processor_name": run.processor_name,
            "processor_version": run.processor_version,
            "rule_version": run.rule_version,
            "model_name": run.model_name,
            "model_revision": run.model_revision,
            "config": run.config,
            "config_sha256": run.config_sha256,
        },
        "quality_report_filename": "integrity-report.json",
    }
    return {
        name: (json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n").encode(
            "utf-8"
        )
        for name, value in {
            "input-manifest.json": manifest,
            "integrity-report.json": report,
        }.items()
    }
