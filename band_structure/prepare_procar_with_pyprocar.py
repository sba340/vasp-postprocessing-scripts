#!/usr/bin/env python3
"""Repair or filter a VASP PROCAR file with PyProcar before plotting.

This script is a command-line wrapper around pyprocar.repair and
pyprocar.filter, which exist in the 4.x and 5.x releases of PyProcar.

Sub-commands:
    repair   Fix PROCAR files in which a number and a minus sign run together
             (for example 0.000000-0.5000000), which VASP can write.
    filter   Write a smaller PROCAR that keeps only part of the data. Use
             exactly one of -bands, -kpoints, -spin or -atoms per run.
             To combine filters, run the script again on the output file.

Typical uses:
    * keep only the bands close to the Fermi level, so that large PROCAR files
      from supercell calculations load faster
    * keep a range of k-points, for example to drop the weighted k-points that
      precede the band path in a hybrid-functional calculation
    * keep one spin channel, or only selected atoms

The numbers for bands, k-points and atoms follow the indexing of the installed
PyProcar version, so check its documentation for whether counting starts at
0 or 1 and whether a range includes its end points.

Usage:
    python prepare_procar_with_pyprocar.py repair PROCAR PROCAR-repaired
    python prepare_procar_with_pyprocar.py filter PROCAR PROCAR-bands -bands 50 70
    python prepare_procar_with_pyprocar.py filter PROCAR PROCAR-k -kpoints 10 13
    python prepare_procar_with_pyprocar.py filter PROCAR PROCAR-up -spin 0
    python prepare_procar_with_pyprocar.py filter PROCAR PROCAR-atoms -atoms 0 1 -atoms 2
"""
import argparse
import os
import sys


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest='command', required=True)

    repair = sub.add_parser('repair', help='Repair the formatting of a PROCAR file')
    repair.add_argument('infile', help='PROCAR file to repair')
    repair.add_argument('outfile', help='Name of the repaired file')

    filt = sub.add_parser('filter', help='Write a PROCAR with a subset of the data')
    filt.add_argument('infile', help='Input PROCAR file')
    filt.add_argument('outfile', help='Name of the filtered file')
    group = filt.add_mutually_exclusive_group(required=True)
    group.add_argument('-bands', nargs=2, type=int, metavar=('BMIN', 'BMAX'),
                       help='Keep the bands from BMIN to BMAX')
    group.add_argument('-kpoints', nargs=2, type=int, metavar=('KMIN', 'KMAX'),
                       help='Keep the k-points from KMIN to KMAX')
    group.add_argument('-spin', nargs='+', type=int,
                       help='Keep the listed spin components')
    group.add_argument('-atoms', nargs='+', type=int, action='append',
                       help='Atom indices of one group; repeat the option '
                            'for several groups')
    return parser.parse_args()


def load_pyprocar():
    try:
        import pyprocar
    except ImportError:
        sys.exit("PyProcar is not installed. Install a 4.x or 5.x release, "
                 "for example: pip install pyprocar==5.6.6")
    for name in ('repair', 'filter'):
        if not hasattr(pyprocar, name):
            sys.exit("The installed PyProcar has no %s function." % name)
    return pyprocar


def main():
    args = parse_args()
    if not os.path.isfile(args.infile):
        sys.exit("%s not found." % args.infile)
    if os.path.abspath(args.infile) == os.path.abspath(args.outfile):
        sys.exit("The output file must differ from the input file.")
    pyprocar = load_pyprocar()

    if args.command == 'repair':
        pyprocar.repair(args.infile, args.outfile)
    else:
        pyprocar.filter(args.infile, args.outfile,
                        bands=args.bands, kpoints=args.kpoints,
                        spin=args.spin, atoms=args.atoms)


if __name__ == '__main__':
    main()

