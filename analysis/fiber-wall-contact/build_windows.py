"""Build the headless, instrumented P0 Swing solver with MinGW and reference LAPACK."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess


def build(source, work, mingw, eigen, lapack, jobs, reverse_polarity):
    # Keep source snapshots and object files outside the original checkout.
    work.mkdir(parents=True, exist_ok=False)
    src = work / "sim/Swing/src"
    shutil.copytree(source / "sim/Swing/src", src)
    shutil.copytree(source / "sim/common", work / "sim/common")
    shim = work / "lapack_shim.h"
    shutil.copyfile(source / "tools/legacy_build/lapack_shim.h", shim)
    patch = Path(__file__).with_name("swing-wall-diagnostics.patch").resolve()
    subprocess.run(["git", "apply", "--no-index", str(patch)], cwd=work, check=True)

    if reverse_polarity:
        polarity_patch = patch.with_name("reverse-tangential-polarity.patch")
        subprocess.run(["git", "apply", "--no-index", str(polarity_patch)], cwd=work, check=True)

    world = src / "world.cpp"
    body = world.read_text(encoding="utf-8")
    old = 'system("mkdir -p datafiles")'
    if body.count(old) != 2:
        raise ValueError("Expected two POSIX directory creation calls in P0 world.cpp")
    world.write_text(body.replace(old, 'system("if not exist datafiles mkdir datafiles")'),
                     encoding="utf-8")

    # Keep the upstream non-rendering stepping loop and exit status verbatim.
    main = (src / "main.cpp").read_text(encoding="utf-8")
    main = main[main.index("#include <iostream>"):]
    main = main[:main.index("static void Key")] + main[main.index("int main(int argc"):]
    start = main.index("if (render)")
    end = main.index("else", start)
    headless = work / "main-headless.cpp"
    headless.write_text(main[:start] + "if(render) return 98;\n" + main[end + 4:],
                        encoding="utf-8")

    env = dict(os.environ)
    env["PATH"] = str(mingw) + os.pathsep + env["PATH"]
    cxx = str(mingw / "g++.exe")
    fc = str(mingw / "gfortran.exe")

    def run(command):
        subprocess.run(command, cwd=work, env=env, check=True)

    fpflags = ["-O2", "-ffp-contract=off", "-fno-fast-math", "-msse2", "-mfpmath=sse"]
    flags = ["-std=c++14", "-w", "-DNOMINMAX", "-D_USE_MATH_DEFINES",
             "-DEIGEN_DONT_VECTORIZE", "-DEIGEN_MAX_ALIGN_BYTES=0", *fpflags,
             "-I" + str(eigen), "-I" + str(src), "-I" + str(work / "sim/common"),
             "-include", str(shim)]
    sources = sorted(f for f in src.glob("*.cpp") if f.name != "main.cpp") + [headless]

    def compile_cpp(path):
        run([cxx, *flags, "-c", str(path), "-o", path.stem + ".o"])

    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        list(pool.map(compile_cpp, sources))
    routines = ("dgbsv dgbtrf dgbtf2 dgbtrs ilaenv iparam2stage ieeeck iparmq "
                "dgemm dtrsm dger dscal dlaswp dswap idamax dtbsv dgemv lsame xerbla dcopy")
    fortran_files = []
    for name in routines.split():
        matches = [file for folder in ("SRC", "BLAS/SRC", "INSTALL")
                   for file in (lapack / folder).glob(name + ".*")
                   if file.suffix.lower() in {".f", ".f90"}]
        if not matches:
            raise FileNotFoundError("Missing reference LAPACK routine " + name)
        fortran_files.append(str(matches[0]))
    run([fc, "-cpp", *fpflags, "-c", *fortran_files])
    exe = work / "simDER_Swing.exe"
    run([cxx, "-static", *map(str, sorted(work.glob("*.o"))),
         "-lgfortran", "-lquadmath", "-o", str(exe)])
    with exe.open("rb") as stream:
        digest = hashlib.sha256(stream.read()).hexdigest()
    print(json.dumps({"binary": str(exe), "sha256": digest}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "work", "mingw", "eigen", "lapack"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--reverse-polarity", action="store_true",
                        help="Build a control with the opposite tangential remanence")
    args = parser.parse_args()
    build(args.source.resolve(), args.work.resolve(), args.mingw.resolve(),
          args.eigen.resolve(), args.lapack.resolve(), args.jobs, args.reverse_polarity)
