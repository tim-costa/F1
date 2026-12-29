# API OpenF1: resumo

Resumo da [documentação oficial](https://openf1.org/docs/), consultada em 2026-12-29.

## Visão geral

- API open source e **não oficial** com dados de telemetria, tempos e sessões da Fórmula 1.
- URL base: `https://api.openf1.org/v1`
- Resposta em JSON (padrão) ou CSV.
- **Dados históricos** (2023 em diante): grátis e sem autenticação.
- **Dados em tempo real**: exigem assinatura paga.

## Conceitos-chave

| Campo | Significado |
|---|---|
| `meeting_key` | Identifica um evento: fim de semana de GP ou de testes |
| `session_key` | Identifica uma sessão do evento: treino, classificação, sprint ou corrida |
| `driver_number` | Número do piloto na temporada |

- `meeting_key` e `session_key` aceitam `latest`, que indica o evento ou a sessão atual ou mais recente.
- As datas são retornadas em UTC, no formato ISO 8601.
- Fluxo típico: buscar a sessão em `/sessions`, pegar o `session_key` e usá-lo nos outros endpoints.

## Endpoints

Quase todos também retornam `meeting_key` e `session_key`, omitidos nas tabelas (`/meetings` só tem `meeting_key`).

### Calendário

Atualizado todo dia à meia-noite UTC.

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/meetings` | GPs e testes | `meeting_name`, `country_name`, `location`, `circuit_short_name`, `circuit_type`, `date_start`, `date_end`, `year`, `is_cancelled` |
| `/sessions` | Sessões de cada evento | `session_name`, `session_type`, `country_name`, `circuit_short_name`, `date_start`, `date_end`, `year`, `is_cancelled` |

### Pilotos e campeonato

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/drivers` | Pilotos de uma sessão | `driver_number`, `full_name`, `name_acronym`, `team_name`, `team_colour`, `headshot_url` |
| `/championship_drivers` (beta) | Campeonato de pilotos, só em corridas | `driver_number`, `points_start`, `points_current`, `position_start`, `position_current` |
| `/championship_teams` (beta) | Campeonato de equipes, só em corridas | `team_name`, `points_start`, `points_current`, `position_start`, `position_current` |

### Resultados

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/session_result` | Classificação final da sessão | `position`, `driver_number`, `duration`, `gap_to_leader`, `number_of_laps`, `dnf`, `dns`, `dsq` |
| `/starting_grid` | Grid de largada | `position`, `driver_number`, `lap_duration` |
| `/position` | Posições ao longo da sessão | `date`, `driver_number`, `position` |

### Ritmo e estratégia

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/laps` | Detalhes de cada volta | `lap_number`, `lap_duration`, `duration_sector_1` a `_3`, `segments_sector_1` a `_3`, `i1_speed`, `i2_speed`, `st_speed`, `is_pit_out_lap`, `date_start` |
| `/stints` | Períodos contínuos de pilotagem e pneus | `stint_number`, `compound`, `lap_start`, `lap_end`, `tyre_age_at_start` |
| `/pit` | Passagens pelo pit lane | `lap_number`, `lane_duration`, `stop_duration`, `date` |
| `/intervals` | Diferenças de tempo, só em corridas (a cada ~4 s) | `gap_to_leader`, `interval`, `date` |
| `/overtakes` | Trocas de posição, só em corridas | `overtaking_driver_number`, `overtaken_driver_number`, `position`, `date` |

### Telemetria

Amostragem de cerca de 3,7 Hz, o que gera muitos dados: filtre por piloto e intervalo de tempo.

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/car_data` | Dados do carro | `speed` (km/h), `rpm`, `n_gear` (0 = neutro), `throttle` (%), `brake` (0 ou 100), `drs`, `date` |
| `/location` | Posição aproximada na pista | `x`, `y`, `z`, `date` |

### Contexto da sessão

| Endpoint | O que traz | Campos principais |
|---|---|---|
| `/race_control` | Bandeiras, safety car, incidentes | `category`, `flag`, `message`, `scope`, `sector`, `lap_number`, `qualifying_phase`, `date` |
| `/weather` | Clima, atualizado a cada minuto | `air_temperature` e `track_temperature` (°C), `humidity` (%), `pressure` (mbar), `rainfall`, `wind_speed` (m/s), `wind_direction` (°) |
| `/team_radio` | Seleção de áudios de rádio | `driver_number`, `recording_url`, `date` |

## Filtros

Os filtros vão na URL e funcionam com qualquer atributo, exceto arrays.

| Recurso | Exemplo |
|---|---|
| Igualdade | `/laps?session_key=9161&driver_number=63` |
| Comparação (`>`, `<`, `>=`, `<=`) | `/car_data?session_key=9159&driver_number=55&speed>=315` |
| Vários valores (repetir o parâmetro) | `/championship_drivers?session_key=9839&driver_number=4&driver_number=81` |
| Intervalo de datas | `/sessions?date_start>=2023-09-01&date_end<=2023-09-30` |
| Saída em CSV | `/sessions?year=2023&csv=true` |

As datas aceitam vários formatos, como `2021-09-10` e `2021-09-10T14:30:20+00:00`. Codifique espaços na URL como `%20`.

## Tabelas de códigos

**DRS** (`drs` em `/car_data`, interpretação não oficial)

| Valor | Significado |
|---|---|
| 0, 1 | Desligado |
| 8 | Detectado, elegível ao entrar na zona de ativação |
| 10, 12, 14 | Ligado |
| 2, 3, 9 | Desconhecido |

**Minissetores** (`segments_sector_*` em `/laps`)

| Valor | Significado |
|---|---|
| 0 | Não disponível |
| 2048 | Amarelo |
| 2049 | Verde |
| 2051 | Roxo |
| 2064 | Pit lane |
| 2050, 2052, 2068 | Desconhecido |

## Cuidados

- **Campos obsoletos**, com remoção prevista para o fim da temporada de 2026: `pit_duration` em `/pit` (use `lane_duration`) e `country_code` em `/drivers`.
- **Tipos variáveis**: em `/intervals`, `gap_to_leader` e `interval` podem ser número, texto (`+1 LAP`) ou `null` (líder). Em `/session_result`, `gap_to_leader` pode ser número ou texto (`+N LAP(S)`).
- **Classificação**: em `/session_result`, `duration` e `gap_to_leader` são arrays com os valores de Q1, Q2 e Q3.
- **`stop_duration`**: disponível a partir do GP dos EUA de 2024. Desde 2026, pode só aparecer algumas horas após a sessão.
- **Minissetores**: indisponíveis em corridas e nem sempre iguais às cores da TV.
- **`/overtakes`**: pode estar incompleto e inclui trocas por pit stop ou punição.
- **`/location`**: não indica a posição lateral na pista, e a origem (0, 0, 0) é arbitrária.
- **`/team_radio`**: a partir de 2026, a maioria dos eventos não tem áudio.
- **Consulta sem resultados**: a API responde HTTP 404 com `{"detail":"No results found."}`, e não uma lista vazia. Comportamento observado em 2026-12-29 e ausente da documentação oficial.
- **Limites de requisição**: não são informados na página consultada.

## Exemplo em Python

Usa só a biblioteca padrão:

```python
import json
from urllib.request import urlopen

BASE_URL = "https://api.openf1.org/v1"

url = f"{BASE_URL}/laps?session_key=9161&driver_number=63&lap_number=8"
with urlopen(url, timeout=30) as response:
    laps = json.load(response)

for lap in laps:
    print(lap["lap_number"], lap["lap_duration"])  # 8 91.743
```
