"""Preview or install one local CET paper bundle. See docs/import-paper.md."""
import argparse
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import urlopen

import pymupdf
from lxml import html
from mutagen import MutagenError
from mutagen.mp3 import MP3
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import QuestionGroup
from scripts import import_lazynote_paper as importer
from shared_listening import listening_source


ROOT = Path(__file__).resolve().parent
SECTIONS = {'listening': 'Listening Comprehension', 'cloze': 'Reading Section A',
            'matching': 'Reading Section B', 'reading': 'Reading Section C'}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def fetch_file(path, url):
    """Cache only complete, readable source files. Existing local inputs win."""
    if path.is_file():
        return
    if urlsplit(url).scheme not in ('https', 'http'):
        raise ValueError(f'Expected an HTTP(S) source for {path.name}')
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as staging:
        temp = Path(staging)/path.name
        with urlopen(url, timeout=60) as response, temp.open('wb') as out:
            shutil.copyfileobj(response, out)
            size = response.headers.get('Content-Length')
            if size is not None and int(size) != out.tell():
                raise ValueError(f'Incomplete download: {url}')
        if path.suffix == '.pdf':
            with pymupdf.open(temp) as doc:
                if not doc.is_pdf or doc.page_count == 0:
                    raise ValueError(f'Invalid PDF: {url}')
        elif path.suffix == '.mp3':
            MP3(temp)
        else:
            doc = html.fromstring(temp.read_text(encoding='utf-8'))
            if doc.xpath('//link[@rel="canonical"]/@href') != [url]:
                raise ValueError(f'Unexpected source page: {url}')
        os.replace(temp, path)


def fetch_lazynote(bundle, filename, config):
    urls = importer.source_urls(filename)
    fetch_file(bundle/'source.html', urls['paper'])
    page = html.fromstring((bundle/'source.html').read_text(encoding='utf-8'))
    urls['reading1'] = importer.reading_url(urls, page)
    links = {urljoin(urls['paper'], link) for link in page.xpath('//a/@href')}
    for name, ending in [('test.pdf', '真题（整卷）.pdf'), ('answers.pdf', '真题及答案解析（整卷）.pdf')]:
        if not (bundle/name).is_file():
            matches = sorted(link for link in links if unquote(urlsplit(link).path).endswith(ending))
            fetch_file(bundle/name, importer.one(matches, name + ' download link'))
    for name in importer.MODULE_SLUGS:
        if name != 'listening' or not config.get('shared_from'):
            fetch_file(bundle/'sections'/(name + '.html'), urls[name])
    if config.get('audio_url'):
        fetch_file(bundle/'audio.mp3', config['audio_url'])


def structured_candidate(bundle, filename, config):
    """Normalize a source-neutral question export to the existing database fields."""
    path = bundle/'questions.json'
    groups = read_json(path)
    if not isinstance(groups, list):
        raise ValueError('questions.json must contain an array of question groups')
    for group in groups:
        if not isinstance(group, dict):
            raise ValueError('Each question group must be a JSON object')
        kind = group['group_type']
        questions = group['questions']
        if kind not in SECTIONS or not isinstance(questions, list) or not questions:
            raise ValueError('Expected a supported group_type and at least one question')
        if not all(isinstance(q, dict) for q in questions):
            raise ValueError('Each question must be a JSON object')
        first, last = questions[0]['q_number'], questions[-1]['q_number']
        group.setdefault('title', f'{kind.title()}: Questions {first} to {last}')
        if kind == 'listening':
            group.setdefault('passage', 'Audio context required.')
        bank = group.get('word_bank', {}) if kind == 'cloze' else {}
        for q in questions:
            q.setdefault('section', SECTIONS[kind])
            q.setdefault('options', bank)
    candidate = {'schema': 1, 'format': 'groups', 'source_file': filename,
                 'source_url': config.get('source_url'), 'groups': groups,
                 'evidence': [{'kind': kind, 'path': p.name, 'sha256': importer.sha256(p)}
                              for kind, p in [('questions-json', path), ('answer-pdf', bundle/'answers.pdf')]]}
    if 'shared_from' in config:
        candidate['shared_from'] = config['shared_from']
    return candidate


def read_bundle(bundle, config, default_name, fetch_source=False):
    if not isinstance(config, dict):
        raise ValueError('paper.json must be an object')
    unknown = config.keys() - {'source_file', 'source_url', 'shared_from', 'omission_pages', 'audio_starts', 'audio_url', 'notes'}
    if unknown:
        raise ValueError(f'Unknown paper.json fields: {sorted(unknown)}')
    filename = config.get('source_file', default_name + '.pdf')
    if not isinstance(filename, str) or not importer.PAPER_FILE.fullmatch(filename):
        raise ValueError('Use YYYY-MM-CET4-N or YYYY-MM-CET6-N as the bundle name, or specify source_file')
    shared = config.get('shared_from')
    if 'shared_from' in config and (not isinstance(shared, str) or not importer.PAPER_FILE.fullmatch(shared)):
        raise ValueError('shared_from must be a CET paper filename')
    if 'audio_starts' in config and not isinstance(config['audio_starts'], dict):
        raise ValueError('audio_starts must map first question numbers to seconds')
    if bool(shared) != ('omission_pages' in config) or (shared and 'audio_starts' in config):
        raise ValueError('Shared papers need omission_pages and use the donor recording and starts')
    structured = (bundle/'questions.json').is_file()
    if fetch_source:
        if structured:
            raise ValueError('--fetch-source is for Lazynote HTML bundles')
        if shared and 'audio_url' in config:
            raise ValueError('Shared papers reuse the donor MP3')
        fetch_lazynote(bundle, filename, config)
    if structured == (bundle/'source.html').is_file():
        raise ValueError('Supply exactly one of questions.json and source.html')
    if structured:
        if 'audio_starts' in config:
            raise ValueError('Set audio_start on each listening group in questions.json')
        candidate = structured_candidate(bundle, filename, config)
    else:
        candidate = importer.build_candidate(bundle/'source.html', bundle/'answers.pdf', bundle/'sections',
                                             filename, bundle, shared_from=shared, audio_starts=config.get('audio_starts'))
    notes = config.get('notes', {})
    questions = {str(q['q_number']): q for g in candidate['groups'] for q in g['questions']}
    if not isinstance(notes, dict) or not notes.keys() <= questions.keys():
        raise ValueError('notes must be keyed by a printed question number')
    for number, note in notes.items():
        if not isinstance(note, str) or not note.strip():
            raise ValueError(f'Empty note on question {number}')
        q = questions[number]
        q['explanation'] = note.strip() + '\n\n' + q['explanation']
    candidate['content_sha256'] = importer.content_digest(candidate)
    return candidate, config


def reference_entry(database, source, audio_hash, pdf_hash, pages):
    engine = create_engine('sqlite://', creator=lambda: sqlite3.connect(database.as_uri() + '?mode=ro', uri=True))
    try:
        with Session(engine) as session:
            _, fingerprints = listening_source(session.query(QuestionGroup), source)
    finally:
        engine.dispose()
    return {'source_file': source, 'audio_sha256': audio_hash, 'omission_pdf_sha256': pdf_hash,
            'omission_pages': pages, **fingerprints}


@contextmanager
def install_resources(data, bundle, candidate, config, database, dry_run, result):
    """Run under the seed writer lock. Publish the auto-discovered PDF only after commit."""
    filename = candidate['source_file']
    mp3 = Path(filename).with_suffix('.mp3').name
    source = candidate.get('shared_from')
    audio = data/'audio'/Path(source).with_suffix('.mp3') if source else bundle/'audio.mp3'
    if not audio.is_file():
        hint = 'import the named listening donor first' if source else 'supply audio.mp3 or use --fetch-source with audio_url'
        raise FileNotFoundError(f'{audio}: {hint}')
    if source and (bundle/'audio.mp3').exists() and importer.sha256(bundle/'audio.mp3') != importer.sha256(audio):
        raise ValueError('Bundle audio differs from the named shared recording')
    duration = MP3(audio).info.length
    if any(g['audio_start'] >= duration for g in candidate['groups'] if g['group_type'] == 'listening'):
        raise ValueError('A listening group starts beyond the end of the MP3')
    pages = config.get('omission_pages')
    with pymupdf.open(bundle/'test.pdf') as paper, pymupdf.open(bundle/'answers.pdf') as answers:
        if not all(doc.is_pdf and doc.page_count > 0 and not doc.needs_pass for doc in (paper, answers)):
            raise ValueError('The exam and answers must be readable PDFs')
        if source and (not isinstance(pages, list) or not pages or
                       any(type(n) is not int or not 1 <= n <= paper.page_count for n in pages)):
            raise ValueError('omission_pages must list valid one-based pages of test.pdf')

    exam = data/filename
    assets = {data/'answers'/filename: bundle/'answers.pdf', data/'audio'/mp3: audio, exam: bundle/'test.pdf'}
    hashes = {dest: importer.sha256(src) for dest, src in assets.items()}
    expected_answers = next(e['sha256'] for e in candidate['evidence'] if e['kind'] == 'answer-pdf')
    if hashes[data/'answers'/filename] != expected_answers:
        raise ValueError('Answer PDF changed while preparing the import')
    missing = []
    for dest in assets:
        if not dest.exists():
            missing.append(dest)
        elif importer.sha256(dest) != hashes[dest]:
            raise ValueError(f'Existing file differs: {dest}')

    registry = data/'shared_listening.json'
    registry_bytes = registry.read_bytes()
    catalog = json.loads(registry_bytes)
    references = catalog['references']
    old_entry = references.get(filename)
    add_reference = False
    if source:
        if source in references:
            raise ValueError('The donor must have its own listening groups')
        entry = reference_entry(database, source, hashes[data/'audio'/mp3], hashes[exam], pages)
        if old_entry is None:
            references[filename] = entry
            add_reference = True
        elif any(old_entry.get(k) != v for k, v in entry.items()):
            raise ValueError(f'Existing shared reference differs: {filename}')
    elif old_entry is not None:
        raise ValueError(f'{filename} already uses shared listening')

    result.update(files_to_add=[p.relative_to(data).as_posix() for p in missing],
                  add_shared_reference=add_reference, shared_from=source)
    if dry_run or (not missing and not add_reference):
        yield
        return

    with TemporaryDirectory(prefix='.paper-import-', dir=data) as staging, ExitStack() as rollback:
        staged = {}
        for dest in missing:
            dest.parent.mkdir(parents=True, exist_ok=True)
            path = Path(staging)/str(len(staged))
            shutil.copyfile(assets[dest], path)
            if importer.sha256(path) != hashes[dest]:
                raise ValueError(f'Source changed while copying {assets[dest]}')
            staged[dest] = path
        for dest, path in staged.items():
            if dest != exam:
                os.replace(path, dest)
                rollback.callback(dest.unlink)
        if add_reference:
            saved = Path(staging)/'previous.json'
            saved.write_bytes(registry_bytes)
            new = Path(staging)/'references.json'
            new.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            os.replace(new, registry)
            rollback.callback(os.replace, saved, registry)
        yield  # SQLite commits while these resources are ready; a failed commit rolls them back.
        rollback.pop_all()
        if exam in staged:
            # Another retry can reach this point first. Recheck under the same writer lock.
            with sqlite3.connect(database) as publication:
                publication.execute('BEGIN IMMEDIATE')
                if not exam.exists():
                    os.replace(staged[exam], exam)
                elif importer.sha256(exam) != hashes[exam]:
                    raise ValueError(f'Existing file differs: {exam}')


def install(bundle, *, root=ROOT, dry_run=True, fetch_source=False):
    bundle, root = Path(bundle).resolve(strict=True), Path(root).resolve(strict=True)
    if bundle.is_file():
        config = read_json(bundle)
        default_name = bundle.stem
        bundle = root/'.cache'/'paper-imports'/(default_name + '-' + importer.digest(config)[:12])
    else:
        config = read_json(bundle/'paper.json') if (bundle/'paper.json').is_file() else {}
        default_name = bundle.name
    candidate, config = read_bundle(bundle, config, default_name, fetch_source)
    database = root/'instance/cet4_v2.db'
    media = {}

    def resources():
        return install_resources(root/'data', bundle, candidate, config, database, dry_run, media)

    result = importer.apply(database, candidate, root=bundle, dry_run=dry_run, resources=resources)
    return {**result, **media, 'source_url': candidate['source_url']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path, help='local bundle directory or a Lazynote recipe JSON file')
    parser.add_argument('--apply', action='store_true', help='write the validated paper (default: preview)')
    parser.add_argument('--fetch-source', action='store_true', help='cache missing Lazynote pages and PDFs in the bundle')
    args = parser.parse_args()
    try:
        result = install(args.bundle, dry_run=not args.apply, fetch_source=args.fetch_source)
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error, MutagenError, pymupdf.FileDataError) as exc:
        parser.exit(1, f'Import failed: {exc}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
