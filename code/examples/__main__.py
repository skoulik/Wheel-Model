"""Run every worked example, or check every case.

    python -m examples --list        what exists, and what it backs
    python -m examples --check       every case, against the article
    python -m examples --run         every example's CLI output at defaults
    python -m examples --figures     write the article's figures to figures/
    python -m examples --figures-check   fail if a committed figure is stale
    python -m examples --appendix    write sections/99-reproduction.md, LF
    python -m examples --appendix-check  fail if the committed appendix is stale
    python -m examples --claims      fail if a signed claim has been reworded
    python -m examples --sign CITING TARGET   sign one claim, after reading both

From `code/`, or anywhere with `code/` on the path.  `verify_examples.py`
calls the same machinery; this is the shortcut for working on one module.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from examples import _harness as H                            # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--coverage", action="store_true",
                    help="every {#eq:} in sections/ has a script, and vice versa")
    ap.add_argument("--references", action="store_true",
                    help="every #ref: cited in sections/ is a bibliography entry")
    ap.add_argument("--registers", action="store_true",
                    help="section 00's anchor registers match what sections declare")
    ap.add_argument("--derivations", action="store_true",
                    help="every #drv: linked in sections/ is a derivations entry")
    ap.add_argument("--appendix", action="store_true",
                    help="write the reproduction appendix, sections/99-reproduction.md, "
                         "with LF endings")
    ap.add_argument("--appendix-check", action="store_true",
                    help="fail if the committed appendix differs from a fresh one")
    ap.add_argument("--figures", action="store_true",
                    help="write the article's figures to figures/ (needs matplotlib)")
    ap.add_argument("--figures-check", action="store_true",
                    help="every {#fig:} has a script and a file, and every "
                         "committed figure matches a fresh draw")
    ap.add_argument("--claims", action="store_true",
                    help="fail if a signed claim, or what it rests on, has been "
                         "reworded since it was signed")
    ap.add_argument("--sign", nargs=2, metavar=("CITING", "TARGET"),
                    help="sign one claim: CITING (a section file, or a para: "
                         "anchor) rests on TARGET (an anchor)")
    ap.add_argument("--unsign", nargs=2, metavar=("CITING", "TARGET"),
                    help="drop one claim's signature")
    ap.add_argument("--only", default=None,
                    help="restrict to modules whose name contains this")
    ap.add_argument("--quiet", action="store_true", help="failures only")
    args = ap.parse_args()

    # Claims concern the prose alone, so they need no example modules.
    if args.claims or args.sign or args.unsign:
        from examples import _claims
        if args.sign:
            _claims.sign(*args.sign)
        if args.unsign:
            _claims.unsign(*args.unsign)
        gaps = _claims.check() if args.claims else []
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if not (args.list or args.check or args.run or args.coverage
            or args.references or args.registers or args.derivations
            or args.appendix or args.appendix_check or args.figures
            or args.figures_check):
        args.check = True

    mods = H.discover()
    if args.only:
        mods = [m for m in mods if args.only in m.__name__]
    if not mods:
        print("no example modules found")
        return 1

    if args.list:
        width = max(len(m.__name__.rsplit(".", 1)[-1]) for m in mods)
        for m in mods:
            name = m.__name__.rsplit(".", 1)[-1]
            print(f"  {name:<{width}}  {m.SECTION:<16} {', '.join(m.EQ)}")
        print(f"\n{len(mods)} modules, "
              f"{sum(len(m.EQ) for m in mods)} formulas, "
              f"{sum(len(m.CASES) for m in mods)} cases")

    if args.run:
        ctx = H.solve_all(H.collect_needs(mods))
        for m in mods:
            print(f"\n{m.TITLE}")
            print(H.render(m, m.compute(**H.params_from(m, ""), ctx=ctx)))

    if args.appendix:
        from examples import _report
        # Written here rather than printed for a redirect: PowerShell's `>` writes
        # CRLF whatever Python sends, and every file in the repository is LF.
        print(f"  wrote {_report.write_appendix(mods)}")

    if args.appendix_check:
        from examples import _report
        gaps = _report.appendix_drift(mods)
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.figures:
        import figures
        # --only narrows what is drawn; the directory is shared, so nothing
        # else in it is touched.
        ctx = H.solve_all(H.collect_needs(mods))
        for path in H.draw_figures(mods, figures.FIGURES_DIR, ctx):
            print(f"  wrote {os.path.relpath(path)}")

    if args.figures_check:
        from examples import _report
        gaps = _report.figures(mods)
        drift = _report.figure_drift(mods)
        gaps += drift or []
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.coverage:
        from examples import _report
        gaps = _report.coverage(mods)
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.references:
        from examples import _report
        gaps = _report.references()
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.registers:
        from examples import _report
        gaps = _report.registers()
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.derivations:
        from examples import _report
        gaps = _report.derivations()
        for g in gaps:
            print(f"  {g}")
        return 1 if gaps else 0

    if args.check:
        ctx = H.solve_all(H.collect_needs(mods))
        failures = H.report_cases(mods, ctx, quiet=args.quiet)
        print(f"\n{len(failures)} failure(s)" if failures else "\nall cases pass")
        for f in failures:
            print(f"  {f}")
        return 1 if failures else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
