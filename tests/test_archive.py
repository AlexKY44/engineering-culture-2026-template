from types import SimpleNamespace

import pytest

from app import archive


def test_window_after_rotation(monkeypatch: pytest.MonkeyPatch) -> None:
    now = 1000.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))

    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None
    assert window.observe(30) == 15.0

    now += archive.WINDOW_SECONDS

    assert window.observe(30) is None
    assert window.observe(50) is None
    assert window.observe(90) == 40.0

    now += archive.WINDOW_SECONDS

    assert window.observe(100) is None
    assert window.observe(200) is None
    assert window.observe(300) == 150.0


def test_rotation_before_third_call(monkeypatch: pytest.MonkeyPatch) -> None:
    now = 1000.0
    monkeypatch.setattr(archive, "time", SimpleNamespace(monotonic=lambda: now))

    window = archive.RecentWindow()

    assert window.observe(10) is None
    assert window.observe(20) is None

    now += archive.WINDOW_SECONDS

    assert window.observe(30) is None
    assert window.observe(40) is None
    assert window.observe(50) == 35.0
