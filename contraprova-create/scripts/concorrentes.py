"""Mapa de concorrentes: inscritos, ritmo, medianas, duração, concentração e palavras dos títulos que mais rendem.

Uso (no PowerShell, @nome sem aspas some sem aviso: escreva sem @ ou entre aspas simples):
  python -I concorrentes.py CanalUm CanalDois --sobre --saida dados/concorrentes
  python -I concorrentes.py --lista handles.txt --saida ... [--semanas 12] [--stop-extra "palavras do nicho"]
  python -I concorrentes.py CanalBr1 CanalBr2 --lang pt --palavras-unicode --saida dados/concorrentes-pt
  python -I concorrentes.py --offline dados/concorrentes/raw --agora 2026-11-25 --saida dados/concorrentes

Online: listagens flat de /videos e /shorts com datas aproximadas (yt-dlp, youtubetab:approximate_date), gravadas
como <handle>_videos.json e <handle>_shorts.json em <saida>/raw/. Inscritos: os da listagem; quando o yt-dlp não traz,
o painel Sobre da página pública. --sobre também grava <handle>_sobre.json (país e data de entrada; melhor esforço).
--lang pt: os títulos de canal que não é em inglês vêm traduzidos para o inglês; uma 2ª passada traz os originais.
Números e datas ficam sempre da 1ª passada, em inglês (com lang diferente de inglês o yt-dlp lê "250 mil
visualizações" como 250). Rode cada idioma numa pasta.
--palavras-unicode: o lift conta palavras com acento (sem a opção, "história" se parte em "hist" e "ria").
Offline: relê uma pasta com esses arquivos.
As datas vêm de "há X semanas": ritmo e "desde" são [ESTIMATIVA]. Views da listagem vêm arredondadas.
No máximo 2 coletas do yt-dlp ao mesmo tempo: com mais, o YouTube passa a pedir "Sign in to confirm you're not a bot".
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import statistics as st
import sys
from collections import Counter
from datetime import datetime, timezone
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import (carimbo, data_utc, fatia_top, inscritos_da_pagina, ler_json, num, preparar_saida,  # noqa: E402
                    salvar_csv, salvar_json, salvar_texto, sobre, tabela_md, url_canal, yt_dlp_json)

# Palavras vazias genéricas (inglês e português). As do nicho entram por --stop-extra.
STOP_BASE = ("the a of in to and that was were from for you your with when how what why it its this are be by on at as "
             "is we our all every o a os as de da do das dos em no na nos nas um uma uns umas para por com que se "
             "mais seu sua como e é").split()

RX_PALAVRA = r"[a-z']+"  # só a–z: parte palavras acentuadas
RX_PALAVRA_UNICODE = r"[a-zà-öø-ÿ']+"  # --palavras-unicode: títulos em português ou espanhol


def titulos_no_idioma(url: str, lang: str, d: dict[str, Any]) -> None:
    """2ª passada só para os títulos: troca o título traduzido pelo do idioma `lang`, casando pelo id."""
    try:
        t = yt_dlp_json(["--flat-playlist", "-J", "--extractor-args", f"youtube:lang={lang}", url])
    except RuntimeError as e:
        d["_titulos"] = f"traduzidos para o inglês (2ª passada falhou: {str(e)[:80]})"
        return
    tit = {e.get("id"): e.get("title") for e in t.get("entries") or [] if e.get("id")}
    for e in d.get("entries") or []:
        o = tit.get(e.get("id"))
        if o and o != e.get("title"):
            e["title_api"], e["title"] = e.get("title"), o
    d["_titulos"] = f"originais (youtube:lang={lang})"


def coletar(handles: list[str], raw: str, com_sobre: bool, lang: str | None = None) -> None:
    os.makedirs(raw, exist_ok=True)
    for h in handles:
        nome = h.strip().lstrip("@")
        for aba in ("videos", "shorts"):
            url = f"{url_canal(h)}/{aba}"
            try:
                d = yt_dlp_json(["--flat-playlist", "-J", "--extractor-args", "youtubetab:approximate_date", url])
            except RuntimeError as e:
                print(f"{nome} {aba}: não lida ({str(e)[:120]})")
                d = {}
            if lang and d.get("entries"):
                titulos_no_idioma(url, lang, d)
            if aba == "videos" and d and d.get("channel_follower_count") is None:
                d["channel_follower_count"] = inscritos_da_pagina(h)
                d["_inscritos_fonte"] = "sobre" if d["channel_follower_count"] is not None else "sem dado"
            salvar_json(os.path.join(raw, f"{nome}_{aba}.json"), d)
        if com_sobre:
            salvar_json(os.path.join(raw, f"{nome}_sobre.json"), sobre(nome))
        print(f"{nome}: ok")


def carregar(pasta: str, h: str, aba: str) -> dict[str, Any]:
    f = os.path.join(pasta, f"{h}_{aba}.json")
    try:
        return ler_json(f) or {}
    except (OSError, ValueError):
        return {}


def analisar(pasta: str, agora: datetime, semanas: int) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]]]:
    saida: dict[str, dict[str, Any]] = {}
    todos: list[dict[str, Any]] = []
    for f in sorted(glob.glob(os.path.join(pasta, "*_videos.json"))):
        h = os.path.basename(f)[: -len("_videos.json")]
        d, s = carregar(pasta, h, "videos"), carregar(pasta, h, "shorts")
        es = [e for e in d.get("entries") or [] if e.get("view_count") is not None]
        if not es:
            continue
        for e in es:
            e["_dt"] = datetime.fromtimestamp(e["timestamp"], tz=timezone.utc) if e.get("timestamp") else None
            e["_ch"] = d.get("channel")
        datados = [e for e in es if e["_dt"]]
        v = [e["view_count"] for e in es]
        topo = sorted(es, key=lambda e: -e["view_count"])

        def por_semana(n: int) -> float:
            return round(sum((agora - e["_dt"]).days <= 7 * n for e in datados) / n, 2)

        primeiro = min((e["_dt"] for e in datados), default=None)
        recentes = [e["view_count"] for e in datados if (agora - e["_dt"]).days <= 7 * semanas]
        durs = [e["duration"] for e in es if e.get("duration")]
        sob = carregar(pasta, h, "sobre")
        saida[h] = {
            "pais_sobre": sob.get("pais"), "entrou_sobre": sob.get("entrou"),
            "canal": d.get("channel"), "inscritos": d.get("channel_follower_count"), "videos": len(es),
            "shorts": len(s.get("entries") or []),
            "primeiro_upload_aprox": primeiro.strftime("%Y-%m") if primeiro else None,
            "uploads_sem_4": por_semana(4), f"uploads_sem_{semanas}": por_semana(semanas),
            "views_soma": sum(v), "mediana": int(st.median(v)),
            f"mediana_ult{semanas}sem": int(st.median(recentes)) if recentes else None,
            "dur_mediana_min": round(st.median(durs) / 60, 1) if durs else None,
            "share_top10": round(fatia_top(v, 10), 1),
            "top10": [(e["view_count"], round((e.get("duration") or 0) / 60),
                       e["_dt"].strftime("%Y-%m") if e["_dt"] else "?", e["title"]) for e in topo[:10]],
        }
        todos += es
    return saida, todos


def lift(todos: list[dict[str, Any]], stop: set[str], corte: float = 0.85, minimo: int = 4,
         rx: str = RX_PALAVRA) -> tuple[int, list[tuple[str, int, float]]]:
    """Palavras sobre-representadas nos títulos do topo (top 15% por views) contra o resto."""
    if not todos:
        return 0, []
    limiar = sorted(e["view_count"] for e in todos)[int(len(todos) * corte)]
    topo: Counter[str] = Counter()
    resto: Counter[str] = Counter()
    for e in todos:
        ws = {w for w in re.findall(rx, (e.get("title") or "").lower()) if w not in stop and len(w) > 2}
        (topo if e["view_count"] >= limiar else resto).update(ws)
    nt = sum(e["view_count"] >= limiar for e in todos)
    nr = sum(e["view_count"] < limiar for e in todos)
    lista = [(w, topo[w], round((topo[w] / nt) / ((resto[w] + 1) / max(nr, 1)), 2)) for w in topo if topo[w] >= minimo]
    return limiar, sorted(lista, key=lambda x: -x[2])


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("handles", nargs="*")
    p.add_argument("--lista", help="arquivo com um handle por linha (# comenta)")
    p.add_argument("--offline", help="pasta com <handle>_videos.json e <handle>_shorts.json")
    p.add_argument("--saida", required=True)
    p.add_argument("--agora", help="data de referência AAAA-MM-DD (padrão: agora)")
    p.add_argument("--semanas", type=int, default=12, help="janela recente, em semanas (padrão 12)")
    p.add_argument("--stop-extra", default="", help="palavras do nicho a ignorar no lift, separadas por espaço")
    p.add_argument("--sobre", action="store_true", help="lê país e data de entrada da aba Sobre (melhor esforço)")
    p.add_argument("--palavras-unicode", action="store_true", help="lift com letras acentuadas")
    p.add_argument("--lang", help="idioma dos títulos (ex.: pt); sem ele, títulos de canal não inglês vêm traduzidos")
    a = p.parse_args()
    handles = list(a.handles)
    if a.lista:
        with open(a.lista, encoding="utf-8-sig") as f:
            handles += [linha.strip() for linha in f if linha.strip() and not linha.lstrip().startswith("#")]
    if bool(handles) == bool(a.offline):
        p.error("informe handles (ou --lista) OU --offline")
    agora = data_utc(a.agora)
    pasta = a.offline or os.path.join(a.saida, "raw")
    if not a.offline:
        coletar(handles, pasta, a.sobre, a.lang)
    res, todos = analisar(pasta, agora, a.semanas)
    if not res:
        print("nenhuma listagem com views em", pasta)
        return 1
    stop = set(STOP_BASE) | set(a.stop_extra.lower().split())
    limiar, palavras = lift(todos, stop, rx=RX_PALAVRA_UNICODE if a.palavras_unicode else RX_PALAVRA)
    numeros = Counter(m.group(1) for e in todos if (m := re.match(r"^(\d+)\b", e.get("title") or "")))
    sem_inscritos = [o["canal"] for o in res.values() if o["inscritos"] is None]

    salvar_json(os.path.join(a.saida, "resumo.json"), {"coleta": a.offline or carimbo(), "agora": agora.isoformat(),
                                                        "canais": res, "lift_limiar": limiar, "lift": palavras[:60],
                                                        "numeros_iniciais": numeros.most_common(15)})
    salvar_csv(os.path.join(a.saida, "concorrentes.csv"),
               [{"handle": h, **{k: v for k, v in o.items() if k != "top10"}} for h, o in res.items()])
    s = a.semanas
    linhas = [[o["canal"], o.get("pais_sobre") or "—", o.get("entrou_sobre") or "—",
               num(o["inscritos"]), o["videos"], o["shorts"], o["primeiro_upload_aprox"] or "?",
               num(o[f"uploads_sem_{s}"], 1), num(o["mediana"]), num(o[f"mediana_ult{s}sem"]),
               num(o["dur_mediana_min"], 0) + " min" if o["dur_mediana_min"] is not None else "—",
               num(o["share_top10"], 0) + "%"]
              for o in sorted(res.values(), key=lambda o: -(o["inscritos"] or 0))]
    texto = "\n".join([
        f"# Concorrentes ({len(res)} canais)", "",
        f"Coleta: {a.offline or carimbo()}. Referência: {agora:%d/%m/%Y}. Datas e ritmo são [ESTIMATIVA] (datas "
        "aproximadas da listagem); medianas e top 10 são [CÁLCULO] sobre views arredondadas.",
        f"Canais sem inscritos: {len(sem_inscritos)} de {len(res)}" + (f" ({', '.join(map(str, sem_inscritos))})"
                                                                      if sem_inscritos else "") + ".", "",
        tabela_md(["Canal", "País (Sobre)", "Entrou em (Sobre)", "Inscritos", "Vídeos", "Shorts", "Desde ~",
                   f"Envios/sem ({s} sem)", "Mediana", f"Mediana {s} sem", "Duração mediana",
                   "Top 10 = % das views"], linhas), "",
        f"**Lift** (palavras nos títulos do top 15%, a partir de {num(limiar)} views, contra o resto): "
        + (", ".join(f"{w} ({num(x, 2)}×)" for w, _, x in palavras[:20]) or "nenhuma com 4 ocorrências ou mais") + ".",
        "**Números de abertura mais usados:** "
        + (", ".join(f"{n} ({c}×)" for n, c in numeros.most_common(8)) or "nenhum") + ".", ""])
    salvar_texto(os.path.join(a.saida, "resumo.md"), texto)
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
