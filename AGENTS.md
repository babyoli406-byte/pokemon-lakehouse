# AGENTS.md
Projeto: pipeline de cartas Pokémon como ativo de coleção (MBA Mackenzie, Data Collection and Storage).
- Bruto em `tcg/raw/` é imutável: só grava se a chave do dia não existe.
- Silver segue o contrato comum da turma (nomes e tipos fixos); gold é reconstruível com `python -m src.silver && python -m src.gold`.
- Preço nulo != zero. PTAX: última cotação conhecida (ASOF), nunca posterior ao dia do preço.
- Nunca versionar `.env`, senhas ou chaves.
- Ordem SDD (prompts CREATE): persona, objetivos, especificação, plano, tarefas, implementação, validação ATAM.
