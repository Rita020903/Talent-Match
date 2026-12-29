# Talent Match

**[Try the live demo](https://rita020903.github.io/Talent-Match/)** · [中文](README.zh-CN.md) · [Download source](https://github.com/Rita020903/Talent-Match/archive/refs/heads/main.zip)

Does “handled weekly reports” establish independent ownership of a SQL report? Select **J01**, compare **C01** with **C02** and **C03**, then check the evidence behind each line of the generated brief.

> The demo runs Python and SQLite in your browser using Pyodide. Reloading resets the sample workspace. Only use fictional résumés in the demo. Run locally for persistent reviews and the optional model integration.

Compare job requirements with evidence in fictional résumés. The interface starts in English. Select **EN / 中文** to switch the sample workspace, briefs and CSV exports. The browser remembers your choice. Imported text, reviewer notes and saved quotes keep their original wording.

## Run locally

Use Python 3.10+ with SQLite. From the folder containing `run.py` run the following command.

```sh
python3 run.py
```

On Windows use `py -3 run.py`. Open [the local workbench](http://127.0.0.1:8781/) and press Ctrl+C in the terminal to stop. No third-party packages or model keys are required. To select a free port add `--port 0`. To start with an empty database in a new folder add `--data ./blank --empty`.

1. Select J01. Compare C01, C02 and C03. The first mentions reporting, the second states independent maintenance of a weekly SQL report and the third describes assisting a colleague.
2. Open **Resume pool** to filter evidence by requirement or review status. **Evidence review** opens the original text and evidence for a single role. **Compare jobs** applies another checklist to the same document.
3. Select **Generate brief** for a cited manager brief. Switch to **Interview guide** for interview questions. Click an evidence reference to see its original wording.
4. Use **Review evidence** to revise individual evidence labels with supporting text and a note. Regenerate the brief or inspect the revision log in **Review history**.

Create a job using **New job**. Review the suggested requirements and assign core or optional status. Import de-identified text via **Import resume**, a UTF-8 TXT file or a two-column CSV with header `title,text`. The sample workspace contains five jobs, fifteen fictional profiles and twenty evidence rules. There are no automatic hiring decisions, candidate scores or ranking. Review the original wording and confirm facts with the individual.

Run `python3 -m unittest discover -v` for unit tests and local HTTP tests. The optional local model can order citations and choose interview angles. It is disabled by default. The text and review history are stored unencrypted at `.talent/talent.sqlite3`. Use authorized, de-identified data only. Keep private files out of version control.

[API](docs/api.md) · [MIT License](LICENSE)

## Earlier examples

- [Early résumé evidence checklist](examples/role-match/)

[Build and deploy the browser demo](demo/README.md)
