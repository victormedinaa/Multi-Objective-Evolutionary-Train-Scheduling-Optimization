Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` (two-sided rank-sum on IGD+, Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+); above 0.5 means `nsga2` is better. IGD+ is pooled as a median because normalisation scales differ between instances; per-instance means follow.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.463 [0.000, 1.251] | 0.551 ± 0.419 | 52.0 % | 82 / 180 | n/a | n/a |
| fcfs | 0.512 [0.500, 0.526] | 0.518 ± 0.259 | 48.6 % | 6 / 6 | 0 / 1 / 5 | 0.58 |
| priority | 0.570 [0.500, 0.675] | 0.457 ± 0.305 | 48.6 % | 3 / 6 | 2 / 1 / 3 | 0.64 |
| random | 3.575 [1.958, 21.477] | 0.021 ± 0.109 | 1.5 % | 2 / 180 | 6 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.191 [0.000, 1.151] | 0.605 ± 0.427 | 58.3 % | 89 / 180 | 0 / 0 / 6 | 0.46 |
| pymoo_nsga3 | 0.214 [0.000, 0.667] | 0.617 ± 0.407 | 59.0 % | 95 / 180 | 0 / 0 / 6 | 0.45 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.720 ± 0.688 | 0.483 ± 0.390 | 44 % | n/a | n/a |
| fcfs | 1 | 0.547 ± 0.000 | 0.410 ± 0.000 | 33 % | 0.40 | 1 |
| priority | 1 | 0.687 ± 0.000 | 0.277 ± 0.000 | 33 % | 0.70 | 0.089 |
| random | 30 | 3.010 ± 0.855 | 0.014 ± 0.075 | 1 % | 0.97 | 1e-08 |
| pymoo_nsga2 | 30 | 0.753 ± 0.628 | 0.441 ± 0.419 | 42 % | 0.52 | 1 |
| pymoo_nsga3 | 30 | 0.496 ± 0.531 | 0.609 ± 0.366 | 57 % | 0.41 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 2.169 ± 4.215 | 0.590 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| random | 30 | 21.967 ± 8.653 | 0.000 ± 0.000 | 0 % | 0.98 | 3.6e-09 |
| pymoo_nsga2 | 30 | 0.910 ± 2.116 | 0.670 ± 0.441 | 67 % | 0.42 | 1 |
| pymoo_nsga3 | 30 | 1.112 ± 2.448 | 0.657 ± 0.395 | 65 % | 0.45 | 1 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.361 ± 0.300 | 0.539 ± 0.374 | 43 % | n/a | n/a |
| fcfs | 1 | 0.527 ± 0.000 | 0.231 ± 0.000 | 25 % | 0.67 | 0.34 |
| priority | 1 | 0.639 ± 0.000 | 0.159 ± 0.000 | 25 % | 0.73 | 0.02 |
| random | 30 | 1.110 ± 0.238 | 0.045 ± 0.132 | 2 % | 0.97 | 1e-08 |
| pymoo_nsga2 | 30 | 0.335 ± 0.340 | 0.596 ± 0.379 | 52 % | 0.47 | 1 |
| pymoo_nsga3 | 30 | 0.337 ± 0.348 | 0.574 ± 0.405 | 49 % | 0.46 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 130.968 ± 143.116 | 0.500 ± 0.509 | 50 % | n/a | n/a |
| fcfs | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.25 | 0.0003 |
| priority | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.25 | 0.0003 |
| random | 30 | 634.169 ± 181.431 | 0.033 ± 0.183 | 3 % | 0.97 | 6.8e-09 |
| pymoo_nsga2 | 30 | 114.701 ± 141.406 | 0.567 ± 0.504 | 57 % | 0.47 | 1 |
| pymoo_nsga3 | 30 | 108.134 ± 132.467 | 0.567 ± 0.504 | 57 % | 0.46 | 1 |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.492 ± 0.577 | 0.602 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.524 ± 0.000 | 0.420 ± 0.000 | 33 % | 0.65 | 0.57 |
| priority | 1 | 0.696 ± 0.000 | 0.257 ± 0.000 | 33 % | 0.72 | 0.039 |
| random | 30 | 2.253 ± 0.716 | 0.014 ± 0.077 | 1 % | 0.97 | 1.3e-08 |
| pymoo_nsga2 | 30 | 0.406 ± 0.528 | 0.669 ± 0.388 | 64 % | 0.46 | 1 |
| pymoo_nsga3 | 30 | 0.443 ± 0.491 | 0.621 ± 0.379 | 60 % | 0.49 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.664 ± 0.856 | 0.590 ± 0.416 | 58 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.58 | 1 |
| random | 30 | 4.735 ± 1.756 | 0.017 ± 0.096 | 2 % | 0.98 | 3.7e-09 |
| pymoo_nsga2 | 30 | 0.549 ± 0.897 | 0.689 ± 0.402 | 68 % | 0.44 | 1 |
| pymoo_nsga3 | 30 | 0.480 ± 0.705 | 0.673 ± 0.399 | 67 % | 0.44 | 1 |
