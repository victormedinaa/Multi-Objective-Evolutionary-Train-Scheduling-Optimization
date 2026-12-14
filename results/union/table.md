Reference: union front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (large_01, large_02, medium_01, medium_02, medium_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 1.372 [1.153, 1.606] | 0.031 ± 0.084 | 0.0 % | 0 / 180 | n/a | n/a |
| fcfs | 0.702 [0.702, 0.702] | 0.213 ± 0.000 | 87.5 % | 6 / 6 | 0 / 1 / 0 | 0.10 |
| priority | 0.625 [0.625, 0.625] | 0.213 ± 0.000 | 87.5 % | 5 / 6 | 0 / 1 / 0 | 0.03 |
| random | 12.116 [11.640, 14.100] | 0.000 ± 0.000 | 0.0 % | 0 / 180 | 1 / 0 / 0 | 1.00 |
| pymoo_nsga2 | 1.477 [1.219, 1.766] | 0.011 ± 0.035 | 0.0 % | 0 / 180 | 0 / 0 / 1 | 0.57 |
| pymoo_nsga3 | 1.616 [1.260, 1.882] | 0.048 ± 0.140 | 0.3 % | 0 / 180 | 0 / 0 / 1 | 0.61 |

### medium_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 0 % | n/a | n/a |

### medium_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 0 % | n/a | n/a |

### medium_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 1.378 ± 0.444 | 0.031 ± 0.084 | 0 % | n/a | n/a |
| fcfs | 1 | 0.702 ± 0.000 | 0.213 ± 0.000 | 25 % | 0.10 | 2.5e-05 |
| priority | 1 | 0.625 ± 0.000 | 0.213 ± 0.000 | 25 % | 0.03 | 2.3e-07 |
| random | 30 | 12.575 ± 2.091 | 0.000 ± 0.000 | 0 % | 1.00 | 1.5e-10 |
| pymoo_nsga2 | 30 | 1.485 ± 0.411 | 0.011 ± 0.035 | 0 % | 0.57 | 0.35 |
| pymoo_nsga3 | 30 | 1.513 ± 0.501 | 0.048 ± 0.140 | 2 % | 0.61 | 0.29 |

### medium_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 0 % | n/a | n/a |

### large_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 0 % | n/a | n/a |

### large_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 0 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 0 % | n/a | n/a |
