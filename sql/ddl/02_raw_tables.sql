-- Паспорт каждой загрузки источника
CREATE TABLE IF NOT EXISTS raw.source_load (
    load_id            BIGSERIAL PRIMARY KEY,
    source_code        TEXT        NOT NULL,
    file_name          TEXT        NOT NULL,
    data_sha256        TEXT,
    ingested_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_last_update TEXT,
    brands_count       INTEGER,
    models_count       INTEGER,
    notes              TEXT
);

-- Записи источников в исходном виде
CREATE TABLE IF NOT EXISTS raw.source_record (
    record_id    BIGSERIAL PRIMARY KEY,
    load_id      BIGINT  NOT NULL REFERENCES raw.source_load(load_id),
    source_code  TEXT    NOT NULL,
    record_type  TEXT    NOT NULL CHECK (record_type IN ('make', 'model')),
    position     INTEGER NOT NULL,
    parent_key   TEXT,
    record_key   TEXT,
    payload      JSONB   NOT NULL
);

CREATE INDEX IF NOT EXISTS ix_source_record_load
    ON raw.source_record (load_id, record_type);
CREATE INDEX IF NOT EXISTS ix_source_record_source
    ON raw.source_record (source_code, record_type);