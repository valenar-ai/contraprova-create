"""Validação de país e idioma por busca no YouTube: onde as fórmulas de título têm demanda e onde canal pequeno emplaca.

Uso:
  python -I validar_pais.py --config mercados.json --saida dados/validacao
  python -I validar_pais.py --config mercados.json --offline dados/validacao/raw \\
         --inscritos dados/validacao/canais_checados.json --saida dados/validacao

Config (modelo em assets/exemplos/mercados.json):
  {"duracao_min_s": 480, "resultados": 40, "filtro_este_ano": true, "titulo_original": true,
   "limiar_hit": 100000, "limiar_canal": 50000, "canal_pequeno": 15000,
   "mercados": {"EUA": {"gl": "US", "hl": "en", "filtro_titulo": "regex do nicho", "consultas": ["...", "..."]}}}

Online: cada consulta vira uma busca com o gl/hl DO MERCADO e o filtro "Este ano"; o JSON bruto vai para
<saida>/raw/. Os títulos da busca vêm traduzidos para o inglês; com "titulo_original" (padrão), cada um é trocado pelo
original pelo oEmbed antes do filtro (o da API fica em title_api). Depois, os canais com vídeo acima de limiar_canal
têm os inscritos lidos (aba Vídeos; se o yt-dlp não trouxer, o painel Sobre da página).
Offline: relê os JSON salvos (chave _mercado) e, com --inscritos, um canais_checados.json salvo.
Saídas: resumo_buscas.json, canais_checados.json, por_consulta.json e resumo.md (tabela por mercado, tabela por
consulta e quantos canais ficaram sem inscritos: sem o número, o canal não entra em "pequenos com hit").
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import statistics as st
import sys
import urllib.parse
from collections import defaultdict
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import (SP_ESTE_ANO, carimbo, inscritos_da_pagina, ler_json, mediana, num, preparar_saida,  # noqa: E402
                    salvar_json, salvar_texto, tabela_md, titulo_original, yt_dlp_json)


def slug(texto: str) -> str:
    return re.sub(r"[^\w]+", "_", texto.lower())[:60].strip("_")


def trocar_por_originais(entries: list[dict[str, Any]], fios: int = 4) -> int:
    """Troca o título traduzido da busca pelo original (oEmbed), guardando o da API em title_api. Devolve quantos
    títulos mudaram."""
    from concurrent.futures import ThreadPoolExecutor

    ids = [e["id"] for e in entries if e.get("id")]
    with ThreadPoolExecutor(max_workers=fios) as ex:
        originais = dict(zip(ids, ex.map(titulo_original, ids)))
    mudou = 0
    for e in entries:
        t = originais.get(e.get("id"))
        if t and t != e.get("title"):
            e["title_api"], e["title"] = e.get("title"), t
            mudou += 1
    return mudou


def url_busca(consulta: str, gl: str, hl: str, este_ano: bool) -> str:
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(consulta)
    if este_ano:
        url += "&sp=" + SP_ESTE_ANO
    return url + f"&gl={gl}&hl={hl}"


def buscar(cfg: dict[str, Any], raw: str) -> None:
    os.makedirs(raw, exist_ok=True)
    n = int(cfg.get("resultados", 40))
    for mercado, m in cfg["mercados"].items():
        for q in m["consultas"]:
            url = url_busca(q, m["gl"], m["hl"], cfg.get("filtro_este_ano", True))
            try:
                d = yt_dlp_json(["--flat-playlist", "-J", "-I", f"1:{n}", url], timeout=300)
            except RuntimeError as e:
                print("ERRO", mercado, q, str(e)[:200])
                continue
            d["_mercado"], d["_consulta"], d["_url"] = mercado, q, url
            if cfg.get("titulo_original", True):
                trocar_por_originais(d.get("entries") or [])
                d["_titulos"] = "originais (oEmbed)"
            salvar_json(os.path.join(raw, f"{slug(mercado)}__{slug(q)}.json"), d)
            print(mercado, "|", q, "|", len(d.get("entries") or []))


def _relevantes(d: dict[str, Any], rx: str | None, dmin: int) -> list[dict[str, Any]]:
    """Vídeos longos (≥ dmin s) com views, cujo título passa no filtro do mercado."""
    return [e for e in d.get("entries") or []
            if e.get("view_count") is not None and e.get("duration") and e["duration"] >= dmin
            and (not rx or re.search(rx, e.get("title") or "", re.I))]


def agregar(cfg: dict[str, Any], raw: str) -> tuple[dict[str, Any], dict[str, Any]]:
    filtros = {k: v.get("filtro_titulo") for k, v in cfg["mercados"].items()}
    dmin = int(cfg.get("duracao_min_s", 480))
    vids: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(raw, "*.json"))):
        d = ler_json(f)
        mercado = d.get("_mercado") or d.get("_pais")
        if mercado not in filtros:
            continue
        for e in _relevantes(d, filtros[mercado], dmin):
            vids[mercado][e["id"]] = e
    hit, lim_canal = int(cfg.get("limiar_hit", 100_000)), int(cfg.get("limiar_canal", 50_000))
    saida, canais = {}, {}
    for mercado, V in vids.items():
        longos = list(V.values())
        v = [e["view_count"] for e in longos]
        grandes = [e for e in longos if e["view_count"] >= hit]
        por_canal: dict[str, int] = defaultdict(int)
        for e in grandes:
            por_canal[e.get("channel") or "?"] += 1
        dois = sorted(por_canal.values(), reverse=True)[:2]
        saida[mercado] = {
            "videos_relevantes_longos": len(longos), "mediana_views": int(st.median(v)) if v else 0,
            "n_hit": len(grandes), "n_500k": sum(x >= 500_000 for x in v),
            "canais_distintos_com_hit": len(por_canal),
            "canais_hit": dict(sorted(por_canal.items(), key=lambda x: -x[1])),
            "hits_dos_2_maiores": sum(dois),
            "duracao_mediana_min": round(st.median(e["duration"] for e in longos) / 60, 1) if longos else 0,
            "top5": [(e["view_count"], e.get("channel"), e.get("title"), round(e["duration"] / 60))
                     for e in sorted(longos, key=lambda e: -e["view_count"])[:5]],
        }
        for e in longos:
            if e["view_count"] >= lim_canal and e.get("channel_id"):
                c = canais.setdefault(e["channel_id"], {"channel": e.get("channel"), "url": e.get("channel_url"),
                                                        "mercados": set(), "max_views": 0})
                c["mercados"].add(mercado)
                c["max_views"] = max(c["max_views"], e["view_count"])
    for c in canais.values():
        c["mercados"] = sorted(c["mercados"])
    return saida, canais


def por_consulta(cfg: dict[str, Any], raw: str) -> list[dict[str, Any]]:
    """Uma linha por busca: resultados, longos relevantes, mediana, hits, canais com hit e os 3 maiores. Mostra qual
    fórmula puxa o número e se alguma puxou outro nicho (abra antes de dar nota)."""
    filtros = {k: v.get("filtro_titulo") for k, v in cfg["mercados"].items()}
    dmin, hit = int(cfg.get("duracao_min_s", 480)), int(cfg.get("limiar_hit", 100_000))
    linhas = []
    for f in sorted(glob.glob(os.path.join(raw, "*.json"))):
        d = ler_json(f)
        mercado = d.get("_mercado") or d.get("_pais")
        if mercado not in filtros:
            continue
        rel = _relevantes(d, filtros[mercado], dmin)
        v = [e["view_count"] for e in rel]
        hits = [e for e in rel if e["view_count"] >= hit]
        topo = sorted(rel, key=lambda e: -e["view_count"])[:3]
        linhas.append({"mercado": mercado, "consulta": d.get("_consulta"), "resultados": len(d.get("entries") or []),
                       "longos_relevantes": len(rel), "mediana": int(st.median(v)) if v else 0, "hits": len(hits),
                       "canais_com_hit": len({e.get("channel") for e in hits}),
                       "top3": [(e["view_count"], e.get("channel"), (e.get("title") or "")[:60]) for e in topo]})
    return linhas


def ler_inscritos(canais: dict[str, Any], arquivo: str | None) -> None:
    if arquivo:
        salvos = ler_json(arquivo)
        for cid, c in canais.items():
            if cid in salvos:
                c["subs"] = salvos[cid].get("subs")
                c["mediana_ult60"] = salvos[cid].get("mediana_ult60")
        return
    for cid, c in canais.items():
        url = c.get("url") or f"https://www.youtube.com/channel/{cid}"
        try:
            d = yt_dlp_json(["--flat-playlist", "-J", "-I", "1:60", url.rstrip("/") + "/videos"], timeout=300)
        except RuntimeError as e:
            c["subs"], c["erro"] = None, str(e)[:120]
            continue
        vs = [x["view_count"] for x in d.get("entries") or [] if x.get("view_count") is not None]
        c["subs"] = d.get("channel_follower_count")
        if c["subs"] is None:
            c["subs"] = inscritos_da_pagina(url)
            c["subs_fonte"] = "pagina" if c["subs"] is not None else "sem dado"
        c["mediana_ult60"] = int(mediana(vs)) if vs else None
        c["n_lidos"] = len(vs)


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", required=True)
    p.add_argument("--offline", help="pasta com os JSON das buscas já feitas")
    p.add_argument("--inscritos", help="canais_checados.json salvo (offline); sem ele, lê os inscritos na rede")
    p.add_argument("--saida", required=True)
    a = p.parse_args()
    cfg = ler_json(a.config)
    raw = a.offline or os.path.join(a.saida, "raw")
    if not a.offline:
        buscar(cfg, raw)
    res, canais = agregar(cfg, raw)
    linhas_q = por_consulta(cfg, raw)
    if not linhas_q:
        print("nenhuma busca salva em", raw)
        return 1
    if a.offline and not a.inscritos:
        print("offline sem --inscritos: pulando a leitura de inscritos (canais pequenos com hit ficam sem resposta)")
    else:
        ler_inscritos(canais, a.inscritos)
    hit, pequeno = int(cfg.get("limiar_hit", 100_000)), int(cfg.get("canal_pequeno", 15_000))
    for mercado, o in res.items():
        o["pequenos_com_hit"] = sorted(
            [(c["channel"], c.get("subs"), c["max_views"]) for c in canais.values()
             if mercado in c["mercados"] and c.get("subs") is not None and c["subs"] < pequeno and c["max_views"] >= hit],
            key=lambda x: -x[2])
        o["canais_sem_inscritos"] = sum(1 for c in canais.values() if mercado in c["mercados"] and c.get("subs") is None)
        o["canais_checados"] = sum(1 for c in canais.values() if mercado in c["mercados"])
    salvar_json(os.path.join(a.saida, "resumo_buscas.json"), res)
    salvar_json(os.path.join(a.saida, "canais_checados.json"), canais)
    salvar_json(os.path.join(a.saida, "por_consulta.json"), linhas_q)
    linhas = [[m, o["videos_relevantes_longos"], num(o["mediana_views"]), o["n_hit"], o["canais_distintos_com_hit"],
               f"{o['hits_dos_2_maiores']} de {o['n_hit']}",
               "; ".join(f"{n} ({num(s)} → {num(v)})" for n, s, v in o["pequenos_com_hit"]) or "—",
               f"{o['canais_sem_inscritos']} de {o['canais_checados']}"]
              for m, o in sorted(res.items(), key=lambda x: -x[1]["mediana_views"])]
    texto = "\n".join([
        "# Validação de país", "",
        f"Coleta: {a.offline or carimbo()}. Consultas por mercado: "
        + "; ".join(f"{m} {len(c['consultas'])}" for m, c in cfg["mercados"].items())
        + f". Conta só vídeos ≥ {cfg.get('duracao_min_s', 480)} s cujo título passa no filtro do mercado.", "",
        tabela_md(["Mercado", "Vídeos longos relevantes", "Mediana de views", f"Vídeos ≥{num(hit)}",
                   f"Canais distintos com ≥{num(hit)}", "Hits dos 2 maiores canais",
                   f"Canais pequenos (<{num(pequeno)} inscritos) com hit (inscritos → máx. views)",
                   "Canais sem inscritos (ficam fora dos pequenos)"], linhas), "",
        "## Por consulta (abra a busca antes de dar nota: uma fórmula pode puxar outro nicho)", "",
        tabela_md(["Mercado", "Consulta", "Resultados", "Longos relevantes", "Mediana", f"≥{num(hit)}",
                   "Canais com hit", "Os 3 maiores (views · canal · título)"],
                  [[q["mercado"], q["consulta"], q["resultados"], q["longos_relevantes"], num(q["mediana"]), q["hits"],
                    q["canais_com_hit"], "; ".join(f"{num(v)} · {c} · {t}" for v, c, t in q["top3"]) or "—"]
                   for q in linhas_q]), "",
        "**Limitações (registre no relatório):** a busca é personalizada e sai do IP desta máquina; 4–5 consultas por "
        "mercado são amostra, não censo; as views não estão normalizadas pela idade do vídeo; as contagens da listagem "
        "vêm arredondadas; RPM não é medido aqui (use RPM líquido, references/pesquisa.md, seção 3).", ""])
    salvar_texto(os.path.join(a.saida, "resumo.md"), texto)
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
