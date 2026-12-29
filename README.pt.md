[Français](README.md) · **Português**

# Marantz Consolette MS7000: Bluetooth e ecrã novo

> ⚠️ **Aviso: tensões perigosas e sem responsabilidade do autor**
>
> - Este aparelho trabalha com **230 V da rede**. Um erro pode matar ou provocar um incêndio.
> - A fonte de alimentação guarda carga **mesmo depois de desligada da tomada**.
> - Lá dentro há ainda 24 V com corrente suficiente para queimar pistas e peças.
> - Trabalhar **sempre com a ficha fora da tomada**. Quem não tem prática com a tensão da rede não deve mexer na fonte.
> - Este projeto é partilhado para quem o quiser usar, **tal como está e sem qualquer garantia**. O autor **não se responsabiliza** por danos em pessoas, no aparelho ou noutros bens. Quem o seguir fá-lo por sua conta e risco.

Este projeto dá **Bluetooth** e um **ecrã a cores** a uma Marantz Consolette MS7000, sem estragar nada do que ela já faz. De origem, este modelo **não tem Bluetooth**. A entrada RCA, o AirPlay e a rádio continuam a funcionar.

> **Estado (26/12/2026): as placas estão desenhadas, mas ainda não foram fabricadas nem testadas. O programa do ESP32 ainda não existe.** Não encomendar antes de fazer a [lista de verificações](#antes-de-encomendar).

## A ideia, sem palavras difíceis

- A Marantz já tem uma entrada para ligar outros aparelhos: a **LINE IN** (as fichas RCA atrás).
- Pomos uma placa pequena (o **ESP32**) que recebe a música do telemóvel por Bluetooth e a entrega nessa mesma entrada.
- O ecrã original avariou. O ESP32 "ouve" o que a Marantz queria mostrar e desenha-o no ecrã novo.

```mermaid
flowchart LR
  T[Telemóvel] -- Bluetooth --> E[Placa do ESP32]
  R[Entradas RCA] --> P[Plaquinha]
  E <--> P
  P --> M[Marantz: amplificador e colunas]
  M -- o que mostrar --> E
  E --> L[Ecrã novo]
```

## Como se vai usar

1. Na Marantz, escolher **LINE IN**: carregar em FUNCTION até aparecer "Source" e rodar o botão grande.
2. Se houver música nas fichas RCA, ouve-se o RCA. **Com o RCA calado, entra o Bluetooth sozinho.**
3. Emparelhar um telemóvel: carregar **3 vezes** seguidas no botão **WPS**, atrás.
4. Apagar todos os telemóveis: 3 vezes para emparelhar e, logo a seguir, **4 vezes**.

*(É assim que está pensado. Falta fazer o programa.)*

## O que há aqui

Os guias existem em português e em francês.

| Ficheiro ou pasta | Para que serve |
|---|---|
| [REPARACAO.pt.md](REPARACAO.pt.md) | **Reparar uma Consolette:** as avarias, a resina da fonte, o ecrã que entra em curto e a fonte nova, sem linguagem técnica |
| [MONTAGEM.pt.md](MONTAGEM.pt.md) | Montar passo a passo |
| [COMPRAS.pt.md](COMPRAS.pt.md) | O que comprar |
| [TESTES.pt.md](TESTES.pt.md) | O que medir antes de ligar a corrente |
| [NOTAS_TECNICAS.pt.md](NOTAS_TECNICAS.pt.md) | Pinos e sinais, para quem percebe |
| `placas/` | As placas em KiCad. Os ficheiros `ENCOMENDAR_...zip` são os que se mandam para a fábrica |
| `imprimir/` | Folha à escala real, para experimentar em papel |
| `ferramentas/` | Programas usados para estudar o aparelho |

## As duas placas

**Placa do ESP32** (55 × 54 mm): aparafusa atrás do ecrã, no lugar da antiga.

![Placa do ESP32](imagens/kicad_lado_das_pecas.png)

**Plaquinha** (22,9 × 22,6 mm): fica no meio do cabo que vai das fichas RCA para a Marantz. O cabo que ia à Marantz liga-se primeiro aqui.

![Plaquinha](imagens/kicad_plaquinha_con5.png)

## Antes de encomendar

- [ ] Imprimir `imprimir/prova_papel_rev_N.pdf` a 100 % e experimentar no aparelho
- [x] Um cabo JST SH de 1,0 mm e 8 fios entra na ficha CON5 da Marantz (experimentado a 29/12/2026: é compatível)
- [ ] O ecrã chegou e os nomes dos 8 pinos batem certo
- [ ] As duas filas de furos da placa ESP32 estão a 25,4 mm uma da outra
- [ ] Medir a peça mais alta da placa ESP32 (a ficha branca da bateria pode ser a mais alta)

## O que já se sabe da avaria

- **Fonte original:** avariou. A cola velha, com humidade, passou a conduzir corrente. Vai uma nova de 24 V, RECOM RACM65S-24SK/277, comprada na Bürklin (artigo 33C6388). A placa para ela ainda não está desenhada. Mais em [REPARACAO.pt.md](REPARACAO.pt.md).
- **Ecrã original:** o OLED entrou em curto-circuito (o vidro não está partido). A fita do OLED avariado fica **desligada**.
- **Entrada RCA:** não tocava porque o cabo fininho do relógio (CON9) estava partido. Com dois fios provisórios tocou bem. Falta o cabo definitivo, U.FL para U.FL.
- **Standby:** com o botão ON/STANDBY o som desliga-se, mas o aparelho continua a gastar cerca de 7 W e fica na rede. Tirar da tomada nas ausências longas.

## Segurança

- Desligar **da tomada** antes de mexer.
- A fonte trabalha com 230 V. Mesmo desligada, os condensadores podem guardar carga.
- Trocar o pino 1 de um cabo pode queimar a Marantz. Confirmar sempre com o multímetro.

## Licença

Copyright 2026 Zambujal.

Este projeto é hardware aberto, com a licença **CERN-OHL-P v2** (permissiva): pode ser copiado, alterado, fabricado e vendido, desde que se mantenham os avisos de autoria e de licença. O texto completo está em [LICENSE](LICENSE).

É fornecido tal como está, **sem qualquer garantia**. Quem o montar fá-lo por sua conta e risco, sobretudo na parte dos 230 V.

Marantz e Consolette são marcas dos seus donos. Este projeto não tem ligação à Marantz.
