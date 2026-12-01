"""Exercise bundle imports against a disposable repo and a real SQLite transaction."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sqlite3

import pymupdf
import pytest

import import_paper
from test_lazynote_import import candidate, database


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False), encoding='utf-8')


@pytest.fixture
def library(tmp_path, database):
    repo = tmp_path/'repo'
    (repo/'instance').mkdir(parents=True)
    database.rename(repo/'instance/cet4_v2.db')
    (repo/'data').mkdir()
    write_json(repo/'data/shared_listening.json', {'schema': 1, 'references': {}})
    return repo


def bundle(tmp_path, candidate, stem, donor=None):
    folder = tmp_path/stem
    folder.mkdir()
    with pymupdf.open() as pdf:
        pdf.new_page()
        pdf.save(folder/'test.pdf')
        pdf.save(folder/'answers.pdf')
    groups = deepcopy(candidate['groups'])
    if donor:
        groups = groups[7:]
        write_json(folder/'paper.json', {'shared_from': donor, 'omission_pages': [1],
                                        'notes': {'40': '校对记录：本卷保留原答案。'}})
    else:
        (folder/'audio.mp3').write_bytes((bytes.fromhex('fffb9000') + bytes(413)) * 150)
        questions = [q for g in groups[:7] for q in g['questions']]
        listening = []
        for i, (start, end) in enumerate([(1, 7), (8, 14), (15, 25)]):
            listening.append({'group_type': 'listening', 'audio_start': i + 0.2,
                              'transcript': 'A recorded passage.', 'questions': questions[start-1:end]})
        groups = listening + groups[7:]
    matching = next(g for g in groups if g['group_type'] == 'matching')
    matching['passage'] += '\nN) North\nO) Olive\nP) Port'
    matching['questions'][4]['correct_answer'] = 'P'
    bank = next(g for g in groups if g['group_type'] == 'cloze')
    bank['word_bank'] = bank['questions'][0]['options']
    for q in bank['questions']:
        del q['options']
    write_json(folder/'questions.json', groups)
    return folder


def test_full_and_shared_bundles_with_another_session_and_layout(tmp_path, library, candidate):
    full = bundle(tmp_path, candidate, '2024-09-CET4-2')
    shared = bundle(tmp_path, candidate, '2024-09-CET4-2-3', donor=full.name+'.pdf')
    db = library/'instance/cet4_v2.db'
    original = db.read_bytes()
    preview = import_paper.install(full, root=library)
    assert preview['pending_questions'] == 55
    assert db.read_bytes() == original
    assert list((library/'data').iterdir()) == [library/'data/shared_listening.json']
    for folder, n in [(full, 55), (shared, 30)]:
        result = import_paper.install(folder, root=library, dry_run=False)
        assert result['inserted_questions'] == n
        assert len(result['files_to_add']) == 3
        before_retry = db.read_bytes()
        again = import_paper.install(folder, root=library, dry_run=False)
        assert again['already_present'] and not again['files_to_add']
        assert db.read_bytes() == before_retry
    refs = json.loads((library/'data/shared_listening.json').read_text())['references']
    assert refs[shared.name+'.pdf']['source_file'] == full.name+'.pdf'
    assert (library/'data/audio'/(shared.name+'.mp3')).read_bytes() == (full/'audio.mp3').read_bytes()
    with sqlite3.connect(db) as conn:
        rows = conn.execute('SELECT q_number,correct_answer,explanation FROM question WHERE source_file=? ORDER BY q_number',
                            (shared.name+'.pdf',)).fetchall()
        assert [r[0] for r in rows] == list(range(26, 56))
        assert rows[14][1] == 'P' and rows[14][2].startswith('校对记录')
        assert conn.execute('SELECT id FROM user_history').fetchall() == [(1,)]


def test_conflict_leaves_library_intact(tmp_path, library, candidate):
    folder = bundle(tmp_path, candidate, '2025-09-CET6-1')
    conflict = library/'data'/(folder.name+'.pdf')
    conflict.write_bytes(b'original')
    db = library/'instance/cet4_v2.db'
    before = db.read_bytes()
    with pytest.raises(ValueError, match='Existing file differs'):
        import_paper.install(folder, root=library, dry_run=False)
    assert db.read_bytes() == before
    assert conflict.read_bytes() == b'original'
    assert not (library/'data/audio'/(folder.name+'.mp3')).exists()


def test_concurrent_retries_append_once(tmp_path, library, candidate):
    folder = bundle(tmp_path, candidate, '2024-12-CET4-2')
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(import_paper.install, folder, root=library, dry_run=False) for _ in range(2)]
        assert sorted(f.result()['inserted_questions'] for f in futures) == [0, 55]
    exam = library/'data'/(folder.name+'.pdf')
    exam.unlink()  # Simulate interruption after DB commit but before PDF publication.
    retry = import_paper.install(folder, root=library, dry_run=False)
    assert retry['already_present'] and retry['files_to_add'] == [exam.name]
    assert exam.read_bytes() == (folder/'test.pdf').read_bytes()


def test_missing_donor_and_bad_omission_evidence(tmp_path, library, candidate):
    folder = bundle(tmp_path, candidate, '2023-03-CET6-3', '2023-03-CET6-1.pdf')
    with pytest.raises(FileNotFoundError):
        import_paper.install(folder, root=library, dry_run=False)
    full = bundle(tmp_path, candidate, '2023-03-CET6-1')
    import_paper.install(full, root=library, dry_run=False)
    cfg = json.loads((folder/'paper.json').read_text())
    cfg['omission_pages'] = [2]
    write_json(folder/'paper.json', cfg)
    with pytest.raises(ValueError, match='omission_pages'):
        import_paper.install(folder, root=library, dry_run=False)
    assert not (library/'data'/(folder.name+'.pdf')).exists()
    assert json.loads((library/'data/shared_listening.json').read_text())['references'] == {}


def test_copy_failure_undoes_new_media_and_rows(tmp_path, library, candidate, monkeypatch):
    folder = bundle(tmp_path, candidate, '2023-03-CET6-2')
    original = import_paper.os.replace

    def fail_audio(src, dest):
        if Path(dest).suffix == '.mp3':
            raise OSError('media unavailable')
        return original(src, dest)

    monkeypatch.setattr(import_paper.os, 'replace', fail_audio)
    with pytest.raises(OSError, match='media unavailable'):
        import_paper.install(folder, root=library, dry_run=False)
    assert not list((library/'data').rglob('*.pdf'))
    with sqlite3.connect(library/'instance/cet4_v2.db') as conn:
        assert conn.execute('SELECT count(*) FROM question').fetchone() == (1,)


@pytest.mark.parametrize('numbered', [False, True])
def test_recipe_fetches_only_missing_materials_for_the_named_session(tmp_path, monkeypatch, numbered):
    urls = import_paper.importer.source_urls('2024-09-CET4-3.pdf')
    reading = urls['reading1'].rstrip('/') + '-1/' if numbered else urls['reading1']
    files = []

    def fetch(path, url):
        files.append((path.relative_to(tmp_path).as_posix(), url))
        if path.name == 'source.html':
            path.write_text(f'<a href="{reading}"></a><a href="真题（整卷）.pdf"></a><a href="真题及答案解析（整卷）.pdf"></a>')

    monkeypatch.setattr(import_paper, 'fetch_file', fetch)
    import_paper.fetch_lazynote(tmp_path, '2024-09-CET4-3.pdf', {'shared_from': '2024-09-CET4-1.pdf'})
    assert files[0] == ('source.html', urls['paper'])
    assert ('sections/matching.html', urls['matching']) in files
    assert ('sections/reading1.html', reading) in files
    assert {name for name, _ in files} == {'source.html', 'test.pdf', 'answers.pdf', 'sections/cloze.html',
                                            'sections/matching.html', 'sections/reading1.html', 'sections/reading2.html'}


def test_fetch_does_not_cache_an_error_page(tmp_path, monkeypatch):
    from io import BytesIO
    response = BytesIO(b'<html>temporarily unavailable</html>')
    response.headers = {}
    monkeypatch.setattr(import_paper, 'urlopen', lambda *a, **kw: response)
    path = tmp_path/'source.html'
    with pytest.raises(ValueError, match='Unexpected source page'):
        import_paper.fetch_file(path, 'https://example.org/paper/')
    assert not path.exists()
