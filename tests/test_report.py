import json

from openseo.audit import AuditResult, Issue
from openseo.report import write_html, write_json


def sample():
    return AuditResult("https://example.com", 0, [], [
        Issue("warning", "missing_title", "Title missing", "https://example.com", "Add a title")
    ], False, False)


def test_json_report(tmp_path):
    target = tmp_path / "report.json"
    write_json(sample(), target)
    data = json.loads(target.read_text())
    assert data["start_url"] == "https://example.com"
    assert data["issues"][0]["code"] == "missing_title"


def test_html_report_escapes_content(tmp_path):
    result = sample()
    result.issues[0].message = "<script>alert(1)</script>"
    target = tmp_path / "report.html"
    write_html(result, target)
    content = target.read_text()
    assert "<script>alert(1)</script>" not in content
    assert "&lt;script&gt;" in content
