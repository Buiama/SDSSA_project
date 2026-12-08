| app | configuration | status | leaks | flows | solver (s) | peak mem (MB) | mem warning at (MB) | XML |
|---|---|---|---|---|---|---|---|---|
| sample_01 | default source/sink list, FlowDroid defaults, heap 4 GB | COMPLETE | 1 | 14 | 5 | 342 | - | yes |
| sample_01 | custom list v1, defaults, heap 4 GB | COMPLETE | 0 | 0 | 2 | 141 | - | no |
| sample_01 | custom list v2, defaults, heap 4 GB | COMPLETE | 2 | 28 | 4 | 149 | - | yes |
| sample_01 | default list, lite (--aliasflowins --aplength 3 --pathalgo SOURCESONLY), heap 7 GB | COMPLETE | 1 | 14 | 2 | 138 | - | yes |
| sample_02 | default source/sink list, FlowDroid defaults, heap 4 GB | TRUNCATED (memory) | 22 | 81 | 7171 | 3976 | 3915 | yes |
| sample_02 | custom list v1, defaults, heap 4 GB | COMPLETE | 2 | 2 | 357 | 2643 | - | yes |
| sample_02 | custom list v2, defaults, heap 4 GB | TRUNCATED (memory) | 1 | 1 | 63 | 3949 | 3917 | yes |
| sample_02 | default list, defaults, heap 10 GB | TRUNCATED (memory), no result (interrupted) | - | - | - | - | 9811 | no |
| sample_02 | custom list v2, defaults, heap 10 GB | CRASHED | 0 | 0 | - | - | - | no |
| sample_02 | default list, lite (--aliasflowins --aplength 3 --pathalgo SOURCESONLY), heap 7 GB | TRUNCATED (memory) | 27 | 165 | 205 | 7174 | 6948 | yes |
| sample_02 | default list, lite2 (--aliasflowins --aplength 2 --pathalgo SOURCESONLY --nostatic), heap 7 GB | TRUNCATED (memory) | 20 | 35 | 173 | 7063 | 6887 | yes |
| sample_02 | custom list v3 (sample_02), --pathalgo SOURCESONLY, heap 7 GB | COMPLETE | 2 | 2 | 24 | 2067 | - | yes |
| sample_02 | custom list stage1 collect->persist (sample_02), --pathalgo SOURCESONLY, heap 7 GB | COMPLETE | 2 | 2 | 35 | 1188 | - | yes |
| sample_02 | custom list v2, single thread (--maxthreadnum 1), heap 7 GB | TRUNCATED (memory) | 1 | 1 | 558 | 6891 | 6834 | yes |
| sample_03 | default source/sink list, FlowDroid defaults, heap 4 GB | COMPLETE | 65 | 120 | 859 | 1157 | - | yes |
| sample_03 | custom list v1, defaults, heap 4 GB | COMPLETE | 0 | 0 | 26 | 1150 | - | no |
| sample_03 | custom list v2, defaults, heap 4 GB | COMPLETE | 8 | 60 | 71 | 1290 | - | yes |
| sample_03 | default list, lite (--aliasflowins --aplength 3 --pathalgo SOURCESONLY), heap 7 GB | COMPLETE | 67 | 123 | 3 | 229 | - | yes |
