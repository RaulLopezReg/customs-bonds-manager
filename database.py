import sqlite3
from datetime import datetime

DB_NAME = "fianzas_aduana.db"

def get_connection():
    """Establece conexión con espera por bloqueos (timeout) y optimizaciones."""
    conn = sqlite3.connect(DB_NAME, timeout=20)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;") 
    conn.execute("PRAGMA synchronous = NORMAL;") 
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Tabla Empresas (Con campo Representante Legal)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS empresas (
            rif TEXT PRIMARY KEY CHECK(length(rif) >= 8),
            nombre TEXT NOT NULL,
            telefono TEXT,
            correo TEXT,
            representante_legal TEXT,
            fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Automigración: Si la tabla ya existía sin este campo, lo agrega sin perder registros
    cursor.execute("PRAGMA table_info(empresas)")
    columnas_emp = [info[1] for info in cursor.fetchall()]
    if "representante_legal" not in columnas_emp:
        cursor.execute("ALTER TABLE empresas ADD COLUMN representante_legal TEXT DEFAULT ''")

    # 2. Catálogos
    cursor.execute('CREATE TABLE IF NOT EXISTS tipos_fianza (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE NOT NULL)')
    cursor.execute('CREATE TABLE IF NOT EXISTS estatus_fianza (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT UNIQUE NOT NULL)')
    
    tipos_default = [("Agente de aduana",), ("Consolidador de carga",), ("Traslado",), ("Almacén general de depósito",), ("Mensajería courier",), ("Transportista internacional",), ("Transportista multimodal",)]
    cursor.executemany("INSERT OR IGNORE INTO tipos_fianza (nombre) VALUES (?)", tipos_default)

    estatus_default = [("Vigente",), ("Vencida",), ("Revocada",), ("Suspendida",)]
    cursor.executemany("INSERT OR IGNORE INTO estatus_fianza (nombre) VALUES (?)", estatus_default)

    # 3. Tabla Fianzas 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fianzas (
            numero_fianza TEXT PRIMARY KEY,
            rif_empresa TEXT NOT NULL,
            tipo_fianza TEXT NOT NULL,
            estatus TEXT NOT NULL DEFAULT 'Vigente',
            fecha_emision TEXT NOT NULL CHECK(length(fecha_emision) == 10),
            fecha_vencimiento TEXT NOT NULL CHECK(length(fecha_vencimiento) == 10),
            monto_asegurado REAL DEFAULT 0.0,
            ubicacion TEXT,
            observaciones TEXT,
            fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (rif_empresa) REFERENCES empresas (rif) ON DELETE RESTRICT ON UPDATE CASCADE
        )
    ''')

    cursor.execute("PRAGMA table_info(fianzas)")
    columnas_fia = [info[1] for info in cursor.fetchall()]
    if "ubicacion" not in columnas_fia:
        cursor.execute("ALTER TABLE fianzas ADD COLUMN ubicacion TEXT DEFAULT ''")

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fianzas_vencimiento ON fianzas(fecha_vencimiento)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_fianzas_rif ON fianzas(rif_empresa)")
    
    conn.commit()
    conn.close()

# ==========================================
# MÓDULO DE FIANZAS
# ==========================================
def guardar_fianza(numero_fianza, rif_empresa, tipo_fianza, estatus, fecha_emision, fecha_vencimiento, monto_asegurado=0.0, observaciones="", ubicacion=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO fianzas (numero_fianza, rif_empresa, tipo_fianza, estatus, fecha_emision, fecha_vencimiento, monto_asegurado, observaciones, ubicacion)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(numero_fianza) DO UPDATE SET
            rif_empresa=excluded.rif_empresa,
            tipo_fianza=excluded.tipo_fianza,
            estatus=excluded.estatus,
            fecha_emision=excluded.fecha_emision,
            fecha_vencimiento=excluded.fecha_vencimiento,
            monto_asegurado=excluded.monto_asegurado,
            observaciones=excluded.observaciones,
            ubicacion=excluded.ubicacion
    ''', (
        numero_fianza.strip().upper(), 
        rif_empresa.strip().upper(), 
        tipo_fianza, 
        estatus, 
        fecha_emision.strip(), 
        fecha_vencimiento.strip(), 
        monto_asegurado, 
        observaciones.strip(),
        ubicacion.strip()
    ))
    conn.commit()
    conn.close()

def obtener_fianzas(rif_filtro=""):
    conn = get_connection()
    cursor = conn.cursor()
    if rif_filtro:
        cursor.execute('''
            SELECT f.numero_fianza, f.rif_empresa, e.nombre, f.tipo_fianza, f.estatus, f.fecha_emision, f.fecha_vencimiento, f.monto_asegurado, f.ubicacion, f.observaciones
            FROM fianzas f INNER JOIN empresas e ON f.rif_empresa = e.rif
            WHERE f.rif_empresa LIKE ? ORDER BY f.fecha_vencimiento ASC
        ''', (f'%{rif_filtro}%',))
    else:
        cursor.execute('''
            SELECT f.numero_fianza, f.rif_empresa, e.nombre, f.tipo_fianza, f.estatus, f.fecha_emision, f.fecha_vencimiento, f.monto_asegurado, f.ubicacion, f.observaciones
            FROM fianzas f INNER JOIN empresas e ON f.rif_empresa = e.rif ORDER BY f.fecha_vencimiento ASC
        ''')
    filas = cursor.fetchall()
    conn.close()
    return filas

def eliminar_fianza(numero_fianza):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM fianzas WHERE numero_fianza = ?', (numero_fianza,))
    conn.commit()
    conn.close()

def obtener_alertas_vencimiento():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT f.numero_fianza, f.rif_empresa, e.nombre, f.tipo_fianza, f.fecha_vencimiento, e.telefono
        FROM fianzas f
        INNER JOIN empresas e ON f.rif_empresa = e.rif
        WHERE f.estatus = 'Vigente' AND f.fecha_vencimiento <= date('now', '+30 days')
        ORDER BY f.fecha_vencimiento ASC
    ''')
    filas = cursor.fetchall()
    conn.close()
    return filas

# ==========================================
# MÓDULO DE EMPRESAS Y CATÁLOGOS
# ==========================================
def guardar_empresa(rif, nombre, telefono="", correo="", representante_legal=""):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO empresas (rif, nombre, telefono, correo, representante_legal)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(rif) DO UPDATE SET
            nombre=excluded.nombre,
            telefono=excluded.telefono,
            correo=excluded.correo,
            representante_legal=excluded.representante_legal
    ''', (rif.strip().upper(), nombre.strip(), telefono.strip(), correo.strip(), representante_legal.strip()))
    conn.commit()
    conn.close()

def importar_empresas_masivo(lista_empresas):
    """Importa una lista de tuplas/listas [RIF, Nombre, Telefono, Correo, RepresentanteLegal]."""
    conn = get_connection()
    cursor = conn.cursor()
    procesados = 0
    for fila in lista_empresas:
        if len(fila) >= 2:
            rif = str(fila[0]).strip().upper()
            nombre = str(fila[1]).strip()
            tlf = str(fila[2]).strip() if len(fila) > 2 else ""
            correo = str(fila[3]).strip() if len(fila) > 3 else ""
            rep_legal = str(fila[4]).strip() if len(fila) > 4 else ""

            if len(rif) >= 8 and nombre:
                cursor.execute('''
                    INSERT INTO empresas (rif, nombre, telefono, correo, representante_legal)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(rif) DO UPDATE SET
                        nombre=excluded.nombre,
                        telefono=excluded.telefono,
                        correo=excluded.correo,
                        representante_legal=excluded.representante_legal
                ''', (rif, nombre, tlf, correo, rep_legal))
                procesados += 1
    conn.commit()
    conn.close()
    return procesados

def obtener_empresas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT rif, nombre, telefono, correo, representante_legal FROM empresas ORDER BY nombre ASC')
    filas = cursor.fetchall()
    conn.close()
    return filas

def eliminar_empresa(rif):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM empresas WHERE rif = ?', (rif,))
        conn.commit()
        exito = True
        mensaje = "Empresa eliminada exitosamente."
    except sqlite3.IntegrityError:
        exito = False
        mensaje = "No se puede eliminar la empresa porque tiene fianzas asociadas."
    conn.close()
    return exito, mensaje

def obtener_tipos_fianza():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT nombre FROM tipos_fianza ORDER BY nombre ASC')
    filas = [row[0] for row in cursor.fetchall()]
    conn.close()
    return filas

def obtener_estatus_fianza():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT nombre FROM estatus_fianza ORDER BY id ASC')
    filas = [row[0] for row in cursor.fetchall()]
    conn.close()
    return filas