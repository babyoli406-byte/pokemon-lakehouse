# ADR-005 — Câmbio e CDI

**Status:** aceito. **Atende:** RF-06.

- **PTAX:** boletim de fechamento do Banco Central (Olinda). Em fim de semana e feriado não há boletim, então vale a última cotação conhecida: `ASOF JOIN` com `data_ptax <= data` em `fato_cambio_diario`. Nunca se usa cotação de data posterior ao preço.
- **CDI:** série 12 do SGS (% ao dia). O CDI do dia só é publicado na manhã seguinte; por isso a coleta pega uma janela de 14 dias e a silver mantém a última publicação de cada data. Em dia sem taxa (fim de semana, feriado) o CDI do dia é 0, e os juros compõem apenas em dia útil.
- **Risco:** se o primeiro dia coletado for feriado, não há cotação anterior na base e o câmbio daquele dia fica nulo.
