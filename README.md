# Lead response review

The team missed both Referral deadlines, but one customer has since had a reply. Search has two overdue enquiries still waiting. This Python script puts Search first because the team wants to clear the largest queue.

## Run the example

From this directory with Python 3.10 or newer, using only the standard library, run

```sh
python3 review.py leads.csv
python3 review.py leads.csv --target 100
python3 -m unittest -v
```

The default target is 60 minutes. The ten fictional enquiries produce this report.

```text
Referral | missed 2/2 (100%) | overdue 1 | replied late 1 | excluded 0
Search | missed 3/4 (75%) | overdue 2 | replied late 1 | excluded 1
Social | missed 0/3 (0%) | overdue 0 | replied late 0 | excluded 0
Review unanswered leads first in Search (2 overdue).
```

## How the decision works

[The input](leads.csv) represents one snapshot. Each row gives a unique lead ID, channel, minutes since arrival and minutes from arrival to first reply. A blank reply means unanswered. Zero means an immediate reply.

1. Reject the whole snapshot if an ID repeats or a reply predates arrival or falls in the future. A partial report could send someone to the wrong queue.
2. Exclude every lead aged at or below the target, including quick wins. Otherwise a burst of new, fast replies could flatter the rate while their unanswered peers still have time left.
3. Count both late replies and overdue unanswered leads as misses. A reply exactly on the deadline is on time.
4. Prioritise by outstanding overdue count. Show tied channels together. A channel without eligible leads has no rate.

[The Python implementation](review.py) makes one pass over the rows and sorts the channel names for display. [The tests](test_review.py) cover boundary times, ties, invalid input and the difference between historical misses and open work.

## What I would investigate next

Check who owns the two Search enquiries before changing ad spend. Compare repeated snapshots and look at shift coverage before blaming the channel. A two-lead sample gives little evidence about future performance.

The rule assumes elapsed minutes, reliable reply logging and equal priority. It ignores working hours, deal value and urgency. It detects breaches of a chosen target, with no statistical anomaly model or conversion prediction. The script prints a recommendation and contacts nobody.

© 2026 Will Baldwin. All rights reserved. You may run this demonstration locally for evaluation.
