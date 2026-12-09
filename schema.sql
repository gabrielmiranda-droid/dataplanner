CREATE TABLE hoteis (hotel_id INTEGER PRIMARY KEY, hotel TEXT NOT NULL UNIQUE, cidade TEXT NOT NULL, uf TEXT NOT NULL, categoria_hotel TEXT NOT NULL);

CREATE TABLE quartos (quarto_id INTEGER PRIMARY KEY, tipo_quarto TEXT NOT NULL UNIQUE);

CREATE TABLE canais (canal_id INTEGER PRIMARY KEY, canal_reserva TEXT NOT NULL UNIQUE);

CREATE TABLE tipos_hospede (hospede_tipo_id INTEGER PRIMARY KEY, tipo_hospede TEXT NOT NULL UNIQUE);

CREATE TABLE motivos_viagem (motivo_id INTEGER PRIMARY KEY, motivo_viagem TEXT NOT NULL UNIQUE);

CREATE TABLE reservas (reserva_id TEXT PRIMARY KEY NOT NULL,
 data_reserva TEXT NOT NULL,
 data_checkin TEXT NOT NULL,
 data_checkout TEXT NOT NULL,
 qtd_hospedes INTEGER NOT NULL CHECK (qtd_hospedes>0),
 qtd_noites INTEGER NOT NULL CHECK (qtd_noites>0),
 tarifa_diaria_rs REAL NOT NULL,
 tarifa_estimada_rs REAL NOT NULL,
 desconto_pct REAL NOT NULL,
 receita_hospedagem_rs REAL NOT NULL,
 receita_servicos_rs REAL NOT NULL,
 receita_total_rs REAL NOT NULL,
 custo_estadia_rs REAL,
 margem_estadia_pct REAL NOT NULL,
 taxa_ocupacao_hotel_pct REAL,
 antecedencia_reserva_dias INTEGER NOT NULL,
 cancelamento INTEGER NOT NULL CHECK (cancelamento IN (0,1)),
 motivo_cancelamento TEXT,
 no_show INTEGER NOT NULL CHECK (no_show IN (0,1)),
 upgrade_quarto INTEGER NOT NULL CHECK (upgrade_quarto IN (0,1)),
 uso_restaurante_rs REAL NOT NULL,
 uso_spa_rs REAL NOT NULL,
 uso_estacionamento_rs REAL NOT NULL,
 qtd_solicitacoes_recepcao INTEGER NOT NULL,
 avaliacao_hospede REAL,
 tempo_checkin_min REAL,
 status_reserva TEXT NOT NULL,
 hotel_id INTEGER REFERENCES hoteis(hotel_id) NOT NULL,
 quarto_id INTEGER REFERENCES quartos(quarto_id),
 canal_id INTEGER REFERENCES canais(canal_id),
 hospede_tipo_id INTEGER REFERENCES tipos_hospede(hospede_tipo_id) NOT NULL,
 motivo_id INTEGER REFERENCES motivos_viagem(motivo_id) NOT NULL, CHECK(data_reserva<=data_checkin AND data_checkin<data_checkout), CHECK(cancelamento=(status_reserva='Cancelada')), CHECK(no_show=(status_reserva='No-show')));

CREATE INDEX idx_reservas_hotel_id ON reservas(hotel_id);

CREATE INDEX idx_reservas_canal_id ON reservas(canal_id);

CREATE INDEX idx_reservas_data_reserva ON reservas(data_reserva);

CREATE INDEX idx_reservas_status_reserva ON reservas(status_reserva);

CREATE VIEW vw_reservas AS SELECT r.reserva_id AS reserva_id, r.data_reserva AS data_reserva, r.data_checkin AS data_checkin, r.data_checkout AS data_checkout, hoteis.hotel AS hotel, hoteis.cidade AS cidade, hoteis.uf AS uf, hoteis.categoria_hotel AS categoria_hotel, quartos.tipo_quarto AS tipo_quarto, canais.canal_reserva AS canal_reserva, tipos_hospede.tipo_hospede AS tipo_hospede, motivos_viagem.motivo_viagem AS motivo_viagem, r.qtd_hospedes AS qtd_hospedes, r.qtd_noites AS qtd_noites, r.tarifa_diaria_rs AS tarifa_diaria_rs, r.tarifa_estimada_rs AS tarifa_estimada_rs, r.desconto_pct AS desconto_pct, r.receita_hospedagem_rs AS receita_hospedagem_rs, r.receita_servicos_rs AS receita_servicos_rs, r.receita_total_rs AS receita_total_rs, r.custo_estadia_rs AS custo_estadia_rs, r.margem_estadia_pct AS margem_estadia_pct, r.taxa_ocupacao_hotel_pct AS taxa_ocupacao_hotel_pct, r.antecedencia_reserva_dias AS antecedencia_reserva_dias, r.cancelamento AS cancelamento, r.motivo_cancelamento AS motivo_cancelamento, r.no_show AS no_show, r.upgrade_quarto AS upgrade_quarto, r.uso_restaurante_rs AS uso_restaurante_rs, r.uso_spa_rs AS uso_spa_rs, r.uso_estacionamento_rs AS uso_estacionamento_rs, r.qtd_solicitacoes_recepcao AS qtd_solicitacoes_recepcao, r.avaliacao_hospede AS avaliacao_hospede, r.tempo_checkin_min AS tempo_checkin_min, r.status_reserva AS status_reserva FROM reservas r LEFT JOIN hoteis ON r.hotel_id=hoteis.hotel_id LEFT JOIN quartos ON r.quarto_id=quartos.quarto_id LEFT JOIN canais ON r.canal_id=canais.canal_id LEFT JOIN tipos_hospede ON r.hospede_tipo_id=tipos_hospede.hospede_tipo_id LEFT JOIN motivos_viagem ON r.motivo_id=motivos_viagem.motivo_id;