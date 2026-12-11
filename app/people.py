"""
Who is signed in, their labs and chair groups, and who runs which lab.

The booking tool has no accounts of its own: it runs inside the Gardiner Lab
suite, whose proxy says who is signed in in an X-Suite-User header (set on
every request, and stripped from what the browser sends). Administrators are
marked in the suite's account directory (MoClo's users table); labs, who is a
lab admin in each, and the chair groups labs are in, are in the suite's own
database. Both are read, never written.

An administrator manages accounts and access in the suite's portal, and has no
more rights here than anyone else: in each lab they are a member of, what their
role there gives; a lab's rooms and equipment are its lab admins' to run.

Only run this behind the suite's proxy: reachable directly, anyone could set
the header themselves.
"""

import os
import sqlite3
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from flask import g, request

HEADER = 'X-Suite-User'


def _read(path: str, sql: str, args=()) -> List[sqlite3.Row]:
    if not path or not os.path.exists(path):
        return []
    try:
        conn = sqlite3.connect(f'file:{path}?mode=ro', uri=True, timeout=5)
        conn.row_factory = sqlite3.Row
        try:
            return conn.execute(sql, args).fetchall()
        finally:
            conn.close()
    except sqlite3.Error:
        return []


def directory_path() -> str:
    return os.environ.get('MOCLO_DATABASE_PATH', '/moclo/moclo.db')


def suite_path() -> str:
    return os.environ.get('SUITE_DATABASE_PATH', '/suite/suite.db')


def _has_column(table: str, column: str) -> bool:
    return column in {r['name'] for r in _read(suite_path(), f'PRAGMA table_info({table})')}


def labs() -> List[dict]:
    """Every lab: {'id', 'name', 'chair_group_id'}."""
    group = 'chair_group_id' if _has_column('labs', 'chair_group_id') else 'NULL AS chair_group_id'
    return [{'id': str(r['id']), 'name': r['name'],
             'chair_group_id': str(r['chair_group_id']) if r['chair_group_id'] is not None else None}
            for r in _read(suite_path(), f'SELECT id, name, {group} FROM labs ORDER BY name COLLATE NOCASE')]


def chair_groups() -> List[dict]:
    """Every chair group: {'id', 'name', 'labs': [lab ids]}."""
    in_group: Dict[str, List[str]] = {}
    for lab in labs():
        if lab['chair_group_id']:
            in_group.setdefault(lab['chair_group_id'], []).append(lab['id'])
    return [{'id': str(r['id']), 'name': r['name'], 'labs': in_group.get(str(r['id']), [])}
            for r in _read(suite_path(), 'SELECT id, name FROM chair_groups ORDER BY name COLLATE NOCASE')]


def memberships(username: str) -> List[dict]:
    """Their labs, first joined first: {'lab_id', 'lab', 'role', 'lab_admin'}."""
    admin = 'm.lab_admin' if _has_column('lab_members', 'lab_admin') else '0 AS lab_admin'
    rows = _read(suite_path(), f'SELECT labs.id AS lab_id, labs.name AS lab, m.role, {admin} '
                               'FROM lab_members m JOIN labs ON labs.id = m.lab_id '
                               'WHERE m.username = ? ORDER BY m.joined_at, m.rowid', (username,))
    return [{'lab_id': str(r['lab_id']), 'lab': r['lab'], 'role': r['role'] or 'member',
             # A lab admin is a lab lead who also runs the lab's people, and here its equipment.
             'lab_admin': bool(r['lab_admin']) and (r['role'] == 'lab_lead')} for r in rows]


def archived() -> Dict[str, str]:
    """
    People who have left: archived by their lab admin or an administrator on the
    suite's dashboard (suite.db: archived), username -> when (UTC). Their work
    stays for their labs; they are left out of lists of people to choose from.
    """
    return {r['username']: r['archived_at'] for r in _read(suite_path(), 'SELECT username, archived_at FROM archived')}


def demo_lab_ids() -> Set[str]:
    """
    The teaching demo's labs: those in the chair group the suite records as the demo's
    (suite.db settings 'demo.chair_group', set by the suite's demo/accounts.py); none without a demo.
    """
    rows = _read(suite_path(), "SELECT value FROM settings WHERE key = 'demo.chair_group'")
    group = rows[0]['value'] if rows else None
    return {lab['id'] for lab in labs() if group and lab['chair_group_id'] == str(group)}


def in_demo(username: Optional[str]) -> bool:
    """
    In the teaching demo: every lab of theirs is one of the demo's. They see the demo's rooms,
    equipment and people, and nothing of the real labs', whatever is shared with everyone.
    """
    demo = demo_lab_ids()
    mine = {m['lab_id'] for m in memberships(username)} if demo and username else set()
    return bool(mine) and mine <= demo


def demo_people() -> Set[str]:
    demo = demo_lab_ids()
    return {r['username'] for r in _read(suite_path(), 'SELECT username, lab_id FROM lab_members')
            if str(r['lab_id']) in demo} if demo else set()


def everyone(include_archived: bool = False, seen_by: Optional[str] = None) -> List[str]:
    """
    Everyone with an account, by name, to tag in bookings: not those who left, unless asked for.
    Seen by someone in the demo, only the demo's people.
    """
    gone = {} if include_archived else archived()
    only = demo_people() if seen_by and in_demo(seen_by) else None
    return [r['username'] for r in _read(directory_path(), 'SELECT username FROM users ORDER BY username COLLATE NOCASE')
            if r['username'] != 'system' and r['username'] not in gone and (only is None or r['username'] in only)]


@dataclass
class Person:
    username: str
    is_admin: bool = False
    labs: List[dict] = field(default_factory=list)

    @property
    def lab_ids(self) -> Set[str]:
        return {m['lab_id'] for m in self.labs}

    @property
    def admin_lab_ids(self) -> Set[str]:
        """The labs whose rooms and equipment they manage: those they are lab admin of (an administrator too, no more)."""
        return {m['lab_id'] for m in self.labs if m['lab_admin']}

    @property
    def chair_group_ids(self) -> Set[str]:
        mine = self.lab_ids
        return {lab['chair_group_id'] for lab in labs() if lab['id'] in mine and lab['chair_group_id']}

    @property
    def in_demo(self) -> bool:
        return bool(self.lab_ids) and self.lab_ids <= demo_lab_ids()

    @property
    def can_add(self) -> bool:
        return bool(self.admin_lab_ids)

    def to_dict(self) -> dict:
        # The role here is what their labs give them; being an administrator of the suite adds nothing.
        return {'username': self.username,
                'labs': [{'id': m['lab_id'], 'name': m['lab'], 'lab_admin': m['lab_admin']} for m in self.labs],
                'can_add': self.can_add,
                'role': 'lab_admin' if any(m['lab_admin'] for m in self.labs) else 'member'}


def current() -> Optional[Person]:
    """Whoever the suite says is signed in, for this request."""
    if 'person' in g:
        return g.person
    username = request.headers.get(HEADER, '').strip()
    person = None
    if username:
        rows = _read(directory_path(), 'SELECT is_admin FROM users WHERE username = ?', (username,))
        person = Person(username=username, is_admin=bool(rows and rows[0]['is_admin']), labs=memberships(username))
    g.person = person
    return person
