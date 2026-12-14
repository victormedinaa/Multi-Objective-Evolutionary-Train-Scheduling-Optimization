Evaluations until the archive first holds every point of the exact front: median [Q1, Q3] over runs, with the number of runs that never did within the budget. A quantile that depends on such a run is 'not reached'; 'never' means no run did. Counts are read at checkpoints every 20 evaluations, so each is an upper bound at that spacing.

### small_exact_seeded

| Instance | Front points | nsga2 | random | pymoo_nsga2 | pymoo_nsga3 |
| --- | --- | --- | --- | --- | --- |
| small_01 | 3 | 120 [120, 140] | never (30 of 30 runs) | 120 [100, 140] | 160 [120, 180] |
| small_02 | 2 | 130 [105, 180] | never (30 of 30 runs) | 160 [125, 195] | 220 [180, 255] |
| small_03 | 4 | 180 [145, 215] | never (30 of 30 runs) | 180 [145, 240] | 250 [205, 295] |
| small_04 | 1 | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] |
| small_05 | 3 | 120 [85, 135] | never (30 of 30 runs) | 100 [80, 160] | 160 [125, 215] |
| small_06 | 2 | 140 [120, 180] | not reached [not reached, not reached], 29 of 30 never | 140 [100, 180] | 190 [180, 280] |

### small_exact_headway_minus20_seeded

| Instance | Front points | nsga2 | random | pymoo_nsga2 | pymoo_nsga3 |
| --- | --- | --- | --- | --- | --- |
| small_01 | 3 | 120 [120, 140] | never (30 of 30 runs) | 120 [100, 140] | 160 [120, 180] |
| small_02 | 2 | 140 [100, 195] | never (30 of 30 runs) | 160 [125, 200] | 230 [165, 295] |
| small_03 | 4 | 180 [160, 215] | never (30 of 30 runs) | 180 [140, 220] | 230 [200, 320] |
| small_04 | 1 | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] |
| small_05 | 3 | 120 [85, 140] | never (30 of 30 runs) | 120 [80, 160] | 160 [125, 200] |
| small_06 | 2 | 140 [120, 195] | not reached [not reached, not reached], 29 of 30 never | 150 [100, 180] | 220 [180, 260] |

### small_exact_headway_plus20_seeded

| Instance | Front points | nsga2 | random | pymoo_nsga2 | pymoo_nsga3 |
| --- | --- | --- | --- | --- | --- |
| small_01 | 3 | 120 [100, 140] | never (30 of 30 runs) | 120 [100, 140] | 140 [100, 180] |
| small_02 | 2 | 130 [100, 180] | never (30 of 30 runs) | 150 [120, 200] | 230 [185, 315] |
| small_03 | 4 | 180 [140, 220] | never (30 of 30 runs) | 200 [160, 235] | 240 [200, 295] |
| small_04 | 1 | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] |
| small_05 | 3 | 120 [85, 120] | never (30 of 30 runs) | 130 [85, 160] | 160 [140, 180] |
| small_06 | 2 | 140 [120, 160] | not reached [not reached, not reached], 29 of 30 never | 140 [80, 180] | 200 [165, 235] |
