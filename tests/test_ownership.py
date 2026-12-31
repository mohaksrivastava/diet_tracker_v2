"""Users may only change their own logs and nudges."""

import pytest

from db.logs import delete_log_entry, update_log_entry
from db.nudges import mark_nudge_seen


class _FakeConn:
    """Holds one row (id=7, owner=1) and applies the id/user_id filter from the params."""

    def __init__(self):
        self.sql = ''
        self.rowcount = 0

    def cursor(self): return self
    def __enter__(self): return self
    def __exit__(self, *exc): return False
    def commit(self): pass

    def execute(self, sql, params):
        self.sql = ' '.join(sql.split()).replace(' = ', '=')
        assert self.sql.endswith('WHERE id=%s AND user_id=%s')
        self.rowcount = int(tuple(params[-2:]) == (7, 1))


CALLS = {
    'update_log': lambda c, uid: update_log_entry(c, uid, 7, 'lunch', 100, 1, 2, 3, 4),
    'delete_log': lambda c, uid: delete_log_entry(c, uid, 7),
    'mark_nudge': lambda c, uid: mark_nudge_seen(c, uid, 7),
}


@pytest.mark.parametrize('name', CALLS)
def test_owner_can_change_row(name):
    assert CALLS[name](_FakeConn(), 1) is True


@pytest.mark.parametrize('name', CALLS)
def test_other_user_cannot_change_row(name):
    assert CALLS[name](_FakeConn(), 2) is False
