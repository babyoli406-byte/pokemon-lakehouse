# Pendências (Aula 08)

Lista honesta do que está atendido e do que ainda não está em relação ao material do professor. Estado em 08/12/2026. Evidências em `docs/evidencias/`; ligação com os requisitos em `docs/rastreabilidade.md`.

## Atendido (com evidência)
- Retry com espera crescente no coletor (T-10), em `src/collect.py`, com 3 testes dedicados em `tests/unidade/test_retry.py` (`pytest.txt`).
- PTAX gravada no formato original do Banco Central (T-11); o arquivo de 04/12 permanece com envelope (ADR-003). `ls_raw.txt`.
- Gravador do raw que não sobrescreve (T-12): Actions coleta-diaria #3 ("0 objeto(s) novo(s) gravado(s); o restante já existia").
- `chave_raw` no fato e aba "Origem" no dashboard (T-13, T-14): `ORIGEM.png`.
- Pergunta 5 com imagem e link na tabela (T-15): `RISCO_E_RETORNO.png`.
- Comando de reprocessamento sem duplicação (T-16): `reprocessar_1.txt`, `reprocessar_2.txt` e `reprocessar_comparacao.txt`.
- Conferência do contrato (T-17): `contrato.txt` (CONTRATO OK).
- Testes de unidade e de VCR executados (T-18, T-20, T-21): `pytest.txt` (20 passaram) e CI verde.
- Evidências, ATAM com resultados reais e rastreabilidade (T-22): `docs/evidencias/`, `docs/atam.md`, `docs/rastreabilidade.md`.
- Buscas de segredo no repositório e no histórico: `segredos.txt`; o `.env` não aparece em nenhum commit.
- Dashboard validado com 3 dias de preço (04 a 06/12/2026): capturas em `docs/evidencias/`.
- Lacunas de coleta declaradas no README (RNF-01).
- Clone limpo (RNF-03): clone do GitHub em pasta nova, instalação das dependências e `pytest` com 20 aprovados e 2 pulados (`CLONE_LIMPO.png`).

## Ainda pendente
- **Teste de integração com Testcontainers (T-19):** está escrito, mas os 2 testes foram pulados no `pytest.txt` e no clone limpo porque o computador da aluna não tem Docker. Falta executar no Codespace e anexar a saída.
- **Clone limpo até o dashboard:** a coleta, a silver, a gold e o dashboard dependem do `.env` com a senha da turma e não foram refeitos no clone.

## Desvios e limites aceitos
- **RF-14:** a credencial da turma não tem permissão de `DeleteObject`. O `reprocessar` sobrescreve os arquivos da silver nas mesmas chaves em vez de apagá-los (`reprocessar_1.txt` mostra o AccessDenied), e a gold é reconstruída a partir da silver. O resultado é idêntico nas duas execuções.
- **Pergunta 5:** o clique em um ponto do gráfico não foi capturado em print; o gráfico e a tabela com imagem e link estão em `RISCO_E_RETORNO.png`.
- **Série curta:** até 06/12 são 3 dias com preço (desde 04/12), o que deixa o efeito câmbio em 0% e os retornos das carteiras perto de zero (ATAM R-01).
