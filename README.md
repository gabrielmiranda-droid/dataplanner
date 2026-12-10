# DataPlanner — Rede de Hotéis | FHO 2026

Pacote de demonstração da Mostra de PIs (9 e 10/12/2026). O banner aprovado foi preservado. A base é a 13 — Rede de Hotéis, **não** a hospitalar.

## Abrir no Windows (sem internet)
1. Extraia **todo** o ZIP numa pasta local.
2. Tenha Python 3.10 ou superior instalado (o app não exige pip, bibliotecas externas nem servidor de banco separado).
3. Dê dois cliques em `ABRIR_DATAPLANNER.bat`. Ou abra o terminal na pasta e execute `python app.py` (ou `py -3 app.py`).
4. Acesse `http://127.0.0.1:8000` se o navegador não abrir automaticamente. Mantenha a janela do terminal aberta. Se a porta estiver ocupada, `python app.py 8001` e acesse `http://127.0.0.1:8001`.
5. Para encerrar, Ctrl+C no terminal.

A aplicação é de consulta, somente leitura, para preservar a base histórica. Usa SQLite e HTML/CSS/JS locais; nenhum dado é enviado a terceiros. O CRUD de cadastros é demonstrado em transação revertida no notebook 04. As projeções são históricas, não de dezembro de 2026.

## Estrutura
- `dados/`: CSV bruto, planilha auditada original, CSV limpo, SQLite relacional pronto.
- `notebooks/`: dois notebooks originais preservados com saídas; 03 (supervisionado) e 04 (SQL e algoritmos) novos e executados.
- `preparar.py`: reconstrói o banco a partir de Dados_limpos, sem refazer a limpeza. `schema.sql` contém o DDL; `consultas.sql`, exemplos.
- `modelos.py`: reproduz agrupamento, previsão temporal e treino/avaliação supervisionada; `algoritmos.py`: busca, ordenação, fila, pilha, hash, grafo, árvore de regras, CRUD e benchmark.
- `resultados/`: métricas, atribuições, previsões e testes.
- `documentacao/`: banner aprovado, relatório, DER, capturas da interface e roteiro.

## Reproduzir análises (opcional; não é necessário para apresentar)
No terminal, na raiz do projeto: `python -m pip install -r requirements.txt`. Depois `python preparar.py`, `python modelos.py`, `python algoritmos.py`, `python testar.py`.
Para executar os notebooks 03 e 04, abra a pasta do projeto no VS Code/Jupyter e selecione um kernel com as dependências. As células reconhecem a raiz do projeto.
Os dois notebooks originais foram conservados sem alteração. Para executá-los novamente, execute `python preparar_entrada_notebooks.py` e abra os notebooks com diretório de trabalho `notebooks/`; o primeiro receberá um Excel de entrada reconstruído da aba bruta auditada, com nome e aba esperados; o segundo receberá o CSV limpo já existente. A execução do primeiro pode sobrescrever o CSV de trabalho em `notebooks/dados_tratados`, mas não modifica `dados/`. A reprodução integral dos dois notebooks originais não foi executada nesta etapa; a base tratada foi conferida e os modelos reproduzidos separadamente.

## Antes da Mostra
Teste o `.bat` no computador que levarão. Confirme que os cartões mostram 9.850 reservas, 8.503 concluídas e R$ 20,79 milhões de receita registrada; use o filtro de Curitiba (938), o detalhe da reserva RES-0000001, os modelos e o cenário Booking (48 cancelamentos a menos, hipoteticamente). Leve também o PDF do banner e as capturas de tela como backup. Confirme cadastro da Mostra, modelo oficial de relatório e entrega com o professor.

## Limitações e evidências
10 testes automatizados da API/SQLite passaram. Em 09/12/2026, os 10 testes passaram novamente no Windows com Python 3.12.10. O painel foi aberto via HTTP no navegador e foram conferidos indicadores, filtro de Curitiba (938 reservas), modelos e cenário Booking. Corrigida a leitura UTF-8 dos JSONs para preservar os nomes acentuados no Windows. A reprodução integral dos notebooks não foi refeita nesta publicação. O relatório está em formato técnico próprio, pois o template institucional de relatório não foi disponibilizado. Não afirmar que a classificação é operacional: ROC-AUC ~0,51, F1 ~0,13. Os agrupamentos têm separação fraca; a previsão melhora pouco o MAE e piora RMSE. Resultados são históricos, sem inferência causal.

## Download para a apresentação

A [versão v1.0.0](https://github.com/gabrielmiranda-droid/dataplanner/releases/tag/v1.0.0) inclui o ZIP original recebido e o pacote com a correção de acentuação. Prefira `DataPlanner_Apresentacao.zip` para executar. O GitHub guarda os arquivos; o painel roda localmente com Python.

## Apresentar no Galaxy Tab S9 (Android)

Abra https://gabrielmiranda-droid.github.io/dataplanner/ no Chrome com internet. Aguarde a mensagem **Pronto para uso sem internet neste navegador**. Use o menu do Chrome para adicionar à tela inicial, se desejar. Antes de sair, ative o modo avião, recarregue e teste os filtros. Use o mesmo navegador, sem modo anônimo; limpar os dados do navegador remove a cópia offline.

Não precisa de BAT, Python ou notebook ligado. As 9.850 reservas estão incluídas na página; filtros, detalhes, gráficos, cenários e exportação CSV funcionam no navegador. Os resultados dos modelos são pré-calculados, sem novo treinamento. A consulta usa uma cópia exportada do SQLite. O botão **Baixar cópia HTML** oferece um backup; a abertura de arquivos locais depende do aplicativo do Android, então prefira o site preparado para uso offline.

A versão Windows continua disponível. Para reconstruir a versão tablet: `python build_tablet.py`. Para conferir equivalência com o SQLite: `python test_tablet.py`. A pasta `docs/` é publicada pelo GitHub Pages.

Validação em 10/12/2026: teste automatizado de equivalência de indicadores, filtros, busca, detalhes, cenários e CSV aprovado; 10 testes originais aprovados. Layout conferido em viewport vertical de 800 × 1280. Página recarregada e filtro de Curitiba (938 reservas) usado com o servidor local desligado, usando cache offline. Não foi testado fisicamente no Tab S9.
