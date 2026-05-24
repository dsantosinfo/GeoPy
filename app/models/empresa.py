from app.config.settings import DB_PATH
import sqlite3
import random
from faker import Faker

fake = Faker('pt_BR')


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS empresas (
            id INTEGER PRIMARY KEY,
            nome TEXT NOT NULL,
            endereco TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            telefone TEXT,
            categoria TEXT
        )
    ''')
    cursor.execute('SELECT COUNT(*) FROM empresas')
    if cursor.fetchone()[0] == 0:
        _seed(cursor)
    conn.commit()
    conn.close()


def _seed(cursor):
    categorias = ['Restaurante', 'Farmácia', 'Supermercado', 'Loja', 'Banco']
    base_lat, base_lng = -23.5505, -46.6333
    for _ in range(50):
        cursor.execute(
            'INSERT INTO empresas (nome, endereco, latitude, longitude, telefone, categoria) VALUES (?, ?, ?, ?, ?, ?)',
            (
                fake.company(),
                fake.address(),
                base_lat + random.uniform(-0.1, 0.1),
                base_lng + random.uniform(-0.1, 0.1),
                fake.phone_number(),
                random.choice(categorias)
            )
        )


def get_all(lat=None, lng=None, categoria=None):
    conn = get_conn()
    cursor = conn.cursor()
    query = 'SELECT * FROM empresas'
    params = []
    if categoria:
        query += ' WHERE categoria = ?'
        params.append(categoria)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    result = [_row_to_dict(row, lat, lng) for row in rows]
    if lat and lng:
        result.sort(key=lambda x: x['distancia'])
    return result


def get_categories():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT categoria FROM empresas ORDER BY categoria')
    cats = [row[0] for row in cursor.fetchall()]
    conn.close()
    return cats


def create(nome, endereco, latitude, longitude, telefone, categoria):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO empresas (nome, endereco, latitude, longitude, telefone, categoria) VALUES (?, ?, ?, ?, ?, ?)',
        (nome, endereco, latitude, longitude, telefone, categoria)
    )
    empresa_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return empresa_id


def update(empresa_id, nome, endereco, latitude, longitude, telefone, categoria):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE empresas SET nome=?, endereco=?, latitude=?, longitude=?, telefone=?, categoria=? WHERE id=?',
        (nome, endereco, latitude, longitude, telefone, categoria, empresa_id)
    )
    conn.commit()
    conn.close()


def delete(empresa_id):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM empresas WHERE id = ?', (empresa_id,))
    conn.commit()
    conn.close()


def _row_to_dict(row, lat=None, lng=None):
    distancia = ((row[3] - lat) ** 2 + (row[4] - lng) ** 2) ** 0.5 if lat and lng else 0
    return {
        'id': row[0], 'nome': row[1], 'endereco': row[2],
        'latitude': row[3], 'longitude': row[4],
        'telefone': row[5], 'categoria': row[6],
        'distancia': distancia
    }
