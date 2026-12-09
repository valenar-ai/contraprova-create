"""Catálogo completo de um canal de referência e as estatísticas do relatório (references/pesquisa.md, seção 2).

Uso (no PowerShell, @nome sem aspas some sem aviso: escreva sem @ ou entre aspas simples):
  python -I catalogo_canal.py NomeDoCanal --saida dados/referencia --sobre
  python -I catalogo_canal.py NomeDoCanal --saida dados/referencia --max 200
  python -I catalogo_canal.py --offline dados/referencia/raw --agora 2026-11-25 --saida dados/referencia

Online:  listagens flat (Vídeos, Shorts, Ao vivo) e o info.json e a thumb de cada vídeo longo (uma chamada do yt-dlp,
         -i, 0,5 s entre pedidos), tudo em <saida>/raw/. Só metadados públicos: não baixa vídeo (vídeo ou trecho pede
         o OK do dono). --sobre lê país e data de entrada da aba Sobre pública.
Offline: relê uma coleta salva (<pasta>/info/*.info.json e, se houver, <pasta>/flat_*.json).
--agora AAAA-MM-DD fixa a data de referência de "dias no ar" e "últimas N semanas" (padrão: agora).

Saídas: videos.csv, resumo.json e resumo.md (tabelas prontas, rotuladas [CÁLCULO], com a data da coleta e quantos
info.json chegaram de quantos vídeos listados: conte pelos arquivos, nunca pelo pedido).
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True  # não grava __pycache__ na pasta da skill
from _comum import (carimbo, data_utc, fatia_top, ler_json, mediana, num, preparar_saida, salvar_csv,  # noqa: E402
                    salvar_json, salvar_texto, sobre, tabela_md, url_canal, yt_dlp_arquivos, yt_dlp_json)

DIAS = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]


def coletar(canal: str, raw: str, maximo: int | None) -> dict[str, Any]:
    base = url_canal(canal)
    os.makedirs(os.path.join(raw, "info"), exist_ok=True)
    abas: dict[str, int | None] = {}
    flat: dict[str, Any] = {}
    for aba in ("videos", "shorts", "streams"):
        args = ["--flat-playlist", "-J", f"{base}/{aba}"]
        if aba == "videos" and maximo:
            args[2:2] = ["-I", f"1:{maximo}"]
        try:
            d = yt_dlp_json(args)
        except RuntimeError as e:
            abas[aba] = None
            print(f"aba {aba}: não lida ({str(e)[:120]})")
            continue
        salvar_json(os.path.join(raw, f"flat_{aba}.json"), d)
        abas[aba] = len(d.get("entries") or [])
        if aba == "videos":
            flat = d
    ids = [e["id"] for e in (flat.get("entries") or []) if e.get("id")]
    salvar_texto(os.path.join(raw, "ids.txt"), "\n".join(f"https://www.youtube.com/watch?v={i}" for i in ids))
    codigo, log = yt_dlp_arquivos(["-i", "--skip-download", "--write-info-json", "--write-thumbnail",
                                   "--sleep-requests", "0.5", "-o", os.path.join(raw, "info", "%(id)s.%(ext)s"),
                                   "-a", os.path.join(raw, "ids.txt")], timeout=max(600, 40 * len(ids)))
    salvar_texto(os.path.join(raw, "info_log.txt"), log)
    return {"abas": abas, "ids_pedidos": len(ids), "codigo_yt_dlp": codigo}


def carregar(pasta: str) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, int | None]]:
    infos = [ler_json(f) for f in sorted(glob.glob(os.path.join(pasta, "info", "*.info.json")))]
    arq_flat = os.path.join(pasta, "flat_videos.json")
    flat = ler_json(arq_flat) if os.path.exists(arq_flat) else {}
    abas: dict[str, int | None] = {}
    for aba in ("videos", "shorts", "streams"):
        f = os.path.join(pasta, f"flat_{aba}.json")
        if os.path.exists(f) and os.path.getsize(f) > 0:
            try:
                abas[aba] = len((ler_json(f) or {}).get("entries") or [])
            except ValueError:
                abas[aba] = None
        else:
            abas[aba] = None
    return infos, flat, abas


def momento(d: dict[str, Any]) -> datetime | None:
    if d.get("timestamp"):
        return datetime.fromtimestamp(d["timestamp"], tz=timezone.utc)
    if d.get("upload_date"):
        return datetime.strptime(d["upload_date"], "%Y%m%d").replace(tzinfo=timezone.utc)
    return None


def linha(d: dict[str, Any], agora: datetime) -> dict[str, Any]:
    ts = momento(d)
    dias = (agora - ts).total_seconds() / 86400 if ts else None
    views = d.get("view_count") or 0
    audio = sorted({x.get("language") for x in d.get("formats") or []
                    if x.get("acodec") not in (None, "none") and x.get("language")})
    desc = d.get("description") or ""
    return {
        "id": d["id"], "titulo": d.get("title"), "url": f"https://www.youtube.com/watch?v={d['id']}",
        "publicado_utc": ts.strftime("%Y-%m-%d %H:%M") if ts else "", "mes": ts.strftime("%Y-%m") if ts else "",
        "dia_semana": DIAS[ts.weekday()] if ts else "", "duracao_s": d.get("duration"),
        "views": views, "likes": d.get("like_count"), "comentarios": d.get("comment_count"),
        "dias_no_ar": round(dias, 1) if dias is not None else None,
        "views_por_dia": round(views / max(dias, 1), 1) if dias is not None else None,
        "capitulos": len(d.get("chapters") or []),
        "timestamps_na_descricao": bool(re.search(r"^\s*\d{1,2}:\d{2}", desc, re.M)),
        "n_tags": len(d.get("tags") or []), "idioma": d.get("language"),
        "faixas_audio": " ".join(a for a in audio if a), "dublado": any(a != d.get("language") for a in audio),
        "categoria": ";".join(d.get("categories") or []), "len_descricao": len(desc),
        "links_na_descricao": len(re.findall(r"https?://\S+", desc)), "hashtags": " ".join(re.findall(r"#\w+", desc)),
    }


def mmss(segundos: float | None) -> str:
    if segundos is None:
        return "—"
    s = int(round(segundos))
    return f"{s // 60}:{s % 60:02d}"


def data_hora(r: dict[str, Any]) -> datetime:
    return datetime.strptime(r["publicado_utc"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


def estatisticas(rows: list[dict[str, Any]], agora: datetime) -> dict[str, Any]:
    datados = sorted((r for r in rows if r["publicado_utc"]), key=lambda r: r["publicado_utc"])
    v = [r["views"] for r in rows]
    por_mes: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in datados:
        por_mes[r["mes"]].append(r)
    meses = {m: {"n": len(L), "media": sum(x["views"] for x in L) / len(L),
                 "mediana": mediana(x["views"] for x in L),
                 "duracao_media_min": sum((x["duracao_s"] or 0) for x in L) / len(L) / 60}
             for m, L in sorted(por_mes.items())}
    k = 20 if len(datados) >= 40 else max(1, len(datados) // 2)
    vpd_primeiros = mediana(r["views_por_dia"] for r in datados[:k])
    vpd_ultimos = mediana(r["views_por_dia"] for r in datados[-k:])

    def ultimos(dias: int) -> int:
        return sum(1 for r in datados if 0 <= (agora - data_hora(r)).total_seconds() / 86400 <= dias)

    intervalos = [(data_hora(b) - data_hora(a)).total_seconds() / 86400 for a, b in zip(datados, datados[1:])]
    durs = [r["duracao_s"] for r in rows if r["duracao_s"]]
    return {
        "n": len(rows), "soma_views": sum(v), "media": (sum(v) / len(v)) if v else None, "mediana": mediana(v),
        "fatia_top10": fatia_top(v, 10), "n_100k": sum(x >= 100_000 for x in v), "n_50k": sum(x >= 50_000 for x in v),
        "n_menos_5k": sum(x < 5_000 for x in v),
        "top10": [[r["views"], r["publicado_utc"][:10], mmss(r["duracao_s"]), r["titulo"]]
                  for r in sorted(rows, key=lambda r: -r["views"])[:10]],
        "meses": meses, "k_views_dia": k, "views_dia_primeiros": vpd_primeiros, "views_dia_ultimos": vpd_ultimos,
        "ult_4_sem": ultimos(28), "ult_12_sem": ultimos(84), "ult_52_sem": ultimos(364),
        "intervalo_medio_dias": (sum(intervalos) / len(intervalos)) if intervalos else None,
        "primeiro": datados[0]["publicado_utc"] if datados else None,
        "ultimo": datados[-1]["publicado_utc"] if datados else None,
        "horarios": Counter(r["publicado_utc"][11:16] for r in datados).most_common(3),
        "horas_cheias": Counter(r["publicado_utc"][11:13] for r in datados).most_common(3),
        "dias_semana": Counter(r["dia_semana"] for r in datados).most_common(),
        "duracao": {"media_min": (sum(durs) / len(durs) / 60) if durs else None,
                    "mediana_min": (mediana(durs) or 0) / 60,
                    "min": mmss(min(durs)) if durs else "—", "max": mmss(max(durs)) if durs else "—"},
        "com_capitulos": sum(1 for r in rows if r["capitulos"]),
        "tags_media": (sum(r["n_tags"] for r in rows) / len(rows)) if rows else None,
        "dublados": sum(1 for r in rows if r["dublado"]),
        "idiomas": Counter(r["idioma"] for r in rows).most_common(),
        "categorias": Counter(r["categoria"] for r in rows).most_common(),
        "descricao_media": (sum(r["len_descricao"] for r in rows) / len(rows)) if rows else None,
        "com_links": sum(1 for r in rows if r["links_na_descricao"]),
    }


def relatorio(est: dict[str, Any], canal: dict[str, Any], abas: dict[str, int | None], coleta: str, agora: datetime,
              completude: str) -> str:
    itens = [
        ["Nome / ID", f"{canal.get('nome') or '?'} / {canal.get('id') or '?'}"],
        ["Inscritos (listagem)", num(canal.get("inscritos"))],
        ["Vídeos longos com info.json", est["n"]],
        ["Shorts / Ao vivo (listagem)", f"{'—' if abas.get('shorts') is None else abas['shorts']} / "
                                       f"{'—' if abas.get('streams') is None else abas['streams']}"],
        ["Primeiro / último envio (UTC)", f"{est['primeiro']} / {est['ultimo']}"],
        ["Soma das views", num(est["soma_views"])],
    ]
    if canal.get("sobre"):
        s = canal["sobre"]
        itens.append(["País / entrou em (aba Sobre)", f"{s.get('pais') or '—'} / {s.get('entrou') or '—'}"
                                                     + (f" ({s['erro']})" if s.get("erro") else "")])
    L = [f"# Catálogo: {canal.get('nome') or '?'}", "",
         f"Coleta: {coleta}. Data de referência: {agora:%d/%m/%Y}. Todos os números são [CÁLCULO] sobre os `info.json` "
         f"de `raw/info/`. {completude}", "",
         "## Canal", tabela_md(["Item", "Valor"], itens), "",
         "## Concentração", tabela_md(["Média", "Mediana", "Top 10 = % das views", "≥100 mil", "≥50 mil", "<5 mil"], [[
             num(est["media"]), num(est["mediana"]), num(est["fatia_top10"], 1) + "%", est["n_100k"], est["n_50k"],
             est["n_menos_5k"]]]), "",
         "## Top 10 por views", tabela_md(["Views", "Publicado", "Duração", "Título"],
                                         [[num(t[0]), t[1], t[2], t[3]] for t in est["top10"]]), "",
         "## Mês a mês", tabela_md(["Mês", "Vídeos", "Média", "Mediana", "Duração média (min)"],
                                   [[m, x["n"], num(x["media"]), num(x["mediana"]), num(x["duracao_media_min"], 1)]
                                    for m, x in est["meses"].items()]), "",
         f"**Views por dia** (corrige a idade do vídeo; o pico de lançamento infla os novos): mediana dos "
         f"{est['k_views_dia']} primeiros = {num(est['views_dia_primeiros'])}; dos {est['k_views_dia']} últimos = "
         f"{num(est['views_dia_ultimos'])}.", "",
         "## Frequência", tabela_md(["Últimas 4 semanas", "Últimas 12", "Últimas 52", "Intervalo médio entre envios"], [[
             est["ult_4_sem"], est["ult_12_sem"], est["ult_52_sem"], num(est["intervalo_medio_dias"], 2) + " dias"]]),
         "",
         "Horários de envio mais comuns (UTC, exatos): " + ", ".join(f"{h} ({n})" for h, n in est["horarios"])
         + ". Por hora cheia: " + ", ".join(f"{h}h–{h}h59 ({n})" for h, n in est["horas_cheias"]) + ".",
         "Dias da semana: " + ", ".join(f"{d} ({n})" for d, n in est["dias_semana"]) + ".", "",
         "## Formato", tabela_md(["Duração média", "Mediana", "Mín.", "Máx.", "Com capítulos", "Tags (média)",
                                  "Com faixa dublada", "Descrição (média de caracteres)", "Com links"], [[
             num(est["duracao"]["media_min"], 1) + " min", num(est["duracao"]["mediana_min"], 1) + " min",
             est["duracao"]["min"], est["duracao"]["max"], f"{est['com_capitulos']} de {est['n']}",
             num(est["tags_media"], 1), f"{est['dublados']} de {est['n']}", num(est["descricao_media"]),
             f"{est['com_links']} de {est['n']}"]]), "",
         "Idiomas: " + ", ".join(f"{i} ({n})" for i, n in est["idiomas"]) + ". Categorias: "
         + ", ".join(f"{c} ({n})" for c, n in est["categorias"]) + ".", "",
         "Não sai daqui (exige o Studio do dono ou outra fonte): horas de exibição, CTR, retenção, RPM, país do público, "
         "data de entrada no YPP. Faixa dublada é a dublagem automática ou manual: confira o idioma original antes de "
         "chamar o canal de 'em inglês'."]
    return "\n".join(L) + "\n"


def main() -> int:
    preparar_saida()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("canal", nargs="?", help="handle (sem @ no PowerShell), UC… ou URL (omitir com --offline)")
    p.add_argument("--offline", help="pasta de uma coleta salva (com info/*.info.json)")
    p.add_argument("--saida", required=True)
    p.add_argument("--max", type=int, help="no máximo N vídeos mais recentes (padrão: todos)")
    p.add_argument("--agora", help="data de referência AAAA-MM-DD (padrão: agora)")
    p.add_argument("--sobre", action="store_true", help="lê país e data de entrada da aba Sobre (precisa do canal)")
    a = p.parse_args()
    if bool(a.canal) == bool(a.offline):
        p.error("informe o canal OU --offline")
    agora = data_utc(a.agora)

    if a.offline:
        pasta, coleta = a.offline, f"coleta salva em {a.offline}"
    else:
        pasta, coleta = os.path.join(a.saida, "raw"), carimbo()
        info = coletar(a.canal, pasta, a.max)
        print("coleta:", info)
    infos, flat, abas = carregar(pasta)
    if not infos:
        print("nenhum info.json encontrado em", os.path.join(pasta, "info"))
        return 1
    rows = sorted((linha(d, agora) for d in infos), key=lambda r: r["publicado_utc"], reverse=True)
    est = estatisticas(rows, agora)
    pedidos = len(flat.get("entries") or []) if flat else None
    completude = (f"Vieram {len(infos)} info.json de {pedidos} vídeos listados." if pedidos is not None
                  else f"{len(infos)} info.json lidos.")
    canal: dict[str, Any] = {
        "nome": flat.get("channel") or infos[0].get("channel"),
        "id": flat.get("channel_id") or infos[0].get("channel_id"),
        "inscritos": flat.get("channel_follower_count") or infos[0].get("channel_follower_count")}
    if a.sobre:
        alvo = a.canal or canal.get("id")
        canal["sobre"] = sobre(alvo) if alvo else {"pais": None, "entrou": None, "erro": "canal desconhecido"}
    salvar_csv(os.path.join(a.saida, "videos.csv"), rows)
    salvar_json(os.path.join(a.saida, "resumo.json"), {"canal": canal, "abas": abas, "coleta": coleta,
                                                        "agora": agora.isoformat(), "estatisticas": est})
    texto = relatorio(est, canal, abas, coleta, agora, completude)
    salvar_texto(os.path.join(a.saida, "resumo.md"), texto)
    print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
