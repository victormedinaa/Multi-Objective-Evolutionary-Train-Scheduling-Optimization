Reference: union front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` (two-sided rank-sum on IGD+, Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+); above 0.5 means `nsga2` is better. IGD+ is pooled as a median because normalisation scales differ between instances; per-instance means follow.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | n/a | n/a |
| fcfs | 0.500 [0.500, 0.500] | 0.554 ± 0.248 | 54.2 % | 6 / 6 | 5 / 0 / 1 | 1.00 |
| priority | 0.500 [0.500, 0.500] | 0.543 ± 0.267 | 54.2 % | 5 / 6 | 5 / 0 / 1 | 1.00 |
| random | 0.500 [0.363, 0.500] | 0.578 ± 0.197 | 58.3 % | 180 / 180 | 5 / 0 / 1 | 1.00 |
| pymoo_nsga2 | 0.000 [0.000, 0.000] | 0.997 ± 0.035 | 99.7 % | 180 / 180 | 0 / 0 / 6 | 0.50 |
| pymoo_nsga3 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | 0 / 0 / 6 | 0.50 |

### medium_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.531 ± 0.000 | 0.231 ± 0.000 | 25 % | 1.00 | 5.1e-13 |
| priority | 1 | 0.638 ± 0.000 | 0.162 ± 0.000 | 25 % | 1.00 | 5.1e-13 |
| random | 30 | 0.363 ± 0.000 | 0.371 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### medium_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| priority | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| random | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### large_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| pymoo_nsga2 | 30 | 0.017 ± 0.091 | 0.984 ± 0.087 | 98 % | 0.52 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### large_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 5.1e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
