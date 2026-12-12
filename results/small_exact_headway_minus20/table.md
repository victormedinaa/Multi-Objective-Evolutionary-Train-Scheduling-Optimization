Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` (two-sided rank-sum on IGD+, Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+); above 0.5 means `nsga2` is better. IGD+ is pooled as a median because normalisation scales differ between instances; per-instance means follow.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.333 [0.000, 1.281] | 0.566 ± 0.425 | 54.4 % | 85 / 180 | n/a | n/a |
| fcfs | 0.510 [0.500, 0.523] | 0.519 ± 0.259 | 48.6 % | 6 / 6 | 1 / 1 / 4 | 0.53 |
| priority | 0.570 [0.500, 0.677] | 0.455 ± 0.306 | 48.6 % | 3 / 6 | 2 / 1 / 3 | 0.59 |
| random | 3.670 [1.985, 28.209] | 0.020 ± 0.109 | 1.5 % | 2 / 180 | 6 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.274 [0.000, 0.668] | 0.614 ± 0.414 | 59.9 % | 91 / 180 | 0 / 0 / 6 | 0.46 |
| pymoo_nsga3 | 0.187 [0.000, 0.667] | 0.626 ± 0.413 | 59.5 % | 97 / 180 | 0 / 0 / 6 | 0.44 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.628 ± 0.726 | 0.561 ± 0.405 | 53 % | n/a | n/a |
| fcfs | 1 | 0.541 ± 0.000 | 0.413 ± 0.000 | 33 % | 0.53 | 1 |
| priority | 1 | 0.690 ± 0.000 | 0.271 ± 0.000 | 33 % | 0.73 | 0.018 |
| random | 30 | 3.089 ± 0.882 | 0.014 ± 0.075 | 1 % | 0.97 | 8.2e-09 |
| pymoo_nsga2 | 30 | 0.516 ± 0.551 | 0.592 ± 0.376 | 57 % | 0.48 | 1 |
| pymoo_nsga3 | 30 | 0.443 ± 0.539 | 0.648 ± 0.378 | 62 % | 0.43 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 3.785 ± 6.427 | 0.541 ± 0.413 | 53 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| random | 30 | 28.328 ± 11.030 | 0.000 ± 0.000 | 0 % | 0.97 | 7.8e-09 |
| pymoo_nsga2 | 30 | 2.104 ± 4.490 | 0.590 ± 0.416 | 58 % | 0.45 | 1 |
| pymoo_nsga3 | 30 | 4.262 ± 5.981 | 0.554 ± 0.461 | 55 % | 0.47 | 1 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.290 ± 0.270 | 0.584 ± 0.351 | 50 % | n/a | n/a |
| fcfs | 1 | 0.524 ± 0.000 | 0.232 ± 0.000 | 25 % | 0.83 | 5e-05 |
| priority | 1 | 0.640 ± 0.000 | 0.158 ± 0.000 | 25 % | 0.87 | 4.5e-06 |
| random | 30 | 1.116 ± 0.240 | 0.044 ± 0.133 | 2 % | 0.98 | 5.3e-09 |
| pymoo_nsga2 | 30 | 0.248 ± 0.264 | 0.643 ± 0.361 | 59 % | 0.43 | 1 |
| pymoo_nsga3 | 30 | 0.233 ± 0.287 | 0.680 ± 0.370 | 57 % | 0.41 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 459.167 ± 633.194 | 0.633 ± 0.490 | 63 % | n/a | n/a |
| fcfs | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.32 | 0.0069 |
| priority | 1 | 0.000 ± 0.000 | 1.000 ± 0.000 | 100 % | 0.32 | 0.0069 |
| random | 30 | 3136.034 ± 897.504 | 0.033 ± 0.183 | 3 % | 0.98 | 3e-09 |
| pymoo_nsga2 | 30 | 438.500 ± 646.268 | 0.667 ± 0.479 | 67 % | 0.49 | 1 |
| pymoo_nsga3 | 30 | 630.067 ± 808.734 | 0.567 ± 0.504 | 57 % | 0.55 | 1 |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.588 ± 0.622 | 0.539 ± 0.434 | 53 % | n/a | n/a |
| fcfs | 1 | 0.521 ± 0.000 | 0.421 ± 0.000 | 33 % | 0.58 | 1 |
| priority | 1 | 0.697 ± 0.000 | 0.253 ± 0.000 | 33 % | 0.65 | 0.6 |
| random | 30 | 2.274 ± 0.726 | 0.014 ± 0.077 | 1 % | 0.96 | 2.7e-08 |
| pymoo_nsga2 | 30 | 0.566 ± 0.581 | 0.541 ± 0.423 | 53 % | 0.48 | 1 |
| pymoo_nsga3 | 30 | 0.430 ± 0.497 | 0.634 ± 0.385 | 59 % | 0.44 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.998 ± 1.263 | 0.537 ± 0.472 | 53 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| random | 30 | 4.893 ± 1.813 | 0.017 ± 0.096 | 2 % | 0.96 | 1.9e-08 |
| pymoo_nsga2 | 30 | 0.640 ± 0.969 | 0.654 ± 0.437 | 65 % | 0.43 | 1 |
| pymoo_nsga3 | 30 | 0.500 ± 0.746 | 0.675 ± 0.376 | 67 % | 0.43 | 1 |
