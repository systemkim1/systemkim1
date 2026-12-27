from conda.review_matches import classify


def test_build_specific():
    issue = dict(package="libzlib", id="CVE-2026-85091", tool="grype-upstream", installed_version="1.3.2")
    data = {"libzlib": dict(version="1.3.2", build="hc0fcb76_4")}
    checks = dict(architecture="x86_64")
    assert classify(issue, data, checks)[0] == "backport"
    data["libzlib"]["build"] = "older"
    assert classify(issue, data, checks)[0] == "review"


def test_version_and_component():
    issue = dict(package="python", id="CVE-2026-147483", tool="grype-upstream", installed_version="3.15.3")
    data = {"python": dict(version="3.15.3")}
    checks = dict(architecture="x86_64", python="3.15.3")
    assert classify(issue, data, checks)[0] == "open"
    issue["id"] = "CVE-2026-115559"
    assert classify(issue, data, checks)[0] == "outside-range"
    checks["python"] = "3.15.2"
    assert classify(issue, data, checks)[0] == "review"


def test_linker_and_tool_evidence_is_required():
    pkg = "ld_impl_linux-64"
    records = {pkg: dict(version="2.46.1")}
    item = dict(package=pkg, id="CVE-2026-3441", tool="grype-upstream", installed_version="2.46.1")
    checks = dict(architecture="x86_64", ld_targets=["elf64-x86-64"], tools={})
    assert classify(item, records, checks)[0] == "review"
    checks["bfd_libraries"] = []
    assert classify(item, records, checks)[0] == "limited"
    checks["ld_targets"].append("xcoff")
    assert classify(item, records, checks)[0] == "review"
    item["id"] = "CVE-2026-6844"
    checks["tools"]["readelf"] = True
    assert classify(item, records, checks)[0] == "review"
