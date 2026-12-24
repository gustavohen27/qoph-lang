# Benchmark reproduzível para linguagens usadas com LLMs

O benchmark do Qoph não deve presumir superioridade. Ele deve medir a qualidade de geração e execução contra alternativas sob condições equivalentes.

## Regras de comparação

1. Use as mesmas tarefas, modelo exato, versão, parâmetros, instruções e limites para todas as linguagens.
2. Faça execuções independentes e emparelhadas por tarefa; alterne aleatoriamente a ordem das linguagens.
3. Use a mesma quantidade de repetições por tarefa em cada grupo comparado; o agregador rejeita conjuntos não pareados por padrão. Registre tentativas completas, inclusive falhas e correções. Não descarte resultados ruins.
4. Considere sucesso somente quando o programa for aceito pelo runtime da linguagem e produzir o resultado esperado (ou o erro esperado para tarefas de borda).
5. Registre tokens e custos informados pelo provedor/modelo. Não use estimativas de caracteres como se fossem tokens.
6. Publique versões do dataset, adaptadores, prompts, dados brutos e ambiente de execução.
7. Separe desempenho de geração (LLM) de desempenho do runtime.

## Dataset inicial

`tasks.json` contém tarefas neutras em relação à linguagem. Cada adaptador deve traduzir a tarefa para a interface da linguagem sob teste e avaliar o resultado com o mesmo critério semântico.

## Formato dos resultados

Um registro JSON por linha:

```json
{
  "task_id": "arith-001",
  "language": "Qoph",
  "format": "text",
  "model": "provider/model-version",
  "attempts": [
    {
      "success": false,
      "input_tokens": 120,
      "output_tokens": 35,
      "latency_ms": 850,
      "cost_usd": 0.0004
    },
    {
      "success": true,
      "input_tokens": 120,
      "output_tokens": 18,
      "latency_ms": 620,
      "cost_usd": 0.0003
    }
  ]
}
```

Cada tentativa precisa conter tokens de entrada/saída, latência, custo e sucesso booleano. O registro termina na primeira tentativa bem-sucedida; tentativas posteriores são rejeitadas. Para sucesso após correção, a métrica tokens até sucesso soma as tentativas até a primeira execução correta. Custo e tokens por tarefa somam todas as tentativas registradas.

## Métricas calculadas

- `success_at_1`: proporção de tarefas resolvidas na primeira tentativa.
- `success_any`: proporção resolvida dentro do limite de tentativas registrado.
- `avg_tokens_to_success`: tokens médios até a primeira solução correta, somente entre tarefas resolvidas.
- `avg_attempts_to_success`: tentativas médias até a solução correta.
- `avg_tokens_per_trial`, `avg_cost_usd_per_trial`, `avg_latency_ms_per_trial`: custo médio total por tarefa, incluindo correções.

O agregador usa apenas a biblioteca padrão do Python:

```bash
python benchmark.py resultados.jsonl
```

## Limitações da versão inicial

O dataset é pequeno e ainda precisa de adaptadores para linguagens concorrentes. Os resultados não devem ser apresentados como prova de superioridade até que haja amostra suficiente, avaliação independente e condições de comparação publicadas. Não é necessário pagar por um modelo específico para desenvolver o harness; os registros podem ser importados de avaliações feitas com modelos já disponíveis.
