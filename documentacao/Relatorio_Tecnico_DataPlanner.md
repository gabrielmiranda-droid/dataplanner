FHO · ENGENHARIA DA COMPUTAÇÃO · PROJETO INTERDISCIPLINAR 2026

# DataPlanner

# Apoio à Decisão em uma Rede de Hotéis

Relatório técnico — protótipo acadêmico para a 3ª Mostra de Projetos Interdisciplinares, 9 e 10 de dezembro de 2026.

Gabriel Augusto Neves Miranda; Bruno Martins; Murilo Lacerda; Luiz Gabriel. Orientador: Maurício Acconcia Dias. Centro Universitário da Fundação Hermínio Ometto.

## Resumo

O projeto organiza o histórico de reservas de uma rede hoteleira para orientar decisões comerciais e operacionais. A base de 10.000 registros, 35 campos e 11 hotéis foi tratada, resultando em 9.850 reservas. A integração com SQLite permite consultas e comparações; os modelos exploram perfis de estadia, previsão temporal e cancelamentos. A aplicação demonstra indicadores, filtros, busca e cenários. Os resultados são históricos e suas limitações são explicitadas.


Indicador | Resultado
Reservas tratadas / concluídas | 9.850 / 8.503
Receita registrada nas concluídas | R$ 20.790.837,13
Ticket médio nas concluídas | R$ 2.445,12
Cancelamentos | 771 (7,83%)
Receita de serviços nas concluídas | R$ 4.247.429,62

## Problema e objetivos

Comparar hotéis, canais e quartos; identificar oportunidades de serviços; examinar a demanda e simular cenários de cancelamento. O público-alvo é o gestor da rede. O protótipo integra Bancos de Dados e Algoritmos e Estruturas de Dados, conforme o manual do PI.

Palavras-chave: Análise de Dados, Apoio à Decisão, Gestão Hoteleira.

# 01 / Dados e modelagem

## Preparação e rastreabilidade

Foram preservados os notebooks originais e a planilha auditada. O processamento anterior removeu 150 duplicatas exatas, padronizou datas e categorias e documentou reconstruções e ausências. O banco foi construído a partir da aba Dados_limpos, sem reimputar a base histórica. A conversão para ISO (AAAA-MM-DD) facilita filtros. O Excel contém a base bruta, registros de tratamentos e relatórios de qualidade.

## Modelo conceitual e lógico

A reserva é a entidade transacional. Hotel, quarto, canal, tipo de hóspede e motivo de viagem são dimensões ligadas por chaves estrangeiras. A separação reduz repetição de atributos e preserva os domínios. Hotel determina cidade, UF e categoria nesta base. Ausências em quarto/canal não são substituídas por categorias fictícias.

Figura: DER.png

Figura 1. DER simplificado: cinco dimensões e tabela central de reservas. O DDL completo está em schema.sql.

## Integridade e consultas

A visão vw_reservas recompõe os 35 campos por LEFT JOIN. Foram testados unicidade, contagem, consistência de datas e indicadores, igualdade dos dados reconstruídos e chaves estrangeiras. Índices em hotel_id, canal_id, data_reserva e status_reserva apoiam consultas. PRAGMA integrity_check retornou ok e foreign_key_check retornou zero ocorrências. A normalização é orientada às dependências observadas; métricas transacionais são mantidas conforme a fonte.

# 02 / Estruturas, algoritmos e SQL

## Escolhas e complexidade


Estrutura / método | Aplicação e custo
Lista / busca sequencial | Localização de reserva; O(n).
Busca binária | Lista ordenada; O(log n), excluindo preparo.
Tabela hash | ID como chave; consulta O(1) média, construção O(n).
Merge sort | Ranking de receita; O(n log n) e O(n) auxiliar.
Fila e pilha | FIFO para sequência e LIFO para histórico de operações.
Grafo e BFS | Comparabilidade por UF ou categoria; O(V+E). Não é rota.
Árvore de regras | Priorizar investigação de cancelamentos acima da referência; amostra mínima de 30.

## Consultas, cadastro e desempenho

O módulo SQL inclui seleção, projeção, filtros, JOINs, agrupamento e ordenação. Inserção, atualização e exclusão de um canal de teste foram verificadas em uma transação SAVEPOINT e revertidas; a base original permanece intacta. O painel de consulta é somente leitura. EXPLAIN QUERY PLAN confirma o uso do índice de data.


Registros | Sequencial (µs) | Binária (µs) | Hash (µs)
100 | 1.566 | 0.559 | 0.033
1000 | 16.412 | 0.849 | 0.035
9850 | 164.92 | 1.203 | 0.04

Medição local: menor tempo médio entre três repetições de 500 buscas pela última chave de cada amostra. Estruturas já preparadas; não mede construção do hash ou ordenação inicial, nem garante o mesmo desempenho em outro computador.

# 03 / Análises e validação dos modelos

## Aprendizado não supervisionado

Nas 8.503 estadias concluídas, seis atributos foram preparados com imputação específica, log1p em medidas selecionadas e escala. PCA foi usado para visualização; K-means utilizou todos os seis atributos. O k escolhido pela silhueta em amostra de 1.500 observações foi 2 (0,179). Os dois componentes explicam 48,45% da variância transformada.


Perfil | Estadias | Hóspedes (mediana) | Serviços/noite (mediana)
1 | 5.650 | 2 | R$ 86,53
2 | 2.853 | 4 | R$ 221,17

A sobreposição é relevante: os grupos são exploratórios e servem para levantar hipóteses sobre pacotes e serviços.

## Previsão temporal

A série diária usa data_reserva, 608 dias até 31/08/2026. Foram separados 496 dias de treino, 84 de validação e 28 de teste. Holt-Winters semanal venceu por MAE na validação. No teste, MAE 3,36 e RMSE 4,21 reservas/dia, versus 3,46 e 3,96 da referência semanal. O ganho médio é pequeno, com pior desempenho nos erros grandes.

## Aprendizado supervisionado

Preditores pré-estadia do notebook original; treino/teste estratificado 80/20 (7.880/1.970), semente 42; pré-processamento ajustado no treino e validação cruzada de cinco folds. A classe cancelada tem baixa frequência.


Modelo | AUC validação | AUC teste | Recall | F1
Referência majoritária | 0.500 | 0.500 | 0.000 | 0.000
Regressão logística | 0.530 | 0.513 | 0.429 | 0.131
Random Forest | 0.503 | 0.516 | 0.013 | 0.021

A regressão logística reproduz AUC 0,513 e F1 0,131 do banner. A referência majoritária tem acurácia 92,18%, mas recall zero. Nenhum classificador demonstra utilidade individual; o desempenho em futuro período ainda não foi validado.

# 04 / Resultados e produto demonstrável

## Evidências comerciais


Achado | Decisão que pode ser avaliada
Curitiba Centro: 938 reservas; Brasília Prime: 805 concluídas | Comparar volume registrado e conversão; investigar diferenças.
Serra Azul: R$ 2,36 mi; Costa Bahia: 3.108 noites | Investigar práticas comerciais e planejamento de serviços.
Site próprio: 2.089 concluídas; Standard: 3.134 | Avaliar canal direto e disponibilidade de quartos.
Booking: 231 de 2.333 canceladas (9,90%) | Se a taxa chegasse a 7,83%, cerca de 48 cancelamentos a menos, a volume constante.

## Integração do protótipo

O servidor Python consulta SQLite com parâmetros SQL. O navegador exibe indicadores, rankings, filtros de hotel/canal/quarto/status/período, detalhes de reservas, exportação CSV, perfis, teste temporal, cenários e evidências técnicas. Os modelos da rede completa foram pré-calculados para apresentação offline; não se recalculam por filtro.

Figura: 01_painel.png

Figura 2. Interface renderizada com respostas reais da base pré-carregadas para teste isolado da UI.

# 05 / Testes, limitações e entrega

## Validação executada


Teste | Evidência
Base relacional | 9.850 IDs únicos; visão de 35 colunas; 0 violações FK; integridade ok.
Indicadores e filtros | Totais batem com o banner; Curitiba 938; NULLs e filtro sem resultados testados.
API HTTP local | 10 testes automatizados passaram: filtros, busca, detalhe, CSV, cenário, modelos, algoritmos e consultas parametrizadas.
Interface | Teste isolado em Chromium com respostas reais pré-carregadas; navegação, filtros, detalhes, modelos e cenário sem erros JS. HTTP no navegador bloqueado pelo ambiente.
Modelos | Treinamento supervisionado, comparação e reprodução da previsão e agrupamentos executados.

## Limites e trabalhos futuros

Não há confirmação de pagamento nem inventário de quartos-noite. A ocupação exibida é média do campo informado; margem é média registrada, não margem contábil agregada. Não se infere causalidade a partir das diferenças entre canais. O protótipo é acadêmico e somente leitura, sem autenticação, operação multiusuário ou integração a um sistema hoteleiro real. A reprodução integral dos dois notebooks originais não foi refeita; os resultados anteriores e arquivos auditados foram preservados. Os dois materiais específicos do professor de novembro não estavam disponíveis.

## Entrega e demonstração

Abrir ABRIR_DATAPLANNER.bat no Windows ou executar python app.py; conferir o painel, filtrar Curitiba, consultar reserva e simular Booking. Validar a conexão navegador-servidor no PC da Mostra. Este relatório usa formato técnico próprio; confirmar o template institucional antes de protocolar. O banner aprovado e impresso permanece inalterado.

## Referências

FHO. DataPlanner: Manual do/a Estudante, 2026. FHO. Limpeza de Dados – Exemplo Base, 2026. FHO. Notebooks de estatística pós-wrangling e séries temporais, 2026. ELMASRI, R.; NAVATHE, S. B. Fundamentals of Database Systems, 7. ed., 2016. JAMES, G. et al. An Introduction to Statistical Learning: with Applications in Python, 2023. HYNDMAN, R. J.; ATHANASOPOULOS, G. Forecasting: Principles and Practice, 3. ed., 2021.
