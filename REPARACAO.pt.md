[Français](REPARACAO.md) · **Português**

# Reparar uma Marantz Consolette MS7000

> ⚠️ **Aviso: tensões perigosas e sem responsabilidade do autor**
>
> - Este aparelho trabalha com **230 V da rede**. Um erro pode matar ou provocar um incêndio.
> - A fonte de alimentação guarda carga **mesmo depois de desligada da tomada**.
> - Lá dentro há ainda 24 V com corrente suficiente para queimar pistas e peças.
> - Trabalhar **sempre com a ficha fora da tomada**. Quem não tem prática com a tensão da rede não deve mexer na fonte.
> - Este projeto é partilhado para quem o quiser usar, **tal como está e sem qualquer garantia**. O autor **não se responsabiliza** por danos em pessoas, no aparelho ou noutros bens. Quem o seguir fá-lo por sua conta e risco.

Guia para quem tem uma Consolette avariada e a quer pôr a funcionar. Está escrito sem linguagem técnica. Conta o que avariou neste aparelho, como se descobriu e o que se trocou.

> **Estado em 26/12/2026:** as avarias estão encontradas e as peças compradas. Falta montar a fonte nova e fabricar as placas do Bluetooth. Este guia vai sendo atualizado.

## Os sintomas e as causas

Neste aparelho havia três avarias. Nenhuma era nas colunas nem no amplificador.

| Sintoma | Causa | Solução |
|---|---|---|
| **Não liga, nem dá sinal de vida** | A fonte de alimentação avariou | Fonte nova (ver abaixo) |
| **Ecrã apagado**, mas a luz azul acende | O ecrã OLED avariou: entrou em curto-circuito | Ecrã novo, ou o ecrã a cores deste projeto (ver abaixo) |
| **Entrada RCA (LINE IN) muda** | Um cabinho interno muito fino estava partido | Cabo novo, com fichas U.FL nas duas pontas |

Se a sua não liga, **comece pela fonte**. É a avaria mais provável e a mais fácil de confirmar.

## A resina que estraga a fonte

A **fonte de alimentação** é a peça que transforma os 230 V da tomada nos 24 V de que o aparelho precisa. É uma placa à parte, dentro de uma caixa de plástico.

Na fábrica, as peças maiores da fonte foram seguras com uma **resina amarela** (uma cola), para não abanarem no transporte. Nova, essa resina é clara e não conduz eletricidade.

O problema vem com os anos:

1. Com o calor da fonte, a resina **escurece**: passa de amarelo-claro a castanho.
2. Envelhecida, **absorve a humidade do ar**.
3. Húmida, **passa a conduzir corrente** entre as peças onde está encostada, e ataca o metal das pernas e das pistas.

Na parte da fonte que trabalha com 230 V, isto acaba em curto-circuito. Foi o que aconteceu aqui: a fonte queimou, com um estalo.

**Como reconhecer:** manchas amareladas ou castanhas, duras, à volta dos condensadores e das bobinas. Quanto mais escura, pior.

**Onde mais aparece:** neste aparelho a mesma resina também segura alguns cabos junto às fichas da placa principal. Vale a pena tirá-la daí.

**Como tirar:** com o aparelho fora da tomada, raspar com um palito ou uma espátula de plástico e limpar o resto com álcool isopropílico. Não usar ferramentas de metal sobre as pistas.

## O ecrã que entra em curto

O ecrã original é um **OLED** pequeno e estreito (RiTdisplay RGC24128022WR001, de 128 × 22 pontos; peça Marantz 924173100200S).

Neste aparelho o OLED **entrou em curto-circuito** na sua alimentação de 12 V. O vidro não está partido: por fora o ecrã parece bom, mas não acende.

**Como reconhecer:** o ecrã fica todo preto, mas a **luz azul** do logótipo acende, porque tem alimentação à parte. O aparelho funciona na mesma, só não mostra nada.

**O que fazer:**

- **Desligar a fita do OLED avariado** da plaquinha do ecrã (ficha CN1) e deixá-la desligada. Assim o curto-circuito sai do caminho.
- O OLED não tem arranjo. As peças à volta dele foram medidas e estavam boas.
- **Ecrã original novo:** encontrou-se à venda na pieces-electro.com, referência H153189, por 57,90 €, por encomenda.
- **Ou o ecrã a cores deste projeto:** um LCD de 2,25" que cabe no mesmo sítio e custa menos. Precisa da placa do ESP32, que "ouve" o que a Marantz queria mostrar e o desenha no ecrã novo.

## A mudança da fonte

**Como confirmar que é a fonte.** A fonte só dá uma coisa ao aparelho: 24 V. Desligando-a e alimentando a placa principal com 24 V de outra fonte, o aparelho arrancou, entrou na rede e tocou música. Ficou provado que o resto estava bom.

**As opções.**

| | Fonte original | Fonte nova, a escolhida |
|---|---|---|
| Marca e modelo | Marantz, peça 924639100700M | **RECOM RACM65S-24SK/277** |
| Tensão de saída | 24 V | 24 V |
| Corrente | 2,7 A | 2,71 A |
| Tensão da tomada | 100 a 240 V | 100 a 240 V |
| Construção | placa aberta, com a resina | bloco fechado e selado |
| Fusível | na placa | dentro do bloco |
| Espera | 7 a 8 semanas | poucos dias |

A fonte nova dá a mesma tensão e a mesma corrente, por isso o aparelho não nota a diferença. Outra fonte de **24 V e pelo menos 2,7 A** que caiba no lugar também serve.

Quem comprar a peça original deve tirar a resina das zonas críticas antes de a montar, para a avaria não se repetir.

**Onde se comprou.** Na loja alemã de eletrónica **Bürklin** (buerklin.com), referência de artigo **33C6388**.

**Como se monta.** No sítio da antiga, dentro da caixa de plástico original. Liga-se ao cabo de corrente de um lado e à ficha branca de 6 pinos da placa principal (X1) do outro: 3 pinos são +24 V e 3 são massa. Por fora não se vê nada.

> **Atenção:** a fonte trabalha com 230 V. Este aparelho não tem fio de terra, por isso os 230 V têm de ficar bem isolados da chapa. Quem não tem prática com a tensão da rede deve pedir a alguém que tenha.

## O que este modelo não tem

**Não tem Bluetooth.** A Consolette saiu de fábrica só com AirPlay, rádio da Internet, USB, base do iPod e entrada RCA. Quem não usa aparelhos da Apple fica sem maneira simples de tocar música do telemóvel. Neste projeto o Bluetooth é acrescentado por nós, com uma placa nova.

**Já quase não tem suporte.** É um modelo antigo, e isso nota-se:

- A aplicação "Marantz Consolette" para Android não é atualizada desde 2021 (versão 1.0.4). Aqui não se conseguiu pô-la a funcionar.
- Sem a aplicação não se mudam as 6 rádios guardadas nos botões.
- As peças originais demoram: 7 a 8 semanas para a fonte.

**O que se fez para contornar isto:**

- O Bluetooth e o ecrã novo deixam de depender da aplicação e de peças da Marantz.
- Na pasta `ferramentas/` há um programa, `radio_marantz.py`, que abre uma página no computador para escolher rádios e mandá-las tocar na Marantz.
- Este guia e os desenhos das placas ficam aqui, para quem precisar.

## O que este projeto acrescenta

- **Bluetooth**, para tocar música do telemóvel sem fios.
- **Ecrã novo a cores**, no lugar do antigo, a mostrar o mesmo: a fonte escolhida, o volume, as horas.

O que o aparelho já fazia continua igual: AirPlay, rádio da Internet, USB, base do iPod e entrada RCA. Os pormenores estão no [README](README.pt.md).

## Como se usa o Bluetooth

1. Escolher a fonte **LINE IN**: carregar em **FUNCTION** até aparecer "Source" e rodar o botão grande.
2. Se estiver alguma coisa a tocar nas fichas RCA, ouve-se isso. **Quando o RCA se cala, o Bluetooth entra sozinho.**
3. **Ligar um telemóvel pela primeira vez:** carregar **3 vezes** seguidas no botão **WPS**, atrás. Depois escolher a Marantz na lista de Bluetooth do telemóvel.
4. **Esquecer todos os telemóveis:** carregar 3 vezes e, logo a seguir, **4 vezes**.

*(É assim que está pensado. O programa ainda não está feito.)*

## O que convém saber sobre este modelo

- **Não desliga por completo.** Com o botão ON/STANDBY o som apaga-se, mas o aparelho continua ligado à rede e gasta cerca de 7 W. Em ausências longas, tirar a ficha da tomada.
- **Pode arrancar com o volume alto.** Baixar o volume antes de pôr música.
- **Demora um a dois minutos a aparecer na rede** depois de ligado.
- **Nunca abrir o aparelho ligado à tomada.**

## Onde se compraram as peças

| Peça | Loja |
|---|---|
| Fonte RECOM RACM65S-24SK/277 | Bürklin (Alemanha), artigo 33C6388 |
| Ecrã a cores de 2,25" | Amazon |
| Fios e fichas pequenas (kit JST SH) | Amazon França |
| Resistências, condensadores e fichas de soldar | TME (Polónia) |

A lista completa, com as referências, está em [COMPRAS.pt.md](COMPRAS.pt.md).

## O que falta neste projeto

- [ ] Montar a fonte nova
- [ ] Fabricar e montar as duas placas
- [ ] Pôr o cabo novo da entrada RCA
- [ ] Fazer e testar o programa do Bluetooth e do ecrã
- [ ] Fechar o aparelho e testar tudo durante umas horas
