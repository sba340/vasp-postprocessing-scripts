#!/usr/bin/env python3
"""Plot a band edge alignment diagram for one semiconductor from a CSV file.

Each row of the CSV is one calculation (for example one functional or one code).
The diagram shows the valence band maximum and conduction band minimum of each
row as two horizontal bars, labels the band gap, and optionally marks the water
redox levels. The vertical axis is energy relative to the vacuum level.

Input CSV format (lines that start with # are ignored):

    label,vb,cb,vacuum
    Method A,-6.20,-3.90,0.0
    Method B,-5.60,-3.70,0.0

    label   name written below the bars
    vb      valence band maximum in eV
    cb      conduction band minimum in eV
    vacuum  optional; the vacuum level in the same energy scale as vb and cb.
            It is subtracted from both edges, so that a calculation reported on
            its own energy scale is placed on the vacuum scale. Leave it out or
            use 0.0 when vb and cb are already relative to vacuum.

The band gap and the gap center are calculated from the edges, they are not
typed in. The default redox levels are H+/H2 at -4.44 eV and O2/H2O at -5.67 eV
relative to vacuum (pH 0); both can be changed or switched off.

Output:
    <outname>.pdf  (default: band_alignment.pdf)

Usage:
    python plot_band_edge_alignment_diagram.py band_edges.csv -title "My material"
    python plot_band_edge_alignment_diagram.py band_edges.csv -bgc "Method B" -noredox
"""
import argparse
import csv
import sys

import matplotlib.pyplot as plt

COLORS = ['#2E8B57', '0.5', '#1E90FF']  # background panels, cycled


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument('csvfile', help='CSV file with the band edges')
    parser.add_argument('-title', default='Band alignment', help='Plot title')
    parser.add_argument('-bgc', default=None, metavar='LABEL',
                        help='Label of the row whose gap center is drawn as a '
                             'dash-dotted line (default: the first row; use '
                             '"none" to omit it)')
    parser.add_argument('-h2level', type=float, default=-4.44,
                        help='H+/H2 level relative to vacuum in eV (default: -4.44)')
    parser.add_argument('-o2level', type=float, default=-5.67,
                        help='O2/H2O level relative to vacuum in eV (default: -5.67)')
    parser.add_argument('-noredox', action='store_true',
                        help='Do not draw the water redox levels')
    parser.add_argument('-ylim', nargs=2, type=float, metavar=('YMIN', 'YMAX'),
                        help='Energy axis limits in eV (default: chosen from the data)')
    parser.add_argument('-decimals', type=int, default=2,
                        help='Decimals shown for the band gap (default: 2)')
    parser.add_argument('-outname', default='band_alignment',
                        help='Output file name without extension')
    return parser.parse_args()


def read_edges(path):
    """Return a list of dicts with label, vb, cb (relative to vacuum)."""
    try:
        with open(path, newline='') as f:
            lines = [ln for ln in f if ln.strip() and not ln.lstrip().startswith('#')]
    except OSError as err:
        sys.exit("Cannot read %s: %s" % (path, err))

    reader = csv.DictReader(lines)
    fields = [name.strip().lower() for name in (reader.fieldnames or [])]
    for needed in ('label', 'vb', 'cb'):
        if needed not in fields:
            sys.exit("The CSV needs the columns label, vb and cb "
                     "(optional: vacuum). Found: %s" % ', '.join(fields))

    systems = []
    for row in reader:
        row = {k.strip().lower(): (v or '').strip() for k, v in row.items()}
        try:
            vacuum = float(row['vacuum']) if row.get('vacuum') else 0.0
            vb = float(row['vb']) - vacuum
            cb = float(row['cb']) - vacuum
        except ValueError:
            sys.exit("Non-numeric value in row '%s'." % row.get('label', '?'))
        if cb <= vb:
            sys.exit("Row '%s': the conduction band minimum must be above the "
                     "valence band maximum." % row['label'])
        systems.append({'label': row['label'], 'vb': vb, 'cb': cb})
    if not systems:
        sys.exit("No data rows found in %s." % path)
    return systems


def main():
    args = parse_args()
    systems = read_edges(args.csvfile)
    n = len(systems)

    labels = [s['label'] for s in systems]
    if args.bgc is None:
        bgc_system = systems[0]
    elif args.bgc.lower() == 'none':
        bgc_system = None
    elif args.bgc in labels:
        bgc_system = systems[labels.index(args.bgc)]
    else:
        sys.exit("-bgc label '%s' not found. Labels: %s" % (args.bgc, ', '.join(labels)))

    fig, ax = plt.subplots(figsize=(1.8 * n + 1.2, 4.8))

    for i, s in enumerate(systems):
        ax.axvspan(i, i + 1, facecolor=COLORS[i % len(COLORS)], alpha=0.3)
        ax.hlines([s['vb'], s['cb']], i + 0.3125, i + 0.6875, color='black')
        gap = s['cb'] - s['vb']
        center = s['vb'] + gap / 2.0
        ax.text(i + 0.5, center, 'BG = {:.{d}f} eV'.format(gap, d=args.decimals),
                fontsize=10, va='center', ha='center',
                bbox=dict(fc='white', ec='none', alpha=0.6, pad=1.5))
        ax.text(i + 0.5, 0.02, s['label'], fontsize=10, va='bottom', ha='center',
                transform=ax.get_xaxis_transform())

    levels = [(s['vb'], s['cb']) for s in systems]
    all_energies = [e for pair in levels for e in pair]
    if bgc_system is not None:
        bgc = (bgc_system['vb'] + bgc_system['cb']) / 2.0
        ax.axhline(bgc, linestyle='-.', color='black', lw=1)
        ax.text(n + 0.05, bgc, r'$E_{BGC}$', fontsize=10, va='center', ha='left')
    if not args.noredox:
        for level, name in ((args.h2level, r'$H^{+}/H_{2}$'),
                            (args.o2level, r'$O_{2}/H_{2}O$')):
            ax.axhline(level, linestyle='--', color='red')
            ax.text(n + 0.05, level, name, fontsize=10, va='center', ha='left')
            all_energies.append(level)

    if args.ylim:
        ymin, ymax = args.ylim
    else:
        ymin, ymax = min(all_energies) - 0.6, max(all_energies) + 0.6
    ax.axis([0, n, ymin, ymax])
    ax.set_xticks([])
    ax.set_ylabel('Energy relative to vacuum [eV]')
    ax.set_title(args.title, fontsize=12)

    plt.savefig(args.outname + '.pdf', format='pdf', bbox_inches='tight', pad_inches=0.09)
    plt.close(fig)


if __name__ == '__main__':
    main()

