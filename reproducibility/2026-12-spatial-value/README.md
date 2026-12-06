# Synthetic spatial-value counterexample (extended technical appendix S16)

This source-defined example illustrates why the value of adding spatial measurement channels need not change monotonically as a residual cap is tightened. It is deliberately not based on any measured thermal trajectory.

The two restricted atoms have (residual, age) pairs (1/2,1) and (0,4). The expanded set adds (1,0) and (0,2). With a common guard already satisfied, allow convex combinations and impose the residual cap rho in [0,1]. The restricted minimum is 1 for rho >= 1/2, and 4 - 6 rho otherwise. The expanded minimum is 2 - 2 rho. The difference is zero at 1/2, rises to 2 at zero, and equals 1 at one.

The exact-rational script enumerates feasible simplex vertices independently of the formulas and tests 101 caps. The finite grid corroborates the formulas; the piecewise linear hull calculation, not the grid, establishes the continuum result. No claims of industrial sensor performance or actual actuator control are made.

Run: `python verify_spatial_value.py`. To obtain the exact table: `python verify_spatial_value.py --csv`.

This public educational companion contains no raw data, private manuscript, or third-party source assets. Public inspectability does not grant a new software license.

[Main repository](../../README.md) | [Interactive first-event example](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/)
