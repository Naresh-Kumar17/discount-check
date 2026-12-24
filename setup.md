# Setup and Daily Running

The commands below work after the agents have built the code. These documents do not include code.

## Install
```
python -m venv .venv
```
Windows: `.venv\Scripts\activate`
Mac or Linux: `source .venv/bin/activate`
```
pip install -r requirements.txt
```
Expected packages: requests, beautifulsoup4, pandas, streamlit, plotly, pytest. Add playwright only if needed.

## Run
```
python -m collector.run
python -m database.build
python -m analysis.run
streamlit run dashboard/app.py
pytest
```

## Daily run
Use Windows Task Scheduler or cron, at the same time each day. The computer must be on and online.

A free cloud scheduler such as GitHub Actions is another option. Some stores may block cloud servers, so test it first.

## Daily check (2 minutes)
- Is there a new raw file?
- Are at least 95% of rows ok or out_of_stock?
- Is any store blocked?

## Backup
Copy data/raw/ to a second place every week. It is the only thing you can't rebuild.

## If something breaks
| Problem | Do this |
|---|---|
| Many parse_error | The page design changed. Fix the parser |
| blocked | Stop. Do not work around it. Review the store choice |
| Missed day | Leave the gap |
| Wrong results | Check the raw row, then the database, then the calculation |
