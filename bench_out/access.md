| Case | Expected | Observed | Status |
|---|---|---|---|
| News user searches (results only from News) | as described | True | Pass |
| News user opens own keyframe | 200 | 200 | Pass |
| News user opens other-department keyframe | 403 | 403 | Pass |
| Anonymous keyframe request | 401 | 401 | Pass |
| News user frame detail of other department | 403 | 403 | Pass |
| News user calls administration | 403 | 403 | Pass |
| Administrator lists users | 200 | 200 | Pass |
| Administrator without grant searches | as described | True | Pass |
| Archive manager lists collections | 200 | 200 | Pass |
| Anonymous search | 401 | 401 | Pass |
