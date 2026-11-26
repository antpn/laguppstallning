CREATE TABLE "platser_kassun_new" (
	"id"	INTEGER NOT NULL UNIQUE,
	"omr"	INTEGER,
	"placering"	INTEGER NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("omr") REFERENCES "omr_kassun"("id") ON DELETE CASCADE
);

INSERT INTO platser_kassun_new
SELECT * FROM platser_kassun WHERE omr IS NOT NULL;

DROP TABLE platser_kassun;
ALTER TABLE platser_kassun_new RENAME TO platser_kassun;