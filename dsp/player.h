/* SPDX-License-Identifier: MPL-2.0
 * HEILIGS BLECHLE - the one who blows. Holds the breath, the tongue, the lips, the slide or the valves and an ear, and does with them what a player
 * does; what it sounds like is the business of lips.h.
 *   beginning  the air is dammed up behind the tongue, shoots into the tube, the lips are never quite right at first and find the note
 *   bound      valves: each finger at its own time, the air falters while a valve stands half way, the lips jump over the partials in between.
 *              slide: the arm really pulls, a soft tongue hides some of it
 *   ear        hears its own pitch and draws it right, slowly */
#pragma once
#include "lips.h"
namespace hb {
constexpr int NB = 11; constexpr float BAND[NB] = {90, 180, 300, 450, 650, 900, 1250, 1800, 2600, 3800, 6000}; constexpr float BQ = 1.6f;   /* the body: eleven bells, dB */
struct Kind { lips::Make m; float a, g1, g2, g3, gain; bool slide, thumb; float heavy, top; /* Hz: above this the player's own instrument gives nothing any more */ float eq[NB]; };
struct Tuned { float off[4], lev[4]; };   /* by breath: semitones above the plain resonance, loudness of the bare tone in dB */
struct Bq { float b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0; void peak(float f, float db, float q, float sr) { const float A = std::pow(10.f, db / 40), w = TAU * std::min(f, sr * .45f) / sr, al = std::sin(w) / (2 * q), c = std::cos(w), n = 1 / (1 + al / A); b0 = (1 + al * A) * n; b1 = -2 * c * n; b2 = (1 - al * A) * n; a1 = b1; a2 = (1 - al / A) * n; } float run(float x) { const float y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } void clear() { x1 = x2 = y1 = y2 = 0; } };
constexpr float URGE = 1.4f, KICK = .85f;
/* How much a held note of a real player moves, in dB: together, and every partial for itself; slow (about 1 Hz), middle (6 Hz), quick (25 Hz). Pitch in cents.
   Measured on held notes. Without it a tone, however well its colour fits, is a frozen one: the ear knows at once. */
struct Alive { float all[3], own[3], cents; };
inline Alive alive(float heavy, bool thumb, bool slide, float top) { if (thumb) return {{.6f, .8f, .4f}, {2.0f, 2.1f, 1.4f}, 3.f}; if (slide) return {{.32f, .32f, .17f}, {.6f, .75f, .42f}, 2.6f}; if (heavy > 1.6f) return {{.5f, .5f, .6f}, {1.0f, 1.3f, 1.4f}, 5.f}; if (heavy > 1.03f) return {{.8f, .7f, .6f}, {1.5f, 1.8f, 1.1f}, 4.f}; (void)top; return {{.45f, .5f, .17f}, {.75f, .75f, .38f}, 3.8f}; }
struct Habits { float tongue = .6f, slide = .5f, life = .5f, vib = .2f, vibHz = 5, air = .4f, metal = .5f, knock = .5f; bool alone = true; };
struct Blower {
    static constexpr int STEP = 16;
    const Kind *k = nullptr; lips::Voice v; float sr = 48000; Rng r; Habits h; Bq eq[NB];
    int key = 60, down = 0, part = 1; float dyn = .6f, to = .6f, bend = 0, cents = 0, vibR = 1, thud = 0, th1 = 0, th2 = 0, th3 = 0, upT = 1, longT = 1, fall = 0, swell = 0, growAt = .45f, tiltG = 1, tiltS = 1, tz = 0, tc = .1f, u1 = 0, u2 = 0, uc = 1; Alive al{}; static constexpr int NP = 8; Bq part_[NP]; float live[NP + 2][3]{}, sway = 1, swayS = 1, wander = 0; int lt = 0; float mute[NB]{}, wob = 0, wobT = 9, wobHz = 28, phrase = 0, sip = 0, sipT = 9, sipL = .4f, s1 = 0, s2 = 0, s3 = 0; 
    float ground = 34, breath = 0, want = 0, lipKey = 60, loss = 0, flow = 0, flow2 = 0, ear = 0, earFast = 0, stop = 1, over = 0, t = 0, tn = 0, tr = 0, fluff = 0, air = 0;
    /* a change under way */
    bool on = false, gate = false, moving = false, soft = false, hard = false; float mt = 0, len = .08f, g0 = 0, g1 = 0, l0 = 0, l1 = 0, lt0 = 0, lt1 = .03f, vs[4]{}, vl[4]{}, dipAt = 0, wobAt = 9, dipLen = .04f, dip = 0; int va = 0, vb = 0, nKey = 0, nDown = 0, nPart = 1; float nDyn = 0, restAt = 0;
    float vph = 0, drift = 0, driftTo = 0, dT = 0, shake = 0, shake2 = 0; bool kicked = true; int n = 0; float last = 0, lastX = 0; double since = 0; float aimHz = 260; float hz = 0; int seen = 0;
    float roll() { return r.bi() * .5f + .5f; }
    void init(float s, uint32_t seed) { sr = s; v.init(s); v.r.s = seed * 7919u + 13u; r.s = seed * 104729u + 7u; for (int i = 0; i < 5; ++i) r.bi(); on = false; }
    /* m: what a mute takes away and adds, dB per band; metal: how soon the wave steepens */
    void take(const Kind &q, const float *m = nullptr, float metal = .5f) { k = &q; al = alive(q.heavy, q.thumb, q.slide, q.top); v.k = q.m; v.k.brass *= std::exp2((metal - .5f) * 2.2f); uc = 1 - std::exp(-TAU * q.top / sr); v.turb = .005f; v.airC = clampf(.13f / (q.heavy * q.heavy) * 48000 / sr, .02f, .3f); for (int i = 0; i < NB; ++i) eq[i].peak(BAND[i], q.eq[i] + (m ? m[i] : 0.f) + (metal - .5f) * (i < 5 ? -1.f : 1.2f * (float)(i - 4)), BQ, sr); }
    /* no note stands still: it settles, and a long one grows again */
    void shape() { const float w = .5f + h.life; upT = .05f + .12f * roll(); fall = w * (.02f + .05f * roll()); swell = w * (.02f + .06f * roll()); if (k->slide) fall *= 1.3f, swell *= .25f; else if (k->heavy < 1.2f) fall *= .15f, swell = w * (.05f + .07f * roll()); longT = .7f + .8f * roll(); growAt = .45f; if (k->heavy < 1.2f) growAt = .04f, longT *= .55f; else if (k->thumb) { /* the horn sings in arches */ fall = w * (.02f + .02f * roll()); swell = w * (.13f + .08f * roll()); growAt = .02f; longT = .45f + .5f * roll(); } else if (k->heavy > 1.6f) { fall = w * (.09f + .06f * roll()); swell *= .4f; upT = .10f; } }
    struct F { int d, n; };
    F finger(int key_, int from) const { F b{0, 1}; float best = 1e9f; const bool horn = k->thumb; for (int d = horn ? -5 : 0; d <= (horn ? 6 : 15); ++d) for (int m = 2; m <= 16; ++m) { if (m == 7 || m == 11 || m == 13 || m == 14) continue; const float off = std::fabs(k->m.open + 12 * std::log2((float)m) - d - key_); if (off > .45f) continue; const float c = off * 6 + (d > 6 ? 3.f : 0.f) /* the fourth valve, the trigger */ + (horn && key_ >= 60 && d < 0 ? -1.2f : horn && d < 0 ? 1.f : 0.f) + (k->slide ? .25f * d + .55f * std::abs(d - from) : .35f * std::fabs((float)(d < 0 ? d + 5 : d))) + (m > 10 ? 1.f : 0); if (c < best) best = c, b = {d, m}; } if (best > 1e8f) { b.d = std::min(6, std::max(0, (int)std::lround(k->m.open - key_))); b.n = 1; } return b; }
    float level(float d) const { d = d < .85f ? std::max(0.f, d) : .85f + .15f * (1 - std::exp(-(d - .85f) / .15f));   /* fortissimo is a wall, one leans on it */ const float a = std::log(k->g1), b = std::log(k->g2), c = std::log(k->g3); return std::exp(d < .5f ? a + (b - a) * d * 2 : b + (c - b) * (d - .5f) * 2); }
    const Tuned *tune = nullptr;   /* 128 keys: how far the tone lies above the plain resonance, by breath */
    float offset(int key_, float d) const { if (!tune) return 1.f; const float p = clampf(d, 0, 1) * 3; const int i = std::min(2, (int)p); const Tuned &q = tune[std::min(127, std::max(0, key_))]; return q.off[i] + (q.off[i + 1] - q.off[i]) * (p - i); }
    /* whisper to blare: 20 dB, the colour does the rest */
    float makeup(int key_, float d) const { if (!tune) return 1e-3f; const float p = clampf(d, 0, 1) * 3; const int i = std::min(2, (int)p); const Tuned &q = tune[std::min(127, std::max(0, key_))]; return std::pow(10.f, .05f * (-2 - 13 * (1 - clampf(d, 0, 1.1f)) - (q.lev[i] + (q.lev[i + 1] - q.lev[i]) * (p - i)))); }
    float amp = 0, ampS = 0;
    void begin(int key_, float dyn_, bool tongued = true) {
        const F f = finger(key_, k->slide ? down : 0); key = key_; down = f.d; part = f.n; dyn = to = dyn_; shape(); on = gate = true; moving = false; t = tn = 0; tr = 0;
        const float w = .35f + h.life; g0 = g1 = ground = -(float)down; lipKey = (float)key + (1.1f * r.bi() - .15f) * w * .55f; fluff = lipKey - key; stop = 1; over = (.12f + .40f * h.tongue * dyn * (1.25f - .6f * dyn)) * (part >= 7 ? .5f : 1.f) * (.75f + .5f * roll()); restAt = .001f + .003f * roll(); kicked = false; earFast = 0; ear *= .4f; if (!tongued) over = 0; air = 1; if (k->slide) { /* the breath builds up: dark first, full after some 80 ms */ over = -(.20f + .10f * roll()) * (1.15f - .4f * h.tongue); fluff *= .3f; settle(.45f); } else if (k->heavy < 1.2f) { over = -(.16f + .10f * roll()) * (1.2f - .5f * h.tongue); fluff = (part <= 3 ? -.75f : .55f) * (.4f + h.life) * (.5f + .8f * roll()); } else if (k->heavy > 1.35f) { /* the big ones: the air has a long way to go, the note swells into being */ over = -(.40f + .12f * roll()) * (1.2f - .5f * h.tongue); fluff *= .5f; } else over = -(.10f + .12f * roll()) * (1.3f - .8f * h.tongue); sipT = 9; }
    /* the lips land a little beside the note and swing into it */
    void settle(float a) { wob = a * (.5f + h.life) * (roll() < .75f ? 1.f : -1.f) * (.7f + .8f * roll()); wobT = 0; wobHz = 24 + 9 * roll(); }
    void slurTo(int key_, float dyn_, bool tongued) {
        const F f = finger(key_, down); nKey = key_; nDown = f.d; nPart = f.n; nDyn = to = dyn_; gate = true; const float leap = std::fabs((float)(key_ - key)), H = k->heavy, w = .3f + h.life;
        g0 = ground; g1 = -(float)f.d; l0 = lipKey; l1 = (float)key_ + r.bi() * .35f * w; moving = true; mt = 0; soft = !tongued; hard = false; const float quick = tn < .16f ? .7f : 1.f;
        if (k->slide) { /* the arm goes first and takes the old note with it, then a soft tongue, and it may arrive late */
            const float way = std::fabs(g1 - g0), run = way < .3f ? 0.f : 1.f; dipAt = run * h.slide * (.080f + .035f * roll()) * quick; dipLen = (.046f + .016f * roll()) * (quick < 1 ? .8f : 1.f); len = way < .3f ? .02f : (.055f + .013f * way + h.slide * (.030f + .075f * roll())) * quick; len = std::max(len, dipAt * 1.25f);
            lt0 = dipAt + dipLen * .30f; lt1 = lt0 + .012f; dip = tongued ? .95f : .74f + .12f * roll(); soft = false; wobAt = lt1; }
        else { static const int V[11] = {0, 2, 1, 3, 6, 5, 7, 9, 12, 14, 13}; auto press = [&](int d) { return d < 0 ? 8 | (d == -4 ? 2 : d == -3 ? 1 : d == -2 ? 4 : d == -1 ? 6 : 0) : V[std::min(d, 10)]; }; va = press(down); vb = press(f.d); len = 0; for (int i = 0; i < 4; ++i) { vs[i] = (.012f * roll()) * w * H; vl[i] = (.014f + .012f * roll()) * H; if ((va ^ vb) >> i & 1) len = std::max(len, vs[i] + vl[i]); } lt0 = (.002f + .010f * roll()) * H; lt1 = lt0 + (.013f + .0016f * leap + .008f * roll()) * H; len = std::max(len, lt1); dipLen = (.030f + .0022f * leap + .010f * roll()) * H; if (tongued) dipLen = (.055f + .022f * roll()) * H * quick; dipAt = .004f * roll(); dip = tongued ? .97f : std::min(.72f, .22f + .035f * leap + .16f * roll()); }
        len = std::max(len, dipAt + dipLen); }
    void release() { gate = false; tr = 0; }
    static float ease(float x) { x = clampf(x, 0, 1); return x * x * x * (10 - 15 * x + 6 * x * x); }
    /* three clocks for each of them, no two alike */
    void breathe(float dt) { static const float tau[3] = {.16f, .027f, .0075f}; for (auto &q : live) for (int i = 0; i < 3; ++i) { const float e = std::exp(-dt / tau[i]); q[i] = q[i] * e + std::sqrt((1 - e * e) * 3.f) * r.bi(); }
        const float w = h.life * 1.8f, wild = 1 + 1.6f * std::exp(-tn / .07f) * (tn > 0 ? 1.f : 0.f); float a = 0; for (int i = 0; i < 3; ++i) a += live[NP][i] * al.all[i]; sway = std::pow(10.f, .05f * w * a); wander = w * al.cents * .01f * (.75f * live[NP + 1][0] + .6f * live[NP + 1][1] + .25f * live[NP + 1][2]);
        const float f0 = mtof(lipKey + bend); for (int j = 0; j < NP; ++j) { float d = 0; for (int i = 0; i < 3; ++i) d += live[j][i] * al.own[i]; const float f = f0 * (float)(j < 6 ? j + 1 : j == 6 ? 8 : 11); const float x1 = part_[j].x1, x2 = part_[j].x2, y1 = part_[j].y1, y2 = part_[j].y2; if (f < sr * .4f) part_[j].peak(f, clampf(w * wild * d * 1.15f, -9, 9), (float)(j + 1) * (j < 6 ? 1.15f : .5f), sr); part_[j].x1 = x1; part_[j].x2 = x2; part_[j].y1 = y1; part_[j].y2 = y2; } }
    void control() {
        const float dt = STEP / sr; if (++lt >= 3) { lt = 0; breathe(3 * dt); } t += dt; tn += dt; loss = 0; float shut = 0;
        if (moving) { mt += dt; const float u = mt / len;
            if (k->slide) ground = g0 + (g1 - g0) * std::pow(clampf(u, 0, 1) * clampf(u, 0, 1) * (3 - 2 * clampf(u, 0, 1)), .85f);
            else { const float drop[4] = {2, 1, 3, k->thumb ? -5.f : 5.f}; float g = 0; bool mid = false; for (int i = 0; i < 4; ++i) { const int a = va >> i & 1, b = vb >> i & 1; float q = (float)a; if (a != b) { q = clampf((mt - vs[i]) / vl[i], 0, 1); if (q >= 1 && mt - dt < vs[i] + vl[i]) { thud = (b ? 1.f : .55f) * (.7f + .6f * roll()); v.kick(.10f, 900); } /* the piston lands: felt on brass, and the air column feels it */  q = q * q; /* a finger, then a spring: slow off, fast home */ const float half = 4 * q * (1 - q); loss = std::max(loss, half * .8f); mid |= half > .3f; q = a + (b - a) * (q > .5f ? 1.f : q * .5f); } g += drop[i] * q; } ground = -g; }
            const float over_ = ease((mt - lt0) / std::max(.004f, lt1 - lt0));
            if (k->slide) { const float a = (float)key + (ground + (float)down), b = (float)nKey + (ground + (float)nDown); lipKey = a + (b - a) * over_; if (mt >= wobAt) { wobAt = 9; settle(.55f); } } else lipKey = l0 + (l1 - l0) * over_;
            const float d = (mt - dipAt) / dipLen; if (d > 0 && d < 1) shut = dip * (d < .35f ? ease(d / .35f) : 1 - ease((d - .35f) / .65f));
            if (mt >= len) { moving = false; key = nKey; down = nDown; part = nPart; dyn += (nDyn - dyn); ground = -(float)down; tn = k->slide ? std::max(0.f, mt - lt1) : 0; fluff = lipKey - key; earFast = 0; shape(); } else if (mt > lt1) dyn += (nDyn - dyn) * .08f; }
        else lipKey = key + fluff * std::exp(-tn / (k->heavy < 1.2f ? (fluff < 0 ? .045f : .016f) : .045f * k->heavy));
        if (!moving) dyn += (to - dyn) * dt / .030f;
        float swing = 0; if (wobT < .2f) { wobT += dt; swing = wob * std::exp(-wobT / .024f) * std::cos(TAU * wobHz * wobT); }
        /* breath: dammed up, let go, settles. Nobody holds it perfectly still */
        dT -= dt; if (dT < 0) { dT = .15f + .5f * roll(); driftTo = r.bi(); } drift += (driftTo - drift) * dt / .22f; shake += (r.bi() - shake) * .06f; shake2 += (shake - shake2) * .10f;
        const float vibIn = clampf((tn - .35f) / .6f, 0, 1) * h.vib; vph += dt * h.vibHz * vibR * (1 + .10f * drift); vph -= std::floor(vph); const float vib = std::sin(TAU * vph) * vibIn;
        const float arc = -fall * ease((tn - upT) / .45f) + (fall + swell) * ease((tn - growAt) / longT) - swell * ease((tn - .5f - longT) / 1.6f);
        const float full = level(dyn + arc + .035f * h.life * drift) * (1 + h.life * (.08f * shake2 + .02f * shake)) * (1 + .13f * vib);
        if (gate) { const float up = t < restAt ? 0 : 1 - std::exp(-(t - restAt) / (.0035f + (.010f - .008f * h.tongue) * k->heavy * (1.2f - .6f * dyn))); want = full * up * (1 + over * std::exp(-(t - restAt) / (k->slide ? .034f : k->heavy < 1.2f ? .10f : k->heavy > 1.35f ? .038f * k->heavy : .055f))) * (1 - shut); }
        else { tr += dt; const float T = (.030f + .03f * h.life) * k->heavy; want = full * std::max(0.f, 1 - tr / (T * 2.2f)); want *= want / full; if (sip <= 0 && phrase > 1.6f && h.alone && tr > .13f) { sip = (.6f + .5f * roll()) * (.3f + h.air); sipT = 0; sipL = .30f + .16f * roll(); phrase = 0; } if (tr > (sipT < sipL ? 1.2f : .7f)) { on = false; sip = 0; phrase = 0; } }
        if (gate) phrase += dt;
        breath += (want - breath) * .45f;
        { /* more breath, more metal: in every moment, so a note begins dark and opens */ const float d = dyn + arc - .5f + .45f * (std::min(1.1f, want / full) - 1); tiltG = std::pow(10.f, .05f * clampf((d > 0 ? k->thumb ? 24.f : 14.f : 11.f) * d, -9, 11)); tc = 1 - std::exp(-TAU * 850 / (k->heavy * k->heavy) / sr); }
        air *= std::exp(-dt / (.022f * k->heavy)); v.turb = (.4f + 1.5f * h.air) * (.005f + .30f * air * (gate ? 1 : 0) + .15f * shut);
        amp += (makeup(moving && mt > .5f * (lt0 + lt1) ? nKey : key, dyn + arc) - amp) * (t < .01f ? 1.f : .06f);
        /* the ear */
        const float target = mtof((float)key + bend + cents + wander + .35f * vib); aimHz = moving ? 1500.f : target; if (!moving && gate && seen > 3 && tn > (k->slide ? .075f : .035f) && hz > 20) { const float c = 12 * std::log2(target / hz); if (std::fabs(c) < 1.6f) { const float q = dt / (tn < .25f ? .05f : .16f); ear = clampf(ear + c * q, -1.6f, 1.6f); } }
        const float still_ = gate ? 1 - .9f * shut : clampf(want / full, 0, 1), o = offset(moving && mt > lt1 ? nKey : key, dyn) * std::sqrt(still_);   /* what rings on without the lips rings on the note, it does not sink */ const int m = moving && mt > .5f * (lt0 + lt1) ? nPart : part;
        const float gm = k->m.open + ground - o + ear + bend + cents + wander + .28f * vib + .6f * swing; { const float per = 1 / target, q = gate ? std::max(0.f, tn - restAt * (t < .2f)) : 9.f; v.urge = t < .25f ? URGE * eager(part) * std::exp(-q / (.012f + 1.5f * per)) : 0; } fit(gm); v.aim = m; v.hold = grip(m); v.tube(gm + just, loss); if (!kicked && t >= restAt) { kicked = true; v.kick(KICK * (k->heavy > 1.6f ? 1.4f : 1.f) * (part <= 2 ? 1.7f : part >= 7 ? .55f : 1.f) * (.6f + .5f * h.tongue) * (.5f + dyn), target); } v.wl = TAU * mtof(lipKey - o + ear + bend + cents + wander + .35f * vib + swing) * ratio(m); }
    /* high up the partials crowd together: the lips have to aim closer */
    float ratio(int m) const { return 1 - (1 - k->a) * std::min(1.f, 4.5f / (float)m); }
    static float eager(int m) { return m <= 2 ? 2.6f : m == 3 ? 1.25f : m >= 7 ? .45f : 1.f; }
    static float grip(int m) { return clampf((m - 3) / 3.f, 0, 1); }
    float just = 0; void fit(float) { const int kk = moving ? (mt > .5f * (lt0 + lt1) ? nKey : key) : key, d = moving ? (mt > .5f * (lt0 + lt1) ? nDown : down) : down, p = moving ? (mt > .5f * (lt0 + lt1) ? nPart : part) : part; const float w = (float)kk - (k->m.open - d + 12 * std::log2((float)p)); just += (w - just) * .2f; }
    float tick() {
        if (!on) return 0; if (n-- <= 0) { n = STEP - 1; control(); }
        float s = 0; for (int o = 0; o < lips::OS; ++o) { flow += .02f * (breath - flow); flow2 += .02f * (flow - flow2); s += v.bell(v.tick(flow2 * k->m.pm)); } s /= lips::OS;
        /* the ear counts the lips' beats */
        since += 1; if (last <= .5f && v.x > .5f && since > .7f * sr / std::max(25.f, aimHz)) { const float per = (float)since; const float f = sr / per; if (hz < 20 || std::fabs(std::log2(f / hz)) > .25f) { hz = f; seen = 0; } else { hz += (f - hz) * .15f; ++seen; } since = 0; } last = v.x;
        for (auto &q : eq) s = q.run(s); for (auto &q : part_) s = q.run(s); swayS += .02f * (sway - swayS); s *= swayS; tiltS += .003f * (tiltG - tiltS); tz += tc * (s - tz); s = tz + (s - tz) * tiltS; u1 += uc * (s - u1); u2 += uc * (u1 - u2); s = u2; return s * k->gain * (ampS += .004f * (amp - ampS)) + knock() + sigh(); }
    /* after a long phrase the lungs want air: heard, not loud */
    float sigh() { if (sipT >= sipL) return 0; sipT += 1 / sr; const float u = sipT / sipL, e = std::sin(PI * u) * (.35f + .65f * u), n = r.bi() * e * sip; const float c = (.16f + .13f * u) * 48000 / sr; s1 += c * (n - s1); s2 += c * (s1 - s2); s3 += .06f * 48000 / sr * (s2 - s3); return (s2 - s3) * .085f; }
    float knock() { if (thud < 1e-4f) return 0; const float x = r.bi() * thud; thud *= 1 - 1 / (.0035f * sr * std::sqrt(k->heavy)); th1 += .16f * (x - th1); th2 += .16f * (th1 - th2); th3 += .035f * (th2 - th3); return (th2 - th3) * .11f * h.knock; }
};
}
