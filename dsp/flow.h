/* SPDX-License-Identifier: MPL-2.0
 * HEILIGS BLECHLE - the soloists: recorded notes, moved by a player (tools/flow.py is the approved model).
 * A bound phrase is ONE breath: one pitch curve runs through it, and every new recording enters in step with the wave that is already sounding.
 * A held note never loops: it goes over into another place of the same recording by the same way. */
#pragma once
#include "room.h"
#include <array>
#include <atomic>
#include <memory>
#include <vector>
namespace hb { namespace flow {
#include "notes.inc"
#include "onset.inc"
#include "harm.inc"
#include "balance.inc"
/* every key as loud to the ear as its neighbours, at every strength (measured, tools/balance.py): dB for this sound, key and strength */
inline float even(int sound, float key, float d) { key = std::min(std::max(key, 24.f), 90.999f); const int k = (int)key - 24; const float f = key - (float)(k + 24), v = std::min(std::max((d - .2f) * 5, 0.f), 3.999f); const int j = (int)v; const float g = v - (float)j; const auto *t = EVEN[sound]; return .1f * ((t[k][j] * (1 - f) + t[k + 1][j] * f) * (1 - g) + (t[k][j + 1] * (1 - f) + t[k + 1][j + 1] * f) * g); }
enum { TPT, TBN, HRN, TUB, NINST };
static const char *const NAME[NINST] = {"TRUMPET", "TROMBONE", "FRENCH HORN", "TUBA"};
static const char *const FILE_[NINST] = {"tpt", "tbn", "hrn", "tub"};
struct Kind { const Note *n; const Onset *o; const float (*h)[6]; const float (*course)[3][6]; int count; const Shade *s; int lo, hi; float lapse, vib, room; bool slide; };
#define HB_K(X) N_##X, O_##X, H_##X, C_##X, (int)(sizeof(N_##X) / sizeof(Note)), S_##X, LO_##X, HI_##X
static const Kind KIND[NINST] = {{HB_K(TPT), .034f, 1.f, .20f, false}, {HB_K(TBN), .036f, .45f, .17f, true}, {HB_K(HRN), .042f, .35f, .15f, false}, {HB_K(TUB), .050f, .3f, .13f, false}};
#undef HB_K
constexpr float RATE = 48000; constexpr int NB = 11; constexpr float DUCK = 4.f; constexpr float AMOUNT = 2.2f;
/* the voicing of the soloists: less of the shrill upper middle (1 to 3 kHz); how much air and edge the exciter adds above */
static const float VOICE[NINST][11] = {{0, 0, 1, 2, 1.5f, -1, -4.5f, -4.5f, -2, 2, 3}, {0, 0, 1, 2, 1.5f, -1.5f, -2, -1.5f, 0, 0, -5}, {0, 0, 1, 1.5f, .5f, -1, -1, 0, 1, 0, -4}, {0, 1, 1.5f, 1, 0, 0, 0, 0, -1.5f, -5, -5}};
/* the ground of the tone: microphones close to the bell miss it, a listener in the room does not. How far the fundamental and the octave may lie under the loudest band (dB), the rest is lifted out of the recording itself */
static const float GROUND[NINST] = {8, 6, 4, 3}, OCTAVE[NINST] = {4, 3, 3, 3};
static const float EDGE[NINST] = {.7f, .7f, .55f, .4f}, FROM[NINST] = {1000, 800, 520, 330}, ABOVE[NINST] = {3500, 2900, 2200, 1500};
static const float OCT[NB] = {60, 110, 180, 300, 480, 750, 1200, 1900, 3000, 5000, 8000};
/* the recordings, decoded once for all windows of the plugin; a pointer appears when its instrument is ready */
struct Bank { std::vector<int16_t> pcm[NINST]; std::atomic<const int16_t *> ready[NINST]; Bank() { for (auto &r : ready) r = nullptr; } };
inline float smo(float x) { x = clampf(x, 0, 1); return x * x * (3 - 2 * x); }
inline float dB(float x) { return std::exp(x * .11512925f); }
inline int layer(float v) { return v < .20f ? 0 : v < .66f ? 1 : 2; }
/* the colour this instrument has at this key and strength */
inline void shade(int in, float key, float v, float *o) {
    const Kind &q = KIND[in]; key = clampf(key, (float)q.lo, (float)q.hi - .001f); const int k = (int)key - q.lo; const float f = key - (float)((int)key);
    const float a = v < .55f ? clampf((v - .15f) / .40f, 0, 1) : 1, b = v < .55f ? 0 : clampf((v - .55f) / .45f, 0, 1);
    for (int i = 0; i < NB; ++i) { auto at = [&](int j) { const auto &m = q.s[j].v; return v < .55f ? m[0][i] + (m[1][i] - m[0][i]) * a : m[1][i] + (m[2][i] - m[1][i]) * b; }; o[i] = at(k) * (1 - f) + at(k + 1) * f; }
}
/* eleven bells whose gains together meet the wanted curve */
struct Eq {
    struct Solve { float inv[NB][NB]; float cw[NB], al[NB]; float sr = 0;
        void make(float r) {
            if (r == sr) return; sr = r; double m[NB][2 * NB] = {};
            for (int j = 0; j < NB; ++j) { const double w = 6.283185307 * std::min(OCT[j], r * .45f) / r; cw[j] = (float)std::cos(w); al[j] = (float)(std::sin(w) / (2 * 1.25)); }
            for (int i = 0; i < NB; ++i) { for (int j = 0; j < NB; ++j) m[i][j] = response(j, OCT[i], 6) / 6; m[i][NB + i] = 1; }
            for (int c = 0; c < NB; ++c) { int p = c; for (int i = c + 1; i < NB; ++i) if (std::fabs(m[i][c]) > std::fabs(m[p][c])) p = i; for (int k = 0; k < 2 * NB; ++k) std::swap(m[c][k], m[p][k]); const double d = m[c][c]; for (int k = 0; k < 2 * NB; ++k) m[c][k] /= d; for (int i = 0; i < NB; ++i) if (i != c) { const double f = m[i][c]; for (int k = 0; k < 2 * NB; ++k) m[i][k] -= f * m[c][k]; } }
            for (int i = 0; i < NB; ++i) for (int j = 0; j < NB; ++j) inv[i][j] = (float)m[i][NB + j]; }
        double response(int j, double hz, double g) const { const double A = std::pow(10., g / 40), w = 6.283185307 * std::min(hz, sr * .45) / sr, c = std::cos(w), s = std::sin(w), c2 = std::cos(2 * w), s2 = std::sin(2 * w); auto mag = [&](double b0, double b1, double b2) { const double x = b0 + b1 * c + b2 * c2, y = b1 * s + b2 * s2; return x * x + y * y; }; const double a = al[j], k = -2. * cw[j]; return 10 * std::log10(mag(1 + a * A, k, 1 - a * A) / mag(1 + a / A, k, 1 - a / A)); } };
    float b0[NB]{}, b1[NB]{}, b2[NB]{}, a1[NB]{}, a2[NB]{}, z1[NB]{}, z2[NB]{}, now[NB]{}; bool use[NB]{};
    void clear() { for (int i = 0; i < NB; ++i) z1[i] = z2[i] = 0; }
    void set(const Solve &s, const float *want, bool force) {
        float far = 0; for (int i = 0; i < NB; ++i) far = std::max(far, std::fabs(want[i] - now[i])); if (!force && far < .15f) return;
        for (int i = 0; i < NB; ++i) now[i] = force ? want[i] : now[i] + clampf(want[i] - now[i], -.8f, .8f);
        for (int j = 0; j < NB; ++j) { float g = 0; for (int i = 0; i < NB; ++i) g += s.inv[j][i] * now[i]; g = clampf(g, -30, 12); use[j] = OCT[j] < s.sr * .45f; const float A = std::exp(g * .057564627f), n = 1 / (1 + s.al[j] / A); b0[j] = (1 + s.al[j] * A) * n; b1[j] = a1[j] = -2 * s.cw[j] * n; b2[j] = (1 - s.al[j] * A) * n; a2[j] = (1 - s.al[j] / A) * n; } }
    float run(float x) { for (int i = 0; i < NB; ++i) if (use[i]) { const float y = b0[i] * x + z1[i]; z1[i] = b1[i] * x - a1[i] * y + z2[i]; z2[i] = b2[i] * x - a2[i] * y; x = y; } return x; }
};
/* six bells that travel with a recording, one on each of its first harmonics: they put every recording onto the even course of its instrument (tools/harm.py), so that
 * neighbouring keys are equally warm, and lift the ground. dB -> gain moves slowly, a new recording starts where it belongs */
struct Bells { static constexpr int M = 6; float g[M]{}, b0[M]{}, b1[M]{}, b2[M]{}, a1[M]{}, a2[M]{}, z1[M]{}, z2[M]{}; bool set_ = false;
    void set(float f0, const float *want, float sr) { for (int h = 0; h < M; ++h) { g[h] = set_ ? g[h] + (want[h] - g[h]) * .03f : want[h]; const float A = std::exp(g[h] * .057564627f), w = TAU * std::min(f0 * (float)(h + 1), .42f * sr) / sr, al = std::sin(w) / (2.6f * (float)(h + 1)), c = -2 * std::cos(w), n = 1 / (1 + al / A); b0[h] = (1 + al * A) * n; b1[h] = a1[h] = c * n; b2[h] = (1 - al * A) * n; a2[h] = (1 - al / A) * n; } set_ = true; }
    float run(float x) { for (int h = 0; h < M; ++h) { const float y = b0[h] * x + z1[h]; z1[h] = b1[h] * x - a1[h] * y + z2[h]; z2[h] = b2[h] * x - a2[h] * y; x = y; } return x; } };
inline float across(const float *g, float hz) { if (hz <= OCT[0]) return g[0]; if (hz >= OCT[NB - 1]) return g[NB - 1]; int i = 0; while (hz > OCT[i + 1]) ++i; const float f = std::log(hz / OCT[i]) / std::log(OCT[i + 1] / OCT[i]); return g[i] + (g[i + 1] - g[i]) * f; }
inline void course(int in, float key, float v, float *o) { const Kind &q = KIND[in]; key = clampf(key, (float)q.lo, (float)q.hi - .001f); const int k = (int)key - q.lo; const float f = key - (float)((int)key), a = v < .55f ? clampf((v - .15f) / .40f, 0, 1) : 1, b = v < .55f ? 0 : clampf((v - .55f) / .45f, 0, 1);
    for (int h = 0; h < 6; ++h) { auto at = [&](int j) { const auto *m = q.course[j]; return v < .55f ? m[0][h] + (m[1][h] - m[0][h]) * a : m[1][h] + (m[2][h] - m[1][h]) * b; }; o[h] = at(k) * (1 - f) + at(k + 1) * f; } }
/* below its own notes an instrument borrows from the next lower one (Player::source): the course goes over from one to the other across an octave, not at one key */
inline void ground(int in, float key, float v, float *o) { auto mix = [&](int low, float from, float to) { const float w = smo((key - from) / (to - from)); if (w >= 1) return; float l[6]; course(low, key, v, l); for (int h = 0; h < 6; ++h) o[h] = l[h] + (o[h] - l[h]) * w; };
    course(in, key, v, o); if (in == TPT) mix(TBN, 45, 57); if (in == TPT || in == TBN) mix(TUB, 27, 39); if (in == HRN) mix(TUB, 25, 35); }
struct Knobs { float slide = .5f, tongue = .5f, metal = .5f, body = .5f, life = .5f, vib = .3f, vibHz = 5, sag = 0; bool clean = true; };
/* one recording that is being played */
struct Head { Bells bells; int src = 0; bool on = false; const Note *n = nullptr; const int16_t *x = nullptr; double pos = 0; const Onset *o = nullptr; float left = 0; float gain = 1, in = 0, inStep = 1, out = 1, outStep = 0, swell = 1, lift = 1, lifted = 1; Eq eq;
    float at(double p) const { const int i = (int)p; if (i < 1 || i + 2 >= n->len) return i >= 0 && i < n->len ? x[i] * (1 / 32768.f) : 0.f; const float f = (float)(p - i), a = x[i - 1], b = x[i], c = x[i + 1], d = x[i + 2]; return (b + .5f * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))) * (1 / 32768.f); } };
/* a player: one line, one breath */
struct Player {
    static constexpr int H = 5, STEP = 32;
    bool on = false, gate = false; int in = 0, key = 60, ch = 1; uint32_t age = 0; float pan = 0, vel = .7f, dynNow = .7f, env = 0;
    Head h[H]; int cur = 0; float K = 60, from = 60, to = 60, tt = 0, at = 0, w = .03f, swing = 0, dip = 0, dipW = .02f, dipAt = -1, rel = 1, t = 0, tNote = 0, vph = 0, dr = 0, drTo = 0, drT = 0, lv = 0, lvTo = 0, vr = 1, soft = 0, level = 0, det = 0, late = 0, wait = 0, amp = 0; int tick = 0; const Note *used[2]{}; Rng r; bool pend = false; int pKey = 0; float pVel = 0;
    /* SAG, the breath that has to build up first: every note has its own (how late, how long, which curve, how far below, how much tongue) */
    float sag = 0, rise = .01f, curve = 1, under = 0, tip = 1, shine = 0, room = 0, trim = 0, soft_ = 0; bool upper = false, part = false; struct Memory { const Note *n[14]{}; int at = 0; } *mem = nullptr;
    float roll() { return .5f + .5f * r.bi(); }
    float struck = 1;      /* the ENSEMBLE plays some of its players softer than the key: the table asks for the strength of the key */
    float dynNow_() const { return dynNow / struck; }
    const float *tuned = nullptr; float tone(int k) const { return (float)k + (tuned ? tuned[k & 127] : 0.f); }   /* the scale of the session (MTS-ESP): semitones for each key */
    /* below its own recordings a trumpet borrows trombone notes (in the trumpet's colour): a note played at a third of its speed also begins at a third of its speed */
    static int source(int in2, float k) { return in2 == TPT && k < 51.5f ? (k < 33.5f ? TUB : TBN) : in2 == HRN && k < 30.f ? TUB : in2 == TBN && k < 33.f ? TUB : in2; }
    static void begin(Head &q, int src, const Note *n) { q.src = src; q.o = KIND[src].o + (n - KIND[src].n); }
    static float table(const signed char *t, double pos, float end) { const float p = clampf((float)(pos / 600), 0, end); const int i = (int)p; return t[i] + (float)(t[i + 1] - t[i]) * (p - (float)i); }
    /* the exciter: overtones made from the singing band of this one player, as strong as that band is; a chord does not blur */
    float h1 = 0, h2 = 0, l1 = 0, l2 = 0, ev = 0, o1 = 0, o2 = 0, dc = 0;
    float edge(float x, float a, float ch, float cl, float co) { h1 += ch * (x - h1); float y = x - h1; h2 += ch * (y - h2); y -= h2; l1 += cl * (y - l1); l2 += cl * (l1 - l2); y = l2; const float e = std::fabs(y); ev += (e > ev ? .02f : .0012f) * (e - ev); const float u = clampf(y / (ev * 1.8f + 1e-5f), -2.5f, 2.5f); const float w = std::max(0.f, u - .35f); float z = w * w * ev;      /* only the crests of the wave: that is where brass turns to metal */ dc += .004f * (z - dc); z -= dc; o1 += co * (z - o1); z -= o1; o2 += co * (z - o2); return x + a * (z - o2); }
    const Note *pick(int in2, float k, float v, bool shortNote) {
        const Kind &q = KIND[in2]; const Note *b = nullptr; float best = 1e9f; const int want = layer(v);
        for (int i = 0; i < q.count; ++i) { const Note &s = q.n[i]; const float d = std::fabs(s.k - k), c = d * (d < .4f ? 2.2f : 3.2f) + (s.lay == want ? 0.f : s.lay > want ? 3.f * (float)(s.lay - want) : 9.f * (float)(want - s.lay))      /* a soft recording in a loud line is heard as a hole: rather the neighbour's note. A loud one can be made darker */  + (&s == used[0] || &s == used[1] ? 2.6f : 0.f) + played(&s) + (shortNote ? 0.f : std::max(0.f, 1.2f - s.end) * .5f); if (c < best) { best = c; b = &s; } }
        used[1] = used[0]; used[0] = b; if (mem) { mem->n[mem->at] = b; mem->at = (mem->at + 1) % 14; } return b; }
    /* a chord struck again takes other recordings: never the same beginning twice */
    float played(const Note *n) const { if (!mem) return 0; float c = 0; for (int i = 0; i < 14; ++i) if (mem->n[i] == n) c = std::max(c, 5.f - .2f * (float)((mem->at - 1 - i + 14) % 14)); return c; }
    Head &fresh(float fade) { for (auto &q : h) if (q.on && q.outStep == 0) q.outStep = 1 / std::max(1.f, fade); int f = -1; for (int i = 0; i < H; ++i) if (!h[i].on) f = i; if (f < 0) { f = 0; for (int i = 1; i < H; ++i) if (h[i].out < h[f].out) f = i; } cur = f; h[f] = Head(); return h[f]; }
    /* the place in the new recording where its wave is in step with what will be sounding meanwhile */
    double step(const Note *n, const int16_t *x, double start, float ratioNew, float *gain) {
        const Head *o = nullptr; for (auto &q : h) if (q.on && (!o || q.in * q.out > o->in * o->out)) o = &q; if (!o) return start;
        constexpr int M = 420; const double per = RATE / (440. * std::exp2((n->k - 69.) / 12)); const double hop = std::max(4., per * 5 / M); const double ro = ratioNew * std::exp2((n->k - o->n->k) / 12.); float ref[M], re = 1e-9f;      /* both follow the same pitch */
        for (int i = 0; i < M; ++i) { ref[i] = o->at(o->pos + i * hop * ro / ratioNew) * o->n->gain * o->gain; re += ref[i] * ref[i]; }
        Head t; t.n = n; t.x = x; double skip = start; float best = -9, be = 1;
        auto test = [&](double c) { float z = 0, e = 1e-9f; for (int i = 0; i < M; ++i) { const float a = t.at(start + c + i * hop) * n->gain; z += a * ref[i]; e += a * a; } z /= std::sqrt(e * re); if (z > best) { best = z; skip = start + c; be = e; } };
        for (int c = 0; c < 48; ++c) test(per * c / 48);
        if (gain) *gain = clampf(std::sqrt(re / be), .7f, 1.45f); return skip; }
    void strike(const Bank &b, int in2, int k, float v, int c, float sr, float heavy = 0, float turn = .5f) {
        const int src = source(in2, tone(k)); const int16_t *x = b.ready[src].load(std::memory_order_acquire); if (!x) return; for (auto &q : h) q = Head(); h1 = h2 = l1 = l2 = ev = o1 = o2 = dc = 0;
        in = in2; key = k; vel = v; ch = c; on = gate = true; from = to = K = tone(k); tt = 9; swing = 0; dipAt = -1; rel = 1; t = tNote = 0; vph = 0; vr = .94f + .12f * roll(); dr = r.bi() * .6f; drT = 0; lv = 0; env = 0; pend = false; tick = 0; 
        sag = heavy; const float weak = 1.25f - .5f * v; rise = (.006f + .010f * roll()) + heavy * (.045f + .125f * roll()) * weak; curve = .7f + .8f * roll(); under = (2 + 3 * roll() + heavy * (3 + 13 * roll())) * (roll() < .15f ? -.5f : 1.f); tip = .75f + .5f * roll(); shine = r.bi() * .035f;
        wait = (late + heavy * (.003f + .050f * turn) * weak) * sr; soft = 1; level = -99; amp = 0;
        const Note *n = pick(src, K, v, false); Head &q = fresh(1); begin(q, src, n); q.left = 1; q.on = true; q.n = n; q.x = x + n->start; q.pos = roll() * (110 + 330 * heavy) * RATE / 48000; q.in = 1; q.gain = 1; }
    void bind(const Bank &b, int k, float v, const Knobs &s, float sr) {
        const int src = source(in, tone(k)); const int16_t *x = b.ready[src].load(std::memory_order_acquire); if (!x) return; const float leap = std::fabs(tone(k) - to); const bool sl = KIND[in].slide && s.slide > .02f; const float far = std::min(9.f, leap), arm = .35f + 1.3f * s.slide;
        const float lp = KIND[in].lapse * (.8f + .5f * roll()); w = (.018f + .0011f * leap) * (.8f + .5f * roll()) * (sl ? 3.2f * arm : .4f + 1.2f * s.slide); at = std::max(lp, w * .5f); from = K; to = tone(k); tt = 0; key = k; vel = .35f * vel + .65f * v; gate = true; rel = 1; tNote = 0;
        swing = sl ? .28f * std::min(1.f, 2 * s.slide) * (roll() < .7f ? 1.f : -1.f) : 0; const float tg = .4f + 1.2f * s.tongue; dip = std::min(.92f, (sl ? .62f + .16f * roll() : (.16f + .030f * far) * (.7f + .6f * roll())) * tg); dipW = (sl ? .021f : .014f) + .004f * roll(); dipAt = at;
        const Note *n = pick(src, to, v, true); const float ratio = std::exp2((to - n->k) / 12); const double p = step(n, x + n->start, .155 * RATE, ratio, nullptr); Head &q = fresh(2 * lp * sr); begin(q, src, n); q.on = true; q.n = n; q.x = x + n->start; q.pos = p; if (in >= HRN) { float e2 = 1e-6f; for (int i = 0; i < 400; ++i) { const float z = q.at(p + i * 30.) * n->gain; e2 += z * z; } q.gain = clampf(1 / std::sqrt(e2 / 400), .75f, 1.9f); }      /* horn and tuba swell slowly: a short note is judged by what one hears of it */ q.inStep = 1 / (2 * lp * sr); }
    void off() { gate = false; }
    void render(float *out, int n, const Bank &bank, const Eq::Solve &sv, const Knobs &s, float dyn, float bend, float sr) {
        const Kind &q = KIND[in]; const float xh = 1 - std::exp(-TAU * FROM[in] / sr), xl = 1 - std::exp(-TAU * 4.4f * FROM[in] / sr), xo = 1 - std::exp(-TAU * ABOVE[in] / sr);
        for (int i = 0; i < n; ++i) {
            if (wait > 0) { --wait; out[i] = 0; continue; }
            if (tick <= 0) {   /* the player, 1500 times a second */
                tick = STEP; const float dt = STEP / sr; t += dt; tNote += dt; tt += dt; drT -= dt; if (drT <= 0) { drT = .16f + .12f * roll(); drTo = r.bi() * 1.15f; lvTo = r.bi(); } dr += (drTo - dr) * (1 - std::exp(-dt / .10f)); lv += (lvTo - lv) * (1 - std::exp(-dt / .16f));
                vph += dt * s.vibHz * vr * (1 + .06f * dr); vph -= std::floor(vph); const float vb = std::sin(TAU * vph) * s.vib * q.vib * smo((tNote - .30f) / .7f);
                to = tone(key); if (tt > 1) from = to; K = from + (to - from) * smo((tt - at + w * .5f) / w) + (tt > at + .012f ? swing * std::exp(-(tt - at - .012f) / .024f) * std::cos(TAU * 27 * (tt - at - .012f)) : 0.f);
                dynNow += (clampf(dyn, 0, 1.08f) - dynNow) * (t < .004f ? 1.f : 1 - std::exp(-dt / .045f));
                const float pitch = K + bend + det * .01f - .01f * under * std::exp(-t / (.30f * rise + .012f)) + .05f * s.life * dr + .26f * vb, full = smo(t / (1.7f * rise)), d = clampf((dynNow + shine) * (1 - .42f * sag * (1 - full)) + .05f * vb + .025f * s.life * lv, .02f, 1.08f);
                trim += (room - trim) * (t < .004f ? 1.f : 1 - std::exp(-dt / .12f)); level = trim + even(part ? 5 : in, K, dynNow_()) - 13 * (1 - d) + .9f * vb + .8f * (s.life - .2f) * lv + 6 * std::min(0.f, d - .25f) / .25f; float want[NB]; shade(in, K, clampf(d + .7f * (s.metal - .5f) + .03f * trim - soft_, 0, 1), want); const float shrill = in == TPT ? -3.f * smo((K - 60) / 12) : 0.f;
                for (auto &e : h) if (e.on) { float g[NB], eqs[NB]; for (int j = 0; j < NB; ++j) { const float hz = OCT[j]; const float mud = s.clean && upper && K < 62 && hz < 420 ? -3.f * smo((62 - K) / 12) : 0.f; eqs[j] = clampf((want[j] - e.n->b[j]) * .85f, -24, 4); g[j] = mud + eqs[j] + 12 * (s.metal - .5f) * clampf(std::log2(hz / 1000) / 2, -.35f, 1.f) + VOICE[in][j] + (j == 7 ? .6f * shrill : j == 8 ? shrill : j == 9 ? .7f * shrill : 0.f) + (in == TPT && j > 7 ? (j == 8 ? -3.f : j == 9 ? -10.f : -16.f) * (1 - smo((K - 50) / 9)) : 0.f) + (in <= TBN && K > 32.5f && j > 5 ? -5 * (1 - smo((K - 32.5f) / 9)) * std::min(1.f, (float)(j - 5) / 3) : 0.f) + 12 * (s.body - .5f) * (1 - smo((hz - 250) / 700)); } e.eq.set(sv, g, e.pos == 0 || e.swell == 1);
                    { const float f0 = 440 * std::exp2((pitch - 69) / 12), more = 8 * (s.body - .5f); float c[6], w[6]; ground(in, K, clampf(d + .03f * trim - soft_, 0, 1), c); const float *have = KIND[e.src].h[e.n - KIND[e.src].n]; float top = -99; for (float x : c) top = std::max(top, x);
                      for (int k = 0; k < 6; ++k) w[k] = clampf(c[k] - have[k] - across(eqs, f0 * (float)(k + 1)), -10, 12); w[0] += clampf(top - c[0] - GROUND[in], 0, 11) + more; w[1] += clampf(top - c[1] - OCTAVE[in], 0, 6) + .5f * more;
                      float u[6]; for (int k = 0; k < 6; ++k) u[k] = clampf(w[k] - .16f * ((k ? w[k - 1] : 0) + (k < 5 ? w[k + 1] : 0)), -12, 18); e.bells.set(f0, u, sr); }
                     /* every note is in tune after the same short time, low or high: a small rest of the scoop stays, the recording's own way there is taken out */
                    const float scoop = .30f * e.left * std::max(0.f, 1 - t / .085f), cents = table(e.o->c, e.pos, 126.99f) * (1 - scoop); e.swell = std::exp2((pitch - e.n->k - .01f * cents) / 12) * RATE / sr;
                    e.lift = e.left > 0 && e.pos < 600 * 40 ? dB(clampf(-24 * std::max(0.f, 1 - t / .060f) - table(e.o->l, e.pos, 62.99f) - 1.5f, 0, 8)) : 1.f; if (tNote > .3f) e.gain += (1 - e.gain) * dt * .8f; }
                Head &c = h[cur]; if (c.on && gate && c.pos > .86 * std::min((double)c.n->len - 960, (double)c.n->end * RATE)) {   /* the note lasts longer than the recording */
                    const double lim = std::min((double)c.n->len - 960, (double)c.n->end * RATE); const Note *n2 = c.n; const int16_t *x = c.x; const float g0 = c.gain; float g = 1; const double p = step(n2, x, lim * (.30 + .18 * roll()), 1, &g); Eq keep = c.eq; const Bells kb = c.bells; const int ks = c.src; const Onset *ko = c.o; const float sw = c.swell; const float fade = .13f * sr; Head &e = fresh(fade); e.on = true; e.o = ko; e.n = n2; e.x = x; e.pos = p; e.inStep = 1 / fade; e.gain = clampf(g, .6f, 1.6f); (void)g0; e.eq = keep; e.bells = kb; e.src = ks; e.swell = sw; }
                const float dp = dipAt >= 0 ? (tt - dipAt) / dipW : 9; amp = dB(level) * (std::fabs(dp) < 4 ? 1 - dip * std::exp(-dp * dp) : 1.f) * (1 + .10f * std::sin(PI * clampf(tNote / 1.6f, 0, 1)));
                amp *= 1 + (.25f * (tip - 1) + 1.3f * std::max(0.f, s.tongue - .5f) * tip) * std::exp(-t / (.016f + .014f * tip)); soft = smo(t / (.0035f + .16f * std::max(0.f, .5f - s.tongue) * tip)); amp *= soft * (1 - std::min(1.f, .25f + sag) * (1 - std::pow(std::max(1e-4f, smo(t / rise)), curve))); }
            --tick; float y = 0; for (auto &e : h) if (e.on) { const float g = smo(e.in) * (1 - smo(1 - e.out)); y += e.bells.run(e.eq.run(e.at(e.pos) * e.n->gain * e.gain * (e.lifted += .01f * (e.lift - e.lifted)))) * g; e.pos += e.swell; if (e.in < 1) e.in = std::min(1.f, e.in + e.inStep); if (e.outStep > 0) { e.out -= e.outStep; if (e.out <= 0) e.on = false; } if (e.pos >= e.n->len) e.on = false; }
            y = edge(y, EDGE[in] * 2 * AMOUNT * s.metal, xh, xl, xo);
            env += (amp - env) * .012f; if (!gate) { rel *= 1 - 1 / (.038f * sr); if (rel < 1e-4f) { on = false; for (auto &e : h) e.on = false; } }
            out[i] = y * env * rel; } }
};
/* the room behind the approved examples */
struct Room { Reverb rev; Stage st; float sr = 48000; void prepare(float r) { sr = r; rev.init(r); st.prepare(r); } void clear() { rev.clear(); st.clear(); e1[0] = e1[1] = e2[0] = e2[1] = 0; } float d = 1, w = 0, s = 0;
    void set(float room, float size, float stage) { rev.set(sr, size, .25f, .5f, .30f); d = std::cos(room * PI / 2); w = std::sin(room * PI / 2); s = stage; }
    /* the first echoes tell how near the player stands; in the low notes they only made one key stronger and the next weaker. They keep what lies above 450 Hz, the hall itself hears everything */
    float e1[2]{}, e2[2]{};
    void run(float &l, float &r) { const float x[2] = {l, r}; float y[2], a, b; st.run(x, y); const float k = 1 - std::exp(-TAU * 450 / sr); float h[2]; for (int c = 0; c < 2; ++c) { e1[c] += k * (y[c] - e1[c]); const float u = y[c] - e1[c]; e2[c] += k * (u - e2[c]); h[c] = u - e2[c]; } rev.run(l + s * y[0], r + s * y[1], a, b, 1); l = (l + s * h[0]) * d + a * w; r = (r + s * h[1]) * d + b * w; } };
struct Band {
    static constexpr int N = 24; Player p[N]; Eq::Solve sv; Knobs s; float sr = 48000, expr = 1, push = 0, press[17]{}, bend[17]{}, bendAll = 0; bool mpe = true; uint32_t clock = 0; std::vector<float> buf; Player::Memory mem; float turn = 0; int lowest = 0; float mix[NINST] = {1, 1, 1, 1}, now[NINST] = {1, 1, 1, 1}, level[NINST]{};      /* the mixer of the ENSEMBLE, and what comes out of each */
    /* no two notes of a chord get the same place in time: steps of the golden section, a little shaken */
    float next() { turn += .618034f + .08f * p[0].r.bi(); turn -= std::floor(turn); return turn; }
    void prepare(float r) { sr = r; sv.make(r); for (int i = 0; i < N; ++i) { p[i] = Player(); p[i].r.s = 0x51edu * (uint32_t)(i * 53 + 7); p[i].mem = &mem; } mem = Player::Memory(); buf.assign(64, 0.f); }
    /* BREATH (common/SwtdBreath.h): one chosen controller alone says how hard, 0..1 (-1: none has), or pressure on the key alone; each part of the ENSEMBLE keeps its share */
    float blown = -1; bool touchOnly = false;
    float blow(const Player &q) const { if (blown >= 0 || touchOnly) return clampf(1.02f * (blown >= 0 ? blown : .22f + .78f * std::max(push, mpe && q.ch > 1 ? press[q.ch] : 0.f)) * q.struck, 0, 1.05f); const float x = std::max(push, mpe && q.ch > 1 ? press[q.ch] : 0.f), d = clampf(q.vel * expr, 0, 1); return clampf(d + (1.05f - d) * x * .85f, 0, 1.05f); }
    const float *tuned = nullptr;
    Player *find() { Player *b = nullptr; for (auto &q : p) if (!q.on) return &q; for (auto &q : p) if (!b || (q.gate ? 1e9f : 0) + (float)q.age < (b->gate ? 1e9f : 0) + (float)b->age) b = &q; return b; }
    /* line: the solo player; a key pressed while another is held is bound to it */
    void solo(const Bank &b, int in, int key, float v, int ch) { Player &q = p[0]; q.tuned = tuned; ++clock; q.age = clock; if (q.on && q.gate && q.in == in && q.K > 0) { q.ch = ch; q.bind(b, key, v, s, sr); } else { q.part = false; q.soft_ = 0; q.struck = 1; q.late = 0; q.det = 0; q.pan = 0; q.strike(b, in, key, v, ch, sr, s.sag, .3f * next()); q.dynNow = clampf(blow(q), 0, 1); } }
    void add(const Bank &b, int in, int key, float v, int ch, float pan, float det, float late, bool part = false, float soft = 0, float struck = 1) { Player *q = nullptr; for (int i = 1; i < N && !q; ++i) if (!p[i].on) q = &p[i]; if (!q) { q = &p[1]; for (int i = 2; i < N; ++i) if ((p[i].gate ? 1e9f : 0) + (float)p[i].age < (q->gate ? 1e9f : 0) + (float)q->age) q = &p[i]; } ++clock; q->tuned = tuned; q->age = clock; q->late = late; q->det = det; q->pan = pan; q->part = part; q->soft_ = soft; q->struck = struck; q->strike(b, in, key, v, ch, sr, s.sag, next()); q->dynNow = clampf(blow(*q), 0, 1); }
    void off(int key) { for (auto &q : p) if (q.on && q.gate && q.key == key) q.off(); }
    void allOff() { for (auto &q : p) q.gate = false; }
    void render(const Bank &b, float *L, float *R, int n) { float to_[NINST]; for (int i = 0; i < NINST; ++i) { to_[i] = now[i] + (mix[i] - now[i]) * std::min(1.f, (float)n / (.02f * sr)); level[i] *= std::exp(-(float)n / (.18f * sr)); } lowest = 999; int highest = 0; for (auto &q : p) if (q.on && q.gate) lowest = std::min(lowest, q.key), highest = std::max(highest, q.key); for (auto &q : p) if (q.on) { if (q.gate) { q.upper = q.key > lowest;
        /* players listen: a low one holds back as soon as somebody plays above, else two basses cover the whole right hand; the top of a chord leads a little */
        const float low = flow::smo((57.f - (float)q.key) / 9), above = flow::smo(((float)highest - (float)q.key - 4) / 6); q.room = -.09f * std::max(0.f, 55.f - (float)q.key) - DUCK * low * above + (highest > lowest + 4 && q.key == highest ? 1.f : 0.f); } const float a = std::sqrt(.5f * (1 - q.pan)), c = std::sqrt(.5f * (1 + q.pan)); float &g = now[q.in]; for (int at = 0; at < n; at += 64) { const int m = std::min(64, n - at); q.render(buf.data(), m, b, sv, s, blow(q), bendAll + (mpe && q.ch > 1 ? bend[q.ch] : 0.f), sr); float pk = level[q.in]; const float w = q.part ? g : 1.f, dw = q.part ? (to_[q.in] - g) / (float)n : 0.f; for (int i = 0; i < m; ++i) { const float y = buf[(size_t)i] * (w + dw * (float)(at + i)); pk = std::max(pk, std::fabs(y)); L[at + i] += a * y; R[at + i] += c * y; } level[q.in] = pk; } }  for (int i = 0; i < NINST; ++i) now[i] = to_[i]; }
};
} }
