Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (small_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.500 [0.000, 1.220] | 0.497 ± 0.408 | 48.9 % | 76 / 180 | n/a | n/a |
| fcfs | 0.528 [0.500, 0.530] | 0.421 ± 0.120 | 48.6 % | 6 / 6 | 0 / 0 / 5 | 0.62 |
| priority | 0.639 [0.500, 0.685] | 0.350 ± 0.165 | 48.6 % | 3 / 6 | 1 / 0 / 4 | 0.62 |
| random | 2.864 [1.530, 5.574] | 0.018 ± 0.087 | 1.5 % | 2 / 180 | 5 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.186 [0.000, 0.508] | 0.673 ± 0.378 | 62.0 % | 96 / 180 | 0 / 0 / 5 | 0.38 |
| pymoo_nsga3 | 0.220 [0.000, 0.624] | 0.642 ± 0.379 | 61.7 % | 95 / 180 | 0 / 0 / 5 | 0.39 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.815 ± 0.699 | 0.416 ± 0.406 | 39 % | n/a | n/a |
| fcfs | 1 | 0.553 ± 0.000 | 0.407 ± 0.000 | 33 % | 0.37 | 1 |
| priority | 1 | 0.685 ± 0.000 | 0.282 ± 0.000 | 33 % | 0.60 | 1 |
| random | 30 | 2.940 ± 0.831 | 0.014 ± 0.074 | 1 % | 0.97 | 1.1e-08 |
| pymoo_nsga2 | 30 | 0.586 ± 0.605 | 0.545 ± 0.426 | 53 % | 0.39 | 1 |
| pymoo_nsga3 | 30 | 0.534 ± 0.461 | 0.546 ± 0.335 | 50 % | 0.39 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 2.611 ± 3.337 | 0.389 ± 0.431 | 38 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.38 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.38 | 1 |
| random | 30 | 15.942 ± 6.342 | 0.000 ± 0.000 | 0 % | 0.97 | 7.3e-09 |
| pymoo_nsga2 | 30 | 1.106 ± 2.451 | 0.721 ± 0.407 | 72 % | 0.30 | 0.087 |
| pymoo_nsga3 | 30 | 1.386 ± 2.855 | 0.687 ± 0.423 | 68 % | 0.32 | 0.21 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.345 ± 0.273 | 0.523 ± 0.374 | 44 % | n/a | n/a |
| fcfs | 1 | 0.530 ± 0.000 | 0.231 ± 0.000 | 25 % | 0.70 | 0.68 |
| priority | 1 | 0.639 ± 0.000 | 0.160 ± 0.000 | 25 % | 0.83 | 0.0065 |
| random | 30 | 1.105 ± 0.236 | 0.045 ± 0.132 | 2 % | 0.97 | 6.4e-09 |
| pymoo_nsga2 | 30 | 0.366 ± 0.312 | 0.565 ± 0.363 | 44 % | 0.53 | 1 |
| pymoo_nsga3 | 30 | 0.256 ± 0.263 | 0.659 ± 0.328 | 58 % | 0.41 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 60 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 3 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 53 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 63 % | n/a | n/a |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.500 ± 0.524 | 0.586 ± 0.384 | 56 % | n/a | n/a |
| fcfs | 1 | 0.528 ± 0.000 | 0.418 ± 0.000 | 33 % | 0.62 | 1 |
| priority | 1 | 0.694 ± 0.000 | 0.260 ± 0.000 | 33 % | 0.77 | 0.094 |
| random | 30 | 2.233 ± 0.707 | 0.014 ± 0.076 | 1 % | 0.97 | 7.3e-09 |
| pymoo_nsga2 | 30 | 0.277 ± 0.365 | 0.745 ± 0.306 | 71 % | 0.38 | 1 |
| pymoo_nsga3 | 30 | 0.508 ± 0.561 | 0.576 ± 0.446 | 57 % | 0.47 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.581 ± 0.729 | 0.573 ± 0.429 | 57 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.62 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.62 | 1 |
| random | 30 | 4.444 ± 1.633 | 0.017 ± 0.096 | 2 % | 0.98 | 2.6e-09 |
| pymoo_nsga2 | 30 | 0.342 ± 0.706 | 0.789 ± 0.335 | 78 % | 0.38 | 1 |
| pymoo_nsga3 | 30 | 0.263 ± 0.372 | 0.741 ± 0.335 | 73 % | 0.39 | 1 |
