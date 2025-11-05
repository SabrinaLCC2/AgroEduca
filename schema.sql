PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password_hash TEXT,
    name TEXT
);

CREATE TABLE IF NOT EXISTS farmers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT,
    location TEXT,
    soil TEXT,
    climate TEXT,
    crop TEXT,
    size TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS machines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    description TEXT,
    price REAL,
    min_size INTEGER
);

CREATE TABLE IF NOT EXISTS seeds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    cycle TEXT,
    resistance TEXT,
    climate TEXT,
    supplier TEXT
);

CREATE TABLE IF NOT EXISTS tutorials (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    filename TEXT
);

-- sample data
INSERT OR IGNORE INTO machines (id, name, description, price, min_size) VALUES (1,'Trator Compacto X120','Trator pequeno adequado para pequenas propriedades',85000,1);
INSERT OR IGNORE INTO machines (id, name, description, price, min_size) VALUES (2,'Plantadeira P200','Plantadeira mecânica para médias propriedades',45000,10);
INSERT OR IGNORE INTO machines (id, name, description, price, min_size) VALUES (3,'Colheitadeira C800','Colheitadeira para grandes áreas',350000,50);

INSERT OR IGNORE INTO seeds (id, name, cycle, resistance, climate, supplier) VALUES (1,'Milho Resistente MZ3','90 dias','seca e pragas','Semiárido','CoopAgro Local');
INSERT OR IGNORE INTO seeds (id, name, cycle, resistance, climate, supplier) VALUES (2,'Feijão Seco F1','75 dias','seca moderada','Semiárido','SementeBR');
INSERT OR IGNORE INTO seeds (id, name, cycle, resistance, climate, supplier) VALUES (3,'Milho Universal U1','100 dias','média','any','AgroSeeds');
