#!/bin/sh
# Builds Athena++ 24.0 of Princeton (BSD) with the ring in its can: scripts/athena/build.sh FOLDER, which ends up with bin/athena. A minute on four cores.
set -e
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1" && cd "$1"
curl -fsSL -o athena.zip https://zenodo.org/api/records/11660592/files/athena-24.0.zip/content
echo "598516d60aba8b6c14cc2fba3bfbfe9e  athena.zip" | md5sum -c
unzip -q athena.zip && mv athena-24.0/* . && rmdir --ignore-fail-on-non-empty athena-24.0
patch -p1 < "$here/hooks.patch"
cp "$here/ring.cpp" src/pgen/
python3 configure.py --prob ring -b --flux hlld --nghost 4 -omp
sed -i 's/^CXXFLAGS := .*/CXXFLAGS := -O3 -march=native -fno-math-errno -fno-trapping-math -std=c++11 -fopenmp/' Makefile
make -j4
