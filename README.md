# Synthetic Clinical Trial Data Workflow

A portfolio demonstration of how invented clinical-study records move from a raw export through data cleaning, standardized tables, participant-level analysis, and a reproducible summary.

## Scenario

A fictional study follows participants using a wearable activity monitor. The exercise uses invented records, event descriptions, IDs, and follow-up days. The endpoint is an educational example, and the results describe the simulated records only.

| Step | Example result |
| --- | --- |
| Participant flow | 18 screened, 15 started device use, 3 screened out |
| Data cleaning | 8 raw event rows became 7 reviewed events across 6 participants |
| Query management | 2 mock queries resolved, an exact duplicate and a missing outcome |
| Day-14 analysis | 12 of 14 evaluable participants had no qualifying event (85.7%) |
| Incomplete follow-up | 1 of 15 participants who started was unevaluable |

## Reproduce the results

Run this command from the repository root using Python 3.10 or newer. The standard library is sufficient.

~~~sh
python run_demo.py --output build
~~~

Compare the result with [example/summary.json](example/summary.json). The command regenerates both the invented inputs and the downstream outputs.

## Follow an example record

1. Find the two copies of EV-03 in [raw/events.csv](example/raw/events.csv).
2. See how the duplicate was resolved in the [query log](example/reviewed/query_log.csv).
3. Find the remaining row in the [SDTM-style event table](example/sdtm_style/ae.csv). Its event ID is kept as AESPID.
4. In the [ADaM-style event table](example/adam_style/adae.csv), look for SRCID = EV-03 and QUALFL = Y.
5. In the [participant endpoint table](example/adam_style/adendpt.csv), the record for DEMO-06 is marked QUALIFYING_EVENT and cites EV-03 in SRCIDS.

## How the day-14 outcome works

- A qualifying event is an explicitly confirmed, device-related event that led to stopping device use and occurred on day 1 through day 14, inclusive. Day 1 is the first day of use.
- A participant with a qualifying event contributes an evaluable result even when the last contact is before day 14.
- With no qualifying event, a participant needs documented contact at day 14 or later to be classified as EVENT_FREE. Earlier contact makes the result UNEVALUABLE.
- The 85.7% denominator is the 14 evaluable participants. The event counts cover all observed event records in the illustration, including an event after day 14.

## Files

| Path | Purpose |
| --- | --- |
| run_demo.py | Generates invented inputs, reviews queries, builds tables, and calculates results |
| example/raw and example/reviewed | Original and reviewed CSVs, with the query log |
| example/sdtm_style | Reduced participant, disposition, and adverse-event tables |
| example/adam_style | Reduced safety population, event analysis, and endpoint tables |
| example/summary.json | Machine-readable summary |
| docs/field-guide.md | Meanings of the demonstration fields |
| docs/Synthetic_Clinical_Trial_Portfolio.pdf | One-page case study for a portfolio or LinkedIn document post |
| docs/linkedin-caption.txt | Ready-to-copy post text |

The datasets use selected field names and ideas inspired by [CDISC SDTM](https://www.cdisc.org/standards/foundational/sdtm) and [CDISC ADaM](https://www.cdisc.org/standards/foundational/adam). These reduced educational CSVs make no conformance or submission-readiness claim.

