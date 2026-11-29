"""Build a reproducible clinical-data example using invented records."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

WINDOW_DAYS = 14

PARTICIPANT_FIELDS = ("subject_id", "site_id", "status", "last_contact_day")
EVENT_FIELDS = (
    "event_id", "subject_id", "onset_day", "term", "category", "device_related",
    "confirmed", "outcome",
)

# All values and IDs are defined here for this educational example.
EVENTS = (
    ("EV-01", "DEMO-02", "3", "Temporary skin redness", "MINOR", "Y", "Y", "RESOLVED"),
    ("EV-02", "DEMO-03", "8", "Mild fit discomfort", "MINOR", "Y", "Y", "RESOLVED"),
    ("EV-03", "DEMO-06", "6", "Stopped use after skin irritation", "STOP_USE", "Y", "Y", "RESOLVED"),
    ("EV-04", "DEMO-06", "2", "Brief strap discomfort", "MINOR", "Y", "Y", "RESOLVED"),
    ("EV-05", "DEMO-09", "11", "Stopped use after skin irritation", "STOP_USE", "Y", "Y", "ONGOING"),
    ("EV-06", "DEMO-12", "17", "Temporary skin redness", "MINOR", "Y", "Y", "RESOLVED"),
    ("EV-07", "DEMO-14", "12", "Mild fit discomfort", "MINOR", "Y", "Y", ""),
)
MOCK_RESPONSES = {"EV-07": "RESOLVED"}


def generate_records():
    participants = []
    for number in range(1, 19):
        started = number <= 15
        contact_day = {6: 9, 12: 18, 15: 10}.get(number, 14) if started else ""
        participants.append(dict(zip(PARTICIPANT_FIELDS, (
            f"DEMO-{number:02}", "SITE-A" if number <= 9 else "SITE-B",
            "STARTED" if started else "SCREEN_OUT", str(contact_day),
        ))))
    events = [dict(zip(EVENT_FIELDS, values)) for values in EVENTS]
    events.append(events[2].copy())
    return participants, events


def review_events(raw_events):
    reviewed = {}
    queries = []
    for raw in raw_events:
        event_id = raw["event_id"]
        if event_id in reviewed:
            if raw != reviewed[event_id]:
                raise ValueError(f"Conflicting duplicate for {event_id}")
            queries.append(dict(
                query_id=f"Q-{len(queries) + 1:02}", source_event_id=event_id,
                issue="Exact duplicate", original="Two matching rows", response="Duplicate confirmed in synthetic export",
                reviewed_value="One row retained",
            ))
            continue
        reviewed[event_id] = raw.copy()

    for event in reviewed.values():
        if not event["outcome"]:
            event_id = event["event_id"]
            if event_id not in MOCK_RESPONSES:
                raise ValueError(f"Missing documented mock response for {event_id}")
            event["outcome"] = MOCK_RESPONSES[event_id]
            queries.append(dict(
                query_id=f"Q-{len(queries) + 1:02}", source_event_id=event_id,
                issue="Missing outcome", original="", response="Outcome confirmed by synthetic query response",
                reviewed_value=event["outcome"],
            ))
    return list(reviewed.values()), queries


def build_tables(participants, events):
    subject_ids = {row["subject_id"] for row in participants}
    started_ids = {row["subject_id"] for row in participants if row["status"] == "STARTED"}
    if len(subject_ids) != len(participants):
        raise ValueError("Duplicate participant ID")
    if any(row["subject_id"] not in started_ids for row in events):
        raise ValueError("Event has an unknown participant or participant did not start")

    dm = [dict(USUBJID=row["subject_id"], SITEID=row["site_id"]) for row in participants]
    ds = [dict(USUBJID=row["subject_id"], DSDECOD=row["status"]) for row in participants]
    ae = []
    adae = []
    endpoint_events = {}
    for row in events:
        subject = row["subject_id"]
        onset = int(row["onset_day"])
        mapped = dict(
            USUBJID=subject, AESPID=row["event_id"], AETERM=row["term"], AESTDY=onset, AEOUT=row["outcome"],
        )
        ae.append(mapped)
        qualifies = (
            1 <= onset <= WINDOW_DAYS and row["category"] == "STOP_USE"
            and row["device_related"] == "Y" and row["confirmed"] == "Y"
        )
        adae.append(dict(
            **mapped, SRCID=row["event_id"], CAT=row["category"], RELFL=row["device_related"],
            CONFIRMFL=row["confirmed"], QUALFL="Y" if qualifies else "N",
        ))
        if qualifies:
            endpoint_events.setdefault(subject, []).append(row["event_id"])

    adsl = []
    endpoint = []
    for row in participants:
        subject = row["subject_id"]
        started = subject in started_ids
        last_contact = int(row["last_contact_day"]) if started else ""
        adsl.append(dict(USUBJID=subject, SAFFL="Y" if started else "N", LASTDAY=last_contact))
        if not started:
            continue
        source_ids = endpoint_events.get(subject, [])
        if source_ids:
            state = "QUALIFYING_EVENT"
        elif last_contact >= WINDOW_DAYS:
            state = "EVENT_FREE"
        else:
            state = "UNEVALUABLE"
        endpoint.append(dict(
            USUBJID=subject, PARAMCD="STOP14", LASTDAY=last_contact,
            AVALC=state, EVALFL="N" if state == "UNEVALUABLE" else "Y",
            SRCIDS="|".join(source_ids),
        ))
    return dm, ds, ae, adsl, adae, endpoint


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(output):
    participants, raw_events = generate_records()
    events, queries = review_events(raw_events)
    dm, ds, ae, adsl, adae, endpoint = build_tables(participants, events)
    states = Counter(row["AVALC"] for row in endpoint)
    evaluable = states["EVENT_FREE"] + states["QUALIFYING_EVENT"]
    summary = dict(
        screened=len(participants),
        started=len(endpoint),
        screened_out=len(participants) - len(endpoint),
        raw_event_rows=len(raw_events),
        reviewed_event_rows=len(events),
        participants_with_reviewed_event=len({row["subject_id"] for row in events}),
        resolved_mock_queries=len(queries),
        endpoint_days=WINDOW_DAYS,
        evaluable=evaluable,
        with_qualifying_event=states["QUALIFYING_EVENT"],
        without_qualifying_event=states["EVENT_FREE"],
        unevaluable=states["UNEVALUABLE"],
        percent_event_free=round(100 * states["EVENT_FREE"] / evaluable, 1) if evaluable else None,
    )
    tables = {
        "raw/participants.csv": participants, "raw/events.csv": raw_events,
        "reviewed/events.csv": events, "reviewed/query_log.csv": queries,
        "sdtm_style/dm.csv": dm, "sdtm_style/ds.csv": ds, "sdtm_style/ae.csv": ae,
        "adam_style/adsl.csv": adsl, "adam_style/adae.csv": adae,
        "adam_style/adendpt.csv": endpoint,
    }
    for filename, rows in tables.items():
        path = output / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        write_csv(path, rows)
    with (output / "summary.json").open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(summary, stream, indent=2)
        stream.write("\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("build"), help="Directory for generated files")
    print(json.dumps(run(parser.parse_args().output), indent=2))

