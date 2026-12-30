# Talent Match

**[Live demo](https://rita020903.github.io/Talent-Match/?lang=en)** · [60-second tour](https://rita020903.github.io/Talent-Match/?lang=en&tour=1) · [中文](README.zh-CN.md) · [Portfolio](https://rita020903.github.io/Rita020903/) · [Download source](https://github.com/Rita020903/Talent-Match/archive/refs/heads/main.zip)

Choose a job requirement and compare the exact wording in up to three résumés. The recruiting agent flags evidence gaps, suggests a question for each passage and drafts a cited brief for human review.

**Right verdict, wrong reasons.** The old product credited warehouse work to an applicant and missed their promotion work. On 24 additional development examples, the revised rules got 21 right and still missed three documented duties. [Replay both versions and inspect the briefs](docs/product-evaluation.md). Try **J02 → Import resume → Try warehouse handoff → Save resume and match**. E2 should be supported and E3 should need verification.

**Who owned the report?** I tested Qwen2.5-1.5B-Instruct locally on fictional work histories across five roles. It marked every claim as supported, getting 22 of 44 right. Describing missing evidence first and rewording the instructions yielded 40 of 44 on the same examples but missed two documented duties. I also checked 12 generated briefs. One credited the writer with a colleague’s work.

[Compare two misses](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en&group=screen&result=reverse_missed) · [Inspect the draft](https://rita020903.github.io/Talent-Match/docs/study.html?lang=en#G12) · [Bilingual study and reproduction](docs/model-evaluation.md)

[![Three résumés for Operations Analyst Intern highlight “handled”, “independently” and “helped”. The evidence labels and interview questions reflect what each person wrote.](docs/screenshots/demo-en.jpg)](https://rita020903.github.io/Talent-Match/?lang=en)

**Who independently maintained a weekly SQL report?** In the fictional examples, C01 handled a report, C02 described a SQL workflow and C03 helped a colleague. Open each quote, then choose **Generate brief** under C03 to see how the agent preserves that distinction.

> The demo runs Python and SQLite in your browser using Pyodide. Reloading resets the sample workspace. Only use fictional résumés in the demo. Run locally for persistent reviews and the optional model integration.

## Can a real quote support the wrong claim?

Choose **J01 → Import resume → Try a shared task → Save resume and match**. The fictional text credits a colleague with maintaining the SQL report. Earlier matching combined all the keywords and credited the applicant. Now E1 stays at **Verify**. Generate a brief and check that the work only appears as a follow-up. After editing an evidence label in **Review evidence**, regenerate the brief and open the revision to compare both labels and reasons.

[Eight focused checks](tests/test_boundaries.py) cover actor, task, punctuation and handover cases. Run `python3 -m unittest tests.test_boundaries -v`. These fixtures measure specific errors in the rule set. Review complex wording manually.

## My role and the product decision

I helped a recruiting team match résumés to open roles. For this independent rebuild, I focused on the handoff to a hiring manager. A recruiter needs to know which claims they can repeat and which details still need a conversation.

I started with [one fictional job and one résumé](examples/role-match/). The same paragraph offered a concrete example of investigating duplicate orders but left the reporting tool unspecified. A single match score would hide that distinction. I built a workbench where each job requirement has its own quote, evidence status and follow-up question. Recruiters can correct a finding and regenerate the brief. The [review history](tests/test_api.py) keeps the reason for each change.

## Test the distinction

Select **Operations Analyst Intern (J01)** and compare the wording for **Own weekly SQL reporting**.

| Sample | Words in the résumé | What a recruiter can use |
| --- | --- | --- |
| C01 | “handled the weekly report” | Ask which tool they used and which steps they owned. They found duplicates. Ask who checked the fix. |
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

1. In **Evidence review**, select a job and switch between E1, E2 and E3. Use each column’s dropdown to swap résumés. Select **Full resume** and **Compare jobs** to apply a different checklist to one document. **Resume pool** filters by requirement, evidence and review status.
2. Choose **Generate brief** under a résumé to draft a cited manager brief for that person. Select **Interview guide** for follow-up questions. Click any evidence reference to see its source.
3. Use **Review evidence** to revise individual evidence labels with supporting text and a note. For J01 and C01, keep E2 at **Verify**, narrow its quote to the duplicate check and explain that the fix remains unconfirmed. Regenerate the brief and inspect **Review history**.

Create a job using **New job**. Review the suggested requirements and assign core or optional status. Import de-identified text via **Import resume**, a UTF-8 TXT file or a two-column CSV with header `title,text`. The sample workspace contains five jobs, fifteen fictional profiles and twenty evidence rules. There are no automatic hiring decisions, candidate scores or ranking. Review the original wording and confirm facts with the individual.

Run `python3 -m unittest discover -v` for unit tests and local HTTP tests. The optional local model can order citations and choose interview angles. It is disabled by default. The text and review history are stored unencrypted at `.talent/talent.sqlite3`. Use authorized, de-identified data only. Keep private files out of version control.

[API](docs/api.md) · [MIT License](LICENSE)

## Earlier examples

- [Early résumé evidence checklist](examples/role-match/)

[Build and deploy the browser demo](demo/README.md)
