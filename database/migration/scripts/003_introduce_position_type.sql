CREATE TABLE plutonsbefattning_type (
	id INTEGER PRIMARY KEY,
	type TEXT NOT NULL,
	sorteringsordning INTEGER NOT NULL
);

ALTER TABLE plutonsbefattningar ADD COLUMN type_id INTEGER REFERENCES plutonsbefattning_type(id) ON DELETE SET NULL;