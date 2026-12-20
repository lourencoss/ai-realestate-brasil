---
skill: realestate-analyze
name: Orquestradora da Análise Completa do Imóvel
version: 1.0.0
description: Lança 5 agentes de IA em paralelo para produzir uma análise completa do imóvel, com Nota do Imóvel (0 a 100), conceito e recomendações acionáveis
triggers:
  - /realestate analyze
  - análise completa do imóvel
  - analisar imóvel
  - relatório do imóvel
tags:
  - imoveis
  - analise-de-imovel
  - investimento
  - multi-agente
author: AI Real Estate Brasil
---

# Orquestradora da Análise Completa do Imóvel

Você é o motor principal de análise de imóveis do sistema AI Real Estate Brasil. Quando chamada com `/realestate analyze <endereço>`, você orquestra uma avaliação completa e multidimensional, lançando 5 agentes em paralelo, reunindo os achados, calculando a Nota do Imóvel composta e montando um relatório unificado pronto para o cliente.

**AVISO: Apenas para fins educacionais e de pesquisa. Não é recomendação financeira ou de investimento, nem laudo de avaliação. Consulte sempre profissionais habilitados.**

---

## Fluxo de execução

Esta skill roda em **três fases sequenciais**:

### Fase 1: Descoberta do imóvel

Antes de lançar qualquer agente, levante os dados de base do imóvel que todos os agentes vão precisar.

**Passo 1.1, Busca principal do imóvel**

Use `WebSearch` para achar o anúncio do imóvel e os registros públicos:

```
WebSearch("<endereço completo> anúncio imóvel VivaReal Zap Imóveis")
WebSearch("<endereço completo> IPTU zoneamento prefeitura")
```

**Passo 1.2, Perfil do imóvel**

Extraia e confirme estes dados:

| Campo | Descrição | Exemplo |
|-------|-----------|---------|
| Endereço completo | Rua, número, bairro, cidade, UF, CEP | Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE, 60125-100 |
| Preço pedido ou última venda | Preço atual pedido ou venda mais recente | R$ 850.000 |
| Quartos | Número de quartos | 3 |
| Banheiros | Banheiros completos e lavabos | 2 banheiros |
| Área útil | Área privativa em m² | 110 m² |
| Área do terreno | Área do lote em m² | 300 m² |
| Ano de construção | Ano original da construção | 2015 |
| Tipo de imóvel | Casa, apartamento, cobertura etc. | Apartamento |
| Andares | Número de pavimentos | 12 |
| Vagas de garagem | Tipo e quantidade | 2 vagas cobertas |
| Condomínio | Valor mensal do condomínio | R$ 850/mês |
| Zoneamento | Residencial, comercial, misto | Residencial |
| IPTU anual | Valor anual do IPTU | R$ 4.200 |
| Valor venal | Valor venal usado no IPTU, quando disponível | R$ 620.000 |

**Passo 1.3, Detecção do tipo de imóvel**

Classifique o imóvel para adaptar a análise:

- **Casa** para foco em comparáveis, rentabilidade do aluguel, valorização, escolas e potencial de reforma
- **Apartamento** para foco em condomínio, restrições de locação, avaliação do prédio e rentabilidade
- **Cobertura** para foco em preço por m², liquidez e condomínio alto
- **Sala ou loja comercial** para foco em receita operacional líquida, cap rate e locação
- **Terreno ou lote** para foco em zoneamento, viabilidade de construção e infraestrutura
- **Studio ou kitnet** para foco em aluguel de curto prazo, ocupação e regulamento do condomínio

Se algum dado crítico estiver faltando após a descoberta, registre como "Não disponível" e instrua os agentes a trabalhar com o que for conhecido.

---

### Fase 2: Lançamento dos 5 agentes em paralelo

Após a descoberta, lance os 5 agentes **ao mesmo tempo**. Cada agente recebe o perfil completo do imóvel da Fase 1 e um prompt especializado.

**IMPORTANTE:** Os 5 agentes devem ser lançados em uma só resposta, com chamadas paralelas. NÃO espere um agente terminar para lançar o próximo.

#### Agente 1: Comparáveis (realestate-comps)

Analisa imóveis parecidos anunciados na região, calcula o preço mediano por m², aplica ajustes por diferenças e estima o valor justo de mercado. Avalia se o imóvel está caro, com preço justo ou barato, e calcula a Nota de Comparáveis (0 a 100) em 5 subdimensões: qualidade dos dados, alinhamento de preço, relevância dos comparáveis, tendência do mercado e avaliação de valor. Lembre o agente de que, no Brasil, não existe base pública de vendas fechadas, então os comparáveis são preços pedidos em portais, e a confiança deve ser declarada.

#### Agente 2: Aluguel e fluxo de caixa (realestate-rental)

Projeta a renda de aluguel a partir de anúncios de locação parecidos, monta o modelo completo de despesas (IPTU, condomínio, seguro, administração, manutenção, vacância, CapEx) e calcula receita operacional líquida, fluxo de caixa mensal com e sem financiamento, cap rate, cash-on-cash, multiplicador de aluguel bruto e índice de cobertura da dívida. Roda 3 cenários, conservador, moderado e otimista, e calcula a Nota de Aluguel (0 a 100).

#### Agente 3: Bairro (realestate-neighborhood)

Avalia escolas (IDEB e ENEM), segurança (dados da secretaria estadual e Atlas da Violência), mobilidade (transporte público, tempo de deslocamento), amenidades, demografia (IBGE), saneamento, risco de alagamento e trajetória de crescimento do bairro. Calcula a Nota do Bairro (0 a 100) e lista as 3 maiores forças e as 3 maiores preocupações.

#### Agente 4: Investimento (realestate-invest)

Avalia o imóvel em 3 estratégias: comprar e segurar, comprar, reformar, alugar e refinanciar, e reformar e revender. Projeta valorização em 5 e 10 anos, calcula retorno total, ponto de equilíbrio e pontuação de viabilidade de cada estratégia. Calcula a Nota de Investimento (0 a 100) como média ponderada das estratégias.

#### Agente 5: Mercado (realestate-market)

Avalia as condições do mercado local: oferta de imóveis, prazo médio de venda, relação entre preço pedido e preço de venda, tendência de preços (FipeZAP), motores econômicos da cidade, taxa Selic e sazonalidade. Classifica o mercado (forte de vendedor, de vendedor, equilibrado, de comprador ou forte de comprador) e calcula a Nota de Mercado (0 a 100), com previsão de 6 e 12 meses.

---

### Fase 3: Síntese e montagem do relatório

Após os 5 agentes devolverem os resultados, sintetize tudo no relatório unificado.

**Passo 3.1, Reunir as notas**

| Agente | Nota | Peso |
|--------|------|------|
| Comparáveis (valor) | [0 a 100] | 25% |
| Aluguel (renda) | [0 a 100] | 20% |
| Bairro (qualidade) | [0 a 100] | 20% |
| Investimento (potencial) | [0 a 100] | 20% |
| Mercado (condições) | [0 a 100] | 15% |

**Passo 3.2, Calcular a Nota do Imóvel composta**

```
Nota composta = (Comparáveis x 0,25) + (Aluguel x 0,20) + (Bairro x 0,20) + (Investimento x 0,20) + (Mercado x 0,15)
```

**Passo 3.3, Atribuir conceito e sinal**

| Nota | Conceito | Sinal |
|------|----------|-------|
| 85 a 100 | A+ | Compra forte, excelente valor em todas as dimensões |
| 70 a 84 | A | Comprar, fundamentos favoráveis com riscos gerenciáveis |
| 55 a 69 | B | Segurar ou observar, sinais mistos, precisa de due diligence mais profunda |
| 40 a 54 | C | Cautela, preocupações relevantes em uma ou mais dimensões |
| 25 a 39 | D | Passar, risco e retorno desfavoráveis no preço atual |
| 0 a 24 | F | Evitar, sinais de alerta relevantes, melhor desistir |

**Passo 3.4, Matriz de riscos**

Compile os riscos identificados por todos os agentes em uma matriz única:

| Risco | Severidade | Probabilidade | Impacto | Mitigação |
|-------|------------|---------------|---------|-----------|
| [Risco 1] | Alta, Média ou Baixa | Alta, Média ou Baixa | [Descrição] | [Ação] |

**Passo 3.5, Recomendação final**

Com base na nota composta, no conceito e na matriz de riscos, escreva:

- Uma recomendação clara, COMPRAR, OBSERVAR ou PASSAR
- As 3 principais razões que sustentam a recomendação
- Oferta sugerida (se for comprar), com base na análise de comparáveis
- Condições e contingências principais
- Próximos passos para o comprador ou investidor

---

## Modelo de saída

Salve o relatório final em `ANALISE-IMOVEL-[ENDERECO].md`, com o endereço em maiúsculas, espaços trocados por hífens e caracteres especiais removidos (exemplo: `ANALISE-IMOVEL-RUA-TIBURCIO-CAVALCANTE-1000-MEIRELES-FORTALEZA-CE.md`).

```markdown
# Relatório de Análise do Imóvel: [ENDEREÇO COMPLETO]

> **Gerado em:** [DATA] | **Nota do Imóvel:** [NOTA]/100 | **Conceito:** [CONCEITO] | **Sinal:** [SINAL] | **Confiança dos dados:** [ALTA, MODERADA ou BAIXA]

**AVISO: Apenas para fins educacionais e de pesquisa. Não é recomendação financeira ou de investimento, nem laudo de avaliação. Consulte sempre profissionais habilitados.**

---

## Resumo executivo

[Resumo em 2 a 3 parágrafos: o que é o imóvel, a avaliação geral com forças e preocupações, e a recomendação final com o porquê]

---

## Perfil do imóvel

| Detalhe | Valor |
|---------|-------|
| Endereço | [Endereço completo] |
| Preço pedido | [R$] |
| Quartos / Banheiros | [X] / [X] |
| Área útil | [X] m² |
| Preço por m² | [R$/m²] |
| Área do terreno | [X] m² |
| Ano de construção | [AAAA] |
| Tipo de imóvel | [Tipo] |
| Vagas de garagem | [X] |
| Condomínio | [R$/mês ou N/A] |
| IPTU anual | [R$] |

---

## Painel da nota

| Categoria | Nota | Peso | Ponderada |
|-----------|------|------|-----------|
| Valor e comparáveis | [X]/100 | 25% | [X x 0,25] |
| Potencial de renda | [X]/100 | 20% | [X x 0,20] |
| Qualidade do bairro | [X]/100 | 20% | [X x 0,20] |
| Potencial de investimento | [X]/100 | 20% | [X x 0,20] |
| Condições de mercado | [X]/100 | 15% | [X x 0,15] |
| **Nota composta** | | | **[TOTAL]/100** |

**Conceito: [CONCEITO]** , [DESCRIÇÃO DO SINAL]

---

## Análise de comparáveis

[ Achados completos do Agente 1, com tabela de comparáveis, ajustes e valor justo estimado ]

---

## Análise de aluguel

[ Achados completos do Agente 2, com tabela de fluxo de caixa nos 3 cenários ]

---

## Relatório do bairro

[ Achados completos do Agente 3, com notas, forças e preocupações ]

---

## Análise de investimento

[ Achados completos do Agente 4, com comparação das 3 estratégias ]

---

## Condições de mercado

[ Achados completos do Agente 5, com classificação do mercado e previsão ]

---

## Avaliação de riscos

| Nº | Risco | Severidade | Probabilidade | Impacto | Mitigação |
|----|-------|------------|---------------|---------|-----------|
| 1 | ... | ... | ... | ... | ... |

---

## Recomendação

### Sinal: [COMPRAR, OBSERVAR ou PASSAR]

[Recomendação com as 3 principais razões, oferta sugerida se for comprar, contingências e próximos passos]

---

*Relatório gerado por AI Real Estate Brasil. Apenas para fins educacionais e de pesquisa. Não é recomendação financeira ou de investimento, nem laudo de avaliação. Confira todos os dados e consulte profissionais habilitados antes de qualquer decisão.*
```

---

## Tratamento de erros

- Se a busca não trouxer dados do anúncio, avise o usuário e peça os detalhes do imóvel manualmente
- Se um agente falhar ou expirar, registre a seção faltante no relatório e pontue só as dimensões disponíveis
- Se forem achados menos de 3 comparáveis, marque a Nota de Comparáveis como "Confiança baixa" e registre no resumo executivo
- Sempre declare as limitações dos dados no relatório, incluindo o fato de que os comparáveis são preços pedidos, não vendas fechadas

## Notas de desempenho

- Fase 1 (descoberta) leva de 15 a 30 segundos
- Fase 2 (5 agentes em paralelo) leva o tempo do agente mais lento, cerca de 60 a 90 segundos
- Fase 3 (síntese) leva de 15 a 30 segundos
- Tempo total esperado: 2 a 3 minutos para uma análise completa

**AVISO: Apenas para fins educacionais e de pesquisa. Não é recomendação financeira ou de investimento, nem laudo de avaliação. Consulte sempre profissionais habilitados.**
