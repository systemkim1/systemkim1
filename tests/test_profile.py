import pytest

from scripts.profile_update import START, END, replace


def test_keep_manual_notes():
    text = f"intro {START}old{END} notes"
    result = replace(text, "new")
    assert result == f"intro {START}\nnew\n{END} notes"
    assert replace(result, "new") == result


def test_broken_markers():
    for text in (START, END + START, START + END + END):
        with pytest.raises(ValueError):
            replace(text, "new")
