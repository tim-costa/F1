# Dashboard

Mostra no navegador as corridas já carregadas no DuckDB. Não acessa a API nem altera o banco.

```bash
poetry run task dashboard
```

Abra `http://127.0.0.1:8501`. O endereço só funciona neste computador e enquanto o comando estiver em execução; `Ctrl+C` encerra.

## Conteúdo

| Seção | Mostra |
|---|---|
| Resumo | Vencedor, volta mais rápida, pit stops e abandonos |
| Ritmo | Tempo de volta de até cinco pilotos |
| Estratégia de pneus | Stints por piloto, em ordem de chegada |
| Resultado e pit stops | Tabelas da sessão |
| Temporada | Soma dos pontos das sessões carregadas do ano, com sprints |

**Só voltas de ritmo**, ativado por padrão, oculta a primeira volta, as de entrada e saída dos boxes e as mais lentas que 107% da mediana da corrida. Em corridas com chuva, isso também pode ocultar voltas normais em pista molhada; desative para ver todas.

## Uso durante uma carga

O DuckDB não permite leitura e escrita por processos diferentes ao mesmo tempo. O dashboard abre o banco só durante cada consulta. Se houver uma carga em andamento, a página pede para tentar de novo. Depois da carga, recarregue a página para ver os dados novos.

A configuração do servidor fica em `.streamlit/config.toml`, com o envio de estatísticas de uso ao Streamlit desativado.
