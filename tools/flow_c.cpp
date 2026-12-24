// g++ -std=c++17 -O3 -ffast-math -fno-finite-math-only -shared -fPIC flow_c.cpp -o libflow.so
#include "../dsp/brass.h"
#include "../dsp/flow.h"
using namespace hb;
struct E { flow::Bank b; flow::Band p; };
extern "C" { void *mk(float sr) { auto *e = new E; e->p.prepare(sr); return e; } void del_(void *e) { delete (E *)e; }
void bank(void *e, int i, const int16_t *x, int n) { auto &q = *(E *)e; q.b.pcm[i].assign(x, x + n); q.b.ready[i] = q.b.pcm[i].data(); }
void knob(void *e, int i, float v) { ((float *)&((E *)e)->p.s)[i] = v; } void sag(void *e, float v) { ((E *)e)->p.s.sag = v; } void expr(void *e, float v) { ((E *)e)->p.expr = v; }
void part(void *e, int in, int k, float v, float soft) { auto &q = *(E *)e; q.p.add(q.b, in, k, v, 1, 0, 0, 0, true, soft); } void on(void *e, int in, int k, float v, int solo) { auto &q = *(E *)e; if (solo) q.p.solo(q.b, in, k, v, 1); else q.p.add(q.b, in, k, v, 1, 0, 0, 0); } void off(void *e, int k) { ((E *)e)->p.off(k); }
void run(void *e, float *l, float *r, int n) { auto &q = *(E *)e; q.p.render(q.b, l, r, n); } }
