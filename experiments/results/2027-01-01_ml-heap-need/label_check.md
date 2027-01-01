# Data in use in the session store, against the sessions really alive

12 changing-load runs, 5424 seconds. `ml/check_labels.py`

| Data in use from | Offset | Average error after the offset | Largest too low | Largest too high |
|---|---|---|---|---|
| The last finished cleanup (what an agent knows) | 20 MiB | 17.8 MiB | 89 MiB | 201 MiB |
| A straight line between major cleanups (the labels) | 19 MiB | 3.9 MiB | 35 MiB | 52 MiB |
