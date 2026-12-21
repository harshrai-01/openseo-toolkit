import pytest

from openseo.audit import _normalise_url, _same_host, audit_site


def test_normalise_removes_fragment():
    assert _normalise_url("https://example.com/path#section") == "https://example.com/path"


def test_same_host():
    assert _same_host("https://example.com", "https://example.com/page")
    assert not _same_host("https://example.com", "https://other.com")


def test_invalid_url():
    with pytest.raises(ValueError):
        audit_site("file:///etc/passwd")


def test_max_pages_validation():
    with pytest.raises(ValueError):
        audit_site("https://example.com", max_pages=0)
