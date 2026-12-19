# FoodPulse AI 3.0 — Inteligência de Feedback para Negócios

**Projeto demonstrativo de portfólio de Monir Sayjari** · Engenharia de Software · IA aplicada a negócios · Produto digital

O FoodPulse AI reúne avaliações de clientes em um painel para organizar reclamações, visualizar indicadores, identificar temas recorrentes e propor ações com **referências aos próprios comentários**. O contexto demonstrativo usa restaurantes, mas os conceitos podem ser aplicados a outros serviços.

> **Transparência:** o aplicativo inicia com **30 avaliações fictícias**. A classificação padrão usa regras determinísticas e **não é IA generativa**. Há um classificador Naive Bayes independente, treinado em exemplos sintéticos, e uma integração generativa opcional com Ollama local. Não há resultados comerciais, clientes, taxas de acerto ou economias comprovados.

## Funcionalidades incluídas

- Dashboard responsivo com contagem, média de notas, sentimentos e casos prioritários.
- Gráficos de evolução por mês e temas mais mencionados.
- Cadastro, edição e exclusão de avaliações com persistência em SQLite.
- Busca, filtros por sentimento, tema e canal, e lista com avaliação individual.
- Importação CSV validada (até 500 avaliações e 1 MB) e exportação CSV protegida contra fórmulas perigosas.
- Recomendações baseadas em evidências: as prioridades referenciam os comentários que as motivaram.
- Relatório executivo exportável em HTML, aberto pelo navegador e imprimível em PDF.
- Análise generativa local opcional com Ollama, formato JSON estruturado, instruções para tratar avaliações como dados e validação das referências.
- Laboratório de aprendizado de máquina: classificação textual e avaliação reproduzível em amostras sintéticas separadas.
- Conteúdo em português, responsivo e demonstrativo para entrevistas.

## Arquitetura

| Camada | Tecnologia | Responsabilidade |
| --- | --- | --- |
| Interface | HTML5, CSS3, JavaScript | Painel, filtros, gráficos, formulários, relatórios |
| Aplicação | Python 3.10+, `http.server` | API HTTP/JSON e arquivos estáticos |
| Banco | SQLite | Avaliações e metadados |
| Análise demonstrativa | `analysis.py` | Regras lexicais + notas, sem modelo externo |
| ML experimental | Naive Bayes multinomial (Python) | Classificação de sentimento sem usar nota |
| IA generativa (opcional) | Ollama local | Resumo e sugestões com evidências |

Esta versão usa apenas bibliotecas-padrão do Python; **não precisa de `pip install`**. A interface funciona sem pacotes de terceiros.

## Rodar localmente

1. Instale Python 3.10 ou superior.
2. Extraia o ZIP e abra um terminal dentro da pasta do projeto.
3. No Windows, execute `INICIAR_NO_WINDOWS.bat` (ele configura Qwen 2.5 0.5B por padrão) ou execute `python server.py` manualmente. No Linux/macOS, use `python3 server.py`.
4. Acesse `http://127.0.0.1:5000` no navegador.

O banco será criado automaticamente em `data/reviews.db`. Na primeira inicialização, serão incluídos dados fictícios identificados na aplicação como demonstração. Ao atualizar, extraia em uma pasta nova; a pasta anterior permanece intacta. Se houver dados próprios a preservar, encerre ambos os servidores e copie o arquivo data/reviews.db anterior para a nova pasta data antes de abrir a versão 3.

## IA e aprendizado de máquina sem assinatura

### Aprendizado de máquina (já funciona sem nenhuma instalação adicional)

Na área **Insights & ações**, digite um comentário no Laboratório de aprendizado de máquina e clique em Classificar texto. O modelo Naive Bayes aprende frequências de palavras a partir de 144 exemplos sintéticos rotulados, separados do conjunto de avaliação. Não consulta a nota da avaliação. Use o botão Avaliar modelo ou execute:

```bash
python ml_sentiment.py
python experiments/compare_models.py
```

O conjunto de avaliação tem 48 exemplos sintéticos separados do treino. Inclui 12 do teste original e 36 adicionais, alguns com negação e contraste. Na comparação no mesmo conjunto, a versão 2 obteve 33/48 (68,75%) e a versão 3 obteve 39/48 (81,25%); precisão macro 84,23%, recall macro 81,22% e F1 macro 81,43%. Esses números não representam desempenho em dados reais. O caso reportado durante o teste no Windows é uma regressão separada, não entra na métrica. Não foi feita validação de generalização; ironia, negação, linguagem informal e termos desconhecidos são limitações. Classificações do laboratório não alteram o dashboard, que permanece baseado em regras.

### IA generativa local (Ollama)

Instale o Ollama em https://ollama.com/download e baixe um modelo local compatível com saída estruturada, por exemplo:

```powershell
ollama pull qwen2.5:0.5b
$env:FOODPULSE_OLLAMA_MODEL = "qwen2.5:0.5b"
python server.py
```

No Linux/macOS: `FOODPULSE_OLLAMA_MODEL=qwen2.5:0.5b python3 server.py`.

Mantenha o Ollama aberto; a aplicação chama `http://127.0.0.1:11434/api/chat` (documentação: https://docs.ollama.com/api/chat). O botão Analisar com IA real solicita até 5 avaliações recentes (250 caracteres por comentário; contexto 2048; limite de espera 300 segundos). Use um modelo local instalado, não um modelo de nuvem. Não há API paga neste projeto; desempenho depende da RAM e CPU/GPU, e o download inicial requer internet. A aplicação valida IDs de evidência, mas não garante que cada afirmação tenha apoio factual. Revise a saída.

A versão 2, após ajustes de carga, foi executada com o Qwen local no Windows e exibiu cinco avaliações no navegador (17/12/2026). A versão 3 consolida esses parâmetros e melhora as instruções. Se o modelo apenas repetir uma reclamação, uma regra de apoio pode sugerir uma ação com os IDs válidos; a interface identifica a origem e não atribui esse texto ao LLM. A versão 3 também foi validada no Windows pelo usuário: o Ollama retornou um resumo e uma sugestão operacional para cinco avaliações; a pertinência semântica de todas as referências não foi comprovada. Os testes automatizados simulam o protocolo.

## Formato de CSV

Use UTF-8 com separador vírgula ou ponto e vírgula, cabeçalhos `texto;nota;canal;data`. Veja [`sample_reviews.csv`](sample_reviews.csv).

Campos: `texto` (3–1200 caracteres), `nota` (inteiro entre 1 e 5), `canal` (`Aplicativo`, `Google`, `Instagram`, `WhatsApp`, `Pesquisa`, `Outro`), `data` (AAAA-MM-DD).

## Testes

```bash
python -m unittest discover -s tests -v
```

Os 32 testes cobrem a classificação, agregação, validações e ciclo de persistência. No Windows, a versão 3 apresentou bloqueio de arquivos temporários SQLite; o fechamento automático de conexões após commit/rollback foi implementado e a suíte completa passou em 19/12/2026 (32/32, 6,882 s, conforme log do usuário). A integração com Ollama é testada por protocolo simulado; os testes HTTP exercitam a API local real.

## Roteiro de demonstração (2 minutos)

1. **Problema (15s):** avaliações fragmentadas dificultam priorizar melhorias.
2. **Painel (30s):** explicar métricas e gráficos calculados sobre os registros.
3. **Investigação (25s):** filtrar comentários negativos por tema e citar evidência.
4. **Ação (25s):** demonstrar sugestão e justificar a decisão com comentários reais do *conjunto fictício*.
5. **Engenharia (25s):** mostrar criação/edição de um comentário, atualização automática e demonstrar o laboratório Naive Bayes. Explique separadamente a integração Ollama.

## Limitações e segurança

- **Portfólio demonstrativo**, não um produto em produção. A API local não tem autenticação ou gestão multiusuário; não coloque em uma URL pública com dados confidenciais.
- O armazenamento SQLite é local à instância; persistência em provedores hospedados deve ser configurada explicitamente.
- A classificação por palavras-chave pode errar ironia, contexto e múltiplos assuntos. A etiqueta de urgência é heurística.
- A integração generativa usa somente a interface de loopback do Ollama; utilize modelo local. Não use informações pessoais nos exemplos de portfólio.
- O app não afirma ser desenvolvido, patrocinado ou validado pelo iFood.
- O arquivo `.gitignore` exclui banco local, credenciais e caches. Confira o repositório antes de torná-lo público.

## Próximos incrementos possíveis

Autenticação, testes de ponta a ponta no navegador, testes com dados reais anonimizados, métricas de qualidade de classificação, implantação segura, observabilidade e integração com serviços externos autorizados.

---

**Autor:** Monir Sayjari · Portfólio independente · 2026
