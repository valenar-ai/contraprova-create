"""Calculadoras do planejamento: horas do YPP, orçamento de narração, RPM líquido e capacidade de produção.

Uso:
  python -I calcular.py horas --meta 8000 --duracao-media-min 6
  python -I calcular.py narracao --roteiro episodios/ep01/roteiro.txt --eps-mes 12 --cota 600000
  python -I calcular.py narracao --palavras-ep 2900 --caracteres-por-palavra 6,1 --eps-mes 12
  python -I calcular.py rpm --rpm-bruto 3-8 --fatia-eua 0,4 --retencao-eua 0,3 --fonte "Fonte X, lida em 08/12/2026"
  python -I calcular.py capacidade --horas-ep 20 --horas-semana 30 --fila 3 --cadencia 1

Nenhuma taxa vem escondida: cada número de terceiro entra por argumento, e o resultado sai rotulado. Aceita vírgula
decimal ("0,3"). As regras citadas foram lidas em 08/12/2026; reabra as páginas antes de decidir.
"""
from __future__ import annotations

import argparse
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import num, preparar_saida  # noqa: E402

DIAS_POR_MES = 365 / 12


def numero(texto: str) -> float:
    """'3,5' ou '3.5' → 3.5. Erro de argparse se não for número."""
    try:
        return float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise argparse.ArgumentTypeError(f"não é número: {texto!r}") from None


def fracao(texto: str) -> float:
    v = numero(texto)
    if not 0 <= v <= 1:
        raise argparse.ArgumentTypeError(f"use uma fração entre 0 e 1 (ex.: 0,3 para 30%), veio {texto!r}")
    return v


def faixa(texto: str) -> tuple[float, float]:
    """'3-8' → (3.0, 8.0); '5' → (5.0, 5.0); aceita vírgula decimal ('2,5-7,5')."""
    partes = [p for p in re.split(r"\s*[-–]\s*", texto.strip()) if p]
    if len(partes) == 1:
        v = numero(partes[0])
        return v, v
    if len(partes) == 2:
        a, b = numero(partes[0]), numero(partes[1])
        return min(a, b), max(a, b)
    raise argparse.ArgumentTypeError(f"faixa inválida: {texto!r} (use 3-8 ou 5)")


def views_para_horas(meta_horas: float, duracao_media_min: float) -> float:
    """Views longas necessárias para somar `meta_horas` com a duração média de visualização dada (minutos)."""
    if duracao_media_min <= 0:
        raise ValueError("a duração média tem de ser maior que zero")
    return meta_horas * 60 / duracao_media_min


def limpar_roteiro(texto: str) -> str:
    """Tira o que não é narrado: comentários HTML, títulos markdown, citações (>), marcas entre colchetes ([F03])."""
    texto = re.sub(r"(?s)<!--.*?-->", "", texto)
    linhas = [linha for linha in texto.splitlines() if not linha.lstrip().startswith(("#", ">"))]
    texto = "\n".join(linhas)
    texto = re.sub(r"\[[^\]]*\]", "", texto)
    return re.sub(r"[ \t]+", " ", texto).strip()


def caracteres_mes(chars_ep: int, eps_mes: float, folga: float) -> int:
    return math.ceil(chars_ep * eps_mes * (1 + folga))


def rpm_liquido(bruto: float, fatia_eua: float = 0.0, retencao_eua: float = 0.0, retencao_mundial: float = 0.0) -> float:
    """RPM depois da retenção de imposto dos EUA: sobre a fatia de receita dos EUA (com formulário e tratado) ou sobre
    tudo (sem formulário). Os dois casos não se somam."""
    if retencao_mundial and retencao_eua:
        raise ValueError("use retenção sobre os EUA OU retenção mundial, não as duas")
    if retencao_mundial:
        return bruto * (1 - retencao_mundial)
    return bruto * (1 - fatia_eua * retencao_eua)


def episodios_por_semana(horas_semana: float, horas_ep: float) -> float:
    if horas_ep <= 0:
        raise ValueError("as horas por episódio têm de ser maiores que zero")
    return horas_semana / horas_ep


def semanas_ate_esvaziar(fila: int, capacidade: float, cadencia: float) -> float | None:
    """Semanas até a fila acabar quando a cadência passa da capacidade. None se a fila não diminui."""
    deficit = cadencia - capacidade
    return fila / deficit if deficit > 0 else None


def cmd_horas(a: argparse.Namespace) -> int:
    views = views_para_horas(a.meta, a.duracao_media_min)
    dias = a.meses * DIAS_POR_MES
    print(f"Meta: {num(a.meta)} h com duração média de visualização de {num(a.duracao_media_min, 1)} min.")
    print(f"Views longas necessárias: {num(views)} em {num(a.meses)} meses = {num(views / a.meses)} por mês = "
          f"{num(views / dias)} por dia [CÁLCULO].")
    print("Views de Shorts no feed de Shorts não contam para as horas de vídeo longo (answer/72851).")
    print("Referência lida em 08/12/2026: hoje, 4.000 h em 12 meses (answer/72851); para quem entra a partir de "
          "01/02/2027, 8.000 h em 365 dias (answer/12843009). Reabra as páginas antes de planejar.")
    return 0


def cmd_narracao(a: argparse.Namespace) -> int:
    if a.roteiro:
        with open(a.roteiro, encoding="utf-8-sig") as f:
            texto = f.read()
        if a.limpar:
            texto = limpar_roteiro(texto)
        chars_ep = len(texto)
        origem = f"roteiro real ({num(chars_ep)} caracteres{', limpo' if a.limpar else ''})"
    elif a.palavras_ep is not None and a.caracteres_por_palavra is not None:
        chars_ep = math.ceil(a.palavras_ep * a.caracteres_por_palavra)
        origem = (f"{num(a.palavras_ep)} palavras × {num(a.caracteres_por_palavra, 2)} caracteres por palavra "
                  "[ESTIMATIVA: meça num roteiro real]")
    else:
        print("informe --roteiro, ou --palavras-ep com --caracteres-por-palavra (sem valor padrão escondido)")
        return 2
    total = caracteres_mes(chars_ep, a.eps_mes, a.folga)
    print(f"Por episódio: {num(chars_ep)} caracteres ({origem}).")
    print(f"Por mês: {num(chars_ep)} × {num(a.eps_mes, 1)} episódios × (1 + {num(a.folga * 100)}% de refações) = "
          f"{num(total)} caracteres [CÁLCULO].")
    print("Confira como o seu serviço de voz cobra (com ou sem espaços e pontuação) e se o plano permite uso comercial.")
    if a.cota:
        uso = 100 * total / a.cota
        print(f"Cota do plano: {num(a.cota)} → {num(uso, 1)}% da cota.")
        if uso > 100:
            print("Passa da cota: subir de plano ou comprar crédito é dinheiro. Pergunte ao dono.")
            return 1
    return 0


def cmd_rpm(a: argparse.Namespace) -> int:
    if a.retencao_eua and a.retencao_mundial:
        print("use --retencao-eua OU --retencao-mundial: com formulário fiscal vale a do tratado sobre a receita dos "
              "EUA; sem formulário, a retenção sobre tudo")
        return 2
    if a.retencao_eua and a.fatia_eua is None:
        print("--retencao-eua precisa de --fatia-eua (a fração da receita que vem de espectadores dos EUA)")
        return 2
    lo, hi = a.rpm_bruto
    f = a.fatia_eua or 0.0
    liq = (rpm_liquido(lo, f, a.retencao_eua, a.retencao_mundial), rpm_liquido(hi, f, a.retencao_eua,
                                                                               a.retencao_mundial))
    print(f"RPM bruto: {num(lo, 2)}–{num(hi, 2)} [ESTIMATIVA de {a.fonte}].")
    if not a.retencao_eua and not a.retencao_mundial:
        print("Sem retenção informada: o líquido abaixo é igual ao bruto. A taxa depende do país de residência do dono, "
              "do tratado com os EUA e do formulário fiscal (answer/10391362, lida em 08/12/2026): pergunte ao dono "
              "ou ao contador. Nunca presuma.")
    elif a.retencao_mundial:
        print(f"Retenção sobre toda a receita: {num(a.retencao_mundial * 100, 1)}% (caso sem formulário fiscal).")
    else:
        print(f"Retenção de {num(a.retencao_eua * 100, 1)}% sobre a fatia dos EUA ({num(f * 100, 1)}% da receita).")
    print(f"RPM líquido: {num(liq[0], 2)}–{num(liq[1], 2)} [CÁLCULO sobre ESTIMATIVA].")
    print("Fontes de RPM divergem de 2 a 4 vezes: anote a faixa e quem estimou. Não projete receita antes de cerca de "
          "60 dias de dados do próprio canal no Studio.")
    return 0


def cmd_capacidade(a: argparse.Namespace) -> int:
    cap = episodios_por_semana(a.horas_semana, a.horas_ep)
    rotulo = "[ESTIMATIVA: meça no piloto]" if a.estimado else "[CÁLCULO sobre horas medidas]"
    print(f"Capacidade: {num(a.horas_semana, 1)} h por semana ÷ {num(a.horas_ep, 1)} h por episódio = "
          f"{num(cap, 2)} episódios por semana {rotulo}.")
    if a.cadencia is not None:
        sem = semanas_ate_esvaziar(a.fila, cap, a.cadencia)
        if sem is None:
            print(f"Cadência de {num(a.cadencia, 2)} por semana cabe na capacidade: a fila de {a.fila} não diminui.")
        else:
            print(f"Cadência de {num(a.cadencia, 2)} por semana passa da capacidade: a fila de {a.fila} acaba em "
                  f"{num(sem, 1)} semanas.")
            print("Regra de segurança sugerida: com a fila abaixo de 3, volte a uma cadência menor. Nunca corte "
                  "qualidade para manter a cadência.")
            return 1
    return 0


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True)

    h = sub.add_parser("horas", help="views longas necessárias para uma meta de horas")
    h.add_argument("--meta", type=numero, required=True, help="horas (ex.: 4000 ou 8000)")
    h.add_argument("--duracao-media-min", type=numero, required=True, help="duração média de visualização, em minutos")
    h.add_argument("--meses", type=numero, default=12.0)
    h.set_defaults(func=cmd_horas)

    n = sub.add_parser("narracao", help="caracteres de narração por mês contra a cota do plano")
    n.add_argument("--roteiro", help="arquivo de texto de um roteiro real")
    n.add_argument("--limpar", action="store_true", help="tira títulos, comentários, citações e [marcas] do roteiro")
    n.add_argument("--palavras-ep", type=numero)
    n.add_argument("--caracteres-por-palavra", type=numero)
    n.add_argument("--eps-mes", type=numero, required=True)
    n.add_argument("--folga", type=fracao, default=0.10, help="refações, em fração (padrão 0,10)")
    n.add_argument("--cota", type=numero, help="caracteres por mês do plano")
    n.set_defaults(func=cmd_narracao)

    r = sub.add_parser("rpm", help="faixa de RPM líquido depois da retenção de imposto dos EUA")
    r.add_argument("--rpm-bruto", type=faixa, required=True, help="faixa estimada por terceiro, ex.: 3-8")
    r.add_argument("--fonte", required=True, help="quem estimou e quando (vai no rótulo)")
    r.add_argument("--fatia-eua", type=fracao, help="fração da receita vinda de espectadores dos EUA")
    r.add_argument("--retencao-eua", type=fracao, default=0.0, help="taxa sobre a receita dos EUA (do tratado)")
    r.add_argument("--retencao-mundial", type=fracao, default=0.0, help="taxa sobre toda a receita (sem formulário)")
    r.set_defaults(func=cmd_rpm)

    c = sub.add_parser("capacidade", help="episódios por semana com as horas de produção")
    c.add_argument("--horas-ep", type=numero, required=True)
    c.add_argument("--horas-semana", type=numero, required=True)
    c.add_argument("--fila", type=int, default=0, help="episódios prontos na fila")
    c.add_argument("--cadencia", type=numero, help="episódios publicados por semana")
    c.add_argument("--estimado", action="store_true", help="as horas por episódio ainda não foram medidas")
    c.set_defaults(func=cmd_capacidade)

    a = p.parse_args()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
