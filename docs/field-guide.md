# Field guide

| Table | Field | Meaning in this demonstration |
| --- | --- | --- |
| Raw participants | subject_id, site_id | Invented participant and site identifiers |
| Raw participants | status | STARTED device use or SCREEN_OUT |
| Raw participants | last_contact_day | Last observed day after the start of use. Empty for participants who screened out |
| Raw events | event_id | Stable identifier used through cleaning and analysis |
| Raw events | onset_day | Day of the event, with first day of use counted as day 1 |
| Raw events | category, device_related, confirmed | Invented source flags that determine whether the event qualifies |
| DM, DS, AE, and analysis tables | USUBJID | Participant identifier used to link records |
| AE and ADAE | AESPID, AETERM, AESTDY, AEOUT | Source event ID, reported term, onset day, and reviewed outcome |
| ADSL | SAFFL | Y for participants who started device use |
| ADAE | SRCID, QUALFL | Source event ID and whether the event qualifies for the day-14 endpoint |
| ADENDPT | PARAMCD, AVALC, EVALFL | Endpoint code, result category, and evaluability flag |
| ADENDPT | LASTDAY, SRCIDS | Last observed day and identifiers of any qualifying events |

SDTM-style tables represent selected recorded observations. ADaM-style tables apply the demonstration rules and support tracing a result back to the reviewed event.

