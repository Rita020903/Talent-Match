# Talent Match

**[Live demo](https://rita020903.github.io/Talent-Match/?lang=en)** · [60-second tour](https://rita020903.github.io/Talent-Match/?lang=en&tour=1) · [中文](README.zh-CN.md) · [Portfolio](https://rita020903.github.io/Rita020903/) · [Download source](https://github.com/Rita020903/Talent-Match/archive/refs/heads/main.zip)

Review résumés against each job requirement. Recruiters can check the original wording, flag missing evidence and draft a hiring brief with interview questions.

[![Talent Match compares C01’s résumé with three requirements. Order investigation has direct evidence, SQL ownership needs verification and English reporting is unmentioned.](docs/screenshots/demo-en.jpg)](https://rita020903.github.io/Talent-Match/?lang=en)

**Does “handled the weekly report” mean the candidate maintained it independently in SQL?** Compare fictional résumés **C01** and **C02**. Click each quote to see what the candidate actually wrote.

> The demo runs Python and SQLite in your browser using Pyodide. Reloading resets the sample workspace. Only use fictional résumés in the demo. Run locally for persistent reviews and the optional model integration.

## My role and the product decision

I helped a recruiting team match résumés to open roles. For this independent rebuild, I focused on the handoff to a hiring manager. A recruiter needs to know which claims they can repeat and which details still need a conversation.

I started with [one fictional job and one résumé](examples/role-match/). The same paragraph offered a concrete example of investigating duplicate orders but left the reporting tool unspecified. A single match score would hide that distinction. I built a workbench where each job requirement has its own quote, evidence status and follow-up question. Recruiters can correct a finding and regenerate the brief. The [review history](tests/test_api.py) keeps the reason for each change.

## Test the distinction

Select **Operations Analyst Intern (J01)** and compare the wording for **Own weekly SQL reporting**.

| Sample | Words in the résumé | What a recruiter can use |
| --- | --- | --- |
| C01 | “handled the weekly report” | Ask which tool they used and which steps they owned. The duplicate-order example stands on its own. |
| C02 | “Maintained a weekly SQL report independently” | Cite the example and ask how they handled refunds. |
| C03 | “Helped a colleague maintain a weekly SQL report” | Preserve “helped” in the brief. Ask which queries they personally maintained. |

In **Resume pool**, choose this requirement and filter by **Verify**. The initial results should be **C01, C03 and C12**. Clear the filter to bring C02 back. The [matching tests](tests/test_engine.py) check all 75 job and résumé pairs for exact quotes and include examples of assistance, negation and planned learning.

The interface starts in English. Select **EN / 中文** to switch the sample workspace, briefs and CSV exports. The browser remembers your choice. Imported text, reviewer notes and saved quotes keep their original wording.

## Run locally

Use Python 3.10+ with SQLite. From the folder containing `run.py` run the following command.

```sh
python3 run.py
```

On Windows use `py -3 run.py`. Open [the local workbench](http://127.0.0.1:8781/) and press Ctrl+C in the terminal to stop. No third-party packages or model keys are required. To select a free port add `--port 0`. To start with an empty database in a new folder add `--data ./blank --empty`.

1. Open **Resume pool** to filter evidence by requirement or review status. **Evidence review** opens the original text and evidence for a single role. **Compare jobs** applies another checklist to the same document.
2. Select **Generate brief** for a cited manager brief. Switch to **Interview guide** for interview questions. Click an evidence reference to see its original wording.
3. Use **Review evidence** to revise individual evidence labels with supporting text and a note. For J01 and C01, change E2 to **Verify** and explain that the text describes detecting duplicates but leaves the fix unconfirmed. Regenerate the brief and inspect **Review history**.

Create a job using **New job**. Review the suggested requirements and assign core or optional status. Import de-identified text via **Import resume**, a UTF-8 TXT file or a two-column CSV with header `title,text`. The sample workspace contains five jobs, fifteen fictional profiles and twenty evidence rules. There are no automatic hiring decisions, candidate scores or ranking. Review the original wording and confirm facts with the individual.

Run `python3 -m unittest discover -v` for unit tests and local HTTP tests. The optional local model can order citations and choose interview angles. It is disabled by default. The text and review history are stored unencrypted at `.talent/talent.sqlite3`. Use authorized, de-identified data only. Keep private files out of version control.

[API](docs/api.md) · [MIT License](LICENSE)

## Earlier examples

- [Early résumé evidence checklist](examples/role-match/)

[Build and deploy the browser demo](demo/README.md)
