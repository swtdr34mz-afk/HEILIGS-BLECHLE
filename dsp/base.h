/* SPDX-License-Identifier: MPL-2.0
 * Small tools (from PUSTEKUCHEN) */
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
namespace hb
{
constexpr float PI = 3.14159265358979f, TAU = 6.28318530717959f;
inline float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
inline float ftanh(float x) { x = clampf(x, -4.5f, 4.5f); float q = x * x; return clampf(x * (27 + q) / (27 + 9 * q), -1.f, 1.f); }
inline float mtof(float m) { return 440.0f * std::exp2((m - 69.0f) / 12.0f); }
struct Rng { uint32_t s = 0x9e3779b9u; float bi() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (float)(int32_t)s * (1.0f / 2147483648.0f); } };
struct Delay {
    std::vector<float> b; uint32_t mask = 0, w = 0;
    void init(int n) { uint32_t k = 16; while ((int)k < n) k <<= 1; b.assign(k, 0.f); mask = k - 1; w = 0; }
    void clear() { std::fill(b.begin(), b.end(), 0.f); }
    void push(float x) { b[w] = x; w = (w + 1) & mask; }
    float tap(int d) const { return b[(w - 1u - (uint32_t)d) & mask]; }
    float read(float d) const {
        d = std::max(d, 1.0f); int i = (int)d; float f = d - (float)i;
        float a = tap(i - 1), x = tap(i), y = tap(i + 1), z = tap(i + 2);
        float c1 = .5f * (y - a), c2 = a - 2.5f * x + 2 * y - .5f * z, c3 = .5f * (z - a) + 1.5f * (x - y);
        return ((c3 * f + c2) * f + c1) * f + x; }
};
}
