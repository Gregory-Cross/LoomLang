// Own evaluator of a flattened start (check_start.py): paid events, W, C, frames, phases, record rows,
// matrix rows and milestones, and the report's logical block/cell/reference model written from its prose.
// usage: meter FLAT [rows=0|1] [fault]   fault: get case tail add order hold
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <map>
using namespace std; typedef uint64_t u;
struct N { u v; uint32_t refs; uint8_t kind, ch, tag, n; N* c[0]; };       // kind 0 natural, 1 tuple, 2 case
struct Site { string name; vector<int> x; int nl; };
struct Def { string name; int np, ns, root; vector<Site> s; int nl, phase; };
vector<Def> D; vector<N*> pool; N *empty_, *none_; N* freeL[9];
int cOption, cOrder, cSeq, cBit, entryDef; string fault; bool fGet, fCase, fTail, fAdd, fOrder, fHold; int rowsOut = 0;
u W, C, step_, blocks, cells, refs; int depth_, maxd, phase_;
const char* PH[] = {"outer", "pairs", "clock", "matrix", "rank"};
const char* KD[] = {"local","literal","call","tuple","case","get","add","compare","entry","analysis-enter","analysis-select","let-extension"};
u ph[5][3], kd[12][3], rows[12], bytes_[12], maxl[12]; vector<u> calls;
struct Peak { u v, s; int p; } pk[4];
inline void mark(int i, u v) { if (v > pk[i].v) pk[i] = {v, step_, phase_}; }
inline u bits(u n) { return n ? 64 - __builtin_clzll(n) : 1; }
inline int digs(u n) { int d = 1; while (n >= 10) n /= 10, d++; return d; }
inline u size(N* n) { return n->kind == 0 ? bits(n->v) : n->kind == 1 ? 1 + n->n : 2; }
inline N* hold(N* n) { n->refs++; refs++; mark(3, n->refs); mark(2, refs); return n; }
N* mk(int kind, u v, int ch, int tag, int n, N** c) {
  N* r = freeL[n]; if (r) freeL[n] = *(N**)r; else { static char *p = 0, *e = 0; size_t z = sizeof(N) + 8 * n;
    if (p + z > e) { p = (char*)malloc(1 << 20); e = p + (1 << 20); } r = (N*)p; p += z; }
  r->kind = kind; r->v = v; r->ch = ch; r->tag = tag; r->n = n; r->refs = 1;
  blocks++; cells += size(r); refs++; mark(0, blocks); mark(1, cells); mark(2, refs); mark(3, 1);
  for (int i = 0; i < n; i++) r->c[i] = hold(c[i]);
  return r; }
void drop(N* n) { for (;;) { refs--; if (--n->refs) return; blocks--; cells -= size(n); int k = n->n; N* c0 = k ? n->c[0] : 0;
    for (int i = k - 1; i > 0; i--) drop(n->c[i]);
    *(N**)n = freeL[k]; freeL[k] = n; if (!k) return; n = c0; } }
inline void row(int k, const Def& d, const Site& s, u w, u c) { if (!rowsOut) { rows[k]++; return; }
  static int kl[12]; if (!kl[0]) for (int i = 0; i < 12; i++) kl[i] = strlen(KD[i]);
  u n = kl[k] + d.nl + s.nl + digs(step_) + digs(W) + digs(C) + digs(w) + digs(c) + 8; rows[k]++; bytes_[k] += n; if (n > maxl[k]) maxl[k] = n; }
inline void pay(int k, const Def& d, const Site& s, u w, u c) { step_++; W += w; C += c; u* p = ph[phase_]; p[0]++; p[1] += w; p[2] += c; p = kd[k]; p[0]++; p[1] += w; p[2] += c; row(k, d, s, w, c); }
inline u h(N* n) { return n->kind == 0 ? bits(n->v) : (fCase && n->kind == 2 ? 2 : 1); }
N* jump_[16]; const N* TAIL = (N*)1;
void bad(const char* m) { printf("BAD %s\n", m); exit(3); }
void milestone(const string& fn, N* v) {
  printf("M %s %llu %llu %llu ", fn.c_str(), (unsigned long long)step_, (unsigned long long)W, (unsigned long long)C);
  if (fn == "row") for (N* q = v; q->tag == 1; q = q->c[0]->c[1]) putchar('0' + q->c[0]->c[0]->tag);
  if (fn == "pairings") for (N* q = v; q->tag == 1; q = q->c[0]->c[1]) { N* e = q->c[0]->c[0]; if (e->kind == 1) { for (int i = 0; i < 8; i++) putchar('0' + e->c[0]->c[i]->v); putchar(','); } else { for (; e->tag == 1; e = e->c[0]->c[1]) printf("%d%d", (int)e->c[0]->c[0]->c[0]->v, (int)e->c[0]->c[0]->c[1]->v); putchar(','); } }
  if (fn == "timefuel") { int n = 0; for (N* q = v; q->tag == 1; q = q->c[0]) n++; printf("%d", n); }
  if (fn == "eliminate") printf("%llu", (unsigned long long)v->v);
  putchar('\n'); }
N* ev(const Def& d, int i, N** e, bool tail);
N* invoke(int f, N** a) { const Def& d = D[f]; if (++depth_ > maxd) maxd = depth_; int sp = phase_, p = 0; if (depth_ == 2 && d.phase) phase_ = p = d.phase; calls[f]++;
  N* e[160]; if (d.ns > 160) bad("slots"); for (int i = 0; i < d.np; i++) e[i] = a[i]; N* v;
  while ((v = ev(d, d.root, e, true)) == TAIL) { for (int i = d.np - 1; i >= 0; i--) drop(e[i]); for (int i = 0; i < d.np; i++) e[i] = jump_[i]; calls[f]++; }
  if (p || (d.name == "row")) milestone(d.name, v);
  for (int i = d.np - 1; i >= 0; i--) drop(e[i]);
  depth_--; phase_ = sp; return v; }
N* ev(const Def& d, int i, N** e, bool tail) { const Site& s = d.s[i]; const int* x = s.x.data();
  switch (x[0]) {
  case 0: pay(0, d, s, 1, 0); return hold(e[x[1]]);
  case 1: pay(1, d, s, 1, 0); return hold(pool[x[1]]);
  case 2: { N* v = ev(d, x[2], e, false); e[x[1]] = v; row(11, d, s, 0, 0); N* r = ev(d, x[3], e, tail); drop(v); return r; }
  case 3: { row(9, d, s, 0, 0); N* v = ev(d, x[2], e, false); row(10, d, s, 0, 0);
    if (v->kind == 2 && v->ch == x[1]) { for (int k = 0; k < x[3]; k++) if (x[4 + 3 * k] == v->tag) { N* b = hold(v->c[0]); e[x[5 + 3 * k]] = b; if (!fHold) drop(v); N* r = ev(d, x[6 + 3 * k], e, tail); if (fHold) drop(v); drop(b); return r; }
      drop(v); return ev(d, x[4 + 3 * x[3]], e, tail); }
    bad("foreign subject"); }
  case 4: { N* a[16]; for (int k = 0; k < x[2]; k++) a[k] = ev(d, x[3 + k], e, false); pay(2, d, s, 1, 0);
    if (tail && !fTail && &D[x[1]] == &d) { for (int k = 0; k < x[2]; k++) jump_[k] = a[k]; return (N*)TAIL; } return invoke(x[1], a); }
  case 5: { N* a[16]; int n = x[1]; u w = n + 1; for (int k = 0; k < n; k++) { a[k] = ev(d, x[2 + k], e, false); w += h(a[k]); } pay(3, d, s, w, n + 1); N* r = mk(1, 0, 0, 0, n, a); for (int k = n - 1; k >= 0; k--) drop(a[k]); return r; }
  case 6: { N* a = ev(d, x[3], e, false); pay(4, d, s, h(a) + 2, 2); N* r = mk(2, 0, x[1], x[2], 1, &a); drop(a); return r; }
  case 7: { N* t = ev(d, x[1], e, false); N* j = ev(d, x[2], e, false); if (t->kind != 1 || j->kind || j->v >= t->n) bad("get"); pay(5, d, s, 2 + bits(j->v) - (fGet ? 1 : 0), 0); N* r; if (fHold) { r = t->c[j->v]; drop(j); r = hold(r); drop(t); } else { r = hold(t->c[j->v]); drop(j); drop(t); } return r; }
  default: { N* p = ev(d, x[1], e, false); N* q = ev(d, x[2], e, false); if (p->kind || q->kind) bad("prim"); u a = p->v, b = q->v, l = bits(a), r = bits(b), m = l > r ? l : r, z = bits(2 * (l + r + 2)); N* o;
    if (x[0] == 8) { pay(6, d, s, l + r + (m + 1) + 4 * z + 2 * (m + 1) + (fAdd ? 1 : 0), bits(a + b)); o = mk(0, a + b, 0, 0, 0, 0); }
    else { pay(7, d, s, l + r + 3 + 4 * z + 1 + (l == r ? 2 * m : 0), 2); int g = a < b ? 0 : a == b ? 1 : 2; if (fOrder && g == 1) g = 2; o = mk(2, 0, cOrder, g, 1, &empty_); }
    drop(q); drop(p); return o; } } }
int main(int c, char** v) { if (c > 2) rowsOut = atoi(v[2]); if (c > 3) fault = v[3];
  fGet = fault == "get"; fCase = fault == "case"; fTail = fault == "tail"; fAdd = fault == "add"; fOrder = fault == "order"; fHold = fault == "hold";
  FILE* f = fopen(v[1], "r"); int n, h0; char b[256]; if (fscanf(f, "%d", &n) != 1) return 2; for (int i = 0; i < n; i++) { unsigned long long q; fscanf(f, "%llu", &q); pool.push_back(mk(0, q, 0, 0, 0, 0)); }
  int nd; fscanf(f, "%d %d %d %d %d %d %d", &h0, &entryDef, &cOption, &cOrder, &cSeq, &cBit, &nd);
  for (int i = 0; i < nd; i++) { Def d; int m; fscanf(f, "%255s %d %d %d %d", b, &d.np, &d.ns, &d.root, &m); d.name = b; d.nl = strlen(b); d.phase = d.name == "pairings" ? 1 : d.name == "timefuel" ? 2 : d.name == "matrix" ? 3 : d.name == "eliminate" ? 4 : 0;
    for (int j = 0; j < m; j++) { Site s; int k; fscanf(f, "%255s %d", b, &k); s.name = b; s.nl = strlen(b); s.x.resize(k); for (int& y : s.x) fscanf(f, "%d", &y); d.s.push_back(s); } D.push_back(d); }
  calls.resize(nd); empty_ = mk(1, 0, 0, 0, 0, 0); none_ = mk(2, 0, cOption, 0, 1, &empty_);
  Site en; en.name = "entry"; en.nl = 5; pay(8, D[entryDef], en, 1, 0); N* a = hold(pool[h0]); N* r = invoke(entryDef, &a);
  if (r->kind) bad("result"); printf("R %llu paid %llu W %llu C %llu frames %d\n", (unsigned long long)r->v, (unsigned long long)step_, (unsigned long long)W, (unsigned long long)C, maxd); drop(r);
  const char* q[] = {"blocks","cells","all_refs","one_block_refs"}; for (int i = 0; i < 4; i++) printf("P %s %llu %llu %s\n", q[i], (unsigned long long)pk[i].v, (unsigned long long)pk[i].s, PH[pk[i].p]);
  for (int i = 0; i < 5; i++) printf("F %s %llu %llu %llu\n", PH[i], (unsigned long long)ph[i][0], (unsigned long long)ph[i][1], (unsigned long long)ph[i][2]);
  for (int i = 0; i < 12; i++) printf("K %s %llu %llu %llu rows %llu %llu %llu\n", KD[i], (unsigned long long)kd[i][0], (unsigned long long)kd[i][1], (unsigned long long)kd[i][2], (unsigned long long)rows[i], (unsigned long long)bytes_[i], (unsigned long long)maxl[i]);
  for (int i = 0; i < nd; i++) printf("C %s %llu\n", D[i].name.c_str(), (unsigned long long)calls[i]);
  drop(none_); drop(empty_); for (N* p : pool) drop(p); printf("L left %llu %llu %llu\n", (unsigned long long)blocks, (unsigned long long)cells, (unsigned long long)refs); }
