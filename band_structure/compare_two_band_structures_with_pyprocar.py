#!/usr/bin/env python3
"""Overlay the band structures of two calculations with PyProcar.

This script is a command-line wrapper around pyprocar.bandscompare, which
plots two PROCAR band structures on the same axes.

Requirements and limits:
  * bandscompare exists only in older PyProcar releases (it is present in
    4.x and in 5.0 to 5.1.0, and absent from 5.1.9 onward). With a newer
    release the script stops with a message.
  * Both PROCAR files must contain the same k-points as the shared KPOINTS
    file. If the two calculations used different k-point meshes along the
    path, filter one PROCAR to the common k-points first.
  * Energies are plotted relative to each calculation's own Fermi level, read
    from its OUTCAR.

Required files (names are set with the options below):
    two PROCAR files, two OUTCAR files, and one line-mode KPOINTS file

Output:
    <outname>.pdf  (default: band_compare.pdf)

Usage:
    python compare_two_band_structures_with_pyprocar.py \\
        -procar1 PROCAR_A -outcar1 OUTCAR_A -label1 "System A" \\
        -procar2 PROCAR_B -outcar2 OUTCAR_B -label2 "System B" \\
        -kpoints KPOINTS -elimit -3 3
"""
import argparse
import os
import sys


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument('-procar1', required=True, help='PROCAR file of system 1')
    parser.add_argument('-procar2', required=True, help='PROCAR file of system 2')
    parser.add_argument('-outcar1', required=True, help='OUTCAR file of system 1')
    parser.add_argument('-outcar2', required=True, help='OUTCAR file of system 2')
    parser.add_argument('-kpoints', default='KPOINTS',
                        help='Shared line-mode KPOINTS file (default: KPOINTS)')
    parser.add_argument('-label1', default='System 1', help='Legend label of system 1')
    parser.add_argument('-label2', default='System 2', help='Legend label of system 2')
    parser.add_argument('-color1', default='r', help='Line color of system 1 (default: r)')
    parser.add_argument('-color2', default='b', help='Line color of system 2 (default: b)')
    parser.add_argument('-elimit', nargs=2, type=float, default=[-3.0, 3.0],
                        metavar=('EMIN', 'EMAX'),
                        help='Energy window relative to E_F (default: -3 3)')
    parser.add_argument('-title', default='Band structure comparison',
                        help='Plot title')
    parser.add_argument('-outname', default='band_compare',
                        help='Output file name without extension')
    return parser.parse_args()


def load_pyprocar():
    try:
        import pyprocar
    except ImportError:
        sys.exit("PyProcar is not installed. bandscompare needs an older "
                 "release, for example: pip install pyprocar==5.0.1")
    if not hasattr(pyprocar, 'bandscompare'):
        sys.exit("The installed PyProcar has no bandscompare function. It is "
                 "available in older releases (for example 5.0.1 or 5.1.0).")
    return pyprocar


def main():
    args = parse_args()
    for path in (args.procar1, args.procar2, args.outcar1, args.outcar2,
                 args.kpoints):
        if not os.path.isfile(path):
            sys.exit("%s not found." % path)
    pyprocar = load_pyprocar()

    pyprocar.bandscompare(args.procar1, args.procar2,
                          outcar=args.outcar1, outcar2=args.outcar2,
                          mode='plain',
                          elimit=args.elimit, kpointsfile=args.kpoints,
                          legend=args.label1, legend2=args.label2,
                          savefig=args.outname + '.pdf', title=args.title,
                          color=args.color1, color2=args.color2)


if __name__ == '__main__':
    main()

