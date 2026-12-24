/* SPDX-License-Identifier: MPL-2.0
 * HEILIGS BLECHLE - the instrument itself. Nothing is painted here: breath pushes against a pair of lips, they beat open and shut, puffs of air shoot
 * into a tube, the tube answers and tells the lips when to open again. In a loud tone the wave steepens on its way to the bell (that is the metal).
 *   lips   one mass on a spring, opening outwards, with a hard stop where they meet
 *   tube   its resonances (complex, exact step), all of them move when a slide is drawn or a valve goes down
 *   bell   what gets out: hardly any of the lows, everything above the cut-off */
#pragma once
#include "base.h"
#include <complex>
namespace hb { namespace lips {
constexpr int M = 16, OS = 2;
struct Make {        /* one kind of instrument */
    float open;      /* the open tube's ground tone, MIDI */
    float zc;        /* resistance of the bore, 1e6 Pa s/m3 */
    float peak;      /* height of the resonances against zc */
    float q0, qs;    /* sharpness at the ground tone and how it grows */
    float cut;       /* the bell lets everything out above this, Hz */
    float zeta;      /* how much air the lips let through against what the tube takes */
    float cut2;      /* and a second, gentler step in the bell, Hz */
    float ql;        /* the lips' own ringing */
    float pm;        /* the pressure that doubles their opening, Pa: high notes tighten the lips, so everything stays in proportion */
    float p0, p1;    /* breath from pianissimo to fortissimo, Pa at 200 Hz */
    float brass;     /* length over which the wave steepens, s/Pa * 1e-8 */
};
struct Tube { float fr[M]; };
struct Voice {
    float sr = 96000, dt = 1 / 96000.f; Make k{}; Rng r;
    float cr[M]{}, ci[M]{}, er[M]{}, ei[M]{}, g[M]{}; int modes = M;
    float x = 0, v = 0, pm = 0, U = 0, p = 0, wl = 1000, x0 = 1e-4f, hp = 0, hx = 0, hp2 = 0, hx2 = 0, lp = 0, lp2 = 0, n1 = 0, n2 = 0, n3 = 0, airC = .12f, turb = .1f, last = 0; Delay line; float out = 0, open = 0, leak = 0; int aim = 0; float hold = 0, urge = 0, seed = 0;   /* aim: the partial the player's mouth supports (a real one shapes the throat for it), how firmly */
    void init(float rate) { sr = rate * OS; dt = 1 / sr; line.init((int)(sr * .012f)); clear(); }
    void clear() { std::fill(cr, cr + M, 0.f); std::fill(ci, ci + M, 0.f); x = v = U = p = hp = hx = hp2 = hx2 = lp = lp2 = n1 = n2 = n3 = last = out = 0; line.clear(); }
    /* semis: the tube's ground tone right now (moves with slide and valves); loss: extra losses while a valve stands half way */
    void tube(float ground, float loss) { const float f0 = mtof(ground); modes = 0; for (int i = 0; i < M; ++i) { const int n = i + 1; float f = f0 * n; if (n == 1) f *= .72f; /* the pedal resonance lies too low, as on every real one */ if (f > k.cut * 1.9f || f > sr * .2f) break; const float damp = 1 / (1 + std::pow(f / k.cut, 4.f)), q = k.q0 * std::pow(f / 100.f, k.qs) * (.25f + .75f * damp) / (1 + 4 * loss), w = TAU * f, a = w / (2 * q), z = k.zc * 1e6f * k.peak * damp * (n == 1 ? .8f : 1.f) * (!aim ? 1.f : (1 - .2f * hold) * (n == aim ? 1 + .4f * hold : std::abs(n - aim) == 1 ? 1 - .8f * hold : 1.f)); const float e = std::exp(-a * dt); er[i] = e * std::cos(w * dt); ei[i] = e * std::sin(w * dt); g[i] = z * a * dt; /* peak impedance z = g/(a dt) */ modes = n; } }
    /* the tongue lets go: the dammed-up air kicks lips and tube at once, in step with each other */
    void kick(float amount, float hz) { puff = amount; puffT = 0; puffD = 1 / std::max(8.f, .5f * sr / hz); }
    float way = 200; float puff = 0, puffT = 1, puffD = 0;
    float tick(float breath) {
        pm = breath;
        for (int o = 0; o < 1; ++o) {
            /* what the tube still holds from before */
            float ps = 0, gs = 0; for (int i = 0; i < modes; ++i) { const float a = cr[i] * er[i] - ci[i] * ei[i], b = cr[i] * ei[i] + ci[i] * er[i]; cr[i] = a; ci[i] = b; ps += a; gs += g[i]; }
            if (puffT < 1) { const float w = std::sin(PI * puffT) * PI * .5f * puffD * puff; puffT += puffD; for (int m = aim, j = 0; m > 0 && m <= M && j < 3; m += aim, ++j) cr[m - 1] += w * k.pm * .75f / (1 + 2.f * j); x += w * 1.2f; }
            /* y = opening against rest. Everything in units of the lips' own pressure */
            const float dp = (pm - p) / k.pm; /* p: an instant ago, the lips are far too heavy to notice */ float acc = -wl / (k.ql * (1 - .4f * hold) * (1 + urge)) * v - wl * wl * (x - 1) + wl * wl * dp; if (x < 0) acc += -4 * wl * wl * x - 2.f * wl * v; v += acc * dt; x += v * dt; x = clampf(x, -3.f, 30.f);
            open = std::max(0.f, x); n1 = r.bi(); n3 += airC * (n1 - n3); n2 += airC * (n3 - n2);
            /* the flow and the pressure it makes in the tube at once (otherwise the air chatters when the pressure turns): q = R c y + y^2 */
            const float c = k.zeta * (1 + urge) * k.pm / (k.zc * 1e6f) * open * (1 + turb * n2 * .8f / std::sqrt(airC)), q = (pm - 2 * ps) / k.pm, h = std::max(0.f, c) * gs / k.pm, y = std::sqrt(h * h + std::fabs(q)) - h; U = c * (q >= 0 ? y : -y);
            for (int i = 0; i < modes; ++i) cr[i] += g[i] * U; p = 2 * (ps + gs * U); }
        const float fwd = .5f * (p + k.zc * 1e6f * U); return fwd; }
    /* the way to the bell: loud peaks travel faster and catch up with the troughs */
    float bell(float fwd) { line.push(fwd); /* a wave can get as steep as a wall, but it cannot fall over */ const float goal = clampf(sr * (.0035f - k.brass * 1e-8f * lp2), 2, sr * .0068f), d = way + clampf(goal - way, -.6f, .6f); way = d; lp2 += .6f * (fwd - lp2); const float y = line.read(d); const float c = std::exp(-TAU * k.cut / sr); hp = c * (hp + y - hx); hx = y; const float c2 = std::exp(-TAU * k.cut2 / sr); hp2 = c2 * (hp2 + hp - hx2); hx2 = hp; return hp2; }
};
} }
