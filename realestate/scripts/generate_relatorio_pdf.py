#!/usr/bin/env python3
"""Gerador de relatório de análise de imóvel em PDF (AI Real Estate Brasil).

Uso:
    python3 generate_relatorio_pdf.py --demo
        Gera um relatório de exemplo: RELATORIO-IMOVEL-exemplo.pdf
    python3 generate_relatorio_pdf.py dados.json
        Gera RELATORIO-IMOVEL.pdf a partir do JSON.
    python3 generate_relatorio_pdf.py dados.json saida.pdf
        Gera o PDF com o nome informado.

O JSON de entrada segue o mesmo formato dos dados de exemplo
retornados por dados_demo(). Campos ausentes recebem valores
padrão, e as seções sem dados aparecem como "Dados não disponíveis".
"""

import json
import math
import os
import sys
from datetime import date
from xml.sax.saxutils import escape

try:
    from reportlab.lib.colors import HexColor, black, white
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.graphics.shapes import Circle, Drawing, Rect, String, Wedge
    from reportlab.platypus import (
        PageBreak,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:
    print("Erro: reportlab é obrigatório. Instale com: pip install reportlab")
    sys.exit(1)


# Paleta de cores
AZUL_MARINHO = HexColor("#1a2332")
AZUL_CLARO = HexColor("#243347")
VERDE = HexColor("#2d8a4e")
VERDE_CLARO = HexColor("#3aaf63")
DOURADO = HexColor("#c9982e")
VERMELHO = HexColor("#d9534f")
AZUL_CEU = HexColor("#4a9eff")
CINZA = HexColor("#78909c")
FUNDO_CLARO = HexColor("#f5f7fa")
TEXTO = HexColor("#1e293b")
TEXTO_CLARO = HexColor("#64748b")
BORDA = HexColor("#cbd5e1")
LINHA_ALT = HexColor("#f0f4f8")

AVISO_TEXTO = (
    "AVISO: este relatório foi gerado por inteligência artificial para fins "
    "educacionais e de pesquisa, a partir de dados públicos. Não é recomendação "
    "financeira ou de investimento, e não é laudo de avaliação de imóvel. "
    "No Brasil, a avaliação oficial segue a norma ABNT NBR 14653 e deve ser feita "
    "por profissional habilitado. Os comparáveis usados são preços pedidos em "
    "portais de anúncios, não preços de vendas fechadas. Confira todos os dados "
    "com profissionais habilitados antes de qualquer decisão."
)


def brl(valor):
    """Formata um número como reais, com separador de milhar brasileiro."""
    try:
        numero = float(valor)
        texto = f"{abs(numero):,.0f}"
    except (TypeError, ValueError):
        return "Dados não disponíveis"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    if numero < 0:
        return f"-R$ {texto}"
    return f"R$ {texto}"


def brl_m2(valor):
    """Formata um valor por m² em reais."""
    try:
        texto = f"{float(valor):,.0f}"
    except (TypeError, ValueError):
        return "Dados não disponíveis"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}/m²"


def cor_da_nota(nota):
    """Verde para 70 ou mais, dourado para 40 a 69, vermelho abaixo de 40."""
    if nota >= 70:
        return VERDE
    if nota >= 40:
        return DOURADO
    return VERMELHO


def conceito_da_nota(nota):
    if nota >= 85:
        return "A+"
    if nota >= 70:
        return "A"
    if nota >= 55:
        return "B"
    if nota >= 40:
        return "C"
    if nota >= 25:
        return "D"
    return "F"


def sinal_da_nota(nota):
    if nota >= 85:
        return "COMPRA FORTE"
    if nota >= 70:
        return "COMPRAR"
    if nota >= 55:
        return "SEGURAR OU OBSERVAR"
    if nota >= 40:
        return "CAUTELA"
    if nota >= 25:
        return "PASSAR"
    return "EVITAR"


def status_da_nota(nota):
    if nota >= 70:
        return "Forte"
    if nota >= 40:
        return "Misto"
    return "Fraco"


def medidor_nota(nota, tamanho=150):
    """Medidor circular da nota, com arco colorido proporcional."""
    desenho = Drawing(tamanho, tamanho)
    centro = tamanho / 2
    raio = tamanho / 2 - 6
    desenho.add(Circle(centro, centro, raio, fillColor=FUNDO_CLARO,
                       strokeColor=BORDA, strokeWidth=1))
    angulo = 360.0 * max(0.0, min(100.0, float(nota))) / 100.0
    if angulo > 0:
        desenho.add(Wedge(centro, centro, raio, 90, -angulo,
                          fillColor=cor_da_nota(nota), strokeColor=None))
    desenho.add(Circle(centro, centro, raio - 18, fillColor=white,
                       strokeColor=None))
    desenho.add(String(centro, centro + 2, str(int(nota)),
                       fontSize=34, fontName="Helvetica-Bold",
                       fillColor=TEXTO, textAnchor="middle"))
    desenho.add(String(centro, centro - 20, "/ 100",
                       fontSize=11, fontName="Helvetica",
                       fillColor=TEXTO_CLARO, textAnchor="middle"))
    return desenho


def grafico_barras(itens, largura=470, altura_linha=30):
    """Gráfico de barras horizontais. Itens: lista de (rótulo, nota 0 a 100)."""
    altura = max(60, altura_linha * len(itens))
    desenho = Drawing(largura, altura)
    largura_barra_max = largura - 210
    y = altura - 22
    for rotulo, nota in itens:
        nota = max(0.0, min(100.0, float(nota)))
        desenho.add(String(0, y, str(rotulo), fontSize=9,
                           fontName="Helvetica-Bold", fillColor=TEXTO))
        desenho.add(Rect(150, y - 2, largura_barra_max, 14,
                         fillColor=FUNDO_CLARO, strokeColor=BORDA,
                         strokeWidth=0.5))
        desenho.add(Rect(150, y - 2, largura_barra_max * nota / 100.0, 14,
                         fillColor=cor_da_nota(nota), strokeColor=None))
        desenho.add(String(150 + largura_barra_max + 8, y, f"{int(nota)}/100",
                           fontSize=9, fontName="Helvetica-Bold",
                           fillColor=TEXTO))
        y -= altura_linha
    return desenho


def estilos():
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle("titulo", parent=base["Title"],
                                 fontSize=26, leading=30,
                                 textColor=AZUL_MARINHO, spaceAfter=6),
        "endereco": ParagraphStyle("endereco", parent=base["Normal"],
                                   fontSize=15, leading=19,
                                   textColor=VERDE, alignment=TA_CENTER,
                                   spaceAfter=4),
        "preco": ParagraphStyle("preco", parent=base["Normal"],
                                fontSize=30, leading=34,
                                textColor=DOURADO, alignment=TA_CENTER,
                                spaceAfter=8),
        "secao": ParagraphStyle("secao", parent=base["Heading1"],
                                fontSize=18, leading=22,
                                textColor=AZUL_MARINHO, spaceBefore=10,
                                spaceAfter=8),
        "subsecao": ParagraphStyle("subsecao", parent=base["Heading2"],
                                   fontSize=13, leading=16,
                                   textColor=VERDE, spaceBefore=8,
                                   spaceAfter=6),
        "corpo": ParagraphStyle("corpo", parent=base["Normal"],
                                fontSize=10, leading=14, textColor=TEXTO,
                                alignment=TA_LEFT, spaceAfter=6),
        "corpo_centro": ParagraphStyle("corpo_centro", parent=base["Normal"],
                                       fontSize=10, leading=14,
                                       textColor=TEXTO, alignment=TA_CENTER,
                                       spaceAfter=6),
        "sinal": ParagraphStyle("sinal", parent=base["Normal"],
                                fontSize=18, leading=22,
                                textColor=AZUL_MARINHO, alignment=TA_CENTER,
                                spaceAfter=6),
        "rodape": ParagraphStyle("rodape", parent=base["Normal"],
                                 fontSize=7, leading=9,
                                 textColor=TEXTO_CLARO, alignment=TA_CENTER),
        "aviso": ParagraphStyle("aviso", parent=base["Normal"],
                                fontSize=7, leading=10,
                                textColor=TEXTO_CLARO, alignment=TA_CENTER,
                                spaceBefore=8),
    }


# Estilos de célula de tabela. As células precisam ser Paragraph para o
# reportlab quebrar o texto dentro da coluna; texto simples transborda
# da célula e invade a coluna vizinha.
ESTILO_CELULA = ParagraphStyle(
    "celula_tabela", parent=getSampleStyleSheet()["Normal"],
    fontName="Helvetica", fontSize=9, leading=11, textColor=TEXTO)
ESTILO_CELULA_CABECALHO = ParagraphStyle(
    "celula_tabela_cabecalho", parent=getSampleStyleSheet()["Normal"],
    fontName="Helvetica-Bold", fontSize=9, leading=11, textColor=white)


def estilo_tabela(extra=None, pad=5):
    comandos = [
        ("BACKGROUND", (0, 0), (-1, 0), AZUL_MARINHO),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("TEXTCOLOR", (0, 1), (-1, -1), TEXTO),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDA),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LINHA_ALT]),
        ("TOPPADDING", (0, 0), (-1, -1), pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if extra:
        comandos.extend(extra)
    return TableStyle(comandos)


def tabela(dados, larguras, extra=None, pad=5):
    """Monta uma tabela com o texto das células quebrado dentro da coluna.

    Texto simples não é quebrado pelo reportlab: ele transborda da célula
    e invade a coluna vizinha. Por isso cada célula vira um Paragraph,
    com escape de caracteres especiais para o analisador XML.
    """
    linhas = []
    for i, linha in enumerate(dados):
        estilo = ESTILO_CELULA_CABECALHO if i == 0 else ESTILO_CELULA
        linhas.append([
            c if isinstance(c, Paragraph) else Paragraph(escape(str(c)), estilo)
            for c in linha
        ])
    tabela_obj = Table(linhas, colWidths=larguras, repeatRows=1)
    tabela_obj.setStyle(estilo_tabela(extra, pad))
    return tabela_obj


def dados_demo():
    """Dados de exemplo: apartamento no Meireles, Fortaleza, CE."""
    return {
        "address": "Rua Tibúrcio Cavalcante, 1000, Meireles, Fortaleza, CE",
        "price": 850000,
        "property_type": "Apartamento",
        "beds": 3,
        "baths": 2,
        "sqm": 110,
        "lot_sqm": 300,
        "year_built": 2015,
        "condo_fee": 850,
        "iptu_annual": 4200,
        "date": "19 de dezembro de 2026",
        "score": 72,
        "categories": [
            {"name": "Valor e comparáveis", "score": 74, "weight": 25},
            {"name": "Potencial de renda", "score": 62, "weight": 20},
            {"name": "Qualidade do bairro", "score": 78, "weight": 20},
            {"name": "Potencial de investimento", "score": 72, "weight": 20},
            {"name": "Condições de mercado", "score": 68, "weight": 15},
        ],
        "comps": [
            {"address": "Rua Osvaldo Cruz, 500, Meireles", "price": 860000,
             "sqm": 110, "price_per_sqm": 7818, "listed_date": "out/2026",
             "distance_km": 0.6},
            {"address": "Av. Beira Mar, 1200, Meireles", "price": 920000,
             "sqm": 115, "price_per_sqm": 8000, "listed_date": "nov/2026",
             "distance_km": 0.9},
            {"address": "Rua João Carvalho, 300, Aldeota", "price": 810000,
             "sqm": 108, "price_per_sqm": 7500, "listed_date": "set/2026",
             "distance_km": 1.4},
            {"address": "Rua Pereira Valente, 700, Meireles", "price": 880000,
             "sqm": 112, "price_per_sqm": 7857, "listed_date": "nov/2026",
             "distance_km": 1.1},
        ],
        "estimated_value": 864000,
        "price_per_sqm": 7727,
        "comps_avg_price_per_sqm": 7794,
        "price_assessment": "Levemente abaixo do preço (-1,6% contra a média dos comparáveis)",
        "cash_flow": {
            "gross_rent_monthly": 4400,
            "vacancy_loss_monthly": -352,
            "effective_gross_monthly": 4048,
            "mortgage_monthly": -2570,
            "iptu_monthly": -350,
            "insurance_monthly": -250,
            "condo_monthly": -850,
            "management_monthly": -404,
            "maintenance_monthly": -202,
            "net_monthly": -578,
            "net_annual": -6936,
        },
        "metrics": [
            {"metric": "Cap rate", "value": "5,2%", "assessment": "Médio"},
            {"metric": "Cash-on-cash", "value": "3,8%", "assessment": "Abaixo da média"},
            {"metric": "Multiplicador de aluguel bruto", "value": "16,1x", "assessment": "Caro para aluguel"},
            {"metric": "DSCR", "value": "1,05", "assessment": "Apertado"},
            {"metric": "Regra de 0,5%", "value": "0,52%", "assessment": "Forte"},
            {"metric": "Ocupação de equilíbrio", "value": "92%", "assessment": "Alta"},
        ],
        "mortgage": {
            "price": 850000, "down_payment": 170000, "loan_amount": 680000,
            "rate_pct": 10.5, "term_years": 30, "system": "SAC",
            "monthly_payment": 6220, "total_monthly": 7670,
        },
        "neighborhood": [
            {"factor": "Escolas", "score": 78},
            {"factor": "Segurança", "score": 72},
            {"factor": "Mobilidade", "score": 65},
            {"factor": "Comércio e serviços", "score": 82},
            {"factor": "Crescimento", "score": 88},
        ],
        "neighborhood_details": [
            {"factor": "Escolas", "detail": "Rede pública nota 7 em 10",
             "note": "Boa oferta de escolas particulares próximas"},
            {"factor": "Segurança", "detail": "22% abaixo da média da cidade",
             "note": "Tendência de melhora em 3 anos"},
            {"factor": "Mobilidade", "detail": "Várias linhas de ônibus",
             "note": "Ciclovia na avenida principal"},
            {"factor": "Renda mediana", "detail": "R$ 9.500 por mês",
             "note": "Acima da mediana de Fortaleza"},
            {"factor": "Crescimento", "detail": "Alta de 8,2% em 5 anos",
             "note": "Lançamentos na orla e expansão de serviços"},
        ],
        "strategies": [
            {"strategy": "Comprar e segurar", "return": "7 a 9% ao ano",
             "timeline": "5 a 10 anos", "risk": "Moderado"},
            {"strategy": "Reformar, alugar e refinanciar",
             "return": "12 a 18% de cash-on-cash",
             "timeline": "Ciclo de 12 a 18 meses", "risk": "Moderado a alto"},
            {"strategy": "Reformar e revender",
             "return": "Lucro de R$ 70 mil a R$ 110 mil",
             "timeline": "4 a 6 meses", "risk": "Alto"},
        ],
        "appreciation": [
            {"year": 1, "conservative": 858500, "moderate": 879750,
             "aggressive": 901000},
            {"year": 3, "conservative": 875965, "moderate": 940245,
             "aggressive": 1011848},
            {"year": 5, "conservative": 893395, "moderate": 1004772,
             "aggressive": 1136658},
            {"year": 10, "conservative": 939636, "moderate": 1198763,
             "aggressive": 1522114},
        ],
        "scenarios": [
            {"scenario": "Otimista", "probability": "25%",
             "return": "+25% a +40% em 5 anos",
             "trigger": "Selic em queda e lançamentos aquecidos"},
            {"scenario": "Base", "probability": "50%",
             "return": "+10% a +20% em 5 anos",
             "trigger": "Mercado estável e valorização moderada"},
            {"scenario": "Pessimista", "probability": "25%",
             "return": "-5% a -15% em 5 anos",
             "trigger": "Juros em alta e oferta em excesso"},
        ],
        "best_strategy": "Comprar e segurar",
        "projected_5y_roi_pct": 48.5,
        "risk_level": "Moderado",
        "market": {
            "type": "Equilibrado (tendendo a vendedor)",
            "median_price": 890000,
            "days_on_market": 34,
            "inventory_months": 3.2,
            "annual_trend_pct": 4.8,
        },
        "key_findings": [
            "Preço 1,6% abaixo da média dos comparáveis, com margem para negociar 3 a 5%.",
            "Bairro em valorização, com alta de 8,2% em 5 anos e lançamentos na orla.",
            "Aluguel estimado de R$ 4.400 por mês, com cap rate de 5,2%.",
            "Fluxo de caixa mensal levemente negativo com financiamento, positivo sem financiamento.",
            "Condomínio de R$ 850 por mês pressiona o fluxo de caixa do aluguel.",
        ],
        "risks": [
            {"factor": "Fluxo de caixa negativo com financiamento",
             "probability": "Alta", "impact": "Médio",
             "note": "Exige entrada maior ou negociação do preço."},
            {"factor": "Alta de juros e da Selic",
             "probability": "Média", "impact": "Alto",
             "note": "Prestação maior e menor demanda de compradores."},
            {"factor": "Oferta de lançamentos na região",
             "probability": "Média", "impact": "Médio",
             "note": "Concorrência com imóveis novos na orla."},
            {"factor": "Vacância acima do esperado",
             "probability": "Baixa", "impact": "Médio",
             "note": "Demanda de locação forte no bairro."},
        ],
        "recommendation": {
            "signal": "COMPRAR",
            "suggested_offer_low": 810000,
            "suggested_offer_high": 830000,
            "summary": (
                "Oportunidade de comprar e segurar em bairro de alto padrão "
                "em Fortaleza, com preço abaixo da média dos comparáveis e "
                "valorização consistente. O fluxo de caixa com financiamento "
                "fica levemente negativo, então a compra faz mais sentido "
                "com entrada maior ou para moradia com potencial de "
                "valorização."
            ),
        },
        "action_items": [
            "Negociar o preço para a faixa de R$ 810 mil a R$ 830 mil.",
            "Fazer vistoria estrutural e conferir a documentação e as dívidas de condomínio.",
            "Simular o financiamento na Caixa (SFH) e comparar SAC e Price.",
            "Conferir o valor venal do IPTU e a situação do zoneamento.",
            "Visitar o imóvel em dois horários diferentes e falar com moradores do prédio.",
        ],
    }


def gerar_relatorio(dados, caminho_saida):
    """Monta o PDF de 6 páginas a partir do dicionário de dados."""
    est = estilos()
    nota = int(dados.get("score", 0))
    conceito = conceito_da_nota(nota)
    sinal = sinal_da_nota(nota)
    data_txt = dados.get("date", date.today().strftime("%d/%m/%Y"))

    doc = SimpleDocTemplate(
        caminho_saida, pagesize=letter,
        topMargin=50, leftMargin=40, rightMargin=40, bottomMargin=50,
        title=f"Relatório de Análise de Imóvel - {dados.get('address', '')}",
        author="AI Real Estate Brasil",
    )

    def rodape(canvas, doc_obj):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(TEXTO_CLARO)
        canvas.drawCentredString(letter[0] / 2, 30,
                                 f"Página {doc_obj.page}  |  AI Real Estate Brasil  |  {data_txt}")
        canvas.restoreState()

    elementos = []

    # Página 1: capa
    elementos.append(Paragraph("Relatório de Análise de Imóvel", est["titulo"]))
    elementos.append(Paragraph(dados.get("address", "Endereço não informado"),
                               est["endereco"]))
    elementos.append(Paragraph(brl(dados.get("price", 0)), est["preco"]))
    elementos.append(Paragraph(f"Gerado em {data_txt}", est["corpo_centro"]))
    elementos.append(Spacer(1, 0.15 * inch))
    elementos.append(medidor_nota(nota))
    elementos.append(Spacer(1, 0.12 * inch))
    elementos.append(Paragraph(
        f"Nota do Imóvel: {nota}/100  |  Conceito: {conceito}",
        est["corpo_centro"]))
    elementos.append(Paragraph(f"Sinal: {sinal}", est["sinal"]))
    detalhes = [
        ["Tipo", dados.get("property_type", "Dados não disponíveis")],
        ["Ano de construção", str(dados.get("year_built", "Dados não disponíveis"))],
        ["Quartos", str(dados.get("beds", "Dados não disponíveis"))],
        ["Banheiros", str(dados.get("baths", "Dados não disponíveis"))],
        ["Área útil", f"{dados.get('sqm', 'Dados não disponíveis')} m²"],
        ["Área do terreno", f"{dados.get('lot_sqm', 'Dados não disponíveis')} m²"],
        ["Condomínio", brl(dados.get("condo_fee", 0)) + "/mês"],
        ["IPTU anual", brl(dados.get("iptu_annual", 0))],
    ]
    elementos.append(tabela([["Detalhe", "Valor"]] + detalhes, [200, 270]))
    elementos.append(Paragraph(AVISO_TEXTO, est["aviso"]))
    elementos.append(PageBreak())

    # Página 2: painel da nota e comparáveis
    elementos.append(Paragraph("Painel da Nota", est["secao"]))
    cats = dados.get("categories", [])
    if cats:
        elementos.append(grafico_barras(
            [(c.get("name", ""), c.get("score", 0)) for c in cats]))
        linhas = [["Categoria", "Nota", "Peso", "Status"]]
        for c in cats:
            linhas.append([c.get("name", ""), f"{c.get('score', 0)}/100",
                           f"{c.get('weight', 0)}%",
                           status_da_nota(c.get("score", 0))])
        elementos.append(Spacer(1, 0.1 * inch))
        elementos.append(tabela(linhas, [200, 70, 60, 140]))
    else:
        elementos.append(Paragraph("Dados não disponíveis.", est["corpo"]))
    elementos.append(Paragraph("Análise de Imóveis Comparáveis", est["subsecao"]))
    comps = dados.get("comps", [])
    if comps:
        linhas = [["Endereço", "Preço", "Área", "R$/m²", "Anunciado", "Dist."]]
        for c in comps:
            linhas.append([
                c.get("address", ""),
                brl(c.get("price", 0)),
                f"{c.get('sqm', '')} m²",
                brl_m2(c.get("price_per_sqm", 0)),
                str(c.get("listed_date", "")),
                f"{c.get('distance_km', '')} km",
            ])
        elementos.append(tabela(linhas, [160, 80, 55, 70, 65, 40]))
        elementos.append(Spacer(1, 0.08 * inch))
        elementos.append(Paragraph(
            f"Valor estimado: {brl(dados.get('estimated_value', 0))}  |  "
            f"Preço por m² do imóvel: {brl_m2(dados.get('price_per_sqm', 0))}  |  "
            f"Média dos comparáveis: {brl_m2(dados.get('comps_avg_price_per_sqm', 0))}",
            est["corpo"]))
        elementos.append(Paragraph(
            f"Avaliação: {dados.get('price_assessment', 'Dados não disponíveis')}",
            est["corpo"]))
    else:
        elementos.append(Paragraph("Dados não disponíveis.", est["corpo"]))
    elementos.append(PageBreak())

    # Página 3: fluxo de caixa
    elementos.append(Paragraph("Projeção de Fluxo de Caixa", est["secao"]))
    fluxo = dados.get("cash_flow", {})
    if fluxo:
        linhas = [["Item", "Mensal", "Anual"]]
        itens_fluxo = [
            ("Aluguel bruto", fluxo.get("gross_rent_monthly", 0)),
            ("Perda por vacância", fluxo.get("vacancy_loss_monthly", 0)),
            ("Renda bruta efetiva", fluxo.get("effective_gross_monthly", 0)),
            ("Prestação do financiamento", fluxo.get("mortgage_monthly", 0)),
            ("IPTU", fluxo.get("iptu_monthly", 0)),
            ("Seguro", fluxo.get("insurance_monthly", 0)),
            ("Condomínio", fluxo.get("condo_monthly", 0)),
            ("Administração", fluxo.get("management_monthly", 0)),
            ("Manutenção", fluxo.get("maintenance_monthly", 0)),
        ]
        for nome, mensal in itens_fluxo:
            linhas.append([nome, brl(mensal), brl(mensal * 12)])
        linhas.append(["Fluxo líquido", brl(fluxo.get("net_monthly", 0)),
                       brl(fluxo.get("net_annual", 0))])
        elementos.append(tabela(
            linhas, [220, 125, 125], pad=3,
            extra=[("BACKGROUND", (0, -1), (-1, -1), LINHA_ALT),
                   ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold")]))
    else:
        elementos.append(Paragraph("Dados não disponíveis.", est["corpo"]))
    elementos.append(Paragraph("Métricas de Investimento", est["subsecao"]))
    metricas = dados.get("metrics", [])
    if metricas:
        linhas = [["Métrica", "Valor", "Avaliação"]]
        for m in metricas:
            linhas.append([m.get("metric", ""), m.get("value", ""),
                           m.get("assessment", "")])
        elementos.append(tabela(linhas, [220, 110, 140], pad=3))
    elementos.append(Paragraph("Resumo do Financiamento", est["subsecao"]))
    fin = dados.get("mortgage", {})
    if fin:
        linhas = [
            ["Item", "Valor"],
            ["Preço", brl(fin.get("price", 0))],
            ["Entrada", brl(fin.get("down_payment", 0))],
            ["Valor financiado", brl(fin.get("loan_amount", 0))],
            ["Taxa, prazo e sistema",
             f"{fin.get('rate_pct', '')}% ao ano, {fin.get('term_years', '')} anos, {fin.get('system', '')}"],
            ["Prestação mensal", brl(fin.get("monthly_payment", 0))],
            ["Custo mensal total", brl(fin.get("total_monthly", 0))],
        ]
        elementos.append(tabela(linhas, [220, 250], pad=3))
    elementos.append(PageBreak())

    # Página 4: bairro
    elementos.append(Paragraph("Análise de Bairro", est["secao"]))
    bairro = dados.get("neighborhood", [])
    if bairro:
        elementos.append(grafico_barras(
            [(b.get("factor", ""), b.get("score", 0)) for b in bairro]))
    detalhes_bairro = dados.get("neighborhood_details", [])
    if detalhes_bairro:
        elementos.append(Paragraph("Detalhes do Bairro", est["subsecao"]))
        linhas = [["Fator", "Detalhe", "Observação"]]
        for d in detalhes_bairro:
            linhas.append([d.get("factor", ""), d.get("detail", ""),
                           d.get("note", "")])
        elementos.append(tabela(linhas, [110, 170, 190]))
    mercado = dados.get("market", {})
    if mercado:
        elementos.append(Paragraph("Mercado Local", est["subsecao"]))
        linhas = [
            ["Métrica", "Valor"],
            ["Tipo de mercado", str(mercado.get("type", ""))],
            ["Preço mediano", brl(mercado.get("median_price", 0))],
            ["Prazo médio de venda", f"{mercado.get('days_on_market', '')} dias"],
            ["Oferta", f"{mercado.get('inventory_months', '')} meses"],
            ["Tendência anual", f"{mercado.get('annual_trend_pct', '')}%"],
        ]
        elementos.append(tabela(linhas, [220, 250]))
    elementos.append(PageBreak())

    # Página 5: investimento
    elementos.append(Paragraph("Análise de Investimento", est["secao"]))
    estrategias = dados.get("strategies", [])
    if estrategias:
        elementos.append(Paragraph("Comparação de Estratégias", est["subsecao"]))
        linhas = [["Estratégia", "Retorno projetado", "Prazo", "Risco"]]
        for e in estrategias:
            linhas.append([e.get("strategy", ""), e.get("return", ""),
                           e.get("timeline", ""), e.get("risk", "")])
        elementos.append(tabela(linhas, [150, 130, 110, 80]))
    valorizacao = dados.get("appreciation", [])
    if valorizacao:
        elementos.append(Paragraph("Projeções de Valorização", est["subsecao"]))
        linhas = [["Ano", "Conservador (1%)", "Moderado (3,5%)", "Agressivo (6%)"]]
        for v in valorizacao:
            linhas.append([f"Ano {v.get('year', '')}",
                           brl(v.get("conservative", 0)),
                           brl(v.get("moderate", 0)),
                           brl(v.get("aggressive", 0))])
        elementos.append(tabela(linhas, [80, 130, 130, 130]))
    cenarios = dados.get("scenarios", [])
    if cenarios:
        elementos.append(Paragraph("Análise de Cenários", est["subsecao"]))
        linhas = [["Cenário", "Probabilidade", "Retorno esperado", "Gatilho"]]
        for c in cenarios:
            linhas.append([c.get("scenario", ""), c.get("probability", ""),
                           c.get("return", ""), c.get("trigger", "")])
        elementos.append(tabela(linhas, [80, 80, 130, 180]))
    elementos.append(PageBreak())

    # Página 6: recomendação e riscos
    elementos.append(Paragraph("Recomendação e Fatores de Risco", est["secao"]))
    rec = dados.get("recommendation", {})
    elementos.append(Paragraph("Recomendação de Investimento", est["subsecao"]))
    elementos.append(Paragraph(
        f"Sinal: {rec.get('signal', sinal)}  |  Nota: {nota}/100 ({conceito})",
        est["sinal"]))
    if rec.get("suggested_offer_low") and rec.get("suggested_offer_high"):
        elementos.append(Paragraph(
            f"Oferta sugerida: {brl(rec['suggested_offer_low'])} a "
            f"{brl(rec['suggested_offer_high'])}", est["corpo_centro"]))
    if rec.get("summary"):
        elementos.append(Paragraph(rec["summary"], est["corpo"]))
    acoes = dados.get("action_items", [])
    if acoes:
        elementos.append(Paragraph("Itens de Ação Antes da Compra", est["subsecao"]))
        for i, item in enumerate(acoes, 1):
            elementos.append(Paragraph(f"{i}. {item}", est["corpo"]))
    achados = dados.get("key_findings", [])
    if achados:
        elementos.append(Paragraph("Principais Achados", est["subsecao"]))
        for item in achados:
            elementos.append(Paragraph(f"- {item}", est["corpo"]))
    riscos = dados.get("risks", [])
    if riscos:
        elementos.append(Paragraph("Fatores de Risco", est["subsecao"]))
        linhas = [["Fator", "Probabilidade", "Impacto", "Observação"]]
        for r in riscos:
            linhas.append([r.get("factor", ""), r.get("probability", ""),
                           r.get("impact", ""), r.get("note", "")])
        elementos.append(tabela(linhas, [140, 80, 60, 190]))
    elementos.append(Spacer(1, 0.15 * inch))
    elementos.append(Paragraph(
        "Gerado por AI Real Estate Brasil para Claude Code", est["rodape"]))
    elementos.append(Paragraph(AVISO_TEXTO, est["aviso"]))

    doc.build(elementos, onFirstPage=rodape, onLaterPages=rodape)


def main(argv):
    if len(argv) <= 1 or argv[1] == "--demo":
        dados = dados_demo()
        saida = "RELATORIO-IMOVEL-exemplo.pdf"
        gerar_relatorio(dados, saida)
        print(f"Relatório de exemplo gerado: {saida}")
        return 0

    caminho_json = argv[1]
    saida = argv[2] if len(argv) > 2 else "RELATORIO-IMOVEL.pdf"
    if not os.path.exists(caminho_json):
        print(f"Erro: arquivo não encontrado: {caminho_json}")
        return 1
    with open(caminho_json, "r", encoding="utf-8") as f:
        dados = json.load(f)
    gerar_relatorio(dados, saida)
    print(f"Relatório gerado: {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
