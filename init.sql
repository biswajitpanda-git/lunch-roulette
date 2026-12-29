CREATE TABLE IF NOT EXISTS rounds (
    id SERIAL PRIMARY KEY,
    status TEXT NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS votes (
    id SERIAL PRIMARY KEY,
    round_id INT NOT NULL,
    user_id INT NOT NULL,
    restaurant_name TEXT NOT NULL,
    UNIQUE (round_id, user_id)
);

INSERT INTO rounds (id, status) VALUES (1, 'open') ON CONFLICT DO NOTHING;