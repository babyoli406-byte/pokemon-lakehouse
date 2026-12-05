import os
from pathlib import Path

_env = Path(".env")
if _env.exists():
    for line in _env.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

S3_ENDPOINT = os.environ.get("S3_ENDPOINT", "https://lake-aulas-mackenzie.afonsolelis.tech")
S3_ACCESS_KEY = os.environ.get("S3_ACCESS_KEY", "")
S3_SECRET_KEY = os.environ.get("S3_SECRET_KEY", "")
S3_REGION = os.environ.get("S3_REGION", "us-east-1")
S3_BUCKET = os.environ.get("S3_BUCKET", "tcg")
GROUP_ID = int(os.environ.get("GROUP_ID", "0") or 0)
RESPONSAVEL = os.environ.get("RESPONSAVEL", "aluno")
TAXA_VENDA = 0.15  # hipótese declarada no ADR-002
DB_PATH = Path("data/gold.duckdb")

# group_id: (nome, sigla, lançamento) — tabela da página do projeto
COLECOES = {
    23381: ("SV05: Temporal Forces", "TEF", "2024-03-22"),
    23473: ("SV06: Twilight Masquerade", "TWM", "2024-05-24"),
    23529: ("SV: Shrouded Fable", "SFA", "2024-08-02"),
    23537: ("SV07: Stellar Crown", "SCR", "2024-09-13"),
    23651: ("SV08: Surging Sparks", "SSP", "2024-11-08"),
    23821: ("SV: Prismatic Evolutions", "PRE", "2025-01-17"),
    24073: ("SV09: Journey Together", "JTG", "2025-03-28"),
    24269: ("SV10: Destined Rivals", "DRI", "2025-05-30"),
    24325: ("SV: Black Bolt", "BLK", "2025-07-18"),
    24326: ("SV: White Flare", "WHT", "2025-07-18"),
    24380: ("ME01: Mega Evolution", "MEG", "2025-09-26"),
    24448: ("ME02: Phantasmal Flames", "PFL", "2025-11-14"),
    24541: ("ME: Ascended Heroes", "ASC", "2026-01-30"),
    24587: ("ME03: Perfect Order", "POR", "2026-03-27"),
    24655: ("ME04: Chaos Rising", "CRI", "2026-05-22"),
    24688: ("ME05: Pitch Black", "PBL", "2026-07-17"),
    24722: ("ME: 30th Celebration", "30C", "2026-09-16"),
}
# Raridades "Double Rare em diante" (pergunta 2 e carteira própria)
RARAS = ["Double Rare", "Ultra Rare", "Illustration Rare", "Special Illustration Rare", "Hyper Rare",
         "Mega Hyper Rare", "Mega Attack Rare", "ACE SPEC Rare", "Shiny Rare", "Shiny Ultra Rare",
         "Black White Rare"]
