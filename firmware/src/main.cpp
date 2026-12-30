// ESP32-S3 firmware: 5x AD5761R (X, Y, Z, bias, slider) and 1x ADS8685 on one SPI bus.
// NOT YET RUN ON HARDWARE. Do the bench checks in docs/BUILD.md before connecting any piezo.
#include <Arduino.h>
#include <driver/spi_master.h>
#include "stm_core.h"

constexpr int PIN_SCK = 12, PIN_MOSI = 11, PIN_MISO = 13, PIN_STOP = 16;
constexpr int CS_ADC = 10, CS_X = 4, CS_Y = 5, CS_Z = 6, CS_BIAS = 7, CS_SLIDER = 15;
constexpr float NA_PER_V = 10.0f;      // 100 Mohm preamp
constexpr float SIGN_I = 1, SIGN_Z = 1, SIGN_X = 1, SIGN_Y = 1, SIGN_SLIDER = 1;   // set during bench checks
constexpr float ADC_LSB = 5.12f / 65536;

static stm::Core core;
static spi_device_handle_t adc, dac[5];
static TaskHandle_t control;
static volatile float loadPct = 0; static volatile uint32_t overruns = 0;
static char mail[80]; static volatile bool mailFull = false; static const char* volatile answer = nullptr; static volatile bool answered = false;
static bool hwOk = false; static uint16_t rangeRead = 0;

static uint32_t xfer(spi_device_handle_t d, uint32_t v, int bits) {
  spi_transaction_t t = {}; t.flags = SPI_TRANS_USE_TXDATA | SPI_TRANS_USE_RXDATA; t.length = bits;
  for (int k = 0; k < bits / 8; k++) t.tx_data[k] = v >> (bits - 8 - 8 * k);
  spi_device_polling_transmit(d, &t);
  uint32_t r = 0; for (int k = 0; k < bits / 8; k++) r = r << 8 | t.rx_data[k];
  return r;
}
static spi_device_handle_t add(int cs, int mode) {
  spi_device_interface_config_t c = {}; c.mode = mode; c.clock_speed_hz = 20000000; c.spics_io_num = cs; c.queue_size = 1;
  spi_device_handle_t h; ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST, &c, &h)); return h;
}
// AD5761R: 4-bit command at bit 16, straight binary, +-10 V. Codes from Analog Devices' no-OS driver.
static void dacInit(spi_device_handle_t d) {
  xfer(d, 0xF0000, 24); delay(5);                                             // software full reset
  xfer(d, 0x40000 | 1 << 9 | 1 << 6 | 1 << 5 | 1 << 3 | 0, 24); delay(5);     // clear and power up at mid scale, thermal shutdown, internal reference, +-10 V
  xfer(d, 0x30000 | 32768, 24);                                               // 0 V
}
static void dacWrite(int k, float v, bool dither) {
  static float err[5]; static int32_t last[5] = {-1, -1, -1, -1, -1};
  float w = (v + 10.0f) * (65536 / 20.0f) + (dither ? err[k] : 0); int32_t n = lroundf(w); n = n < 0 ? 0 : n > 65535 ? 65535 : n;
  err[k] = dither ? constrain(w - n, -1.0f, 1.0f) : 0;                        // carries the rounding error forward: finer than 16 bits on average
  if (n != last[k]) { xfer(dac[k], 0x30000 | n, 24); last[k] = n; }
}
static bool adcInit() {
  xfer(adc, 0xD0140004, 32); delayMicroseconds(10);                           // RANGE_SEL_REG (14h) = 4: +-2.56 V
  xfer(adc, 0xC8140000, 32); delayMicroseconds(10);                           // read it back
  rangeRead = xfer(adc, 0, 32) >> 16; return (rangeRead & 0xF) == 4;
}
static void IRAM_ATTR onTimer() { BaseType_t w = pdFALSE; vTaskNotifyGiveFromISR(control, &w); portYIELD_FROM_ISR(w); }

static void controlTask(void*) {
  uint32_t worst = 0, n = 0;
  for (;;) {
    uint32_t due = ulTaskNotifyTake(pdTRUE, portMAX_DELAY); if (due > 1) overruns = overruns + due - 1;
    uint32_t t0 = micros();
    float amps = ((int32_t)(xfer(adc, 0, 32) >> 16) - 32768) * ADC_LSB * NA_PER_V * SIGN_I;
    if (digitalRead(PIN_STOP) == LOW) core.command("stop");
    else if (mailFull) { answer = core.command(mail); mailFull = false; answered = true; }
    core.tick(amps);
    dacWrite(2, core.o.z * SIGN_Z, true); dacWrite(0, core.o.x * SIGN_X, true); dacWrite(1, core.o.y * SIGN_Y, true);
    dacWrite(3, core.o.bias, false); dacWrite(4, core.o.slider * SIGN_SLIDER, false);
    uint32_t dt = micros() - t0; if (dt > worst) worst = dt;
    if (++n >= stm::FS) { loadPct = worst; n = worst = 0; }                   // percent of the 100 us budget, worst case each second
  }
}
static void put(const char* s) { Serial.println(s); }

void setup() {
  Serial.setTxBufferSize(16384); Serial.begin(921600); pinMode(PIN_STOP, INPUT_PULLUP);
  for (int cs : {CS_ADC, CS_X, CS_Y, CS_Z, CS_BIAS, CS_SLIDER}) { pinMode(cs, OUTPUT); digitalWrite(cs, HIGH); }
  delay(200);
  spi_bus_config_t b = {}; b.mosi_io_num = PIN_MOSI; b.miso_io_num = PIN_MISO; b.sclk_io_num = PIN_SCK; b.quadwp_io_num = b.quadhd_io_num = -1;
  ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_DISABLED));
  adc = add(CS_ADC, 0); int cs[5] = {CS_X, CS_Y, CS_Z, CS_BIAS, CS_SLIDER}; for (int k = 0; k < 5; k++) { dac[k] = add(cs[k], 1); dacInit(dac[k]); }
  hwOk = adcInit();
  if (!hwOk) return;                                                          // no ADC: never start the loop, outputs stay at 0 V
  xTaskCreatePinnedToCore(controlTask, "control", 8192, nullptr, configMAX_PRIORITIES - 1, &control, 1);
  hw_timer_t* t = timerBegin(1000000); timerAttachInterrupt(t, onTimer); timerAlarm(t, (uint64_t)(1e6f / stm::FS), true, 0);
}
void loop() {
  static char in[80]; static unsigned n = 0;
  if (core.ready >= 0) { stm::sendLine(put, core.line[core.ready]); core.ready = -1; }
  if (core.iv_ready) { core.iv_ready = false; char b[60]; for (int k = 0; k < core.IVN; k++) { snprintf(b, sizeof b, "V %.4f %.4f", core.iv_v[k], core.iv_i[k]); put(b); } }
  while (Serial.available()) {
    char c = Serial.read(); if (c == '\r') continue; if (c != '\n') { if (n < sizeof in - 1) in[n++] = c; continue; }
    in[n] = 0; n = 0; if (!*in) continue;
    if (!strcmp(in, "status")) { stm::sendStatus(put, core, loadPct); continue; }
    if (!hwOk) { Serial.printf("ERR ADC did not answer (range register read %04X); check wiring and power\n", rangeRead); continue; }
    if (!strcmp(in, "overruns")) { Serial.printf("N overruns %lu\n", (unsigned long)overruns); continue; }
    answered = false; strcpy(mail, in); mailFull = true; uint32_t t = millis(); while (!answered && millis() - t < 500) delay(1);
    if (!answered) put("ERR control loop not answering"); else if (answer) Serial.printf("ERR %s\n", answer); else Serial.printf("OK %s\n", in);
  }
  delay(1);
}
