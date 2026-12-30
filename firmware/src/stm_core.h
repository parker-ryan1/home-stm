// STM control logic. No hardware calls: runs identically on the ESP32-S3 and in the PC simulator.
// Units: volts at the DACs, nA, seconds. Positive Z moves the tip TOWARD the sample.
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace stm {
constexpr float FS = 10000.0f;          // control ticks per second
constexpr int MAXPX = 512;
constexpr float DAC_MAX = 9.99f, SUM_MAX = 12.0f;  // electrode sees |Z| + max(|X|,|Y|)

enum State : uint8_t { IDLE, APPROACH, HOLD, SCAN, IV, FAULT };
inline const char* name(State s) { static const char* n[] = {"idle", "approach", "hold", "scan", "iv", "fault"}; return n[s]; }

struct Params {
  float bias = 0.05f, setpoint = 1.0f;       // V, nA
  float ki = 0.3f, kp = 0.0f;                // V/s and V, per e-fold of current error
  float search = 10.0f;                      // V/s while looking for current
  float trip = 20.0f;                        // nA: emergency retract
  float slider = 10.0f;                      // V peak to peak
  float steps = 1;                           // slider steps between searches
  float size = 0.1f, x0 = 0, y0 = 0;         // V: scan width and center
  float px = 128, rate = 4;                  // pixels, lines per second
  float height = 0;                          // 1: constant height (feedback nearly off while scanning)
};

struct Out { float x = 0, y = 0, z = -DAC_MAX, bias = 0, slider = 0; };
struct Line { int16_t row, n; float z[2][MAXPX], i[2][MAXPX]; };

class Core {
 public:
  Params p; Out o;
  State state = IDLE;
  float i = 0;                                // filtered current, nA
  uint32_t steps_done = 0, trips = 0;
  const char* why = "";
  Line line[2]; volatile int ready = -1;      // finished line for the comms side; it sets this back to -1
  uint32_t dropped = 0;
  static constexpr int IVN = 200; float iv_v[IVN], iv_i[IVN]; volatile bool iv_ready = false;

  // One command. Returns nullptr if fine, else the reason it was refused.
  const char* command(const char* s) {
    char c[16] = {0}; float v[3] = {0, 0, 0}; int k = 0;
    while (*s && *s != ' ' && *s != '\r' && k < 15) c[k++] = *s++;
    int n = 0; char* e; while (n < 3) { float f = strtof(s, &e); if (e == s) break; if (!isfinite(f)) return "not a number"; v[n++] = f; s = e; }
    while (*s == ' ' || *s == '\r') s++;
    if (*s) return "extra text";
    if (!strcmp(c, "stop")) { state = IDLE; retract(); wave_ = 0; o.slider = 0; why = ""; return nullptr; }
    if (!strcmp(c, "approach")) { if (state != IDLE) return "stop first"; state = APPROACH; retract(); settle_ = 200; left_ = 0; steps_done = 0; return nullptr; }
    if (!strcmp(c, "slide")) {                // + toward tip, - away
      if (state != IDLE) return "stop first"; if (n < 1 || fabsf(v[0]) > 20000 || v[0] == 0) return "need -20000 to 20000 steps";
      retract(); left_ = (int)fabsf(v[0]); dir_ = v[0] > 0 ? 1 : -1; settle_ = 200; return nullptr; }
    if (!strcmp(c, "scan")) { if (state != HOLD) return "need tunneling first"; startScan(); return nullptr; }
    if (!strcmp(c, "endscan")) { if (state != SCAN) return "not scanning"; state = HOLD; return nullptr; }
    if (!strcmp(c, "iv")) { if (state != HOLD) return "need tunneling first"; if (n < 2 || fabsf(v[0]) > 2 || fabsf(v[1]) > 2) return "need two voltages within 2 V";
      iv0_ = v[0]; iv1_ = v[1]; t_ = 0; acc_ = 0; iv_ready = false; state = IV; return nullptr; }
    struct { const char* n; float* f; float lo, hi; } t[] = {
      {"bias", &p.bias, -5, 5}, {"set", &p.setpoint, .05f, 10}, {"ki", &p.ki, 0, 20}, {"kp", &p.kp, 0, .01f}, {"search", &p.search, 1, 20},
      {"trip", &p.trip, 1, 25}, {"slider", &p.slider, 1, 19}, {"steps", &p.steps, 1, 50}, {"size", &p.size, .001f, 8}, {"x0", &p.x0, -4, 4}, {"y0", &p.y0, -4, 4},
      {"px", &p.px, 16, MAXPX}, {"rate", &p.rate, .1f, 50}, {"height", &p.height, 0, 1}};
    for (auto& q : t) if (!strcmp(c, q.n)) {
      if (n != 1) return "need one value"; if (!(v[0] >= q.lo && v[0] <= q.hi)) return "out of range";
      if (state == SCAN && (q.f == &p.px || q.f == &p.size || q.f == &p.rate || q.f == &p.x0 || q.f == &p.y0 || q.f == &p.height)) return "stop the scan first";
      if (q.f == &p.bias && fabsf(v[0]) < .001f) return "bias cannot be zero"; if (q.f == &p.trip && v[0] < 2 * p.setpoint) return "must be at least twice the set current";
      if (q.f == &p.setpoint && v[0] > p.trip / 2) return "too close to the trip current";
      *q.f = v[0]; return nullptr; }
    return "unknown command";
  }

  // Call every 1/FS s with the newest current reading in nA.
  void tick(float raw) {
    i += .5f * (raw - i);
    const bool closed = state == APPROACH || state == HOLD || state == SCAN || state == IV;
    if (closed && fabsf(raw) >= p.trip) { if (++over_ >= 3) { retract(); wave_ = 0; o.slider = 0; state = FAULT; why = "current over trip limit"; trips++; over_ = 0; } } else over_ = 0;
    o.bias = state == IV ? o.bias : p.bias;
    if (wave_) stepWave();
    switch (state) {
      case IDLE: case FAULT: if (state == IDLE && !wave_ && left_ > 0 && !wait()) { left_--; startWave(dir_); } break;
      case APPROACH: approach(); break;
      case HOLD: feedback(1); break;
      case SCAN: scan(); break;
      case IV: iv(); break;
    }
    limit();
  }

 private:
  int over_ = 0, settle_ = 0, left_ = 0, dir_ = 1, wave_ = 0; bool searching_ = false;
  uint32_t t_ = 0; int buf_ = 0, row_ = 0, cnt_[2][MAXPX]; float acc_ = 0, iv0_ = 0, iv1_ = 0, xs_ = 0, ys_ = 0;

  bool wait() { if (settle_ > 0) { settle_--; return true; } return false; }
  void retract() { o.z = -DAC_MAX; searching_ = false; left_ = 0; }
  // Slow 2 ms ramp carries the sample, instant return slips. Reversed to back away.
  void startWave(int d) { dir_ = d; wave_ = 1; }
  void stepWave() {
    const int N = 20; const float a = p.slider / 2;
    if (wave_ <= N) o.slider = dir_ * (-a + 2 * a * wave_ / N);
    else if (wave_ == N + 1) o.slider = -dir_ * a;
    if (++wave_ > N + 20) { wave_ = 0; steps_done++; }
  }
  void approach() {
    if (wave_ || wait()) return;
    if (left_ > 0) { left_--; startWave(1); return; }
    if (!searching_) { searching_ = true; }
    if (fabsf(i) > .3f * p.setpoint) { state = HOLD; searching_ = false; return; }
    o.z += p.search / FS;
    if (o.z >= DAC_MAX) { retract(); settle_ = 100; left_ = (int)p.steps; }  // nothing found: pull back BEFORE stepping
  }
  void feedback(float g) {
    float e = logf(fmaxf(fabsf(i), .01f) / p.setpoint);        // log makes the loop gain the same at any gap
    float de = e - acc_; acc_ = e;
    o.z -= g * (p.ki * e / FS + p.kp * de);
  }
  void startScan() { row_ = 0; t_ = 0; xs_ = o.x; ys_ = o.y; state = SCAN; begin(); }
  void begin() { memset(cnt_, 0, sizeof cnt_); memset(&line[buf_], 0, sizeof(Line)); }
  void scan() {
    feedback(p.height > .5f ? .02f : 1);
    const int n = (int)p.px; const uint32_t half = (uint32_t)(FS / p.rate / 2);
    const float left = p.x0 - p.size / 2, y = p.y0 - p.size / 2 + p.size * row_ / (n - 1);
    if (row_ == 0 && t_ < 2000) { float f = ++t_ / 2000.0f; o.x = xs_ + f * (left - xs_); o.y = ys_ + f * (y - ys_); if (t_ == 2000) t_ = 2001; return; }
    const uint32_t k = row_ == 0 ? t_ - 2001 : t_;
    const int d = k >= half; const float f = (float)(k - d * half) / half; const float u = d ? 1 - f : f;
    o.x = left + p.size * u; o.y = y;
    int q = (int)(u * n); if (q >= n) q = n - 1;
    Line& L = line[buf_]; L.z[d][q] += o.z; L.i[d][q] += i; cnt_[d][q]++;
    t_++;
    if (k + 1 >= 2 * half) {
      for (int s = 0; s < 2; s++) for (int j = 0; j < n; j++) if (cnt_[s][j]) { L.z[s][j] /= cnt_[s][j]; L.i[s][j] /= cnt_[s][j]; } else if (j) { L.z[s][j] = L.z[s][j - 1]; L.i[s][j] = L.i[s][j - 1]; }
      L.row = row_; L.n = n;
      if (ready < 0) { ready = buf_; buf_ ^= 1; } else dropped++;
      if (++row_ >= n) { state = HOLD; return; }
      t_ = 0; begin();
    }
  }
  void iv() {                                                     // Z frozen, 2 ms per point
    int k = t_ / 20, s = t_ % 20;
    if (k >= IVN) { o.bias = p.bias; if (t_++ >= 20 * IVN + 50) { iv_ready = true; state = HOLD; } return; }
    if (s == 0) acc_ = 0;
    o.bias = iv0_ + (iv1_ - iv0_) * k / (IVN - 1);
    if (s >= 10) acc_ += i / 10;
    if (s == 19) { iv_v[k] = o.bias; iv_i[k] = acc_; if (k == IVN - 1) acc_ = 0; }
    t_++;
  }
  static float clamp(float v, float m) { return v > m ? m : v < -m ? -m : v; }
  void limit() { o.x = clamp(o.x, 4.5f + 3.5f); o.y = clamp(o.y, 8); float lat = fmaxf(fabsf(o.x), fabsf(o.y)); o.z = clamp(o.z, fminf(DAC_MAX, SUM_MAX - lat)); o.bias = clamp(o.bias, 5); o.slider = clamp(o.slider, 9.6f); }
};

// Text protocol shared by both builds: one line per message.
template <class P> void sendLine(P&& put, const Line& L) {
  static char b[MAXPX * 9 + 64];
  for (int d = 0; d < 2; d++) for (int c = 0; c < 2; c++) {
    int n = snprintf(b, sizeof b, "L %d %d %c", L.row, d, c ? 'i' : 'z');
    for (int j = 0; j < L.n; j++) n += snprintf(b + n, sizeof b - n, " %d", (int)lroundf(c ? L.i[d][j] * 1e4f : L.z[d][j] * 1e6f));  // 0.1 pA, uV
    put(b);
  }
}
template <class P> void sendStatus(P&& put, const Core& c, float load) {
  char b[220]; snprintf(b, sizeof b, "S %s i=%.4f z=%.5f x=%.4f y=%.4f bias=%.4f steps=%lu trips=%lu dropped=%lu load=%.0f%s%s", name(c.state), c.i, c.o.z, c.o.x, c.o.y, c.o.bias,
    (unsigned long)c.steps_done, (unsigned long)c.trips, (unsigned long)c.dropped, load, *c.why ? " why=" : "", c.why); put(b);
}
}  // namespace stm
