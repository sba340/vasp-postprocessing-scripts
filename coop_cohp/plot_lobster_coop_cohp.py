#!/usr/bin/env python3
"""Plot COHP and COOP curves from LOBSTER output files.

Give one or more -cohp and/or -coop curves, each as a file name followed by a
legend label. COHP is plotted as -COHP, so that bonding states are positive.
With both kinds present, COOP is drawn above COHP in two panels.

Reading the files: header lines are skipped automatically. A data line is
recognized as a line of numbers with the most common number of columns in the
file. Column 0 is the energy and -column selects the curve (default 1). In a
LOBSTER COHPCAR or COOPCAR file for a non-spin-polarized calculation, column 1
is the average over the listed interactions, followed by its integrated values
in column 2, and then the values and integrated values of each interaction in
turn (columns 3 and 4 for the first interaction, 5 and 6 for the second, and
so on). Check the header of your file. Files that contain a single interaction
need no -column option.

Energies are taken as they are written in the file (LOBSTER normally writes
them relative to the Fermi level). With -integrate EMIN the script also
prints, for each COHP curve, the integral of -COHP from EMIN to 0 eV, found by
summing the values on the energy grid, which is assumed to be uniform.

Output:
    <out>.pdf  (and <out>.png with -png)

Usage:
    python plot_lobster_coop_cohp.py -cohp COHPCAR_A.lobster "A-B (1)" \\
        -cohp COHPCAR_B.lobster "A-B (2)" -elim -10 5 -out cohp
    python plot_lobster_coop_cohp.py -coop COOPCAR_A.lobster "A-B" \\
        -cohp COHPCAR_A.lobster "A-B" -out coop_cohp
    python plot_lobster_coop_cohp.py -cohp COHPCAR.lobster "A-B" -horizontal -fill
"""
import argparse
import os
import sys
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument('-cohp', nargs=2, action='append', default=[],
                        metavar=('FILE', 'LABEL'),
                        help='COHP file and legend label (repeatable)')
    parser.add_argument('-coop', nargs=2, action='append', default=[],
                        metavar=('FILE', 'LABEL'),
                        help='COOP file and legend label (repeatable)')
    parser.add_argument('-column', type=int, default=1,
                        help='Column of the curve in the file, 0 is the energy '
                             '(default: 1)')
    parser.add_argument('-elim', nargs=2, type=float, default=[-10.0, 5.0],
                        metavar=('EMIN', 'EMAX'),
                        help='Energy window in eV (default: -10 5)')
    parser.add_argument('-xlim', nargs=2, type=float, metavar=('MIN', 'MAX'),
                        help='Limits of the COHP/COOP axis (default: from the data)')
    parser.add_argument('-horizontal', action='store_true',
                        help='Put the energy on the horizontal axis')
    parser.add_argument('-fill', action='store_true',
                        help='Shade the area under each curve')
    parser.add_argument('-integrate', type=float, metavar='EMIN',
                        help='Print the integral of -COHP from EMIN to 0 eV')
    parser.add_argument('-energylabel', default='Energy (eV)',
                        help='Label of the energy axis (default: Energy (eV))')
    parser.add_argument('-out', default='coop_cohp',
                        help='Output file name without extension')
    parser.add_argument('-png', action='store_true', help='Also save a PNG')
    parser.add_argument('-dpi', type=int, default=300,
                        help='Resolution of the PNG (default: 300)')
    args = parser.parse_args()
    if not args.cohp and not args.coop:
        parser.error("give at least one -cohp or -coop curve")
    return args


def read_curve(path, column):
    """Return (energy, values) from a LOBSTER-style text file."""
    if not os.path.isfile(path):
        sys.exit("%s not found." % path)
    rows = []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts or line.lstrip().startswith('#'):
                continue
            try:
                rows.append([float(x) for x in parts])
            except ValueError:
                continue  # text header line
    if not rows:
        sys.exit("No numeric data found in %s." % path)
    ncols = Counter(len(r) for r in rows).most_common(1)[0][0]
    data = np.array([r for r in rows if len(r) == ncols])
    if column >= ncols:
        sys.exit("%s has %d columns; -column %d does not exist." % (path, ncols, column))
    return data[:, 0], data[:, column]


def padded_limits(arrays, pad=0.08):
    lo = min(0.0, min(a.min() for a in arrays))
    hi = max(0.0, max(a.max() for a in arrays))
    span = (hi - lo) or 1.0
    return lo - pad * span, hi + pad * span


def draw_panel(ax, curves, ylabel, args):
    emin, emax = args.elim
    windowed = []
    for energy, values, label in curves:
        if args.horizontal:
            (line,) = ax.plot(energy, values, lw=1.5, label=label)
            if args.fill:
                ax.fill_between(energy, values, 0, color=line.get_color(), alpha=0.4)
        else:
            (line,) = ax.plot(values, energy, lw=1.5, label=label)
            if args.fill:
                ax.fill_betweenx(energy, values, 0, color=line.get_color(), alpha=0.4)
        windowed.append(values[(energy >= emin) & (energy <= emax)])

    if args.xlim:
        vmin, vmax = args.xlim
    else:
        vmin, vmax = padded_limits([w for w in windowed if w.size])

    if args.horizontal:
        ax.axhline(0, ls='--', lw=0.5, color='gray')
        ax.axvline(0, ls='-.', lw=0.5, color='k')
        ax.set_xlim(emin, emax)
        ax.set_ylim(vmin, vmax)
        ax.set_xlabel(args.energylabel)
        ax.set_ylabel(ylabel)
    else:
        ax.axhline(0, ls='-.', lw=0.5, color='k')
        ax.axvline(0, ls='--', lw=0.5, color='gray')
        ax.set_ylim(emin, emax)
        ax.set_xlim(vmin, vmax)
        ax.set_xlabel(ylabel)
        ax.set_ylabel(args.energylabel)
    ax.tick_params(direction='in')
    ax.legend(frameon=False, fontsize=8)


def main():
    args = parse_args()

    coop = []
    for path, label in args.coop:
        energy, values = read_curve(path, args.column)
        coop.append((energy, values, label))
    cohp = []
    for path, label in args.cohp:
        energy, values = read_curve(path, args.column)
        cohp.append((energy, -values, label))
        if args.integrate is not None:
            mask = (energy > args.integrate) & (energy <= 0)
            step = energy[1] - energy[0]
            print("integral of -COHP from %.2f to 0 eV for %s = %.4f"
                  % (args.integrate, label, np.sum(-values[mask]) * step))

    panels = [(c, 'COOP') for c in (coop,) if c] + [(c, '-COHP') for c in (cohp,) if c]
    plt.rc('font', size=8)
    plt.rcParams['axes.linewidth'] = 0.75
    if args.horizontal:
        fig, axes = plt.subplots(len(panels), 1, figsize=(3.4, 2.4 * len(panels)),
                                 squeeze=False)
    else:
        fig, axes = plt.subplots(len(panels), 1, figsize=(3.4, 3.4 * len(panels)),
                                 squeeze=False)
    for ax, (curves, ylabel) in zip(axes[:, 0], panels):
        draw_panel(ax, curves, ylabel, args)

    fig.tight_layout()
    plt.savefig(args.out + '.pdf', bbox_inches='tight', pad_inches=0.02)
    if args.png:
        plt.savefig(args.out + '.png', bbox_inches='tight', pad_inches=0.02, dpi=args.dpi)
    plt.close(fig)


if __name__ == '__main__':
    main()

