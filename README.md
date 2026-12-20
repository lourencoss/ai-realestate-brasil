# AI Real Estate Brasil, Analista de Imóveis para Claude Code

<p align="center">
  <strong>Pesquisa e análise de investimento em imóveis</strong> para Claude Code, adaptada ao Brasil.<br/>
  Analise imóveis, estime aluguel, avalie oportunidades de investimento, escreva anúncios e gere relatórios em PDF, tudo pela linha de comando.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/instala%C3%A7%C3%A3o-um--comando-2d8a4e?style=for-the-badge" alt="Instalação"/>
  <img src="https://img.shields.io/badge/skills-15-c9982e?style=for-the-badge" alt="15 Skills"/>
  <img src="https://img.shields.io/badge/agentes-5-4a9eff?style=for-the-badge" alt="5 Agentes"/>
  <img src="https://img.shields.io/badge/relat%C3%B3rios%20PDF-sim-2d8a4e?style=for-the-badge" alt="Relatórios PDF"/>
  <img src="https://img.shields.io/badge/licen%C3%A7a-MIT-1a2332?style=for-the-badge" alt="Licença MIT"/>
</p>

---

## Aviso de adaptação

Este projeto é uma adaptação brasileira do `ai-realestate-claude`, de [zubair-trabzada](https://github.com/zubair-trabzada/ai-realestate-claude), licenciado em MIT. Todo o crédito pelo desenho original, pela estrutura de skills e agentes e pelo conteúdo base pertence ao autor original. A adaptação troca as fontes de dados, os custos, o financiamento e as regras pelo contexto brasileiro, e reescreve os textos em português. Veja a seção [Licença](#licença) e o arquivo `LICENSE`.

## O que faz

O AI Real Estate Brasil transforma o Claude Code em um sistema completo de pesquisa de imóveis. Ele roda **5 agentes de IA em paralelo** para analisar qualquer imóvel em valor, potencial de renda, qualidade do bairro, potencial de investimento e condições de mercado, e produz uma **Nota do Imóvel (0 a 100)** com sinal claro de comprar, segurar ou passar.

### Destaques

| Recurso | Descrição |
|---------|-----------|
| **Análise completa** | 5 agentes em paralelo analisam valor, renda, bairro, investimento e mercado ao mesmo tempo |
| **Nota do Imóvel (0 a 100)** | Nota composta e ponderada, com conceito (A+ a F) e sinal de investimento |
| **Comparáveis** | Imóveis parecidos anunciados na região, preço por m², estimativa de valor de mercado |
| **Fluxo de caixa** | Aluguel mensal e anual, despesas, receita operacional líquida, cap rate, cash-on-cash |
| **Inteligência de bairro** | Escolas, segurança, mobilidade, demografia, saneamento, risco de alagamento, crescimento |
| **Cenários de investimento** | Comprar e segurar, reformar e revender, comprar, reformar, alugar e refinanciar |
| **Anúncios profissionais** | Descrições de anúncio prontas para portais |
| **Financiamento** | Simulação SFH e SFI, SAC e Price, FGTS, comprometimento de renda |
| **Análise de mercado** | Oferta, prazo médio de venda, tendência de preços, sazonalidade |
| **Triagem de imóveis** | Filtro de imóveis por critério de investimento |
| **Relatórios em PDF** | Relatórios profissionais de 6 páginas, com gráficos, tabelas e medidores |
| **Análise comercial** | Receita operacional líquida, cap rate, prazos de locação, qualidade do inquilino |

---

## Começo rápido

### Instalação em um comando (macOS e Linux)

```bash
git clone https://github.com/lourencoss/ai-realestate-brasil.git
cd ai-realestate-brasil
./install.sh
```

### Requisitos

- Python 3.8 ou superior
- Claude Code CLI
- Git
- `reportlab` (instalado automaticamente)

---

## Comandos

Abra o Claude Code e use estes comandos:

| Comando | O que faz | Saída |
|---------|-----------|-------|
| `/realestate analyze <endereço>` | Análise completa do imóvel (5 agentes em paralelo) | `ANALISE-IMOVEL-*.md` |
| `/realestate quick <endereço>` | Resumo do imóvel em 60 segundos | Saída no terminal |
| `/realestate comps <endereço>` | Análise de imóveis comparáveis | `COMPARAVEIS-*.md` |
| `/realestate rental <endereço>` | Renda de aluguel e fluxo de caixa | `ALUGUEL-*.md` |
| `/realestate listing <endereço>` | Anúncio profissional pronto para portais | `ANUNCIO-*.md` |
| `/realestate invest <endereço>` | Análise de investimento (segurar, reformar, revender) | `INVESTIMENTO-*.md` |
| `/realestate neighborhood <endereço>` | Escolas, segurança, mobilidade, demografia | `BAIRRO-*.md` |
| `/realestate flip <endereço>` | Reformar e revender, com orçamento de reforma | `REFORMA-*.md` |
| `/realestate commercial <endereço>` | Análise de imóvel comercial | `COMERCIAL-*.md` |
| `/realestate mortgage <preço>` | Financiamento e capacidade de pagamento | `FINANCIAMENTO.md` |
| `/realestate market <cidade ou CEP>` | Condições e tendências do mercado local | `MERCADO-*.md` |
| `/realestate compare <end1> <end2>` | Comparação lado a lado de dois imóveis | `COMPARACAO.md` |
| `/realestate screen <critério>` | Triagem de imóveis por critério de investimento | `TRIAGEM-*.md` |
| `/realestate report-pdf` | Relatório profissional em PDF | `RELATORIO-IMOVEL.pdf` |

---

## Arquitetura

```
ai-realestate-brasil/
├── realestate/                     # Skill principal (orquestradora)
│   ├── SKILL.md                    # Arquivo principal, roteamento, nota, padrões de saída
│   └── scripts/
│       └── generate_relatorio_pdf.py  # Gerador de relatório PDF (ReportLab)
├── skills/                         # 14 sub-skills
│   ├── realestate-analyze/         # Orquestradora da análise completa (lança 5 agentes)
│   ├── realestate-comps/           # Análise de imóveis comparáveis
│   ├── realestate-rental/          # Renda de aluguel e fluxo de caixa
│   ├── realestate-listing/         # Escritor de anúncios para portais
│   ├── realestate-invest/          # Análise de investimento (segurar, reformar, revender)
│   ├── realestate-neighborhood/    # Escolas, segurança, mobilidade, demografia
│   ├── realestate-flip/            # Reformar e revender
│   ├── realestate-commercial/      # Análise de imóvel comercial
│   ├── realestate-mortgage/        # Financiamento e capacidade de pagamento
│   ├── realestate-market/          # Condições do mercado local
│   ├── realestate-compare/         # Comparação lado a lado
│   ├── realestate-screen/          # Triagem de imóveis
│   ├── realestate-quick/           # Resumo em 60 segundos
│   └── realestate-report-pdf/      # Geração de relatório PDF
├── agents/                         # 5 agentes em paralelo
│   ├── realestate-comps.md         # Agente de comparáveis
│   ├── realestate-rental.md        # Agente de renda de aluguel
│   ├── realestate-neighborhood.md  # Agente de análise de bairro
│   ├── realestate-invest.md        # Agente de análise de investimento
│   └── realestate-market.md        # Agente de condições de mercado
├── install.sh                      # Instalador em um comando
├── uninstall.sh                    # Desinstalador limpo
├── requirements.txt                # Dependências Python
└── README.md
```

---

## Metodologia da nota

A **Nota do Imóvel (0 a 100)** é uma composição ponderada de 5 dimensões de análise:

| Categoria | Peso | O que mede |
|-----------|------|------------|
| Valor e comparáveis | 25% | Preço contra comparáveis, preço por m², valor justo de mercado |
| Potencial de renda | 20% | Rentabilidade do aluguel, fluxo de caixa, cap rate, cash-on-cash |
| Qualidade do bairro | 20% | Escolas, segurança, mobilidade, amenidades, crescimento |
| Potencial de investimento | 20% | Potencial de valorização, oportunidade de agregar valor, saídas |
| Condições de mercado | 15% | Oferta e demanda, prazo médio de venda, tendência de preços, sazonalidade |

### Conceito e sinal

| Nota | Conceito | Sinal |
|------|----------|-------|
| 85 a 100 | A+ | **Compra forte**, excelente valor em todas as dimensões |
| 70 a 84 | A | **Comprar**, fundamentos favoráveis com riscos gerenciáveis |
| 55 a 69 | B | **Segurar ou observar**, sinais mistos, precisa de due diligence mais profunda |
| 40 a 54 | C | **Cautela**, preocupações relevantes em uma ou mais dimensões |
| 25 a 39 | D | **Passar**, risco e retorno desfavoráveis no preço atual |
| 0 a 24 | F | **Evitar**, sinais de alerta relevantes, melhor desistir |

---

## Tipos de imóvel

| Tipo | Foco principal da análise |
|------|---------------------------|
| **Casa** | Comparáveis, rentabilidade do aluguel, valorização, escolas, potencial de reforma |
| **Apartamento** | Condomínio, restrições de locação, avaliação do prédio, rentabilidade |
| **Cobertura** | Preço por m², liquidez, condomínio alto, público restrito |
| **Sala ou loja comercial** | Receita operacional líquida, cap rate, prazo de locação, qualidade do inquilino |
| **Galpão ou industrial** | Pé-direito, docas, acesso logístico, prazo de locação |
| **Terreno ou lote** | Zoneamento, viabilidade de construção, infraestrutura, melhor uso |
| **Studio ou kitnet** | Aluguel de curto prazo, ocupação, regulamento do condomínio |

---

## Fontes de dados no Brasil

A ferramenta pesquisa dados públicos brasileiros:

- Anúncios e imóveis vendidos em VivaReal, Zap Imóveis, OLX, QuintoAndar e Loft
- Índice FipeZAP de preços de venda e de locação
- IBGE, dados de população, renda e demografia por bairro e município
- Banco Central, taxa Selic e condições de crédito
- Caixa Econômica Federal, regras de SFH, SFI e uso do FGTS
- Secretarias estaduais de segurança pública e Atlas da Violência
- IDEB e ENEM para qualidade das escolas
- Prefeituras, IPTU, zoneamento e risco de alagamento

### Limite honesto dos dados no Brasil

No Brasil **não existe uma base pública de preços de vendas fechadas** como o MLS dos Estados Unidos. Os comparáveis vêm de portais de anúncios, ou seja, são **preços pedidos, não preços fechados**. Anúncios podem estar duplicados, desatualizados ou com preço acima do valor real de venda. Por isso as estimativas de valor deste projeto são aproximações para triagem e decisão, com nível de confiança declarado em cada relatório, e nunca um laudo de avaliação.

---

## Custos brasileiros incluídos nas contas

Toda análise de fluxo de caixa e de investimento inclui, quando aplicável:

- IPTU anual e taxa de condomínio mensal
- ITBI, escritura e registro na compra
- Corretagem na compra e na venda
- Seguro do imóvel
- Taxa de administração (8 a 10% do aluguel) e reserva de manutenção
- Reserva de vacância e reserva de CapEx
- Reforma por categoria, com contingência de 15 a 20%
- Financiamento SFH ou SFI, SAC ou Price, com FGTS quando aplicável

---

## Relatórios em PDF

Gere relatórios profissionais de 6 páginas em PDF com:

- **Capa** com medidor da Nota do Imóvel (0 a 100, com cores)
- **Detalhes do imóvel** (endereço, preço, quartos, banheiros, área, ano, lote)
- **Painel da nota** com gráfico de barras e detalhamento por categoria
- **Análise de comparáveis** com tabela de imóveis parecidos
- **Projeções de fluxo de caixa** mensais e anuais, com métricas de investimento
- **Notas do bairro** com gráfico de barras (escolas, segurança, mobilidade, crescimento)
- **Análise de investimento** com comparação de estratégias e projeções de valorização
- **Recomendação** com oferta sugerida, itens de ação e matriz de riscos

Esquema de cores: azul-marinho (#1a2332), verde (#2d8a4e), dourado (#c9982e).

```bash
# Gerar um relatório de exemplo em PDF
python3 ~/.claude/skills/realestate/scripts/generate_relatorio_pdf.py --demo
```

---

## Exemplo de saída

```
/realestate quick Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  RESUMO RÁPIDO DO IMÓVEL
  Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  Preço:          R$ 850.000
  Quartos/Banhos: 3 quartos / 2 banhos
  Área:           110 m²
  Preço/m²:       R$ 7.727
  Ano:            2015

  Nota do Imóvel: 72/100 (Conceito: A)
  Sinal:          COMPRAR

  3 fatores principais:
  1. Bairro em valorização, alta de 8,2% em 5 anos
  2. Preço na média dos comparáveis, margem para negociar 3 a 5%
  3. Escolas bem avaliadas (7/10) sustentam a demanda

  Aluguel estimado:  R$ 4.200 a R$ 4.600/mês
  Cap rate estimado: 5,2%
  Mercado:            Aquecido, 18 dias de prazo médio de venda

  AVISO: Pesquisa gerada por IA para fins
  educacionais. Não é recomendação financeira
  ou de investimento, nem laudo de avaliação.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Contribuição

1. Faça um fork do repositório
2. Crie sua branch (`git checkout -b feature/nova-analise`)
3. Faça o commit (`git commit -m 'Adiciona nova análise'`)
4. Envie para a branch (`git push origin feature/nova-analise`)
5. Abra um Pull Request

---

## Licença

Licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes. O trabalho original é de zubair-trabzada, licenciado em MIT, e esta adaptação mantém a mesma licença.

---

## Aviso legal

Esta ferramenta serve **apenas para fins educacionais e de pesquisa**. **NÃO** é recomendação financeira ou de investimento, e **NÃO** é laudo de avaliação de imóvel. Valores, estimativas de aluguel e projeções de investimento são aproximações geradas por IA a partir de dados públicos. No Brasil, a avaliação oficial de imóvel segue a norma ABNT NBR 14653 e deve ser feita por profissional habilitado, e o corretor de imóveis pode emitir o Parecer Técnico de Avaliação Mercadológica (PTAM) conforme as normas do COFECI. Sempre confira todas as informações com profissionais habilitados, corretor de imóveis, avaliador, engenheiro, arquiteto e consultor financeiro, antes de qualquer decisão de compra ou investimento. Investimentos em imóveis envolvem risco relevante, incluindo perda de capital.

---

<p align="center">
  Feito para <a href="https://claude.com/claude-code">Claude Code</a>
</p>
