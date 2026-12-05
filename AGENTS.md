# AGENTS.md — regras para qualquer agente de código neste repositório

## Escopo
Pipeline diário de preços de cartas Pokémon da coleção SV05: Temporal Forces (groupId 23381): coleta, bruto, silver, gold, dashboard e desafio da carteira. Fora do escopo: previsão de preço, recomendação de compra, streaming (ver ADR-004).

## Comandos permitidos
`python -m src.collect`, `python -m src.silver`, `python -m src.gold`, `python -m src.carteira`, `python -m src.reprocessar`, `python -m src.contrato`, `pytest tests/unidade`, `streamlit run dashboard/app.py`, comandos `git` de leitura e `git commit` em branch de trabalho.
Proibido sem pedido explícito da aluna: `git push --force`, apagar ou sobrescrever objetos em `raw/`, escrever em prefixos de outras coleções, instalar pacotes fora de `requirements.txt`.

## Política de segredos
- Nenhum segredo vai para o repositório: nem `.env`, nem a chave de acesso e a senha do RustFS da turma, nem tokens do GitHub.
- Credenciais só em variáveis de ambiente (`.env` local, ignorado pelo Git) e em secrets do GitHub Actions.
- O `.env.example` contém apenas marcadores. Se um segredo aparecer em um commit, avisar a aluna e o professor; apagar o arquivo não retira o segredo do histórico.

## Gates por etapa (nada avança sem o anterior revisado)
1. Persona (`docs/00_persona.md`) → 2. Objetivos (`docs/01_objetivos_negocio.md`) → 3. Especificação (`specs/spec.md`) → 4. Plano (`specs/plan.md`) → 5. Tarefas (`specs/tasks.md`) → 6. Implementação com teste → 7. Validação ATAM (`docs/atam.md`, `docs/adr/`, `docs/rastreabilidade.md`).
Cada etapa só começa depois de a aluna revisar a anterior. Código novo exige RF/RNF e tarefa T-xx já escritos.

## Convenção de commits
`tipo(T-xx): descrição [RF-yy]`, uma coisa por commit. Tipos: `feat`, `fix`, `test`, `docs`, `refactor`, `chore`. Exemplo: `feat(T-11): gravador do raw recusa sobrescrita [RF-02]`.

## Regras de dados
- Bruto (`raw/`) é imutável e guarda a resposta original da fonte, sem alteração.
- Preço ausente é nulo, nunca zero; dia sem coleta é lacuna, nunca preenchido nem interpolado.
- Câmbio: PTAX de fechamento do dia ou do último dia útil anterior (ASOF), nunca posterior.
- Silver segue o contrato comum da turma; quem muda tipo ou nome de coluna quebra a gold dos colegas.
