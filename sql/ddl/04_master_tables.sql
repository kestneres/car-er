CREATE TABLE IF NOT EXISTS master.make (
    master_make_id BIGSERIAL PRIMARY KEY,
    make_norm      TEXT NOT NULL UNIQUE,
    make_name      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS master.model (
    master_model_id BIGSERIAL PRIMARY KEY,
    master_make_id  BIGINT  NOT NULL REFERENCES master.make(master_make_id),
    model_name      TEXT    NOT NULL,
    model_compact   TEXT    NOT NULL,
    n_sources       INTEGER NOT NULL,
    year_from       INTEGER,
    year_to         INTEGER
);

CREATE TABLE IF NOT EXISTS master.model_source (
    clean_model_id  BIGINT PRIMARY KEY REFERENCES clean.model(clean_model_id),
    master_model_id BIGINT NOT NULL REFERENCES master.model(master_model_id),
    match_method    TEXT   NOT NULL
        CHECK (match_method IN ('exact', 'compact', 'manual'))
);

CREATE TABLE IF NOT EXISTS master.manual_pair (
    make_norm TEXT     NOT NULL,
    model_a   TEXT     NOT NULL,
    model_b   TEXT     NOT NULL,
    label     SMALLINT NOT NULL CHECK (label IN (0, 1)),
    PRIMARY KEY (make_norm, model_a, model_b)
);

CREATE INDEX IF NOT EXISTS ix_master_model_make
    ON master.model (master_make_id, model_compact);

ALTER TABLE master.model
    ADD COLUMN IF NOT EXISTS is_placeholder BOOLEAN NOT NULL DEFAULT FALSE;

CREATE TABLE IF NOT EXISTS master.make_alias (
    alias_norm     TEXT PRIMARY KEY,
    canonical_norm TEXT NOT NULL,
    relation       TEXT NOT NULL CHECK (relation IN ('alias', 'sub_brand')),
    note           TEXT
);

INSERT INTO master.make_alias (alias_norm, canonical_norm, relation) VALUES
 ('GAC TRUMPCHI','TRUMPCHI','alias'), ('GAC AION','AION','alias'),
 ('ZX AUTO','ZX','alias'), ('HAWTAI NEW ENERGY','HAWTAI','alias'),
 ('YEMA NEW ENERGY','YEMA','alias'), ('XIN KAI','XINKAI','alias'),
 ('HUAZI AUTO','HUAZI','alias'), ('PUNK AUTO','PUNK','alias'),
 ('SONGSAN MOTORS','SONGSAN','alias'), ('JIANGNAN AUTO','JIANGNAN','alias')
ON CONFLICT (alias_norm) DO NOTHING;