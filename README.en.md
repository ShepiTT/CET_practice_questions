<div align="center">
  <img src="static/favicon.svg" width="80" alt="CET Practice icon">
  <h1>CET Practice · 英语四六级真题练习</h1>
  <p>A local study app for past CET-4 and CET-6 exam papers.</p>
  <p>Full papers · Focused drills · Listening playback · Answer explanations · Wrong-answer review</p>
  <p>
    <a href="https://github.com/ShepiTT/CET_practice_questions/releases/latest">Latest release</a> ·
    <a href="#screenshots">Screenshots</a> ·
    <a href="#local-development">Local development</a> ·
    <a href="docs/import-paper.md">Paper import guide</a>
  </p>
  <p><a href="README.md">🌐 中文</a></p>
</div>

![CET Practice home screen with progress and paper selection](docs/images/home.jpg)

## Download and run

**The `main` branch** includes 99 papers and 5,289 questions from June 2019 through June 2026. The three CET-4 sets and three CET-6 sets from June 2026 each have 55 objective questions available for practice. In both levels, Set 3 uses the listening section from Set 1. The original PDFs also include the writing and translation prompts. [Download the main branch](https://github.com/ShepiTT/CET_practice_questions/archive/refs/heads/main.zip)

**Windows v1.2.1** includes 94 papers and 5,064 questions. Both portable ZIPs include the question bank, exam PDFs, answer PDFs, and MP3s for offline use on Windows 10/11 x64. Extract the whole folder, then run the matching executable. [Release notes](https://github.com/ShepiTT/CET_practice_questions/releases/tag/v1.2.1) · [SHA-256 checksums](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/SHA256SUMS.txt)

| Package | How to launch | Download |
| --- | --- | --- |
| Desktop | Run `CETPractice.exe`. The standalone window uses the system Edge WebView2 and .NET runtimes. | [Desktop ZIP](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/cet-practice-1.2.1-windows-desktop-x64.zip) |
| Browser launcher | Run `CETPractice-Web.exe` to open your default browser. Use the launcher window to stop the local service when finished. | [Browser launcher ZIP](https://github.com/ShepiTT/CET_practice_questions/releases/download/v1.2.1/cet-practice-1.2.1-windows-web-launcher-x64.zip) |

The Windows launchers share your personal database under `%LOCALAPPDATA%\CETPractice`. To update, close the old app and extract the new ZIP into a fresh folder. The launcher backs up your existing database before importing new papers from the package.

## Screenshots

### Focused drills

Choose listening, banked cloze, paragraph matching, or careful reading. Filter by CET level and choose how many question groups to practice.

![Focused drill settings and the available question types](docs/images/special-practice.jpg)

### Listening practice

Start playback at a question group's cue, expand its transcript, or jump to a question from the answer sheet. Submit a choice to see its result and explanation. Revisit missed questions from the wrong-answer list.

![Listening questions with playback controls and an audio timeline](docs/images/listening-practice.jpg)

## Local development

Use Python 3.10 or later and Git. The repository includes a ready-to-use SQLite question bank and the companion media.

```bash
git clone https://github.com/ShepiTT/CET_practice_questions.git
cd CET_practice_questions
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell, or `source .venv/bin/activate` in macOS or Linux shells. Then install the dependencies and start the Flask app.

```bash
python -m pip install -r requirements.txt
python app.py
```

Open the local app in your browser. [http://127.0.0.1:5000](http://127.0.0.1:5000)

## Maintenance

- Use `import_paper.py` to preview a paper import and apply it when verified. The guide covers source downloads, local PDF and audio bundles, and shared listening. [Paper import guide](docs/import-paper.md)
- With the local app running, use `python scripts/validate_shared_listening.py` to check question coverage, answer sources, and audio range requests. [Shared listening mappings](data/shared_listening.json)
- See the source and answer checks for the June 2026 additions. [CET-4 verification](reports/cet4-2026-06.json) · [CET-6 verification](reports/cet6-2026-06-sets-2-3.json)

## License

Project code is licensed under PolyForm Noncommercial 1.0.0. Exam papers, answer keys, and recordings belong to their respective rights holders. Follow the usage terms of their original sources. [License](LICENSE)
