Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (small_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.354 [0.000, 0.736] | 0.561 ± 0.400 | 52.0 % | 82 / 180 | n/a | n/a |
| fcfs | 0.524 [0.500, 0.527] | 0.422 ± 0.120 | 48.6 % | 6 / 6 | 0 / 0 / 5 | 0.63 |
| priority | 0.639 [0.500, 0.687] | 0.348 ± 0.167 | 48.6 % | 3 / 6 | 0 / 0 / 5 | 0.70 |
| random | 2.916 [1.534, 5.775] | 0.018 ± 0.087 | 1.5 % | 2 / 180 | 5 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.203 [0.000, 0.729] | 0.613 ± 0.411 | 58.3 % | 89 / 180 | 0 / 0 / 5 | 0.46 |
| pymoo_nsga3 | 0.263 [0.000, 0.667] | 0.627 ± 0.385 | 59.0 % | 95 / 180 | 0 / 0 / 5 | 0.45 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.720 ± 0.688 | 0.483 ± 0.390 | 44 % | n/a | n/a |
| fcfs | 1 | 0.547 ± 0.000 | 0.410 ± 0.000 | 33 % | 0.40 | 1 |
| priority | 1 | 0.687 ± 0.000 | 0.277 ± 0.000 | 33 % | 0.70 | 0.77 |
| random | 30 | 3.010 ± 0.855 | 0.014 ± 0.075 | 1 % | 0.97 | 8.9e-09 |
| pymoo_nsga2 | 30 | 0.753 ± 0.628 | 0.441 ± 0.419 | 42 % | 0.52 | 1 |
| pymoo_nsga3 | 30 | 0.496 ± 0.531 | 0.609 ± 0.366 | 57 % | 0.41 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 2.167 ± 4.212 | 0.590 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| random | 30 | 21.948 ± 8.643 | 0.000 ± 0.000 | 0 % | 0.98 | 3e-09 |
| pymoo_nsga2 | 30 | 0.910 ± 2.116 | 0.670 ± 0.441 | 67 % | 0.42 | 1 |
| pymoo_nsga3 | 30 | 1.112 ± 2.448 | 0.657 ± 0.395 | 65 % | 0.45 | 1 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.361 ± 0.300 | 0.539 ± 0.374 | 43 % | n/a | n/a |
| fcfs | 1 | 0.527 ± 0.000 | 0.231 ± 0.000 | 25 % | 0.67 | 1 |
| priority | 1 | 0.639 ± 0.000 | 0.159 ± 0.000 | 25 % | 0.73 | 0.32 |
| random | 30 | 1.110 ± 0.238 | 0.045 ± 0.132 | 2 % | 0.97 | 8.9e-09 |
| pymoo_nsga2 | 30 | 0.335 ± 0.340 | 0.596 ± 0.379 | 52 % | 0.47 | 1 |
| pymoo_nsga3 | 30 | 0.337 ± 0.348 | 0.574 ± 0.405 | 49 % | 0.46 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 50 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 3 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 57 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 57 % | n/a | n/a |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.492 ± 0.577 | 0.602 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.524 ± 0.000 | 0.420 ± 0.000 | 33 % | 0.65 | 1 |
| priority | 1 | 0.696 ± 0.000 | 0.257 ± 0.000 | 33 % | 0.72 | 0.46 |
| random | 30 | 2.253 ± 0.716 | 0.014 ± 0.077 | 1 % | 0.97 | 1.1e-08 |
| pymoo_nsga2 | 30 | 0.406 ± 0.528 | 0.669 ± 0.388 | 64 % | 0.46 | 1 |
| pymoo_nsga3 | 30 | 0.443 ± 0.491 | 0.621 ± 0.379 | 60 % | 0.49 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.600 ± 0.809 | 0.590 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.63 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.63 | 1 |
| random | 30 | 4.591 ± 1.689 | 0.017 ± 0.096 | 2 % | 0.98 | 3e-09 |
| pymoo_nsga2 | 30 | 0.531 ± 0.881 | 0.689 ± 0.402 | 68 % | 0.45 | 1 |
| pymoo_nsga3 | 30 | 0.407 ± 0.637 | 0.673 ± 0.399 | 67 % | 0.43 | 1 |
