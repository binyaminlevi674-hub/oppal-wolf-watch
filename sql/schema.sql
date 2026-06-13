-- schema.sql
-- Star-ish schema for the OPPAL wolf-watch analysis.
-- SQLite is used so the project runs with zero database setup.

DROP TABLE IF EXISTS observations;
DROP TABLE IF EXISTS pastures;
DROP TABLE IF EXISTS deployments;

-- Large-carnivore monitoring records (KORA / GBIF schema, simplified)
CREATE TABLE observations (
    observation_id     TEXT PRIMARY KEY,
    event_date         TEXT NOT NULL,      -- ISO date
    year               INTEGER NOT NULL,
    month              INTEGER NOT NULL,   -- 1-12
    species            TEXT NOT NULL,      -- Wolf / Lynx / Bear / Golden Jackal / Wildcat
    canton             TEXT NOT NULL,
    canton_key         TEXT NOT NULL,      -- internal key (handles split cantons)
    compartment        TEXT NOT NULL,      -- Swiss wolf management compartment I-V
    latitude           REAL,
    longitude          REAL,
    observation_type   TEXT NOT NULL,      -- camera_trap / genetic / dead_find /
                                           -- livestock_kill / track_sign / sighting
    scalp_category     INTEGER NOT NULL,   -- 1 hard fact, 2 confirmed, 3 unverified
    n_individuals      INTEGER NOT NULL,
    data_source        TEXT NOT NULL
);

-- Alpine summering pastures and their current herd-protection status
CREATE TABLE pastures (
    pasture_id         TEXT PRIMARY KEY,
    pasture_name       TEXT NOT NULL,
    canton             TEXT NOT NULL,
    canton_key         TEXT NOT NULL,
    compartment        TEXT NOT NULL,
    elevation_m        INTEGER,
    latitude           REAL,
    longitude          REAL,
    livestock_type     TEXT NOT NULL,      -- sheep / goat / cattle
    n_animals          INTEGER NOT NULL,
    herd_protection    TEXT NOT NULL,      -- none / fence / guard_dog / watchman
    data_source        TEXT NOT NULL
);

-- OPPAL volunteer watch-night deployments (the intervention being evaluated)
CREATE TABLE deployments (
    deployment_id      TEXT PRIMARY KEY,
    year               INTEGER NOT NULL,
    month              INTEGER NOT NULL,
    canton             TEXT NOT NULL,
    canton_key         TEXT NOT NULL,
    compartment        TEXT NOT NULL,
    volunteer_nights   INTEGER NOT NULL,
    data_source        TEXT NOT NULL
);

CREATE INDEX idx_obs_canton  ON observations(canton_key);
CREATE INDEX idx_obs_species ON observations(species);
CREATE INDEX idx_obs_type    ON observations(observation_type);
CREATE INDEX idx_past_canton ON pastures(canton_key);
