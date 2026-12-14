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