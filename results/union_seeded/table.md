Reference: union front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (medium_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | n/a | n/a |
| fcfs | 0.500 [0.500, 0.500] | 0.465 ± 0.131 | 54.2 % | 6 / 6 | 5 / 0 / 0 | 1.00 |
| priority | 0.500 [0.500, 0.500] | 0.451 ± 0.162 | 54.2 % | 5 / 6 | 5 / 0 / 0 | 1.00 |
| random | 0.500 [0.500, 0.500] | 0.493 ± 0.061 | 58.3 % | 180 / 180 | 5 / 0 / 0 | 1.00 |
| pymoo_nsga2 | 0.000 [0.000, 0.000] | 0.997 ± 0.039 | 99.7 % | 180 / 180 | 0 / 0 / 5 | 0.50 |
| pymoo_nsga3 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | 0 / 0 / 5 | 0.50 |

### medium_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 4.2e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 4.2e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.531 ± 0.000 | 0.231 ± 0.000 | 25 % | 1.00 | 3.7e-08 |
| priority | 1 | 0.638 ± 0.000 | 0.162 ± 0.000 | 25 % | 1.00 | 3.7e-08 |
| random | 30 | 0.363 ± 0.000 | 0.371 ± 0.000 | 50 % | 1.00 | 4.2e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 100 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 100 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 100 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 100 % | n/a | n/a |

### large_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 4.2e-13 |
| pymoo_nsga2 | 30 | 0.017 ± 0.091 | 0.984 ± 0.087 | 98 % | 0.52 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### large_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 3.7e-08 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 4.2e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
