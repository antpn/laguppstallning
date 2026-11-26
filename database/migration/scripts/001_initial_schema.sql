PRAGMA application_id = 0x4C414755;   -- "LAGU"

CREATE TABLE IF NOT EXISTS "grader" (
	"id"	INTEGER NOT NULL UNIQUE,
	"forkortning"	TEXT,
	"grad"	TEXT,
	"sorteringsordning"	INTEGER,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "kompetenser" (
	"id"	INTEGER NOT NULL UNIQUE,
	"kompetens"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "omr_kassun" (
	"id"	INTEGER NOT NULL UNIQUE,
	"omrade"	TEXT,
	"sorteringsordning"	INTEGER,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "personal" (
	"id"	INTEGER NOT NULL UNIQUE,
	"fodelsedatum"	TEXT,
	"fornamn"	TEXT,
	"efternamn"	TEXT,
	"epost"	TEXT,
	"tel1"	TEXT,
	"tel2"	TEXT,
	"adress"	TEXT,
	"postnummer"	TEXT,
	"postort"	TEXT,
	"arbete"	TEXT,
	"grad"	TEXT,
	"grad_sedan"	INTEGER,
	"befattning_prio"	INTEGER,
	"i_befattning_sedan"	INTEGER,
	"vpn_placering"	INTEGER,
	"vpn_nr"	TEXT,
	"vpn_rodpunkt"	TEXT,
	"vpn_las"	TEXT,
	"ksp_grg"	TEXT,
	"vpn_kommentar"	TEXT,
	"vpn_inventerat"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("befattning_prio") REFERENCES "priobefattningar"("id") ON DELETE SET NULL,
	FOREIGN KEY("vpn_placering") REFERENCES "platser_kassun"("id") ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS "personal_kommentar" (
	"id"	INTEGER NOT NULL UNIQUE,
	"personal_id"	INTEGER NOT NULL,
	"datum"	DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
	"kommentar"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("personal_id") REFERENCES "personal"("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "personal_kompetens" (
	"personal_id"	INTEGER NOT NULL,
	"kompetens_id"	INTEGER NOT NULL,
	"year"	TEXT,
	"giltig"	TEXT,
	"kommentar"	TEXT,
	PRIMARY KEY("personal_id","kompetens_id"),
	FOREIGN KEY("kompetens_id") REFERENCES "kompetenser"("id") ON DELETE CASCADE,
	FOREIGN KEY("personal_id") REFERENCES "personal"("id") ON DELETE CASCADE,
	CHECK("giltig" IN ('Ja', 'Nej'))
);
CREATE TABLE IF NOT EXISTS "platser_kassun" (
	"id"	INTEGER NOT NULL UNIQUE,
	"omr"	INTEGER,
	"placering"	INTEGER NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("omr") REFERENCES "omr_kassun"("id") ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS "plutonsbefattningar" (
	"id"	INTEGER NOT NULL UNIQUE,
	"befattning"	TEXT NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "plutonsbefattningar_personal" (
	"id"	INTEGER NOT NULL UNIQUE,
	"enhet"	INTEGER NOT NULL,
	"befattning_id"	INTEGER NOT NULL,
	"personal_id"	INTEGER,
	"sorteringsordning"	INTEGER,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("befattning_id") REFERENCES "plutonsbefattningar"("id") ON DELETE CASCADE,
	FOREIGN KEY("enhet") REFERENCES "underenheter"("id") ON DELETE CASCADE,
	FOREIGN KEY("personal_id") REFERENCES "personal"("id") ON DELETE SET NULL
);
CREATE TABLE IF NOT EXISTS "priobefattningar" (
	"id"	INTEGER NOT NULL UNIQUE,
	"befattnings_id"	INTEGER UNIQUE,
	"befattning"	TEXT,
	"flera_ok"	INTEGER DEFAULT 0,
	PRIMARY KEY("id" AUTOINCREMENT),
	CONSTRAINT "flera_ok_0or1" CHECK("flera_ok" = 0 OR "flera_ok" = 1)
);
CREATE TABLE IF NOT EXISTS "underenheter" (
	"id"	INTEGER NOT NULL UNIQUE,
	"enhet"	TEXT NOT NULL,
	"sorteringsordning"	INTEGER,
	PRIMARY KEY("id" AUTOINCREMENT)
);
INSERT INTO "grader" ("id","forkortning","grad", "sorteringsordning")
VALUES
 (1,'OR 1','Menig',1),
 (2,'OR 1','Menig 1',2),
 (3,'OR 1','Menig 2',3),
 (4,'OR 2','Menig 3',4),
 (5,'OR 2','Menig 4',5),
 (6,'OR 3','Vicekorpral',6),
 (7,'OR 4','Korpral',7),
 (8,'OR 5','Furir',8),
 (9,'OR 5','Överfurir',9),
 (10,NULL,'Kadett',10),
 (11,'SO 6','Sergeant',11),
 (12,'SO 6B','Översergeant',12),
 (13,'SO 7','Fanjunkare',13),
 (14,'SO 7B','Överfanjunkare',14),
 (15,'SO 8','Förvaltare',15),
 (16,'SO 9','Regementsförvaltare',16),
 (17,'OF 1','Fänrik',17),
 (18,'OF 1','Löjtnant',18),
 (19,'OF 2','Kapten',19),
 (20,'OF 3','Major',20),
 (21,'OF 4','Överstelöjtnant',21),
 (22,'OF 5','Överste',22),
 (23,'OF 6','Brigadgeneral',23),
 (24,'OF 7','Generalmajor',24),
 (25,'OF 8','Generallöjtnant',25),
 (26,'OF 9','General',26);