/* SPDX-License-Identifier: MPL-2.0
 * HEILIGS BLECHLE - the brass players. No samples: every overtone is computed. Three things are measured on real players:
 *   measured.inc  the colour of a held tone, soft, middle, loud. It is followed all the time: a swell or a vibrato wave does
 *                 not only get louder, it turns to metal the way brass does.
 *   START         335 real beginnings as curves: how the overtones arrive (the metal after the tone) and where the pitch comes
 *                 from. Every note takes another one, from a player who played about this high and this loud.
 *   HELD          83 held notes as curves: what a real embouchure does while nothing seems to happen. */
#pragma once
#include "room.h"
namespace hb
{
#include "measured.inc"
#include "gestures.inc"
enum { TRUMPET, FLUGEL, HORN, TROMBONE, BASSBONE, EUPHONIUM, TUBA, CONTRA, NBRASS };
static const char *const BRASS[NBRASS] = {"TRUMPET", "FLUGELHORN", "FRENCH HORN", "TROMBONE", "BASS TROMBONE", "EUPHONIUM", "TUBA", "CONTRABASS TUBA"};
static const int BLO[NBRASS] = {52, 52, 34, 38, 29, 34, 28, 21}, BHI[NBRASS] = {87, 84, 78, 72, 65, 70, 62, 55};
enum { M_OPEN, M_STRAIGHT, M_HARMON, NMUTE };
constexpr int K = 96, CB = 64;
inline float sm(float x) { x = clampf(x, 0, 1); return x * x * (3 - 2 * x); }
inline float dbg(float x) { return std::exp(x * .11512925f); }
struct Sheet { float lv[3][K]; };
/* one column, between the measured keys; smoothed over the neighbours so that one odd recording does not stick out */
inline void look(const Anchor *a, int n, float key, Sheet &o) {
    int i = 0; while (i < n - 2 && a[i + 1].key <= key) ++i;
    const float f = clampf((key - a[i].key) / (float)(a[i + 1].key - a[i].key), 0, 1), over = std::max(0.f, key - a[n - 1].key);
    auto at = [&](int j, int d, int k) { auto g = [&](int q) { return std::max(-60.f, a[std::max(0, std::min(n - 1, q))].lv[d][k]); }; const float e = a[std::max(0, std::min(n - 1, j))].lv[d][k]; return e < -60 ? e : .5f * g(j) + .25f * g(j - 1) + .25f * g(j + 1); };
    for (int d = 0; d < 3; ++d) for (int k = 0; k < K; ++k) o.lv[d][k] = at(i, d, k) * (1 - f) + at(i + 1, d, k) * f - .35f * over * std::log2(1.f + k);
}
inline void norm(Sheet &o) { for (auto &l : o.lv) { float s = 1e-9f; for (int k = 0; k < K; ++k) s += std::pow(10.f, l[k] / 10); s = 10 * std::log10(s); for (int k = 0; k < K; ++k) l[k] -= s; } }
inline void sheet(int in, float key, int mute, Sheet &o, bool solo = false) {
    Sheet b;
    auto mix = [&](const Anchor *a, int n, float key2, float w) { look(a, n, key2, b); for (int d = 0; d < 3; ++d) for (int k = 0; k < K; ++k) o.lv[d][k] += (b.lv[d][k] - o.lv[d][k]) * w; };
    auto tilt = [&](float db) { for (auto &l : o.lv) for (int k = 0; k < K; ++k) l[k] += db * std::log2(1.f + k); };
    const float hz = mtof(key);
    auto round = [&](float from, float db) { for (auto &l : o.lv) for (int k = 0; k < K; ++k) l[k] -= db * std::max(0.f, std::log2(hz * (k + 1) / from)); };   /* a wide, conical bell: duller above */
    switch (in) {
    case TRUMPET: if (mute == M_STRAIGHT) look(TPS, NTPS, key, o); else if (mute == M_HARMON) look(TPH, NTPH, key, o); else look(TPT, NTPT, key, o); break;
    case FLUGEL: look(TPT, NTPT, key, o); if (solo) round(1300, 3.2f); else { mix(HRN, NHRN, key, .35f); tilt(-.8f); round(1100, 2.5f); } break;
    case HORN: if (mute) look(HRM, NHRM, key, o); else look(HRN, NHRN, key, o); break;
    case TROMBONE: if (solo) look(OLD, NOLD, key, o); else look(TBN, NTBN, key, o); break;
    case BASSBONE: if (solo) { look(TBN, NTBN, key, o); mix(OLD, NOLD, std::max(41.f, key + 4), .4f); } else { look(TBN, NTBN, key + 3, o); mix(TUB, NTUB, key, .25f); } break;
    case EUPHONIUM: if (solo) { look(OLD, NOLD, key, o); mix(TUB, NTUB, key, .45f); round(1000, 2.f); } else { look(TUB, NTUB, key - 5, o); mix(TBN, NTBN, key, .38f); round(900, 1.5f); } break;
    case TUBA: look(TUB, NTUB, key, o); break;
    default: look(TUB, NTUB, key + 5, o); for (auto &l : o.lv) { l[0] += 1.5f; l[1] += 1; } round(420, 1.5f); }
    if (solo && !mute && in <= FLUGEL) {   /* the body of a trumpet heard from two metres (a player's phrase against ours, third octaves) */
        static const float HZ[13] = {200, 250, 314, 400, 630, 800, 1000, 1600, 2300, 3170, 4000, 6300, 9000}, DB[13] = {-7, -6.5f, -5.5f, -2, 0, 5.5f, 1.5f, .5f, 2, -3.2f, -6.5f, -9.5f, -12};
        for (int k = 0; k < K; ++k) { const float f = hz * (k + 1); int j = 0; while (j < 11 && HZ[j + 1] < f) ++j; const float g = DB[j] + (DB[j + 1] - DB[j]) * clampf(std::log2(f / HZ[j]) / std::log2(HZ[j + 1] / HZ[j]), 0, 1); for (auto &l : o.lv) l[k] += g * (in == FLUGEL ? .8f : 1.f); } }
    if (mute && in != TRUMPET && in != HORN) { Sheet m, t; look(mute == M_STRAIGHT ? TPS : TPH, mute == M_STRAIGHT ? NTPS : NTPH, key + (in == TROMBONE ? 12.f : 19.f), m); look(TPT, NTPT, key + (in == TROMBONE ? 12.f : 19.f), t); norm(m); norm(t); for (int d = 0; d < 3; ++d) for (int k = 0; k < K; ++k) o.lv[d][k] += clampf(m.lv[d][k] - t.lv[d][k], -16, 14); }
    norm(o);
}
inline const float *phases(int in, float key) { const Anchor *a = TBN; int n = NTBN; if (in <= FLUGEL) a = TPT, n = NTPT; else if (in == HORN) a = HRN, n = NHRN; else if (in >= EUPHONIUM) a = TUB, n = NTUB; int b = 0; for (int i = 1; i < n; ++i) if (std::fabs(a[i].key - key) < std::fabs(a[b].key - key)) b = i; return a[b].ph; }
struct Hall {   /* where the player stands: a dozen reflections, each a little duller */
    Delay d; float z[2]{}; int n[2][9]; float g[2][9];
    void init(float s) { d.init((int)(s * .12f)); static const float ms[2][9] = {{6.1f, 11.3f, 14.9f, 21.7f, 27.1f, 34.3f, 41.9f, 53.3f, 67.7f}, {7.9f, 9.7f, 17.3f, 19.9f, 29.3f, 37.1f, 46.1f, 57.7f, 71.3f}}; for (int c = 0; c < 2; ++c) for (int i = 0; i < 9; ++i) { n[c][i] = (int)(ms[c][i] * .001f * s); g[c][i] = .36f * std::exp(-ms[c][i] / 38.f) * ((i * 5 + c * 3) % 7 < 3 ? -1.f : 1.f); } }
    void clear() { d.clear(); z[0] = z[1] = 0; }
    void run(float x, float &l, float &r) { d.push(x); float o[2]{}; for (int c = 0; c < 2; ++c) for (int i = 0; i < 9; ++i) o[c] += g[c][i] * d.tap(n[c][i]); for (int c = 0; c < 2; ++c) z[c] += .35f * (o[c] - z[c]); l = z[0]; r = z[1]; }
};
struct Knobs { bool choir = false; /* the DEEP CHOIR's own way of playing: never changes */ float cleanUp = 1, sag = .5f, stage = .5f; int inst = TROMBONE, mute = M_OPEN; float metal = .5f, tongue = .5f, vib = .4f, vibHz = 5.0f, life = .5f, air = .4f, slide = 0, room = .3f, size = .45f, volume = .10f; bool mono = true; };
struct Lip {
    bool on = false, gate = false, fresh = false; int in = 0, key = 60, ch = 1, mute = 0; uint32_t age = 0; float shine = 0, shineTo = 0, fizz = 0, blare = 0; float vel = .7f, dyn = .7f, f = 262, fFrom = 262, glide = 1, glideT = .02f, x = 1, xT = .02f, t = 0, tNote = 0, tRel = 0, late = 0, det = 0, pan = 0, gain = 1;
    double ph = 0; float inc = 0, env = 0, flat = 0, dip = 0, bloom = 0, bump = 0, slow = 0, slowTo = 0, jit = 0, jit2 = 0, wob = 0, vph = 0, vRate = 1, vDep = 1, tongue = 0, spit = 0, breath = 0, last = 0, tail = 0, leap = 0, cut = 0, stretch = 1; bool solo = false, pend = false; int nKey = 0, nCh = 1; float nVel = 0, pT = 0, pA = .014f, gap = 0, depth = 0, glow = 0, scoop = 0, arcUp = 0, arcT = .2f, arcDn = 0; int st = -1, hA = 0, hB = 0; float hp = 0, hq = 0, hx = 0, hs = 1, hs2 = 1;
    float a[K]{}, to[K]{}, th[K]{}, w1[K]{}, w2[K]{}, pk[K]{}, lag[K]{}; Sheet A, B; float buf[CB]{}; int at = CB; float n1 = 0, n2 = 0, n3 = 0, n4 = 0; Rng r;
};
struct Brass {
    static constexpr int N = 64; Lip v[N]; Knobs s; Hall hall[3]; Reverb rev; Guard guard; float sr = 48000, expr = 1; uint32_t clock = 0; int recent[8]{}, rec = 0; Stage stage; Sag sag; Rng dice, whim; float knot[K]{}; int knotI[K]{}; float press[17]{}, bend[17]{}, push = 0, bendAll = 0; bool mpe = true; int still = 0; bool clean = false;
    void prepare(float x) { sr = x; for (int i = 0; i < N; ++i) v[i].r.s = 0x2c7du * (uint32_t)(i * 37 + 11); for (auto &h : hall) h.init(x); stage.prepare(x); sag.prepare(x); dice.s = 0x51b7c3u; whim.s = 0x77a1f3u; for (int k = 0; k < K; ++k) { const float q = std::min(4.9999f, std::log2(1.f + k)); knotI[k] = (int)q; knot[k] = q - (int)q; } rev.init(x); guard.prepare(x, .7f); }
    static int family(int in) { return in <= FLUGEL ? 0 : in == HORN ? 1 : in <= BASSBONE ? 2 : 3; }
    /* one of the beginnings nearest to this key and strength, not one of the last eight */
    int choose(int in, int key, float dyn) { const int fam = family(in); constexpr int M = 7; int b[M]; float c[M]; for (float &q : c) q = 1e9f; for (int &q : b) q = 0; int n = 0; for (int i = 0; i < NSTART; ++i) { if (START[i].fam != fam) continue; bool old = false; for (int q : recent) old |= q == i + 1; if (old) continue; const float x = std::fabs(START[i].key - key) / 4.f + std::fabs(START[i].dyn * .01f - dyn) * 9.f; if (n == M && c[M - 1] <= x) continue; int j = n < M ? n++ : M - 1; while (j > 0 && c[j - 1] > x) { c[j] = c[j - 1]; b[j] = b[j - 1]; --j; } c[j] = x; b[j] = i; }
        const int got = b[(int)((dice.bi() * .5f + .5f) * .999f * (float)n)]; recent[rec] = got + 1; rec = (rec + 1) & 7; return got; }
    int hold(int in) { const int fam = family(in); int n = 0, at = 0; for (int i = 0; i < NHELD; ++i) n += HELD[i].fam == fam; int k = (int)((dice.bi() * .5f + .5f) * .999f * (float)n); for (int i = 0; i < NHELD; ++i) if (HELD[i].fam == fam && k-- == 0) at = i; return at; }
    float blow(int ch, float vel) const { const float q = std::max(push, mpe && ch > 1 ? press[ch] : 0.f), d = clampf(vel * expr, 0, 1); return clampf(d + (1.08f - d) * q * .85f, 0, 1.08f); }
    float bent(int ch) const { return bendAll + (mpe && ch > 1 ? bend[ch] : 0.f); }
    void allOff() { for (auto &p : v) if (p.gate) { p.gate = false; p.tRel = 0; } }
    void colour(Lip &p, bool bound) {
        if (bound) { const float m = sm(p.x); for (int d = 0; d < 3; ++d) for (int k = 0; k < K; ++k) p.A.lv[d][k] += (p.B.lv[d][k] - p.A.lv[d][k]) * m; }
        sheet(p.in, (float)p.key, p.mute, p.B, p.solo); if (!bound) p.A = p.B;
        for (int k = 0; k < K; ++k) p.pk[k] = p.r.bi() * std::min(1.6f, .25f * k); }
    /* det: cents beside the others, late: seconds behind them, pan -1..1: for sections */
    void noteOn(int key, float vel, int in = -1, int ch = 1, float det = 0, float late = 0, float pan = 0, float gain = 1) {
        if (in < 0) in = s.inst;
        ++clock; const float hz = mtof((float)key);
        if (s.mono) for (auto &p : v) if (p.on && p.in == in && (p.gate || p.tRel < .03f)) {
            if (p.solo && s.slide <= .01f) {   /* measured on a trumpeter's phrase: the old note breaks off (8-25 dB in 15-30 ms), the pitch jumps in the hole, the new one opens */
                const float low = clampf(std::pow(262.f / hz, .4f), .7f, 1.9f), leap = std::fabs((float)(key - p.key)); p.gate = true; p.pend = true; p.pT = 0; p.pA = .013f * low * (1 + .25f * whim.bi()); p.nKey = key; p.nVel = vel; p.nCh = ch;
                p.depth = clampf((5.f + 12.f * s.tongue + .45f * std::min(12.f, leap)) * (1 + .35f * whim.bi()), 5, 24); return; }
            const float now = p.fFrom * std::pow(p.f / p.fFrom, way(p)), held = p.tNote; const int leap = std::abs(key - p.key); const float low = clampf(std::pow(262.f / hz, .4f), .6f, 2.4f);
            p.gate = true; p.ch = ch; p.key = key; p.vel += (vel - p.vel) * .85f; colour(p, true); p.fFrom = now; p.f = hz; p.glide = p.x = 0; p.tNote = 0; p.leap = 12 * std::log2(hz / now);
            /* valves: the pitch snaps in 15-30 ms and the lips catch it, a wide leap crosses the overtones in between */
            p.glideT = (.011f + .0011f * leap) * low; p.xT = (.028f + .002f * leap) * low; p.dip = std::min(1.f, .28f + .055f * leap) * (.8f + .3f * p.r.bi()); p.tongue = .22f * s.tongue; p.bump = .5f * p.vel; p.flat = (hz > now ? -1.f : .7f) * std::min(26.f, 3.f * leap) * (.7f + .4f * p.r.bi());
            /* the trombone has no valves: SLIDE lets it be heard. The others only smear */
            if (s.slide > .01f) { const bool bone = in == TROMBONE || in == BASSBONE; float T = (.04f + .40f * s.slide) * (.55f + .06f * std::min(12, leap)) * (1.2f - .35f * p.vel); if (!bone) T = std::min(.11f, T * .35f); if (held < .3f) T = std::min(T, .02f + .5f * held); p.glideT = T; p.xT = T; p.dip *= bone ? .25f : .7f; p.flat *= .3f; }
            return; }
        Lip *p = nullptr; for (auto &q : v) if (!q.on) { p = &q; break; }
        if (!p) { p = &v[0]; for (auto &q : v) if ((q.gate ? 10.f : q.env) < (p->gate ? 10.f : p->env) || (q.gate && p->gate && q.age < p->age)) p = &q; p->tail = p->last; } else p->tail = 0;
        auto &r = p->r; const float low = lowness(hz), loud = s.choir ? clampf(blow(ch, vel), 0, 1) : bright(clampf(blow(ch, vel), 0, 1), in);
        p->on = p->gate = p->fresh = true; p->solo = !s.choir; p->pend = false; p->gap = p->glow = p->scoop = p->arcUp = p->arcDn = 0; if (p->solo) arc(*p); p->ch = ch; p->in = in; p->mute = s.mute; p->key = key; p->vel = vel; p->dyn = loud; p->f = p->fFrom = hz; p->glide = p->x = 1; p->t = p->tNote = p->tRel = 0; p->late = late; p->det = det; p->pan = pan; p->gain = gain; p->age = clock; p->ph = 0; p->env = 0; p->at = CB; p->dip = 0; p->leap = 0;
        p->shine = p->fizz = p->blare = 0; p->shineTo = p->r.bi(); p->slow = p->slowTo = p->jit = p->jit2 = p->wob = 0; p->vph = r.bi() * .5f + .5f; p->vRate = p->vDep = 1; p->n1 = p->n2 = p->n3 = p->n4 = 0;
        p->flat = p->bump = p->bloom = 0; p->tongue = 0; p->st = choose(in, key, loud); p->stretch = (1.35f - .85f * s.tongue) * (.93f + .14f * (r.bi() * .5f + .5f)); (void)low;
        p->hA = hold(in); p->hB = hold(in); p->hp = (r.bi() * .5f + .5f) * 70; p->hq = 0; p->hx = 0; p->hs = r.bi() > 0 ? 1.f : -1.f; p->hs2 = 1; if (p->hs < 0) p->hp += 40;
        /* CLEAN UP: a low note above a lower one leaves the ground to it, so deep chords stay clear */
        p->cut = 0; if (s.cleanUp > 0 && key < 62) for (auto &q : v) if (&q != p && q.on && q.gate && q.key < key) { p->cut = s.cleanUp * std::min(1.f, (62 - key) / 12.f); break; }
        colour(*p, false); std::memcpy(p->th, phases(in, (float)key), sizeof p->th); if (det != 0) for (int k = 0; k < K; ++k) p->th[k] += r.bi() * .5f;
        std::fill(p->a, p->a + K, 0.f); std::fill(p->to, p->to + K, 0.f);
        for (int k = 0; k < K; ++k) { p->w1[k] = r.bi() * .7f; p->w2[k] = 0; p->lag[k] = r.bi() * .05f; } }
    void noteOff(int key, int in = -1) { for (auto &p : v) if (p.on && p.gate && p.key == key && (in < 0 || p.in == in)) { p.gate = false; p.tRel = 0; } }
    /* a soloist plays out: at the same loudness he uses the upper half of the instrument's colours */
static float bright(float d, int in) { static const float A[NBRASS] = {.42f, .48f, .60f, .56f, .58f, .58f, .65f, .70f}; return 1.05f * std::pow(std::max(0.f, d), A[in]); }
    /* no note stands still: it opens, and lets go again */
    void arc(Lip &p) { p.arcUp = 1.6f + .9f * whim.bi(); p.arcT = .14f + .06f * whim.bi(); p.arcDn = 2.6f + 1.3f * whim.bi(); }
    void change(Lip &p) { const int leap = p.nKey - p.key; const float hz = mtof((float)p.nKey), old = p.f; p.key = p.nKey; p.ch = p.nCh; p.vel += (p.nVel - p.vel) * .9f; p.pend = false; p.gap = p.depth; p.glow = 1; p.scoop = -(16 + 26 * (whim.bi() * .5f + .5f)) * (leap > 0 ? 1.f : .6f); p.f = hz; const bool bone = p.in == TROMBONE || p.in == BASSBONE;
        p.fFrom = bone && std::abs(leap) < 8 ? hz * std::pow(old / hz, .55f) : hz; p.glide = bone ? 0.f : 1.f; p.glideT = .030f; p.tNote = 0; p.st = -1; arc(p); colour(p, false); p.x = 1; }
    static float lowness(float hz) { return clampf(std::sqrt(262.f / hz), .55f, 2.7f); }
    static float way(const Lip &p) { const float y = sm(p.glide); return y; }
    /* the level (dB) of overtone k at strength d (0..1.08), on the measured curve and a little beyond it */
    static float curve(const Sheet &S, int k, float d) { const float s = S.lv[0][k], m = S.lv[1][k], l = S.lv[2][k]; if (d < .2f) return s - (m - s) * (.2f - d) * 1.2f; if (d < .55f) return s + (m - s) * (d - .2f) / .35f; return m + (l - m) * (d - .55f) / .4f; }
    void block(Lip &p) {
        const float dt = CB / sr; if (p.late > 0) { p.late -= dt; std::fill(p.buf, p.buf + CB, 0.f); return; }
        auto &r = p.r; p.t += dt; p.tNote += dt; if (!p.gate) p.tRel += dt; const float low = lowness(p.f), life = .35f + 1.3f * s.life; auto dec = [&](float &x, float tau) { x *= std::exp(-dt / tau); };
        const float want = blow(p.ch, p.vel); if (p.pend) { p.pT += dt; if (p.pT >= p.pA) change(p); } p.dyn += (want - p.dyn) * (1 - std::exp(-dt / .025f)); const float loud = clampf(p.dyn, 0, 1);
        const bool held = p.gate || (p.solo && p.t < .10f);   /* no tongue is shorter than that */
        if (held) p.env += (1 - p.env) * (1 - std::exp(-dt / ((p.solo ? .0042f : .0022f) * std::pow(low, 1.7f)))); else p.env -= p.env * (1 - std::exp(-dt / ((p.solo ? .042f : .024f) * std::sqrt(low) * (1 + .4f * (1 - loud)))));
        float gapNow = 0, arcNow = 0; if (p.solo) { gapNow = p.pend ? p.depth * std::min(1.f, p.pT / p.pA) : p.gap; if (!p.pend) dec(p.gap, .0105f * std::sqrt(low)); dec(p.glow, .06f); dec(p.scoop, .016f * std::sqrt(low)); const float u = p.tNote; arcNow = p.arcUp * sm(u / p.arcT) - (p.arcUp + p.arcDn) * sm((u - p.arcT) / (1.1f + p.arcT)) + p.arcDn * .5f * sm((u - 1.4f) / 1.5f); }
        dec(p.flat, .034f * low); dec(p.bump, .06f * low); dec(p.dip, .020f * low); dec(p.tongue, .012f * std::sqrt(low)); p.fizz = p.fizz * std::exp(-dt * 130) + r.bi() * .5f;
        /* the curves: the beginning of a real note, and then the way a real player holds one */
        float dev[7]{}; const float ts = p.t / p.stretch; if (p.st >= 0 && ts < TGRID[NT - 1]) { int g = 0; while (g < NT - 2 && TGRID[g + 1] <= ts) ++g; const float f = (ts - TGRID[g]) / (TGRID[g + 1] - TGRID[g]); const auto &S = START[p.st]; for (int q = 0; q < 7; ++q) dev[q] = (S.v[q][g] + (S.v[q][g + 1] - S.v[q][g]) * f) * (q < 6 ? .3125f : 2.f); }
        { const float step = dt / .02f * (.8f + .4f * s.life); p.hp += p.hs * step; p.hq += p.hs2 * step; const float left = p.hs > 0 ? NH - 2 - p.hp : p.hp; if (left < 18 && p.hx <= 0) { p.hB = hold(p.in); p.hs2 = r.bi() > 0 ? 1.f : -1.f; p.hq = p.hs2 > 0 ? 0.f : (float)(NH - 2); p.hx = 1e-4f; }
          if (p.hx > 0) { p.hx += step / 16; if (p.hx >= 1) { p.hA = p.hB; p.hp = p.hq; p.hs = p.hs2; p.hx = 0; } }
          auto at = [&](int h, float x, int q) { x = clampf(x, 0, NH - 1.001f); const int n = (int)x; const auto &X = HELD[h].x[q]; return X[n] + (X[n + 1] - X[n]) * (x - n); };
          const float in = sm((p.t - .1f) / .35f) * life; for (int q = 0; q < 7; ++q) { const float a = at(p.hA, p.hp, q); dev[q] += in * (q < 6 ? .125f : .25f) * (p.hx > 0 ? a + (at(p.hB, p.hq, q) - a) * sm(p.hx) : a); } }
        p.jit += r.bi() * .20f - p.jit * dt * 30;
        /* vibrato: comes late, no two waves alike. The horn hardly has any */
        p.vph += dt * s.vibHz * p.vRate; if (p.vph >= 1) { p.vph -= 1; p.vRate = 1 + .08f * r.bi() * life; p.vDep = 1 + .28f * r.bi() * life; }
        const float own = p.in == HORN ? .45f : p.in >= TUBA ? .55f : 1, sv = own * s.vib * sm((p.tNote - .28f) / .7f) * sm((p.t - .3f) / .8f) * p.vDep, vb = std::sin(TAU * p.vph) + .15f * std::sin(2 * TAU * p.vph + .6f);
        p.x = std::min(1.f, p.x + dt / p.xT); p.glide = std::min(1.f, p.glide + dt / p.glideT);
        /* how strong this moment is, in dB beside the note: everything below follows it, the loudness and the colour */
        const float body = (p.solo ? 1.f : 1.5f) * sv * vb + arcNow + 2.f * p.bump - 4.5f * p.dip + (held ? 0 : -3 * (1 - p.env));
        const float d = clampf((p.solo ? bright(p.dyn, p.in) : p.dyn) + body / 20 * 1.5f, 0, 1.12f), level = (p.solo ? -20 + 19 * p.dyn : -23 + 22 * p.dyn) + body - gapNow, m = sm(p.x), hz = p.fFrom * std::pow(p.f / p.fFrom, way(p)), nyq = std::min(16500.f, sr * .44f), metal = (s.metal - .5f) * 5.f, e = std::max(p.env, 1e-5f), le = 8.685890f * std::log(e);
        static const float FIZZ[NBRASS] = {1.f, .7f, .32f, .7f, .8f, .55f, .85f, .85f};
        const float calm = 1.75f - .85f * loud, fizz = life * FIZZ[p.in] * (.35f + .65f * loud), sheen = -life * .30f * p.fizz * FIZZ[p.in] + (p.solo ? .32f * gapNow - .75f * p.glow * (1 - .8f * std::min(1.f, p.gap / 6)) : 0.f), vibHigh = p.solo ? 3.2f * sv * vb : 0.f;
        const float k1 = std::exp(-dt * 7), k2 = std::exp(-dt * 45); static const auto lg = [] { std::vector<float> q(K); for (int k = 0; k < K; ++k) q[(size_t)k] = std::log2(1.f + k); return q; }();
        for (int k = 0; k < K; ++k) {
            const float h = hz * (k + 1); if (h > nyq) { p.to[k] = 0; continue; }
            p.w1[k] = p.w1[k] * k1 + r.bi() * .17f; p.w2[k] = p.w2[k] * k2 + r.bi() * .40f;
            float x = curve(p.A, k, d); x += (curve(p.B, k, d) - x) * m;
            const float wide = std::min(1.f, .10f + .085f * k), L = lg[(size_t)k];
            x += p.pk[k] + level + le * (1 + std::min(1.2f, .05f * k)) + metal * (L - 1.5f) * (metal > 0 ? .55f + .5f * loud : 1.f) - sheen * L + (vibHigh != 0 ? vibHigh * std::min(1.f, .28f * k) : 0.f) + life * calm * wide * (2.0f * p.w1[k] + 1.6f * p.w2[k]) + dev[knotI[k]] + (dev[knotI[k] + 1] - dev[knotI[k]]) * knot[k] - (h < 330 ? p.cut * 9 * std::min(1.f, (330 - h) / 180) : 0) + fizz * wide * 2.3f * r.bi() + (std::sin(TAU * (p.vph + p.lag[k])) - vb) * .6f * sv * (k ? 1 : 0) + (held ? 0 : -L * (p.solo ? 1.8f : 3.f) * (1 - e));
            p.to[k] = dbg(x) * clampf((nyq - h) / 2500, 0, 1); }
        const float cents = p.det + dev[6] + life * (1.1f * p.jit + 1.2f * p.fizz * FIZZ[p.in]) + (p.in == TROMBONE || p.in == BASSBONE ? 15.f : 11.f) * sv * vb + p.flat + p.scoop + (p.solo && p.pend ? -25 * p.pT / p.pA : 0) + (held ? 0 : -14 * (1 - e));
        const float inc = hz * std::exp2(cents / 1200 + bent(p.ch) / 12) / sr;
        /* 96 overtones, eight at a time; the phase is exact at every block, so nothing drifts */
        float out[CB]{}; const float w0 = TAU * (float)p.ph, dw = TAU * inc;
        for (int k = 0; k < K; k += 8) {
            float c[8], q[8], rc[8], rs[8], a[8], da[8]; bool any = false;
            for (int j = 0; j < 8; ++j) { const float n = (float)(k + j + 1), ph = n * w0 + p.th[k + j]; c[j] = std::cos(ph); q[j] = std::sin(ph); rc[j] = std::cos(n * dw); rs[j] = std::sin(n * dw); a[j] = p.a[k + j]; da[j] = (p.to[k + j] - a[j]) / CB; any |= a[j] > 1e-7f || p.to[k + j] > 1e-7f; p.a[k + j] = p.to[k + j]; }
            if (!any) continue;
            for (int i = 0; i < CB; ++i) { float o = 0; for (int j = 0; j < 8; ++j) { a[j] += da[j]; o += a[j] * c[j]; const float x = c[j] * rc[j] - q[j] * rs[j]; q[j] = q[j] * rc[j] + c[j] * rs[j]; c[j] = x; } out[i] += o; } }
        /* the air: little of it, dark, it goes with the wave. And the tongue: a short, dull puff before the tone stands */
        const float ga = dbg(level + le + std::min(0.f, dev[1]) - 39 + 22 * (s.air - .4f)) * 5.f, gt = dbg(-23 + 22 * p.dyn - 27) * p.tongue * sm(p.t / .006f) * 9.f, wa = clampf(TAU * std::min(2600.f, hz * 4 + 300) / sr, 0, .6f), wt = clampf(TAU * std::min(1500.f, 300 + 2 * hz) / sr, 0, .6f);
        for (int i = 0; i < CB; ++i) { const float n = r.bi(); p.n1 += wa * (n - p.n1); p.n2 += wa * (p.n1 - p.n2); p.n3 += wt * (n - p.n3); p.n4 += wt * (p.n3 - p.n4); const float pulse = std::cos(w0 + dw * i); p.breath += (ga - p.breath) * .01f; p.spit += (gt - p.spit) * .02f; out[i] += (p.n2 * p.breath * (1 + .6f * pulse) + (p.n4 - .35f * p.n2) * p.spit); p.tail *= .996f; p.buf[i] = p.gain * (p.solo ? .78f : 1.414f) * out[i] + p.tail; }
        p.ph += (double)inc * CB; p.ph -= std::floor(p.ph); p.last = p.buf[CB - 1];
        if (!held && p.tRel > .1f && p.env < 2e-5f) p.on = false; }
    float tick(Lip &p) { if (p.at >= CB) { p.at = 0; block(p); } return p.buf[p.at++]; }
    void render(float *L, float *R, int n) {
        bool any = false; for (auto &p : v) any |= p.on; if (any) still = 0; else if (still > (int)(sr * .4f)) { if (!clean) { rev.clear(); for (auto &h : hall) h.clear(); stage.clear(); guard.clear(); clean = true; } std::fill(L, L + n, 0.f); std::fill(R, R + n, 0.f); return; }
        clean = false; rev.set(sr, s.size, .25f, .5f, .30f); const float dry = std::cos(s.room * PI / 2), wet = std::sin(s.room * PI / 2);
        float pl[N], pr[N]; for (int j = 0; j < N; ++j) { pl[j] = std::sqrt(.5f * (1 - v[j].pan)); pr[j] = std::sqrt(.5f * (1 + v[j].pan)); }
        for (int i = 0; i < n; ++i) { float l = 0, r = 0, g[3]{};
            for (int j = 0; j < N; ++j) if (v[j].on) { float x = tick(v[j]); if (!std::isfinite(x)) { v[j].on = false; x = 0; } l += x * pl[j]; r += x * pr[j]; g[j % 3] += x; }
            sag.set(s.sag); sag.run(l, r); float el = 0, er = 0; for (int h = 0; h < 3; ++h) { float a, b; hall[h].run(g[h], a, b); if (h & 1) std::swap(a, b); el += a; er += b; }
            const float x[2] = {l, r}; float y[2]; stage.run(x, y); l += .35f * el + s.stage * y[0]; r += .35f * er + s.stage * y[1]; float wl, wr; rev.run(l, r, wl, wr, 1); l = (l * dry + wl * wet) * s.volume; r = (r * dry + wr * wet) * s.volume;
            guard.run(l, r); L[i] = l; R[i] = r; if (std::fabs(l) + std::fabs(r) > 2e-6f) still = 0; else ++still; } }
};
}
