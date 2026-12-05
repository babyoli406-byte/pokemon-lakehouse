# ADR-003 — Bruto original, imutável e idempotente

**Status:** aceito. **Atende:** RF-02, RF-03, RNF-01, RF-13.

**Decisão:** `raw/` guarda a resposta original de cada fonte, sem alteração, em `raw/<fonte>/group_id=<id>/data=<dia>/`. Se a chave do dia já existe, o gravador recusa a escrita e o coletor segue sem erro (rodar duas vezes no mesmo dia não muda nada). Cada linha da silver e do gold guarda `chave_raw`.

**Incidente registrado:** no primeiro dia (04/12/2026) o coletor gravou a PTAX dentro de um envelope próprio (`consultas`), o que altera a resposta original. Como o raw não é sobrescrito, o arquivo de 04/12 foi mantido como está; a silver lê os dois formatos, e a partir da correção (T-11) o coletor grava a resposta original do Banco Central.

**Consequência:** reprocessar é seguro, porque a fonte da verdade nunca muda.
