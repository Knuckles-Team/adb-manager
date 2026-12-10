"""Tests of the connector ontology pack: every class must roll up to core."""

import re
from pathlib import Path

import pytest

TTL = Path(__file__).resolve().parents[1] / "adb_manager/ontology/adb-manager.ttl"
CORE = "https://knuckles-team.github.io/ontology/core#"
PACK = "https://knuckles-team.github.io/ontology/connector/adb-manager#"


def _expand(term: str, prefixes: dict[str, str]) -> str:
    term = term.strip()
    if term.startswith("<") and term.endswith(">"):
        return term[1:-1]
    prefix, _, local = term.partition(":")
    return prefixes.get(prefix, prefix + ":") + local


def _pack() -> tuple[set[str], dict[str, set[str]], dict[str, tuple[str, str]]]:
    text = TTL.read_text(encoding="utf-8")
    prefixes = {
        match.group(1): match.group(2)
        for match in re.finditer(r"@prefix\s+(\w*):\s*<([^>]+)>", text)
    }
    classes: set[str] = set()
    supers: dict[str, set[str]] = {}
    properties: dict[str, tuple[str, str]] = {}
    for statement in text.split(" ."):
        body = "\n".join(
            line for line in statement.splitlines() if not line.strip().startswith("#")
        ).strip()
        if not body or body.startswith("@"):
            continue
        head, _, rest = body.partition(" ")
        subject = _expand(head, prefixes)
        if re.search(r"\ba\s+owl:Class\b", rest):
            classes.add(subject)
        for match in re.finditer(r"rdfs:subClassOf\s+([^;]+)", rest):
            for term in match.group(1).split(","):
                supers.setdefault(subject, set()).add(
                    _expand(term.split()[0], prefixes)
                )
        if re.search(r"\ba\s+owl:ObjectProperty\b", rest):
            domain = re.search(r"rdfs:domain\s+(\S+)", rest)
            rng = re.search(r"rdfs:range\s+(\S+)", rest)
            if domain and rng:
                properties[subject] = (
                    _expand(domain.group(1), prefixes),
                    _expand(rng.group(1), prefixes),
                )
    return classes, supers, properties


def _reaches_core(class_name: str, supers: dict[str, set[str]]) -> bool:
    seen: set[str] = set()
    frontier = [class_name]
    while frontier:
        node = frontier.pop()
        if node != class_name and node.startswith(CORE):
            return True
        if node not in seen:
            seen.add(node)
            frontier.extend(supers.get(node, ()))
    return False


@pytest.mark.spec("CONN-ADB-MANAGER-R003")
def test_every_class_reaches_the_core_namespace():
    classes, supers, _ = _pack()
    assert classes == {
        PACK + "AndroidDevice",
        PACK + "AppPackage",
        PACK + "DeviceProbe",
        PACK + "DeviceObservation",
    }
    for class_name in classes:
        assert _reaches_core(class_name, supers), class_name


@pytest.mark.spec("CONN-ADB-MANAGER-R003")
def test_installed_on_links_packages_to_devices():
    _, _, properties = _pack()
    assert properties.get(PACK + "installedOn") == (
        PACK + "AppPackage",
        PACK + "AndroidDevice",
    )


def test_the_pack_never_imports_a_parent():
    assert "owl:imports" not in TTL.read_text(encoding="utf-8")
