// Fake microscope around the real control code. Speaks the same text protocol on stdin/stdout.
#include "../src/stm_core.h"
#include <atomic>
#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif
#include <mutex>
#include <queue>
#include <random>
#include <string>
#include <thread>
#include <iostream>
int main(int argc, char** argv) {
  const float gap_um = argc > 1 ? atof(argv[1]) : 5;
  static stm::Core c; std::mt19937 g(1); std::normal_distribution<float> N(0, 1);
  // tip position (nm toward sample) lags as a 4.9 kHz resonator, Q 20
  double sample = gap_um * 1000, tip = -999, vel = 0, amp = 0, min_gap = 1e9, jump = 0; float prev = 0; float adc = 0;
  std::queue<std::string> q; std::mutex m; std::atomic<bool> end{false};
  std::thread r([&] { std::string s; while (std::getline(std::cin, s)) { while (!s.empty() && s.back() == '\r') s.pop_back(); std::lock_guard<std::mutex> l(m); q.push(s); } end = true; });
  auto put = [](const char* s) { fputs(s, stdout); fputc('\n', stdout); fflush(stdout); };
  auto surface = [](double x, double y) {              // graphite: 0.246 nm hexagonal lattice, 40 pm corrugation, slight tilt
    double k = 4 * M_PI / (sqrt(3.0) * .246), h = 0; for (int j = 0; j < 3; j++) { double a = .2 + j * 2 * M_PI / 3; h += cos(k * (x * cos(a) + y * sin(a))); }
    return .04 * h / 4.5 + .01 * x; };
  for (uint64_t t = 0; !end || !q.empty(); t++) {
    if (t % 200 == 0) {
      std::string s; { std::lock_guard<std::mutex> l(m); if (!q.empty()) { s = q.front(); q.pop(); } }
      if (!s.empty()) {
        if (s == "status") stm::sendStatus(put, c, 0);
        else if (s.rfind("simjump ", 0) == 0) jump += atof(s.c_str() + 8);
        else if (s == "simgap") { char b[80]; snprintf(b, 80, "G min=%.4f now=%.4f", min_gap, sample - jump - tip); put(b); min_gap = 1e9; }
        else { const char* e = c.command(s.c_str()); std::string a = e ? std::string("ERR ") + e : "OK " + s; put(a.c_str()); }
      }
      if (c.ready >= 0) { stm::sendLine(put, c.line[c.ready]); c.ready = -1; }
      if (c.iv_ready) { c.iv_ready = false; for (int k = 0; k < c.IVN; k++) { char b[60]; snprintf(b, 60, "V %.4f %.4f", c.iv_v[k], c.iv_i[k]); put(b); } }
    }
    c.tick(adc);
    float dv = c.o.slider - prev; prev = c.o.slider;                   // big instant jumps slip, slow ramps carry
    if (fabsf(dv) < 2.5f) sample -= dv * 20 * (1 + .2 * N(g));          // 20 nm/V, uneven steps
    double target = 100 * c.o.z, w = 2 * M_PI * 4900, dt = 1e-6;
    for (int k = 0; k < 100; k++) {
      vel += dt * (w * w * (target - tip) - w / 20 * vel); tip += dt * vel;
      if (k % 5) continue;
      double d = sample - jump - tip + surface(c.o.x * 32.8, c.o.y * 32.8); if (d < min_gap) min_gap = d;
      double I = d > 3 ? 0 : d < 0 ? 1e3 : c.o.bias / .05 * exp(-(d - .6) / .05);
      amp += 5e-6 * 2 * M_PI * 8000 * (I - amp);
    }
    adc = amp + .005f * N(g); if (adc > 25.6f) adc = 25.6f; if (adc < -25.6f) adc = -25.6f; adc = roundf(adc / 7.8125e-4f) * 7.8125e-4f;
  }
  r.join();
}
