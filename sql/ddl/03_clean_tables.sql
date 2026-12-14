CREATE TABLE IF NOT EXISTS clean.make (
    clean_make_id  BIGSERIAL PRIMARY KEY,
    raw_record_id  BIGINT NOT NULL UNIQUE REFERENCES raw.source_record(record_id),
    source_code    TEXT   NOT NULL,
    source_make_id TEXT,
    make_raw       TEXT   NOT NULL,
    make_norm      TEXT   NOT NULL,
    year_from      INTEGER,
    year_to        INTEGER
);

CREATE TABLE IF NOT EXISTS clean.model (
    clean_model_id BIGSERIAL PRIMARY KEY,
    raw_record_id  BIGINT NOT NULL UNIQUE REFERENCES raw.source_record(record_id),
    source_code    TEXT   NOT NULL,
    source_make_id TEXT,
    make_norm      TEXT   NOT NULL,
    model_raw      TEXT   NOT NULL,
    model_norm     TEXT   NOT NULL,
    model_compact  TEXT   NOT NULL,
    year_from      INTEGER,
    year_to        INTEGER
);

CREATE INDEX IF NOT EXISTS ix_clean_make_norm
    ON clean.make (make_norm);
CREATE INDEX IF NOT EXISTS ix_clean_model_keys
    ON clean.model (make_norm, model_norm);
CREATE INDEX IF NOT EXISTS ix_clean_model_compact
    ON clean.model (make_norm, model_compact);