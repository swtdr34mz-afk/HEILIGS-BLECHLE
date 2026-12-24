/* The live player's rules. g++ -std=c++17 -O3 -ffast-math -fno-finite-math-only flow_test.cpp -o t && ./t   (tone instead of recordings) */
#include "../dsp/brass.h"
#include "../dsp/flow.h"
#include <chrono>
#include <cstdio>
using namespace hb; static int bad = 0; static void ok(bool x, const char *t, double v = 0) { printf("%s %s (%.3f)\n", x ? "ok  " : "BAD ", t, v); bad += !x; }
int main() {
    auto bank = std::make_unique<flow::Bank>(); for (int i = 0; i < flow::NINST; ++i) { const auto &K = flow::KIND[i]; int n = 0; for (int j = 0; j < K.count; ++j) n = std::max(n, K.n[j].start + K.n[j].len + 1024); bank->pcm[i].assign((size_t)n, 0); for (int j = 0; j < K.count; ++j) { auto &q = K.n[j]; const double w = 6.283185307 * 440 * std::exp2((q.k - 69) / 12) / 48000; for (int k = 0; k < q.len; ++k) bank->pcm[i][(size_t)(q.start + k)] = (int16_t)(32767 / q.gain * (std::sin(w * k) + .5 * std::sin(2 * w * k)) / .79 * .999 * std::min(1., k / 400.) * std::min(1., (q.len - k) / 960.) * (q.gain > 1.6 ? 1 : q.gain / 1.6)); } bank->ready[i] = bank->pcm[i].data(); }
    auto B = std::make_unique<flow::Band>(); std::vector<float> l(4800), r(4800); auto clear = [&] { std::fill(l.begin(), l.end(), 0.f); std::fill(r.begin(), r.end(), 0.f); };
    for (float sr : {44100.f, 48000.f, 96000.f, 192000.f}) { *B = flow::Band(); B->prepare(sr); float worst = 0; double click = 0; bool fin = true; const int bl = 480;
        for (int in = 0; in < 4; ++in) for (int k = 0; k < 128; k += 5) { B->solo(*bank, in, k, .3f + .7f * (k % 7) / 6, 1); for (int j = 0; j < 12; ++j) { clear(); if (j == 5) B->solo(*bank, in, std::min(127, k + 3), .8f, 1); if (j == 9) B->off(std::min(127, k + 3)); B->render(*bank, l.data(), r.data(), bl); for (int i = 0; i < bl; ++i) { fin &= std::isfinite(l[(size_t)i]); worst = std::max(worst, std::fabs(l[(size_t)i])); } } }
        ok(fin && worst < 6, "every key, every instrument: finite and in range, at this rate", worst); (void)click; }
    B->prepare(48000); B->solo(*bank, 2, 55, .7f, 1); float lo = 1e9f, hi = 0; for (int j = 0; j < 200; ++j) { clear(); B->render(*bank, l.data(), r.data(), 4800); float e = 0; for (float x : l) e += x * x; e = std::sqrt(e / 4800); if (j > 4) lo = std::min(lo, e), hi = std::max(hi, e); } ok(lo > .4f * hi, "a note held for twenty seconds goes on", lo / hi);
    B->off(55); for (int j = 0; j < 10; ++j) { clear(); B->render(*bank, l.data(), r.data(), 4800); } bool any = false; for (auto &p : B->p) any |= p.on; ok(!any, "and is gone after the key is let go");
    for (int j = 0; j < 19; ++j) B->add(*bank, j % 4, 45 + j, .7f, 1, 0, 0, 0); auto t0 = std::chrono::steady_clock::now(); for (int j = 0; j < 100; ++j) { clear(); B->render(*bank, l.data(), r.data(), 4800); } const double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); ok(el < 3, "nineteen players, part of one core", el / 10);
    B->allOff(); t0 = std::chrono::steady_clock::now(); for (int j = 0; j < 300; ++j) B->solo(*bank, 1, 45 + j % 12, .7f, 1), B->render(*bank, l.data(), r.data(), 32); const double e2 = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / 300 * 1000; ok(e2 < .7, "a bound note begins fast enough, ms", e2);
    printf(bad ? "%d BAD\n" : "all good\n", bad); return bad; }
