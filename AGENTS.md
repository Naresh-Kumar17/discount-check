# Agents

Four agents work separately. Read prd.md and data_contracts.md before starting.

## Folder ownership
| Folder | Owner |
|---|---|
| collector/ | Agent 1 |
| database/ | Agent 2 |
| analysis/ | Agent 3 |
| dashboard/, report/ | Agent 4 |
| tests/fixtures/, docs, data/listings.csv | Human owner |

## Rules for every agent
1. Edit only your folder and your tests (tests/test_<your_area>.py).
2. Do not change data formats. Ask the owner.
3. Never invent data, results or a passing test.
4. Use test fixtures until real data is ready.
5. Keep passwords and keys out of the code.
6. Use Python 3.11 or newer. Add packages to requirements.txt only after telling the owner.
7. Finish with a short note: what works, what fails, how to run it.

## Agent 1: Collector
**Job:** get prices once a day.
**Input:** data/listings.csv
**Output:** data/raw/YYYY-MM-DD.csv
**Command:** `python -m collector.run` (option `--limit 5`)

Tasks:
- Check robots.txt and record the result in collector/STORE_CHECKS.md. The owner reads the store terms.
- Use requests and BeautifulSoup. Use Playwright only if the price needs a real browser.
- One parser file per store.
- Wait 5 seconds or more between requests. Retry at most 2 times.
- Stop for a store if it blocks you.
- Print a summary: total, ok, failed.

Done when: 7 days in a row, at least 95% of listings recorded with ok or out_of_stock, and 10 random rows match the web page.

Prompt to paste:
> You are Agent 1 (Collector). Read prd.md, data_contracts.md and agents.md. Work only in collector/ and tests/test_collector.py. First check the store's robots.txt and ask me to confirm its terms. Build the parser for 5 listings and show me the output before scaling up.

## Agent 2: Data
**Job:** check and store raw files.
**Input:** data/raw/, data/listings.csv
**Output:** data/discounts.db
**Command:** `python -m database.build`

Tasks:
- Rebuild the whole database from raw files each run.
- Apply the daily row rule and issue codes in data_contracts.md.
- Add missing_day for any listing with no row on a date after added_on.
- Print counts of rows read, stored and flagged.

Done when: running twice gives the same database, no duplicate (listing_id, date), and each issue code has a test.

Prompt to paste:
> You are Agent 2 (Data). Read prd.md, data_contracts.md and agents.md. Work only in database/ and tests/test_database.py. Start with tests/fixtures. Do not delete or silently fix bad records.

## Agent 3: Analysis
**Job:** apply the calculation rules.
**Input:** data/discounts.db
**Output:** data/results/
**Command:** `python -m analysis.run`

Tasks:
- Follow prd.md section 7 exactly.
- Use calendar days, not the last 14 rows.
- Never use today's or future prices in the normal price.
- Write tests for the three worked examples, missing days and short history.

Done when: tests pass and 20 results match the owner's hand calculation.

Prompt to paste:
> You are Agent 3 (Analysis). Read prd.md, data_contracts.md and agents.md. Work only in analysis/ and tests/test_analysis.py. Write tests from the worked examples before the code. Report sample sizes with every rate.

## Agent 4: Dashboard and report
**Job:** show findings.
**Input:** data/results/
**Output:** Streamlit app and report/report.md
**Command:** `streamlit run dashboard/app.py`

Tasks:
- Build the screens in ui.md.
- Read results only. Do not recalculate the measures.
- Write the report: question, method, results, limits, what you would do next.

Done when: a new reader can find the main answer and its limits in 2 minutes.

Prompt to paste:
> You are Agent 4 (Dashboard). Read prd.md, data_contracts.md, ui.md and agents.md. Work only in dashboard/, report/ and tests/test_dashboard.py. Use test fixtures first and show a clear "TEST DATA" banner when you do.

## Order of joining
Formats and fixtures first. Then all four work at once. Join real data in this order: Collector, Data, Analysis, Dashboard.

**Start the Collector first.** Lost days can't be recovered.

## Owner checklist after each agent
- Did you run it yourself?
- Can you explain the code in an interview?
- Did you compare some output with the source?

## Guardrails (apply to every agent)
These reduce mistakes. They don't remove them.

### Before work
- Restate the task and the "done" test. Ask if anything is unclear. Do not guess.
- Take one small step at a time.
- Commit working code with Git before changing it.

### Never
- Say something works without running it. Show the command and its output.
- Make up prices, results, links or page contents.
- Delete, weaken or skip a test to make it pass.
- Delete or edit files in data/raw/.
- Edit another agent's folder or change a data format without approval.
- Bypass a block, login or CAPTCHA.
- Hide an error with an empty "except".

### Stop and ask the owner when
- The same error happens twice after a fix.
- A store blocks you or its rules are unclear.
- A rule in the documents is missing or two documents disagree.

### Report after every task
- What changed (files)
- What was run, and the result
- What was NOT tested
- Known problems

## Release checklist (owner, before publishing)
- [ ] All tests pass on a fresh install
- [ ] 10 random prices match the website on the day collected
- [ ] 20 results match hand calculations
- [ ] Test data is absent from real results
- [ ] One published number can be traced back to its raw row
- [ ] Every percentage shows its count
- [ ] Report states the limits and claims no cheating
- [ ] No passwords or keys in Git
- [ ] I can explain every part
