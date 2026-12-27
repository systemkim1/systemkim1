from scripts.aggregate_security_reports import norm_severity, render_markdown


def test_grype_severity_and_installed_version():
    assert norm_severity("Negligible") == "NEGLIGIBLE"
    assert norm_severity("unrecognised") == "UNKNOWN"
    finding = dict(tool="grype-upstream", id="example", package="demo",
                   installed_version="1.2", target="Conda / native",
                   severity="NEGLIGIBLE")
    meta = dict(repository="example", generated_at="test", ref="main",
                sha="abc", run_url="")
    md = render_markdown("Test", [finding], meta)
    assert "| NEGLIGIBLE | 1 |" in md
    assert "demo@1.2" in md
