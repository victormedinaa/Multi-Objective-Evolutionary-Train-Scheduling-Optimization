Reference: exact front. Budget 1000 evaluations, 30 runs per stochastic algorithm, 6 instances. Comparisons are against `nsga2` on IGD+ (two-sided rank-sum, or an exact sign test of its runs against the single value of a deterministic rule; Holm-corrected over all cells, alpha 0.05). A12 = P(algorithm IGD+ > nsga2 IGD+), for a rule the share of `nsga2` runs below its value, ties counted half; above 0.5 means `nsga2` is better. IGD+ and HV are computed on objectives normalised by the reference front's ideal and nadir points; an objective with no range on the front is dropped. IGD+ is pooled as a median, per-instance means follow. Single-point reference fronts (small_04) have no range to normalise by: they count in the found column only, not in IGD+, HV or the tests.

| Algorithm | IGD+ median [IQR] | HV ratio mean ± std | Reference points found | Runs that kept the planned order | Instances where `nsga2` is better / worse / no difference | Median A12 |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 0.333 [0.000, 1.169] | 0.552 ± 0.412 | 54.4 % | 85 / 180 | n/a | n/a |
| fcfs | 0.521 [0.500, 0.524] | 0.423 ± 0.119 | 48.6 % | 6 / 6 | 1 / 0 / 4 | 0.57 |
| priority | 0.640 [0.500, 0.690] | 0.346 ± 0.168 | 48.6 % | 3 / 6 | 1 / 0 / 4 | 0.65 |
| random | 2.969 [1.538, 5.929] | 0.018 ± 0.088 | 1.5 % | 2 / 180 | 5 / 0 / 0 | 0.97 |
| pymoo_nsga2 | 0.333 [0.000, 0.667] | 0.604 ± 0.400 | 59.9 % | 91 / 180 | 0 / 0 / 5 | 0.45 |
| pymoo_nsga3 | 0.187 [0.000, 0.666] | 0.638 ± 0.393 | 59.5 % | 97 / 180 | 0 / 0 / 5 | 0.43 |

### small_01

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.628 ± 0.726 | 0.561 ± 0.405 | 53 % | n/a | n/a |
| fcfs | 1 | 0.541 ± 0.000 | 0.413 ± 0.000 | 33 % | 0.53 | 1 |
| priority | 1 | 0.690 ± 0.000 | 0.271 ± 0.000 | 33 % | 0.73 | 0.29 |
| random | 30 | 3.089 ± 0.882 | 0.014 ± 0.075 | 1 % | 0.97 | 7e-09 |
| pymoo_nsga2 | 30 | 0.516 ± 0.551 | 0.592 ± 0.376 | 57 % | 0.48 | 1 |
| pymoo_nsga3 | 30 | 0.443 ± 0.539 | 0.648 ± 0.378 | 62 % | 0.43 | 1 |

### small_02

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 3.783 ± 6.426 | 0.541 ± 0.413 | 53 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.53 | 1 |
| random | 30 | 28.313 ± 11.022 | 0.000 ± 0.000 | 0 % | 0.97 | 6.7e-09 |
| pymoo_nsga2 | 30 | 2.104 ± 4.490 | 0.590 ± 0.416 | 58 % | 0.45 | 1 |
| pymoo_nsga3 | 30 | 4.262 ± 5.981 | 0.554 ± 0.461 | 55 % | 0.47 | 1 |

### small_03

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.290 ± 0.270 | 0.584 ± 0.351 | 50 % | n/a | n/a |
| fcfs | 1 | 0.524 ± 0.000 | 0.232 ± 0.000 | 25 % | 0.83 | 0.0062 |
| priority | 1 | 0.640 ± 0.000 | 0.158 ± 0.000 | 25 % | 0.87 | 0.0012 |
| random | 30 | 1.116 ± 0.240 | 0.044 ± 0.133 | 2 % | 0.98 | 4.5e-09 |
| pymoo_nsga2 | 30 | 0.248 ± 0.264 | 0.643 ± 0.361 | 59 % | 0.43 | 1 |
| pymoo_nsga3 | 30 | 0.233 ± 0.287 | 0.680 ± 0.370 | 57 % | 0.41 | 1 |

### small_04

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | n/a | n/a | 63 % | n/a | n/a |
| fcfs | 1 | n/a | n/a | 100 % | n/a | n/a |
| priority | 1 | n/a | n/a | 100 % | n/a | n/a |
| random | 30 | n/a | n/a | 3 % | n/a | n/a |
| pymoo_nsga2 | 30 | n/a | n/a | 67 % | n/a | n/a |
| pymoo_nsga3 | 30 | n/a | n/a | 57 % | n/a | n/a |

### small_05

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.588 ± 0.622 | 0.539 ± 0.434 | 53 % | n/a | n/a |
| fcfs | 1 | 0.521 ± 0.000 | 0.421 ± 0.000 | 33 % | 0.58 | 1 |
| priority | 1 | 0.697 ± 0.000 | 0.253 ± 0.000 | 33 % | 0.65 | 1 |
| random | 30 | 2.274 ± 0.726 | 0.014 ± 0.077 | 1 % | 0.96 | 2.3e-08 |
| pymoo_nsga2 | 30 | 0.566 ± 0.581 | 0.541 ± 0.423 | 53 % | 0.48 | 1 |
| pymoo_nsga3 | 30 | 0.430 ± 0.497 | 0.634 ± 0.385 | 59 % | 0.44 | 1 |

### small_06

| Algorithm | Runs | IGD+ | HV ratio | Found | A12 | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- |
| nsga2 | 30 | 0.933 ± 1.225 | 0.537 ± 0.472 | 53 % | n/a | n/a |
| fcfs | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.57 | 1 |
| priority | 1 | 0.500 ± 0.000 | 0.524 ± 0.000 | 50 % | 0.57 | 1 |
| random | 30 | 4.751 ± 1.748 | 0.017 ± 0.096 | 2 % | 0.96 | 1.5e-08 |
| pymoo_nsga2 | 30 | 0.588 ± 0.930 | 0.654 ± 0.437 | 65 % | 0.43 | 1 |
| pymoo_nsga3 | 30 | 0.470 ± 0.737 | 0.675 ± 0.376 | 67 % | 0.43 | 1 |
