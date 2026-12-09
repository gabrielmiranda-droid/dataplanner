# Roteiro de apresentação — DataPlanner (5 a 7 minutos)

**Gabriel — problema e proposta (1 min):** Uma rede de hotéis precisa saber onde vende mais, quais serviços geram receita e onde há oportunidades de reduzir cancelamentos. O DataPlanner organiza o histórico de reservas e transforma dados em indicadores. A base original tinha 10 mil reservas, 35 campos e 11 hotéis. Removemos 150 duplicatas e preservamos 9.850 registros; valores desconhecidos não foram inventados.

**Bruno — metodologia e banco (1 min):** Python tratou a base; SQLite separa reservas e cinco tabelas de referência, vinculadas por chaves. A visão SQL recupera os 35 campos originais. Consultas com filtros, JOINs e índices alimentam a aplicação. Os algoritmos de busca sequencial, binária e hash e merge sort foram avaliados; o grafo compara hotéis por categoria/UF e a árvore prioriza revisão de canais.

**Murilo — demonstração comercial (2 min):** Abra Visão executiva. A receita registrada das 8.503 reservas concluídas foi de R$ 20,79 milhões, com ticket médio de R$ 2.445,12. Serra Azul lidera em receita; Curitiba Centro em reservas registradas (938), e Brasília Prime em concluídas (805). Filtre Curitiba, limpe, entre em Comparar hotéis e mostre site próprio (2.089 concluídas) e o Standard (3.134 concluídas). Busque a reserva RES-0000001 e abra os detalhes.

**Luiz — modelos e decisões (1–2 min):** Os dois perfis apresentam medianas de gasto em serviços/noite de R$ 86,53 e R$ 221,17, mas há sobreposição. A previsão Holt-Winters obteve MAE 3,36 reservas/dia contra 3,46 da referência; RMSE foi pior. O classificador de cancelamento ficou próximo do acaso e não deve ser usado individualmente. Abra Cenários: Booking 2.333 reservas, 231 canceladas (9,90%). Se alcançasse 7,83% com volume constante, seriam aproximadamente 48 cancelamentos a menos. Isso indica hipótese de revisão, não efeito garantido. Conclua: o diferencial é apoiar decisões com dados, explicitando incertezas.

## Perguntas de defesa
- **Por que SQLite?** Persistência em arquivo, SQL e integridade relacional, simples de levar offline para a Mostra.
- **Por que receita apenas nas concluídas?** Evitar misturar valores registrados de canceladas e confirmadas; não é comprovação de pagamento recebido.
- **O que é a silhueta 0,18?** Separação fraca dos grupos, uso exploratório.
- **Por que a acurácia não basta?** Cerca de 92% não cancelam; prever apenas maioria tem alta acurácia e recall zero para cancelamento.
- **O que demonstra a árvore?** Regras explícitas de priorização, não previsão individual.
- **O que significa o grafo?** Ligações de comparabilidade por UF ou categoria; não representa rotas.
- **O que falta para produção?** Autenticação, permissões, integração a sistema de reservas real, validação externa, revisão de dados e testes com gestores. A demonstração local é de leitura; o CRUD é mostrado no notebook em transação revertida.
- **Se a aplicação falhar:** abrir as capturas e notebooks executados, sem fingir que é uma demonstração ao vivo.
