// Marantz MS7000 - leitor do I2C do ecra, para ESP32-S3-DevKitC-1
// Faz de conta que e o OLED (SSD1305, 0x3C): responde ao Marantz, mostra o que
// ele manda e desenha o ecra no terminal.
//
//   Placa do OLED   ESP32-S3
//   TP43 GND        GND
//   TP39 SDA        GPIO 8
//   TP40 SCL        GPIO 9
//   TP41 reset      GPIO 10
//   TP42 LED azul   GPIO 11
//   TP38 liga 12V   GPIO 12
//
// NAO ligar TP46 nem TP75 (12 V). NAO ligar os 3,3 V nem os 5 V as duas placas.
// Fita do painel partido desligada. Ligar o USB da S3 ANTES do Marantz.
// Terminal a 921600. Teclas: d = desenha o ecra, h = liga/desliga o hexadecimal.

#include <Arduino.h>
#include <Wire.h>

const uint8_t ENDERECO = 0x3C;           // SA0 (D/C#) a massa no esquema, p.51
const int P_SDA = 8, P_SCL = 9, P_RST = 10, P_LED = 11, P_12V = 12;

// ---------- fila entre a tarefa do I2C e o loop ----------
const uint32_t FILA = 32768;             // potencia de 2
static uint8_t fila[FILA];
static volatile uint32_t w = 0, r = 0, perdidas = 0;

void recebe(int n) {                     // [n baixo][n alto][4 bytes de tempo][dados]
  if (n <= 0) return;
  uint32_t livre = FILA - (w - r);
  if ((uint32_t)n + 6 > livre) { while (Wire.available()) Wire.read(); perdidas = perdidas + 1; return; }
  uint32_t p = w, t = micros();
  fila[p++ % FILA] = n & 255; fila[p++ % FILA] = n >> 8;
  for (int i = 0; i < 4; i++) fila[p++ % FILA] = t >> (8 * i);
  for (int i = 0; i < n; i++) fila[p++ % FILA] = Wire.available() ? Wire.read() : 0;
  w = p;
}

// ---------- emulacao do SSD1305 ----------
static uint8_t ram[8][132];
static uint8_t pag = 0, col = 0, modo = 2, c0 = 0, c1 = 131, p0 = 0, p1 = 7;
static uint8_t cmd = 0, falta = 0, na = 0, arg[8];
static bool mudou = false;

static int nargs(uint8_t c) {
  switch (c) {
    case 0x20: case 0x81: case 0x82: case 0xA8: case 0xAD: case 0xD3: case 0xD5:
    case 0xD8: case 0xD9: case 0xDA: case 0xDB: return 1;
    case 0x21: case 0x22: case 0xA3: return 2;
    case 0x26: case 0x27: case 0x91: case 0x92: case 0x93: return 4;
    case 0x29: case 0x2A: return 5;
  }
  return 0;
}
static void executa() {
  Serial.printf("  CMD %02X", cmd);
  for (int i = 0; i < na; i++) Serial.printf(" %02X", arg[i]);
  if (cmd <= 0x0F) col = (col & 0xF0) | cmd;
  else if (cmd <= 0x1F) col = (col & 0x0F) | ((cmd & 15) << 4);
  else if (cmd == 0x20) { modo = arg[0] & 3; Serial.print("  modo de enderecamento"); }
  else if (cmd == 0x21) { c0 = min<int>(arg[0], 131); c1 = min<int>(arg[1], 131); col = c0; }
  else if (cmd == 0x22) { p0 = arg[0] & 7; p1 = arg[1] & 7; pag = p0; }
  else if (cmd >= 0x40 && cmd <= 0x7F) Serial.printf("  linha inicial %d", cmd & 63);
  else if (cmd == 0x81) Serial.printf("  contraste %d", arg[0]);
  else if (cmd == 0xA0 || cmd == 0xA1) Serial.printf("  segmentos %s", cmd & 1 ? "invertidos" : "normais");
  else if (cmd == 0xA6 || cmd == 0xA7) Serial.printf("  imagem %s", cmd & 1 ? "negativa" : "normal");
  else if (cmd == 0xA8) Serial.printf("  altura %d linhas", (arg[0] & 63) + 1);
  else if (cmd == 0xAC || cmd == 0xAF) Serial.print("  ECRA LIGADO");
  else if (cmd == 0xAE) Serial.print("  ECRA DESLIGADO");
  else if (cmd >= 0xB0 && cmd <= 0xB7) { pag = cmd & 7; Serial.printf("  pagina %d", pag); }
  else if (cmd == 0xC0 || cmd == 0xC8) Serial.printf("  linhas %s", cmd & 8 ? "invertidas" : "normais");
  else if (cmd == 0xD3) Serial.printf("  deslocamento %d", arg[0]);
  Serial.println();
}
static void comando(uint8_t b) {
  if (falta) { arg[na++] = b; if (--falta == 0) executa(); return; }
  cmd = b; na = 0; falta = nargs(b);
  if (!falta) executa();
}
static void dado(uint8_t b) {
  if (col < 132 && ram[pag][col] != b) { ram[pag][col] = b; mudou = true; }
  if (modo == 1) { if (pag++ >= p1) { pag = p0; if (col++ >= c1) col = c0; } pag &= 7; }
  else if (modo == 0) { if (col++ >= c1) { col = c0; if (pag++ >= p1) pag = p0; pag &= 7; } }
  else if (col < 132) col++;
}
static void trama(const uint8_t *b, int n) {
  int i = 0;
  while (i < n) {
    uint8_t c = b[i++];
    if (c & 0x80) { if (i < n) { if (c & 0x40) dado(b[i++]); else comando(b[i++]); } }   // Co=1: um byte
    else { while (i < n) { if (c & 0x40) dado(b[i++]); else comando(b[i++]); } }         // Co=0: ate ao fim
  }
}
static void desenha() {                  // so as paginas com alguma coisa, 2 linhas por caracter
  Serial.printf("\n===== ECRA  t=%lu ms =====\n", (unsigned long)millis());
  for (int p = 0; p < 8; p++) {
    bool tem = false;
    for (int x = 0; x < 132; x++) tem |= ram[p][x];
    if (!tem) continue;
    for (int y = 0; y < 8; y += 2) {
      Serial.printf("%2d |", p * 8 + y);
      for (int x = 0; x < 132; x++) {
        bool a = ram[p][x] >> y & 1, b = ram[p][x] >> (y + 1) & 1;
        Serial.print(a ? (b ? "\u2588" : "\u2580") : (b ? "\u2584" : " "));
      }
      Serial.println("|");
    }
  }
  Serial.println();
}

// ---------- pinos ----------
static const int PINO[3] = {P_RST, P_LED, P_12V};
static const char *NOME[3] = {"RESET", "LED AZUL", "ORDEM 12V"};
static int estado[3] = {-1, -1, -1};
static uint32_t ultima = 0, avisadas = 0, tramas = 0;
static bool hexa = true;

void setup() {
  Serial.setTxBufferSize(16384);
  Serial.begin(921600);
  delay(300);
  for (int p : PINO) pinMode(p, INPUT_PULLDOWN);
  Wire.setBufferSize(1100);              // cabe um ecra inteiro numa so trama
  Wire.onReceive(recebe);
  bool ok = Wire.begin(ENDERECO, P_SDA, P_SCL, 400000);
  Serial.printf("\nMarantz I2C, a fazer de OLED em 0x%02X: %s\n", ENDERECO, ok ? "pronto. Liga o Marantz." : "ERRO no I2C");
}

void loop() {
  for (int i = 0; i < 3; i++) {
    int v = digitalRead(PINO[i]);
    if (v != estado[i]) { estado[i] = v; Serial.printf("[%lu ms] %s = %d\n", (unsigned long)millis(), NOME[i], v); }
  }
  while (r != w) {
    static uint8_t b[1200];
    uint32_t p = r, t = 0;
    int n = fila[p % FILA] | fila[(p + 1) % FILA] << 8; p += 2;
    for (int i = 0; i < 4; i++) t |= (uint32_t)fila[p++ % FILA] << (8 * i);
    for (int i = 0; i < n; i++) { uint8_t v = fila[p++ % FILA]; if (i < (int)sizeof b) b[i] = v; }
    r = p;
    n = min<int>(n, sizeof b);
    tramas++;
    if (hexa) {
      Serial.printf("[%lu us] #%lu %d bytes:", (unsigned long)t, (unsigned long)tramas, n);
      for (int i = 0; i < n; i++) Serial.printf(" %02X", b[i]);
      Serial.println();
    }
    trama(b, n);
    ultima = millis();
  }
  if (mudou && millis() - ultima > 60) { mudou = false; desenha(); }   // desenha quando ele para de escrever
  if (perdidas != avisadas) { avisadas = perdidas; Serial.printf("AVISO: %lu tramas perdidas\n", (unsigned long)avisadas); }
  if (Serial.available()) {
    int c = Serial.read();
    if (c == 'd') desenha();
    if (c == 'h') { hexa = !hexa; Serial.printf("hexadecimal %s\n", hexa ? "ligado" : "desligado"); }
  }
}
