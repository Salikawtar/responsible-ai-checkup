from app import audit


def test_log_starts_empty(tmp_path):
    assert audit.read_log(tmp_path / "log.jsonl") == []


def test_actions_are_added_in_order(tmp_path):
    path = tmp_path / "log.jsonl"
    audit.log_action("Kawtar", "update_fact", "hirefast", {"field": "employee_count"}, path=path)
    audit.log_action("Reviewer", "accepted", "hirefast", path=path)
    log = audit.read_log(path)
    assert [e["who"] for e in log] == ["Kawtar", "Reviewer"]
    assert all(e["when"] for e in log)


def test_old_lines_never_change(tmp_path):
    path = tmp_path / "log.jsonl"
    audit.log_action("Kawtar", "update_fact", "hirefast", path=path)
    first_line = path.read_text(encoding="utf-8")
    audit.log_action("Reviewer", "accepted", "hirefast", path=path)
    # The file must still start with exactly the first line: nothing was rewritten.
    assert path.read_text(encoding="utf-8").startswith(first_line)


def test_there_is_no_edit_or_delete_function():
    public = [name for name in dir(audit) if not name.startswith("_")]
    for word in ("edit", "delete", "remove", "update", "clear"):
        assert not any(word in name for name in public)
