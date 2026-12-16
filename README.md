# Lead response review

A sales manager looking at yesterday’s missed targets and a colleague picking up the next enquiry need different information. A late reply counts against performance even after the customer has heard back. For the person working through the queue, the unanswered enquiries matter first.

This Python demonstration reads a single CSV export, measures missed first-response deadlines and recommends which channel to review first. I set the brief around a practical decision a team could make from existing operational data.

## A worked example

The [sample](leads.csv) contains ten fictional enquiries. With a 60-minute target, nine are old enough to assess.

| Channel | Eligible enquiries | Missed target | Replied late | Still overdue |
| --- | ---: | ---: | ---: | ---: |
| Referral | 2 | 2 of 2 (100%) | 1 | 1 |
| Search | 4 | 3 of 4 (75%) | 1 | 2 |
| Social | 3 | 0 of 3 (0%) | 0 | 0 |

**Start with Search.** Two of the three customers still waiting beyond the target came through that channel. Check who owns those enquiries and follow them up. Referral merits a separate look at how the team handles introductions, although two enquiries are too few to judge the channel’s performance.

## Why the rules matter

The input records a unique enquiry ID, channel, age in minutes and time to first reply. A blank reply means unanswered. Zero means an immediate response.

- **Give each enquiry the full response window.** A 15-minute-old lead still has 45 minutes left. Excluding all leads at or below the target, even those already answered, prevents early successes from skewing the comparison. A reply at exactly 60 minutes is on time.
- **Separate the rate from the workload.** Both late replies and overdue unanswered enquiries count as misses. Only the latter determine priority. Tied channels are shown together. A channel with no eligible enquiries has no rate.
- **Reject inconsistent data.** Duplicate IDs could count one opportunity twice. A reply time greater than the age of the enquiry is impossible at the snapshot date. Either stops the report so the export can be checked.

## Run the review

Use Python 3.10 or later from the repository directory. The [implementation](review.py) uses the standard library.

```sh
python3 review.py leads.csv
python3 review.py leads.csv --target 100
python3 -m unittest -v
```

At 100 minutes, Search has one overdue enquiry. The other has been waiting 95 minutes and has dropped out of the count without anyone replying. Changing a target can improve a reported figure without improving the customer experience.

The [eight tests](test_review.py) cover deadline boundaries, ties, invalid data, empty comparison groups and the distinction between missed targets and outstanding work.

## Limits of the recommendation

The rule prioritises the largest overdue queue. It assumes reliable reply records, elapsed clock time and equal urgency. A high-value enquiry, a customer waiting overnight or a channel with different staffed hours could warrant a different decision.

The report doesn’t contact customers, predict conversions or establish why replies were late. Before changing staffing or advertising spend, I’d compare several periods and check lead mix, coverage and eventual outcomes.

© 2026 Will Baldwin. All rights reserved. You may run this demonstration locally for evaluation.
