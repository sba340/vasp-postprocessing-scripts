# VASP Post-processing Scripts

Python scripts for analyzing and plotting output from VASP density functional
theory calculations: band gaps, band structures, density of states, bonding
analysis, and phonons.

## Requirements

Python 3.8 or later. Individual scripts list their own dependencies (numpy and matplotlib for most; PyProcar 4.x or 5.x for the PyProcar scripts).

## Scripts

| Script | Folder | Description |
|---|---|---|
| estimate_bandgap_from_doscar.py | band_structure | Estimates band gaps from DOSCAR |
| plot_band_structure_from_eigenval.py | band_structure | Plots a band structure from EIGENVAL, KPOINTS and OUTCAR (non-spin-polarized) |
| quick_band_plot_and_gap_from_eigenval.py | band_structure | Quick band plot by k-point index with band edge and gap summary from EIGENVAL and OUTCAR (non-spin-polarized) |
| plot_total_dos_from_doscar.py | band_structure | Plots the total density of states from DOSCAR, spin-polarized or not |
| plot_band_structure_with_dos.py | band_structure | Plots a band structure next to the total DOS from EIGENVAL, KPOINTS, OUTCAR and DOSCAR, spin-polarized or not |
| plot_projected_bands_with_pyprocar.py | band_structure | Command-line wrapper for PyProcar (4.x or 5.x): plain and atom-projected band structures from PROCAR |
| compare_two_band_structures_with_pyprocar.py | band_structure | Command-line wrapper that overlays two PROCAR band structures with PyProcar (needs release 5.1.0 or older) |
| prepare_procar_with_pyprocar.py | band_structure | Command-line wrapper to repair or filter (bands, k-points, spin, atoms) a PROCAR file with PyProcar |
| plot_band_edge_alignment_diagram.py | band_alignment | Band edge alignment diagram from a CSV of valence and conduction band edges, with water redox levels |
| example_band_edges.csv | band_alignment | Illustrative input file for the band alignment script (hypothetical values) |
| plot_lobster_coop_cohp.py | coop_cohp | Plots COHP and COOP curves from LOBSTER output files, with optional integration below the Fermi level |

Input files are not included. Each script reads standard VASP output from the
current working directory.

## Further reading

- PyProcar documentation and source: https://github.com/romerogroup/pyprocar
