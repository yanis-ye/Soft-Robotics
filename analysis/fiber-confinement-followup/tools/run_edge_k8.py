"""Run the archived run_edge.py unchanged, except that its argparse guard on
--normal-stiffness-factor also accepts 8.0 (R8 needs 8x stiffness; the
archived guard lists 0.5, 1, 2, 4). The factor is applied by run_edge.py's own
code path (base stiffness x factor). The scheduler checks that the case.json it
writes equals the registered common.json field for field.
"""
import argparse
import runpy
import sys

RUN_EDGE = r"E:\科学研究\outputs\fiber-continuous-contact_2026-12-08\run_edge.py"
_add = argparse.ArgumentParser.add_argument


def add_argument(self, *names, **kwargs):
    if names and names[0] == "--normal-stiffness-factor":
        kwargs["choices"] = [0.5, 1.0, 2.0, 4.0, 8.0]
    return _add(self, *names, **kwargs)


argparse.ArgumentParser.add_argument = add_argument
sys.argv[0] = RUN_EDGE
runpy.run_path(RUN_EDGE, run_name="__main__")
