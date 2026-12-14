"""lockdrift - lockfile vs manifest dependency drift auditor (two inputs).

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("LD001", 'dependency missing from lock', "high", 'manifest declares a dependency that the lockfile does not pin'),
    Rule("LD002", 'residual locked package', "medium", 'lockfile contains a package no longer declared in the manifest'),
    Rule("LD003", 'version conflict', "critical", 'manifest and lockfile disagree on the version of the same package'),
    Rule("LD004", 'locked package without integrity', "high", 'locked package has no integrity hash, so tampering is undetectable'),
)
RULE_BY_ID = {r.id: r for r in RULES}


def audit_files(manifest_path: str, lock_path: str) -> Report:
    try:
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        lock = json.loads(Path(lock_path).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError) as exc:
        report = build_report([])
        report.errors.append(str(exc))
        return report
    declared = manifest.get("dependencies", {})
    packages = lock.get("packages", [])
    if not isinstance(declared, dict) or not isinstance(packages, list):
        report = build_report([])
        report.errors.append("dependencies must be an object and packages must be an array")
        return report
    findings = []
    locked = {}
    for idx, pkg in enumerate(packages, 1):
        if not isinstance(pkg, dict):
            continue
        name = str(pkg.get("name", ""))
        locked[name] = pkg
        if not pkg.get("integrity"):
            findings.append(make(RULE_BY_ID, "lock.json", idx, "LD004",
                                 f"name={name} integrity missing"))
    scanned = 0
    for idx, name in enumerate(sorted(declared), 1):
        scanned += 1
        requested = str(declared[name])
        if name not in locked:
            findings.append(make(RULE_BY_ID, "manifest.json", idx, "LD001",
                                 f"name={name} requested={requested} lock=missing"))
            continue
        pinned = str(locked[name].get("version", ""))
        if pinned and pinned != requested:
            findings.append(make(RULE_BY_ID, "manifest.json", idx, "LD003",
                                 f"name={name} manifest={requested} lock={pinned}"))
    for idx, name in enumerate(sorted(set(locked) - set(declared)), 1):
        findings.append(make(RULE_BY_ID, "lock.json", idx, "LD002",
                             f"name={name} version={locked[name].get('version','')} manifest=missing"))
    return build_report(findings, scanned=scanned)


def audit_file(path, *extra):
    report = Report()
    report.errors.append("this tool needs two inputs; call audit_files(first, second)")
    return report
