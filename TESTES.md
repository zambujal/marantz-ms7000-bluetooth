**Português** · [Français](TESTES.fr.md)

# Testes com o multímetro

## Plaquinha, solta e sem cabos

| Medir entre | Tem de dar |
|---|---|
| DA PLACA RCA pino 5 e MARANTZ CON5 pino 5 | 1 kΩ |
| ESP32 pino 5 e MARANTZ CON5 pino 5 | 0 Ω |
| ESP32 pino 1 e DA PLACA RCA pino 5 | 1 kΩ |
| ESP32 pino 6 e MARANTZ CON5 pino 6 | 100 Ω |
| ESP32 pino 7 e MARANTZ CON5 pino 7 | 100 Ω |
| Pino 1 e pino 3 (massa) | sem ligação |
| Pino 2 e pino 3 (massa) | sem ligação |

O pino 1 é o que tem o ponto. **Não usar a numeração da folha da JST**, que é ao contrário.

## Cabos

- Cada ponta: pino 1 com pino 1, e assim até ao 8. Trocado, põe os 3,3 V em curto.

## Placa do ESP32, ainda sem o ESP32

- 5V e GND: sem curto
- 3V3 e GND: sem curto

## Antes de ligar a fita do ecrã de vez

1. Deixar **R5, R6, R7 e R8 por montar** e a ponte **JP1 aberta**.
2. Ligar a Marantz e medir no ponto **12V?**: tem de dar 12 V.
3. Se der, desligar da tomada, montar as resistências e fechar a JP1.
4. **Se não der, parar.** A fita ou a ficha estão ao contrário.
