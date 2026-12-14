Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (small_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | n/a | n/a |
| random | 0.364 [0.333, 0.500] | 0.547 ± 0.107 | 64.2 % | 180 / 180 | 5 / 0 / 0 | 1.00 |
| pymoo_nsga2 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | 0 / 0 / 5 | 0.50 |
| pymoo_nsga3 | 0.000 [0.000, 0.000] | 1.000 ± 0.000 | 100.0 % | 180 / 180 | 0 / 0 / 5 | 0.50 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| random | 30 | 0.333 ± 0.000 | 0.652 ± 0.000 | 67 % | 1.00 | 2.5e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| random | 30 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 1.00 | 2.5e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| random | 30 | 0.351 ± 0.033 | 0.378 ± 0.022 | 50 % | 1.00 | 1.4e-12 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 100 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 100 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 100 % | n/a | n/a |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| random | 30 | 0.333 ± 0.000 | 0.640 ± 0.000 | 67 % | 1.00 | 2.5e-13 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | n/a | n/a |
| random | 30 | 0.483 ± 0.091 | 0.540 ± 0.087 | 52 % | 0.98 | 1.4e-12 |
| pymoo_nsga2 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
| pymoo_nsga3 | 30 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.50 | 1 |
