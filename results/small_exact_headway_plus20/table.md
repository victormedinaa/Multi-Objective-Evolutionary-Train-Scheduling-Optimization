Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` (two-sided rank-sum on IGD+, Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+); above 0.5 means `nsga2` is better. IGD+ is pooled as a median because normalisation scales differ between instances; per-instance means follow.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.500 [0.000, 1.316] | 0.514 ± 0.425 | 48.9 % | 76 / 180 | n/a | n/a |
| fcfs | 0.514 [0.500, 0.529] | 0.517 ± 0.260 | 48.6 % | 6 / 6 | 0 / 1 / 5 | 0.47 |
| priority | 0.569 [0.500, 0.674] | 0.458 ± 0.304 | 48.6 % | 3 / 6 | 2 / 1 / 3 | 0.58 |
| random | 3.479 [1.935, 15.346] | 0.021 ± 0.109 | 1.5 % | 2 / 180 | 6 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.151 [0.000, 0.667] | 0.650 ± 0.404 | 62.0 % | 96 / 180 | 0 / 0 / 6 | 0.39 |
| pymoo_nsga3 | 0.220 [0.000, 0.667] | 0.641 ± 0.398 | 61.7 % | 95 / 180 | 0 / 0 / 6 | 0.40 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.815 ± 0.699 | 0.416 ± 0.406 | 39 % | n/a | n/a |
| fcfs | 1 | 0.553 ± 0.000 | 0.407 ± 0.000 | 33 % | 0.37 | 0.91 |
| priority | 1 | 0.685 ± 0.000 | 0.282 ± 0.000 | 33 % | 0.60 | 1 |
| random | 30 | 2.940 ± 0.831 | 0.014 ± 0.074 | 1 % | 0.97 | 1.3e-08 |
| pymoo_nsga2 | 30 | 0.586 ± 0.605 | 0.545 ± 0.426 | 53 % | 0.39 | 1 |
| pymoo_nsga3 | 30 | 0.534 ± 0.461 | 0.546 ± 0.335 | 50 % | 0.39 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 2.611 ± 3.337 | 0.389 ± 0.431 | 38 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.38 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.38 | 1 |
| random | 30 | 15.968 ± 6.356 | 0.000 ± 0.000 | 0 % | 0.97 | 8.9e-09 |
| pymoo_nsga2 | 30 | 1.106 ± 2.451 | 0.721 ± 0.407 | 72 % | 0.30 | 0.091 |
| pymoo_nsga3 | 30 | 1.386 ± 2.855 | 0.687 ± 0.423 | 68 % | 0.32 | 0.22 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.345 ± 0.273 | 0.523 ± 0.374 | 44 % | n/a | n/a |
| fcfs | 1 | 0.530 ± 0.000 | 0.231 ± 0.000 | 25 % | 0.70 | 0.091 |
| priority | 1 | 0.639 ± 0.000 | 0.160 ± 0.000 | 25 % | 0.83 | 5.2e-05 |
| random | 30 | 1.105 ± 0.236 | 0.045 ± 0.132 | 2 % | 0.97 | 7.8e-09 |
| pymoo_nsga2 | 30 | 0.366 ± 0.312 | 0.565 ± 0.363 | 44 % | 0.53 | 1 |
| pymoo_nsga3 | 30 | 0.256 ± 0.263 | 0.659 ± 0.328 | 58 % | 0.41 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 552.067 ± 781.430 | 0.600 ± 0.498 | 60 % | n/a | n/a |
| fcfs | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.30 | 0.0033 |
| priority | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.30 | 0.0033 |
| random | 30 | 3205.034 ± 917.317 | 0.033 ± 0.183 | 3 % | 0.96 | 9.1e-09 |
| pymoo_nsga2 | 30 | 629.167 ± 733.194 | 0.533 ± 0.507 | 53 % | 0.54 | 1 |
| pymoo_nsga3 | 30 | 501.333 ± 701.890 | 0.633 ± 0.490 | 63 % | 0.49 | 1 |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.500 ± 0.524 | 0.586 ± 0.384 | 56 % | n/a | n/a |
| fcfs | 1 | 0.528 ± 0.000 | 0.418 ± 0.000 | 33 % | 0.62 | 1 |
| priority | 1 | 0.694 ± 0.000 | 0.260 ± 0.000 | 33 % | 0.77 | 0.0033 |
| random | 30 | 2.233 ± 0.707 | 0.014 ± 0.076 | 1 % | 0.97 | 9e-09 |
| pymoo_nsga2 | 30 | 0.277 ± 0.365 | 0.745 ± 0.306 | 71 % | 0.38 | 1 |
| pymoo_nsga3 | 30 | 0.508 ± 0.561 | 0.576 ± 0.446 | 57 % | 0.47 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.648 ± 0.778 | 0.573 ± 0.429 | 57 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.57 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.57 | 1 |
| random | 30 | 4.592 ± 1.704 | 0.017 ± 0.096 | 2 % | 0.98 | 3.4e-09 |
| pymoo_nsga2 | 30 | 0.346 ± 0.717 | 0.789 ± 0.335 | 78 % | 0.37 | 0.91 |
| pymoo_nsga3 | 30 | 0.308 ± 0.443 | 0.741 ± 0.335 | 73 % | 0.39 | 1 |
