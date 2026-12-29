# F1

Carrega dados históricos de corridas de Fórmula 1 (2023 em diante) da [API OpenF1](https://openf1.org/docs/) em um banco DuckDB local, para análise de ritmo e estratégia por SQL ou notebook.

São seis tabelas: sessões, pilotos, resultados, voltas, stints e pit stops. Corridas principais e sprints entram; treinos, classificações, telemetria e tempo real ficam de fora.

## Pré-requisitos

- Python 3.12 ou superior
- Poetry 2.2 ou superior
- Acesso à internet. A API não exige credenciais para dados históricos

## Início rápido

```bash
poetry install
poetry run f1 --session-key 9165
```

O banco é criado em `data/f1.duckdb`. Para ver os dados no navegador, execute `poetry run task dashboard` ([detalhes](modules/dashboard.md)).

Exemplo de consulta, com o ritmo médio por piloto:

```python
import duckdb

with duckdb.connect("data/f1.duckdb", read_only=True) as connection:
    pace = connection.sql("""
        SELECT d.full_name, round(avg(l.lap_duration_ms)) AS avg_lap_ms
        FROM laps AS l
        JOIN drivers AS d USING (session_key, driver_number)
        WHERE l.session_key = 9165 AND NOT l.is_pit_out_lap
        GROUP BY d.full_name
        ORDER BY avg_lap_ms
    """).df()
```

## Próximos passos

- [Corridas](modules/race.md): tabelas, regras de qualidade e reprocessamento
- [Dashboard](modules/dashboard.md): gráficos de ritmo, estratégia e pontos
- [Configuração](configuration.md): variáveis de ambiente
- [Arquitetura](architecture.md) e [desenvolvimento](development.md)
