# Validação ATAM (preencher com os resultados reais após alguns dias de coleta)
| Atributo | Cenário | Decisão | Risco / ponto de sensibilidade |
|---|---|---|---|
| Confiabilidade | Coleta repetida no mesmo dia | `write_once` no bruto | Dia sem coleta vira lacuna |
| Integridade | PTAX em feriado | ASOF, nunca cotação futura | Primeiro dia coletado em feriado fica sem câmbio |
| Interoperabilidade | Dashboard lê silver dos colegas | Schema pyarrow fixo | Colega fora do contrato quebra a consulta |
| Sensibilidade | Taxa de venda 15% vs 0% | Parâmetro mostrado nos dois cenários | Resultado muda a conclusão do desafio |
