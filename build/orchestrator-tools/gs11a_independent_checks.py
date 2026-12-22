"""Independent local fixtures for the GS11a publication and staging review."""

from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile

import recoryn
from recoryn.domain import StateConflict, ValidationError
from recoryn.jobs import JobStore
from recoryn.storage import Library
from recoryn.storage.deletion_history import HistoryClockSample


def expect_error(call, error_type, message):
    try:
        call()
    except error_type as error:
        assert error.args == (message,), error.args
    else:
        raise AssertionError(f'{error_type.__name__} was not raised')


def expiration_and_ack(root):
    elapsed = 0

    def clock():
        return HistoryClockSample(10**12 + elapsed, 10**15 + elapsed)

    with Library(root, history_clock=clock) as library, JobStore(library.db_path) as jobs:
        library.create_session('reader-session')
        library.create_session('retired-session')
        assert library.verify_deletion_history(fresh=True)['status'] == 'READY'
        job = jobs.create('transcription', 'independent-job')
        jobs.bind_session(job.job_id, 'reader-session')
        attempt = jobs.claim(job.job_id, 'review-reader')
        jobs.reader_started(attempt)
        assert jobs.local_reader_active(job.job_id) is True

        elapsed = 29_999_999_999
        assert library.delete_session('retired-session')['state'] == 'DELETED_LOCAL'
        assert [s.session_id for s in library.list_sessions()] == ['reader-session']
        saved = jobs.get(job.job_id)
        elapsed = 30_000_000_000
        expect_error(library.list_sessions, ValidationError, 'DELETION_HISTORY_UNAVAILABLE')
        expect_error(lambda: jobs.complete(job.job_id, attempt.attempt_id, attempt.fence, 'unused'),
                     StateConflict, 'DELETION_HISTORY_UNAVAILABLE')
        assert jobs.get(job.job_id) == saved
        assert jobs.local_reader_active(job.job_id) is True
        jobs.reader_finished(attempt)
        assert jobs.local_reader_active(job.job_id) is False
        assert jobs.get(job.job_id) == saved
        assert library.get_session('reader-session').session_id == 'reader-session'
        expect_error(lambda: library.get_session('retired-session'), StateConflict,
                     'Session has a deletion intent')


def check_provisional(root, name):
    with Library(root) as library:
        library.create_session('target-session')
        library.create_session('other-session')
    staged = root / name
    body = b'{"schema_version":1,"session_id":"target-session","generation":7,"state":"DELETE_REQUESTED"}'
    staged.write_bytes(body)
    with Library(root) as library:
        assert library.deletion_history_status()['status'] == 'UNAVAILABLE'
        assert library.verify_deletion_history(fresh=True)['status'] == 'UNAVAILABLE'
        expect_error(lambda: library.get_session('target-session'), StateConflict,
                     'Session has a deletion intent')
        assert library.get_session('other-session').session_id == 'other-session'
        with closing(sqlite3.connect(library.db_path.as_uri() + '?mode=ro', uri=True)) as connection:
            assert connection.execute('SELECT COUNT(*) FROM deleted_sessions').fetchone() == (0,)
        assert list((root / 'deletion-journal').iterdir()) == []
        assert staged.read_bytes() == body


def check_page_cursor(root):
    with Library(root) as library:
        for name in ('west', 'east', 'north'):
            library.create_session(name)
        first = library.sessions_page(limit=2)
        assert [session.session_id for session in first['sessions']] == ['east', 'north']
        assert first['next'] is not None
        trailing = library.sessions_page(cursor=first['next'], limit=2)
        assert [session.session_id for session in trailing['sessions']] == ['west']
        assert trailing['next'] is None
        assert trailing['catalog_version'] == first['catalog_version']
        assert library.delete_session('west')['state'] == 'DELETED_LOCAL'
        expect_error(lambda: library.sessions_page(cursor=first['next']), StateConflict,
                     'STALE_SESSION_VERSION')
        assert [session.session_id for session in library.list_sessions()] == ['east', 'north']
        old_cursor = library.sessions_page(limit=1)['next']
        assert old_cursor is not None
    with Library(root) as restarted:
        expect_error(lambda: restarted.sessions_page(cursor=old_cursor), StateConflict,
                     'STALE_SESSION_VERSION')
        assert [session.session_id for session in restarted.list_sessions()] == ['east', 'north']


if __name__ == '__main__':
    assert Path(recoryn.__file__).resolve().is_relative_to(Path.cwd() / 'src')
    scratch = Path(tempfile.mkdtemp(prefix='recoryn-gs11a-independent-'))
    checks = []
    expiration_and_ack(scratch / 'expiry')
    checks.append('expiration, unchanged Job, real reader ACK, negative floor')
    check_page_cursor(scratch / 'pages')
    checks.append('keyset pages, stale cursor after deletion and restart')
    for label, pattern in (
        ('staged', '.DELETION-STAGE-{}.JSON'),
        ('atomic', '.deletion-atomic-{}.json'),
        ('legacy', '.TMP-{}'),
    ):
        if os.name == 'nt':
            check_provisional(scratch / label, pattern.format('AC' * 16))
            checks.append(f'{label}: negative fence with bytes retained')
    print(json.dumps({'source': recoryn.__file__, 'fixture_root': str(scratch), 'passed': checks}))
