# Corridas

Carrega corridas e sprints da OpenF1. A unidade de carga é a sessão, identificada por `session_key`.

## Tabelas

| Tabela | Endpoint | Chave |
|---|---|---|
| `sessions` | `/sessions` | `session_key` |
| `drivers` | `/drivers` | `session_key`, `driver_number` |
| `session_results` | `/session_result` | `session_key`, `driver_number` |
| `laps` | `/laps` | `session_key`, `driver_number`, `lap_number` |
| `stints` | `/stints` | `session_key`, `driver_number`, `stint_number` |
| `pit_stops` | `/pit` | `session_key`, `driver_number`, `lap_number` |

- Todas têm `run_id` e `loaded_at`, que identificam a execução que gravou a linha.
- Tempos são inteiros em milissegundos, com sufixo `_ms`.
- Datas são instantes com fuso (`TIMESTAMPTZ`). O DuckDB as exibe no fuso local; execute `SET TimeZone = 'UTC'` para vê-las em UTC.
- Em `session_results`, a diferença para o líder fica em `gap_to_leader_ms` ou, para quem levou volta, em `laps_behind`.
- Em `pit_stops`, `recorded_at` é o campo `date` da origem, e `lane_duration_ms` é o tempo no pit lane. `stop_duration_ms` é o tempo parado, disponível a partir do GP dos EUA de 2024.

## Transformações

Textos perdem espaços nas pontas, e textos em branco viram nulos. Um valor que não pode ser convertido vira nulo e faz a linha ser rejeitada na validação.

## Validações

| Situação | Tratamento |
|---|---|
| Sessão que não é corrida, foi cancelada ou não terminou | Interrompe |
| Sessões, pilotos, resultados ou voltas vazios | Interrompe |
| Stints ou pit stops vazios | Aceita com `WARNING`; interrompe se já houver linhas gravadas |
| Coluna obrigatória ausente ou linha de outra sessão | Interrompe |
| Chave nula, tipo inválido ou tempo negativo | Rejeita a linha |
| Nulo fora da chave | Aceita |
| Cópias idênticas | Mantém uma e conta |
| Mesma chave com valores diferentes | Rejeita todas as versões |
| Rejeição acima de `F1_MAX_REJECTION_RATE` em um conjunto | Interrompe |

As linhas rejeitadas são contadas no log, mas não são gravadas.

## Carga

As seis tabelas são substituídas para a sessão em uma única transação. Se algo falhar, os dados anteriores permanecem.

## Execução e reprocessamento

```bash
poetry run f1 --session-key 9165
poetry run f1 --year 2024
```

- Repetir a mesma sessão não duplica dados. Recarregue uma corrida recente para obter valores publicados depois, como `stop_duration`.
- `--year` ignora sessões canceladas ou não encerradas. Se uma sessão falhar, as demais continuam.
- O processo termina com código 0 em caso de sucesso, 1 se alguma sessão falhar e 2 para argumentos inválidos.
- Com o intervalo padrão, cada sessão leva cerca de 12 segundos, e um ano, cerca de 6 minutos.

Para investigar uma falha, procure no log o `run_id`, que aparece no início, no fim e no erro da execução.
