import sqlite3
import random
from faker import Faker

fake = Faker('pt_BR')

def init_db():
    try:
        conn = sqlite3.connect('empresas.db')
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
        
        # Verificar se já existem dados
        cursor.execute('SELECT COUNT(*) FROM empresas')
        count = cursor.fetchone()[0]
        print(f"Empresas no banco: {count}")
        
        if count == 0:
            print("Gerando empresas...")
            generate_companies(cursor)
            print("Empresas geradas com sucesso!")
        
        conn.commit()
        conn.close()
        print("Banco inicializado com sucesso!")
    except Exception as e:
        print(f"Erro ao inicializar banco: {e}")

def generate_companies(cursor):
    categorias = ['Restaurante', 'Farmácia', 'Supermercado', 'Loja', 'Banco']
    
    # Coordenadas de São Paulo
    base_lat, base_lng = -23.5505, -46.6333
    
    for i in range(50):  # Reduzindo para 50 empresas
        lat = base_lat + random.uniform(-0.1, 0.1)
        lng = base_lng + random.uniform(-0.1, 0.1)
        
        cursor.execute('''
            INSERT INTO empresas (nome, endereco, latitude, longitude, telefone, categoria)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            fake.company(),
            fake.address(),
            lat,
            lng,
            fake.phone_number(),
            random.choice(categorias)
        ))

def get_all_companies_sorted(lat=None, lng=None, categoria=None):
    try:
        conn = sqlite3.connect('empresas.db')
        cursor = conn.cursor()
        
        query = 'SELECT * FROM empresas'
        params = []
        
        if categoria:
            query += ' WHERE categoria = ?'
            params.append(categoria)
        
        cursor.execute(query, params)
        companies = cursor.fetchall()
        conn.close()
        
        result = []
        for row in companies:
            empresa = {
                'id': row[0],
                'nome': row[1],
                'endereco': row[2],
                'latitude': row[3],
                'longitude': row[4],
                'telefone': row[5],
                'categoria': row[6],
                'distancia': 0
            }
            
            if lat and lng:
                # Calcular distância aproximada
                empresa['distancia'] = ((row[3] - lat) ** 2 + (row[4] - lng) ** 2) ** 0.5
            
            result.append(empresa)
        
        # Ordenar por distância se coordenadas fornecidas
        if lat and lng:
            result.sort(key=lambda x: x['distancia'])
        
        print(f"Retornando {len(result)} empresas")
        return result
    except Exception as e:
        print(f"Erro ao buscar empresas: {e}")
        return []

def get_categories():
    try:
        conn = sqlite3.connect('empresas.db')
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT categoria FROM empresas ORDER BY categoria')
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()
        print(f"Categorias encontradas: {categories}")
        return categories
    except Exception as e:
        print(f"Erro ao buscar categorias: {e}")
        return []

def add_company(nome, endereco, latitude, longitude, telefone, categoria):
    try:
        conn = sqlite3.connect('empresas.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO empresas (nome, endereco, latitude, longitude, telefone, categoria)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (nome, endereco, latitude, longitude, telefone, categoria))
        empresa_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return empresa_id
    except Exception as e:
        print(f"Erro ao adicionar empresa: {e}")
        return None

def delete_company(empresa_id):
    try:
        conn = sqlite3.connect('empresas.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM empresas WHERE id = ?', (empresa_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erro ao deletar empresa: {e}")
        return False

def update_company(empresa_id, nome, endereco, latitude, longitude, telefone, categoria):
    try:
        conn = sqlite3.connect('empresas.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE empresas 
            SET nome=?, endereco=?, latitude=?, longitude=?, telefone=?, categoria=?
            WHERE id=?
        ''', (nome, endereco, latitude, longitude, telefone, categoria, empresa_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Erro ao atualizar empresa: {e}")
        return False