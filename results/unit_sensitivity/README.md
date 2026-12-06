# Length-unit sensitivity on the recorded robot trajectory

Trials: 100; seed: 42. All position errors below are in mm.

The physical measurements and noise are identical across units. This tests the
unit used for calculations, not whether physical measurements become more precise.

- **solver**: estimate target poses once in mm, then rescale both robot and target
  translations before hand-eye calibration. This isolates the hand-eye solver.
- **pipeline**: also express target points in the selected unit and repeat PnP
  using the same image coordinates. Intrinsics and distortion remain fixed.

The reference is the saved synthetic camera/mount, not independently surveyed
laboratory truth. Float64 board/feature coordinates are used throughout; this
is a new paired experiment, not a byte-for-byte reproduction of older trials.

Unit sensitivity may reflect changed rotation/translation weighting as well as
floating-point effects. It is not by itself proof of improved numerical stability.

The last column selects the lowest mean translation error among units with the
fewest failures. Differences within 1e-6 mm + 1e-6 relative are treated as ties.
This is a position-based comparison; also inspect rotation errors, P95, maximum
and failure counts in summary.csv before choosing a unit for an application.
Errors above 100 mm are counted separately without clipping;
that threshold is descriptive, not an engineering acceptance limit.

## solver: 8 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 5.45921e-06 / 0 | 5.45921e-06 / 0 | 5.45921e-06 / 0 | mm, cm, m |
| Park | 5.53946e-06 / 0 | 5.53946e-06 / 0 | 5.53946e-06 / 0 | mm, cm, m |
| Horaud | 5.55018e-06 / 0 | 5.55018e-06 / 0 | 5.55018e-06 / 0 | mm, cm, m |
| Andreff | 1.56246e-05 / 0 | 1.55695e-05 / 0 | 9.78723e-06 / 0 | m |
| Daniilidis | 3.68651e-06 / 0 | 3.68534e-06 / 0 | 4.40474e-06 / 0 | mm, cm, m |

## solver: 12 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 3.78478e-06 / 0 | 3.78478e-06 / 0 | 3.78478e-06 / 0 | mm, cm, m |
| Park | 3.60799e-06 / 0 | 3.60799e-06 / 0 | 3.60799e-06 / 0 | mm, cm, m |
| Horaud | 3.61146e-06 / 0 | 3.61146e-06 / 0 | 3.61146e-06 / 0 | mm, cm, m |
| Andreff | 1.16788e-05 / 0 | 1.16541e-05 / 0 | 7.59019e-06 / 0 | m |
| Daniilidis | 2.82158e-06 / 0 | 2.82117e-06 / 0 | 3.79206e-06 / 0 | mm, cm, m |

## solver: 16 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 2.56666e-06 / 0 | 2.56666e-06 / 0 | 2.56666e-06 / 0 | mm, cm, m |
| Park | 2.28147e-06 / 0 | 2.28147e-06 / 0 | 2.28147e-06 / 0 | mm, cm, m |
| Horaud | 2.27426e-06 / 0 | 2.27426e-06 / 0 | 2.27426e-06 / 0 | mm, cm, m |
| Andreff | 8.36885e-06 / 0 | 8.35154e-06 / 0 | 5.22733e-06 / 0 | m |
| Daniilidis | 2.16559e-06 / 0 | 2.1661e-06 / 0 | 3.2774e-06 / 0 | mm, cm |

## solver: 20 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.86947e-06 / 0 | 1.86947e-06 / 0 | 1.86947e-06 / 0 | mm, cm, m |
| Park | 1.52222e-06 / 0 | 1.52222e-06 / 0 | 1.52222e-06 / 0 | mm, cm, m |
| Horaud | 1.50178e-06 / 0 | 1.50178e-06 / 0 | 1.50178e-06 / 0 | mm, cm, m |
| Andreff | 6.97794e-06 / 0 | 6.96284e-06 / 0 | 4.37236e-06 / 0 | m |
| Daniilidis | 1.82642e-06 / 0 | 1.82753e-06 / 0 | 2.96354e-06 / 0 | mm, cm |

## pipeline: 8 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 5.45921e-06 / 0 | 5.75675e-06 / 0 | 1.7815e-06 / 0 | m |
| Park | 5.53946e-06 / 0 | 5.88204e-06 / 0 | 1.97363e-06 / 0 | m |
| Horaud | 5.55018e-06 / 0 | 5.89553e-06 / 0 | 1.97486e-06 / 0 | m |
| Andreff | 1.56246e-05 / 0 | 1.63117e-05 / 0 | 2.79637e-06 / 0 | m |
| Daniilidis | 3.68651e-06 / 0 | 3.77638e-06 / 0 | 1.65492e-06 / 0 | m |

## pipeline: 12 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 3.78478e-06 / 0 | 4.09374e-06 / 0 | 1.21198e-06 / 0 | m |
| Park | 3.60799e-06 / 0 | 3.88782e-06 / 0 | 1.42796e-06 / 0 | m |
| Horaud | 3.61146e-06 / 0 | 3.89714e-06 / 0 | 1.42871e-06 / 0 | m |
| Andreff | 1.16788e-05 / 0 | 1.20263e-05 / 0 | 2.09503e-06 / 0 | m |
| Daniilidis | 2.82158e-06 / 0 | 2.85208e-06 / 0 | 1.30805e-06 / 0 | m |

## pipeline: 16 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 2.56666e-06 / 0 | 2.99342e-06 / 0 | 9.15757e-07 / 0 | m |
| Park | 2.28147e-06 / 0 | 2.64091e-06 / 0 | 1.10882e-06 / 0 | m |
| Horaud | 2.27426e-06 / 0 | 2.64159e-06 / 0 | 1.1091e-06 / 0 | m |
| Andreff | 8.36885e-06 / 0 | 8.47021e-06 / 0 | 1.71298e-06 / 0 | m |
| Daniilidis | 2.16559e-06 / 0 | 2.08254e-06 / 0 | 1.05435e-06 / 0 | m |

## pipeline: 20 poses, exact noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.86947e-06 / 0 | 2.32036e-06 / 0 | 7.47734e-07 / 0 | m |
| Park | 1.52222e-06 / 0 | 1.87427e-06 / 0 | 9.55272e-07 / 0 | mm, cm, m |
| Horaud | 1.50178e-06 / 0 | 1.86247e-06 / 0 | 9.54982e-07 / 0 | mm, cm, m |
| Andreff | 6.97794e-06 / 0 | 6.83051e-06 / 0 | 1.57007e-06 / 0 | m |
| Daniilidis | 1.82642e-06 / 0 | 1.61622e-06 / 0 | 1.0003e-06 / 0 | mm, cm, m |

## solver: 8 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 2.30175 / 0 | 2.30175 / 0 | 2.30175 / 0 | mm, cm, m |
| Park | 2.30197 / 0 | 2.30197 / 0 | 2.30197 / 0 | mm, cm, m |
| Horaud | 2.30221 / 0 | 2.30221 / 0 | 2.30221 / 0 | mm, cm, m |
| Andreff | 3.62126 / 0 | 3.61024 / 0 | 3.044 / 0 | m |
| Daniilidis | 2.05202 / 0 | 2.05151 / 0 | 2.17088 / 0 | cm |

## solver: 12 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.70336 / 0 | 1.70336 / 0 | 1.70336 / 0 | mm, cm, m |
| Park | 1.6906 / 0 | 1.6906 / 0 | 1.6906 / 0 | mm, cm, m |
| Horaud | 1.69189 / 0 | 1.69189 / 0 | 1.69189 / 0 | mm, cm, m |
| Andreff | 2.83324 / 0 | 2.82758 / 0 | 2.19899 / 0 | m |
| Daniilidis | 1.5236 / 0 | 1.52323 / 0 | 1.5638 / 0 | cm |

## solver: 16 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.39582 / 0 | 1.39582 / 0 | 1.39582 / 0 | mm, cm, m |
| Park | 1.37887 / 0 | 1.37887 / 0 | 1.37887 / 0 | mm, cm, m |
| Horaud | 1.38081 / 0 | 1.38081 / 0 | 1.38081 / 0 | mm, cm, m |
| Andreff | 2.2671 / 0 | 2.26324 / 0 | 1.84599 / 0 | m |
| Daniilidis | 1.25714 / 0 | 1.25689 / 0 | 1.29693 / 0 | cm |

## solver: 20 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.17118 / 0 | 1.17118 / 0 | 1.17118 / 0 | mm, cm, m |
| Park | 1.16443 / 0 | 1.16443 / 0 | 1.16443 / 0 | mm, cm, m |
| Horaud | 1.16539 / 0 | 1.16539 / 0 | 1.16539 / 0 | mm, cm, m |
| Andreff | 1.91705 / 0 | 1.91464 / 0 | 1.63756 / 0 | m |
| Daniilidis | 1.06435 / 0 | 1.06419 / 0 | 1.11214 / 0 | cm |

## pipeline: 8 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 2.30175 / 0 | 2.30175 / 0 | 2.30175 / 0 | mm, cm, m |
| Park | 2.30197 / 0 | 2.30197 / 0 | 2.30197 / 0 | mm, cm, m |
| Horaud | 2.30221 / 0 | 2.30221 / 0 | 2.30221 / 0 | mm, cm, m |
| Andreff | 3.62126 / 0 | 3.61024 / 0 | 3.044 / 0 | m |
| Daniilidis | 2.05202 / 0 | 2.05151 / 0 | 2.17088 / 0 | cm |

## pipeline: 12 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.70336 / 0 | 1.70336 / 0 | 1.70336 / 0 | mm, cm, m |
| Park | 1.6906 / 0 | 1.6906 / 0 | 1.6906 / 0 | mm, cm, m |
| Horaud | 1.69189 / 0 | 1.69189 / 0 | 1.69189 / 0 | mm, cm, m |
| Andreff | 2.83324 / 0 | 2.82758 / 0 | 2.19899 / 0 | m |
| Daniilidis | 1.5236 / 0 | 1.52323 / 0 | 1.5638 / 0 | cm |

## pipeline: 16 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.39582 / 0 | 1.39582 / 0 | 1.39582 / 0 | mm, cm, m |
| Park | 1.37887 / 0 | 1.37887 / 0 | 1.37887 / 0 | mm, cm, m |
| Horaud | 1.38081 / 0 | 1.38081 / 0 | 1.38081 / 0 | mm, cm, m |
| Andreff | 2.2671 / 0 | 2.26325 / 0 | 1.84599 / 0 | m |
| Daniilidis | 1.25714 / 0 | 1.25689 / 0 | 1.29693 / 0 | cm |

## pipeline: 20 poses, low noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 1.17118 / 0 | 1.17118 / 0 | 1.17118 / 0 | mm, cm, m |
| Park | 1.16443 / 0 | 1.16443 / 0 | 1.16443 / 0 | mm, cm, m |
| Horaud | 1.16539 / 0 | 1.16539 / 0 | 1.16539 / 0 | mm, cm, m |
| Andreff | 1.91705 / 0 | 1.91464 / 0 | 1.63756 / 0 | m |
| Daniilidis | 1.06435 / 0 | 1.06419 / 0 | 1.11214 / 0 | cm |

## solver: 8 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 12.1483 / 0 | 12.1483 / 0 | 12.1483 / 0 | mm, cm, m |
| Park | 10.8814 / 0 | 10.8814 / 0 | 10.8814 / 0 | mm, cm, m |
| Horaud | 10.8821 / 0 | 10.8821 / 0 | 10.8821 / 0 | mm, cm, m |
| Andreff | 17.1591 / 0 | 17.1073 / 0 | 27.6951 / 0 | cm |
| Daniilidis | 865.624 / 0 | 869.22 / 0 | 10.0719 / 0 | m |

## solver: 12 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 9.65475 / 0 | 9.65475 / 0 | 9.65475 / 0 | mm, cm, m |
| Park | 7.99705 / 0 | 7.99705 / 0 | 7.99705 / 0 | mm, cm, m |
| Horaud | 8.00233 / 0 | 8.00233 / 0 | 8.00233 / 0 | mm, cm, m |
| Andreff | 13.1645 / 0 | 13.1398 / 0 | 23.1394 / 0 | cm |
| Daniilidis | 743.856 / 0 | 745.402 / 0 | 7.26321 / 0 | m |

## solver: 16 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 8.49336 / 0 | 8.49336 / 0 | 8.49336 / 0 | mm, cm, m |
| Park | 6.55944 / 0 | 6.55944 / 0 | 6.55944 / 0 | mm, cm, m |
| Horaud | 6.56795 / 0 | 6.56795 / 0 | 6.56795 / 0 | mm, cm, m |
| Andreff | 10.5227 / 0 | 10.5055 / 0 | 22.1834 / 0 | cm |
| Daniilidis | 375.045 / 0 | 375.978 / 0 | 7205.03 / 0 | mm |

## solver: 20 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 7.57139 / 0 | 7.57139 / 0 | 7.57139 / 0 | mm, cm, m |
| Park | 5.56604 / 0 | 5.56604 / 0 | 5.56604 / 0 | mm, cm, m |
| Horaud | 5.57004 / 0 | 5.57004 / 0 | 5.57004 / 0 | mm, cm, m |
| Andreff | 9.02115 / 0 | 9.01098 / 0 | 21.3568 / 0 | cm |
| Daniilidis | 3436.54 / 0 | 3444.38 / 0 | 5.15142 / 0 | m |

## pipeline: 8 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 12.1483 / 0 | 12.1483 / 0 | 12.1483 / 0 | mm, cm, m |
| Park | 10.8814 / 0 | 10.8814 / 0 | 10.8814 / 0 | mm, cm, m |
| Horaud | 10.8821 / 0 | 10.8821 / 0 | 10.8821 / 0 | mm, cm, m |
| Andreff | 17.1591 / 0 | 17.1073 / 0 | 27.695 / 0 | cm |
| Daniilidis | 865.624 / 0 | 869.22 / 0 | 10.0719 / 0 | m |

## pipeline: 12 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 9.65475 / 0 | 9.65475 / 0 | 9.65475 / 0 | mm, cm, m |
| Park | 7.99705 / 0 | 7.99705 / 0 | 7.99704 / 0 | mm, cm, m |
| Horaud | 8.00233 / 0 | 8.00233 / 0 | 8.00233 / 0 | mm, cm, m |
| Andreff | 13.1645 / 0 | 13.1398 / 0 | 23.1394 / 0 | cm |
| Daniilidis | 743.856 / 0 | 745.402 / 0 | 7.26321 / 0 | m |

## pipeline: 16 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 8.49336 / 0 | 8.49336 / 0 | 8.49337 / 0 | mm, cm, m |
| Park | 6.55944 / 0 | 6.55944 / 0 | 6.55944 / 0 | mm, cm, m |
| Horaud | 6.56795 / 0 | 6.56795 / 0 | 6.56796 / 0 | mm, cm, m |
| Andreff | 10.5227 / 0 | 10.5055 / 0 | 22.1834 / 0 | cm |
| Daniilidis | 375.045 / 0 | 375.978 / 0 | 7205.03 / 0 | mm |

## pipeline: 20 poses, high noise

| Method | mm: mean / failures | cm: mean / failures | m: mean / failures | Lowest mean (fewest failures) |
| --- | ---: | ---: | ---: | --- |
| Tsai | 7.57139 / 0 | 7.57139 / 0 | 7.57139 / 0 | mm, cm, m |
| Park | 5.56604 / 0 | 5.56604 / 0 | 5.56604 / 0 | mm, cm, m |
| Horaud | 5.57004 / 0 | 5.57005 / 0 | 5.57005 / 0 | mm, cm, m |
| Andreff | 9.02115 / 0 | 9.01096 / 0 | 21.3568 / 0 | cm |
| Daniilidis | 3436.54 / 0 | 3444.38 / 0 | 5.15142 / 0 | m |

## Reading the saved files

This archived run retains the complete raw CSV as trials.csv.gz. The script writes uncompressed trials.csv when run locally.

- [trials.csv.gz](trials.csv.gz): every attempt, errors in mm/degrees, status, and paired differences from mm.
- [summary.csv](summary.csv): means, medians, P95, maxima, failures, large errors and paired comparisons.
- [metadata.json](metadata.json): runtime versions, settings and input/source hashes.
A failure has blank errors and remains in the failure count. Summary error statistics
use successful estimates only. Paired comparisons require success in both units.
