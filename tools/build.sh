#!/bin/sh
cd "$(dirname "$0")" && g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -Wall brass_c.cpp -o libbrass.so
