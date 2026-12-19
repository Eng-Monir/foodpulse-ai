# Validação da versão 3.0 — 17/12/2026
- 32 testes Python aprovados, incluindo os 21 existentes e 11 verificações novas.
- JavaScript validado com node --check; arquivos Python passaram em compileall.
- Caso reportado no Windows: "A comida estava fria e o pedido chegou muito atrasado." V2: Positivo (incorreto). V3: Negativo (correto). Caso separado da avaliação agregada.
- 144 exemplos sintéticos de treino, 48 de avaliação sem frases idênticas ao treino. No mesmo conjunto: V2 33/48 (68,75%); V3 39/48 (81,25%). Macro precisão 84,23%, recall 81,22%, F1 81,43%. Matriz, predições e erros em avaliacao_sintetica.json. A amostra sintética é pequena e não valida generalização ou desempenho comercial.
- API HTTP funcional em servidor real local com banco temporário.
- V2 ajustada: usuário confirmou inferência real no Ollama Qwen 2.5 0.5B e exibição de 5 avaliações no navegador Windows. Encontramos problema de tempo limite e ações que repetiam as reclamações. V3 incorpora os parâmetros validados, reforça o prompt e identifica o apoio determinístico por regras.
- V3: chamadas Ollama testadas com respostas simuladas, incluindo timeout e validação de evidências. O usuário também confirmou em Windows a inferência real de cinco avaliações e a geração de resumo e ação (Revisar o prazo de entrega). A pertinência semântica de todas as referências ainda deve ser revisada; não afirmar qualidade garantida.
- Não publicado no GitHub nem hospedado; uso local sem autenticação.

## Atualização de compatibilidade — 19/12/2026
- O usuário relatou 10 erros de limpeza de arquivos temporários SQLite no Windows (WinError 32). A conexão padrão não era fechada ao sair de with.
- Aplicada a classe ClosingConnection, que preserva commit/rollback e chama close em finally.
- Após a correção, o usuário executou 32 testes em 6,882 s, resultado OK. Respostas HTTP 400 e 404 são esperadas nos testes de entradas inválidas.
- Esta distribuição consolida exatamente a correção aplicada ao servidor; não inclui o banco local nem o backup do código.
