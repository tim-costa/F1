# Configuração

As configurações vêm de variáveis de ambiente ou de um arquivo `.env` na raiz, criado a partir do `.env.example`. Todas são opcionais, e nenhuma é secreta. Um valor inválido impede a execução.

| Variável | Finalidade | Padrão |
|---|---|---|
| `F1_API_BASE_URL` | Endereço da API | `https://api.openf1.org/v1` |
| `F1_DATABASE_PATH` | Arquivo do DuckDB. Caminho relativo parte do diretório atual | `data/f1.duckdb` |
| `F1_REQUEST_TIMEOUT_SECONDS` | Tempo limite de cada requisição | `30` |
| `F1_REQUEST_INTERVAL_SECONDS` | Intervalo mínimo entre requisições | `2` |
| `F1_MAX_REJECTION_RATE` | Proporção máxima de rejeitados por conjunto, de 0 a 1 | `0.05` |
| `F1_LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING` ou `ERROR` | `INFO` |

Os limites da API não estão documentados. Aumente `F1_REQUEST_INTERVAL_SECONDS` se aparecerem respostas 429 no log.
