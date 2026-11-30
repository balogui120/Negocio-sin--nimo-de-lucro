#!/usr/bin/env python3
"""
Crea las 12 tablas del proyecto STOP_BULLYING_DATA en:
- MySQL 8.4
- MariaDB 11
- PostgreSQL 17

Las bases de datos (stop_bullying_data) ya las crea docker-compose.yml.
Este script crea únicamente las tablas y sus claves/relaciones.

Instalación de dependencias:
    python3 -m pip install mysql-connector-python psycopg2-binary

Ejecución:
    python3 crear_bbdd.py

Si cambias las credenciales o los puertos de docker-compose.yml, modifica
la sección CONFIGURACIÓN de este archivo.
"""

# ---------------------------------------------------------------------
# CONFIGURACIÓN: coincide con el BBDD.yml facilitado
# ---------------------------------------------------------------------

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3307,
    "user": "root",
    "password": "mi_password_secreto",
    "database": "stop_bullying_data",
}

MARIADB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "mi_password_secreto",
    "database": "stop_bullying_data",
}

POSTGRES_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "user": "admin",
    "password": "mi_password_secreto",
    "dbname": "stop_bullying_data",
}


# ---------------------------------------------------------------------
# SQL PARA MYSQL 8.4 Y MARIADB 11
# Los dos motores utilizan aquí la misma sintaxis.
# ---------------------------------------------------------------------

SQL_MYSQL_MARIADB = [
    """
    CREATE TABLE IF NOT EXISTS INSTITUTOS (
        id_instituto INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        localidad VARCHAR(100),
        provincia VARCHAR(100),
        email_contacto VARCHAR(150),
        fecha_registro DATE NOT NULL
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS CURSOS (
        id_curso INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(20) NOT NULL,
        fecha_inicio DATE NOT NULL,
        fecha_fin DATE NOT NULL,
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS CLASES (
        id_clase INT AUTO_INCREMENT PRIMARY KEY,
        nombre_clase VARCHAR(20) NOT NULL,
        nivel VARCHAR(30) NOT NULL,
        id_curso INT NOT NULL,
        FOREIGN KEY (id_curso)
            REFERENCES CURSOS(id_curso)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS ROLES (
        id_rol INT AUTO_INCREMENT PRIMARY KEY,
        nombre_rol VARCHAR(50) NOT NULL UNIQUE,
        descripcion VARCHAR(255)
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS USUARIOS (
        id_usuario INT AUTO_INCREMENT PRIMARY KEY,
        codigo_usuario VARCHAR(50) NOT NULL UNIQUE,
        nombre_usuario VARCHAR(50) NOT NULL,
        email VARCHAR(150) UNIQUE,
        contrasena_hash VARCHAR(255) NOT NULL,
        fecha_registro DATE NOT NULL,
        id_rol INT NOT NULL,
        id_clase INT,
        FOREIGN KEY (id_rol)
            REFERENCES ROLES(id_rol)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_clase)
            REFERENCES CLASES(id_clase)
            ON DELETE SET NULL
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS ENCUESTAS (
        id_encuesta INT AUTO_INCREMENT PRIMARY KEY,
        titulo VARCHAR(150) NOT NULL,
        descripcion TEXT,
        fecha_inicio DATE NOT NULL,
        fecha_fin DATE NOT NULL,
        estado VARCHAR(20) NOT NULL DEFAULT 'Borrador',
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS PREGUNTAS (
        id_pregunta INT AUTO_INCREMENT PRIMARY KEY,
        texto_pregunta TEXT NOT NULL,
        tipo_respuesta VARCHAR(30) NOT NULL,
        id_encuesta INT NOT NULL,
        CONSTRAINT uq_pregunta_encuesta UNIQUE (id_pregunta, id_encuesta),
        FOREIGN KEY (id_encuesta)
            REFERENCES ENCUESTAS(id_encuesta)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS RESPUESTAS (
        id_respuesta INT AUTO_INCREMENT PRIMARY KEY,
        respuesta TEXT NOT NULL,
        fecha_respuesta DATETIME NOT NULL,
        codigo_participacion VARCHAR(64) NOT NULL,
        id_pregunta INT NOT NULL,
        id_encuesta INT NOT NULL,
        CONSTRAINT fk_respuesta_pregunta_encuesta
            FOREIGN KEY (id_pregunta, id_encuesta)
            REFERENCES PREGUNTAS(id_pregunta, id_encuesta)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS CATEGORIAS_ACOSO (
        id_categoria INT AUTO_INCREMENT PRIMARY KEY,
        nombre_categoria VARCHAR(50) NOT NULL UNIQUE,
        descripcion TEXT
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS INCIDENCIAS (
        id_incidencia INT AUTO_INCREMENT PRIMARY KEY,
        fecha_comunicacion DATETIME NOT NULL,
        descripcion TEXT NOT NULL,
        estado VARCHAR(30) NOT NULL DEFAULT 'Pendiente',
        nivel_prioridad VARCHAR(20),
        canal_comunicacion VARCHAR(30),
        id_instituto INT NOT NULL,
        id_categoria INT NOT NULL,
        id_responsable INT,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_categoria)
            REFERENCES CATEGORIAS_ACOSO(id_categoria)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_responsable)
            REFERENCES USUARIOS(id_usuario)
            ON DELETE SET NULL
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS ANALISIS (
        id_analisis INT AUTO_INCREMENT PRIMARY KEY,
        tipo_analisis VARCHAR(30) NOT NULL,
        descripcion TEXT,
        resultado TEXT,
        fecha_analisis DATETIME NOT NULL,
        periodo_analizado VARCHAR(50),
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
    """
    CREATE TABLE IF NOT EXISTS ACCIONES_PREVENTIVAS (
        id_accion INT AUTO_INCREMENT PRIMARY KEY,
        nombre_accion VARCHAR(150) NOT NULL,
        descripcion TEXT,
        fecha_inicio DATE,
        fecha_fin DATE,
        estado VARCHAR(30) NOT NULL DEFAULT 'Planificada',
        resultado TEXT,
        id_analisis INT NOT NULL,
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_analisis)
            REFERENCES ANALISIS(id_analisis)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE RESTRICT
            ON UPDATE CASCADE
    ) ENGINE=InnoDB
    """,
]


# ---------------------------------------------------------------------
# SQL PARA POSTGRESQL 17
# ---------------------------------------------------------------------

SQL_POSTGRES = [
    """
    CREATE TABLE IF NOT EXISTS INSTITUTOS (
        id_instituto SERIAL PRIMARY KEY,
        nombre VARCHAR(100) NOT NULL,
        localidad VARCHAR(100),
        provincia VARCHAR(100),
        email_contacto VARCHAR(150),
        fecha_registro DATE NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS CURSOS (
        id_curso SERIAL PRIMARY KEY,
        nombre VARCHAR(20) NOT NULL,
        fecha_inicio DATE NOT NULL,
        fecha_fin DATE NOT NULL,
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS CLASES (
        id_clase SERIAL PRIMARY KEY,
        nombre_clase VARCHAR(20) NOT NULL,
        nivel VARCHAR(30) NOT NULL,
        id_curso INT NOT NULL,
        FOREIGN KEY (id_curso)
            REFERENCES CURSOS(id_curso)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ROLES (
        id_rol SERIAL PRIMARY KEY,
        nombre_rol VARCHAR(50) NOT NULL UNIQUE,
        descripcion VARCHAR(255)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS USUARIOS (
        id_usuario SERIAL PRIMARY KEY,
        codigo_usuario VARCHAR(50) NOT NULL UNIQUE,
        nombre_usuario VARCHAR(50) NOT NULL,
        email VARCHAR(150) UNIQUE,
        contrasena_hash VARCHAR(255) NOT NULL,
        fecha_registro DATE NOT NULL,
        id_rol INT NOT NULL,
        id_clase INT,
        FOREIGN KEY (id_rol)
            REFERENCES ROLES(id_rol)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_clase)
            REFERENCES CLASES(id_clase)
            ON DELETE SET NULL
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ENCUESTAS (
        id_encuesta SERIAL PRIMARY KEY,
        titulo VARCHAR(150) NOT NULL,
        descripcion TEXT,
        fecha_inicio DATE NOT NULL,
        fecha_fin DATE NOT NULL,
        estado VARCHAR(20) NOT NULL DEFAULT 'Borrador',
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS PREGUNTAS (
        id_pregunta SERIAL PRIMARY KEY,
        texto_pregunta TEXT NOT NULL,
        tipo_respuesta VARCHAR(30) NOT NULL,
        id_encuesta INT NOT NULL,
        CONSTRAINT uq_pregunta_encuesta UNIQUE (id_pregunta, id_encuesta),
        FOREIGN KEY (id_encuesta)
            REFERENCES ENCUESTAS(id_encuesta)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS RESPUESTAS (
        id_respuesta SERIAL PRIMARY KEY,
        respuesta TEXT NOT NULL,
        fecha_respuesta TIMESTAMP NOT NULL,
        codigo_participacion VARCHAR(64) NOT NULL,
        id_pregunta INT NOT NULL,
        id_encuesta INT NOT NULL,
        CONSTRAINT fk_respuesta_pregunta_encuesta
            FOREIGN KEY (id_pregunta, id_encuesta)
            REFERENCES PREGUNTAS(id_pregunta, id_encuesta)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS CATEGORIAS_ACOSO (
        id_categoria SERIAL PRIMARY KEY,
        nombre_categoria VARCHAR(50) NOT NULL UNIQUE,
        descripcion TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS INCIDENCIAS (
        id_incidencia SERIAL PRIMARY KEY,
        fecha_comunicacion TIMESTAMP NOT NULL,
        descripcion TEXT NOT NULL,
        estado VARCHAR(30) NOT NULL DEFAULT 'Pendiente',
        nivel_prioridad VARCHAR(20),
        canal_comunicacion VARCHAR(30),
        id_instituto INT NOT NULL,
        id_categoria INT NOT NULL,
        id_responsable INT,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_categoria)
            REFERENCES CATEGORIAS_ACOSO(id_categoria)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_responsable)
            REFERENCES USUARIOS(id_usuario)
            ON DELETE SET NULL
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ANALISIS (
        id_analisis SERIAL PRIMARY KEY,
        tipo_analisis VARCHAR(30) NOT NULL,
        descripcion TEXT,
        resultado TEXT,
        fecha_analisis TIMESTAMP NOT NULL,
        periodo_analizado VARCHAR(50),
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE CASCADE
            ON UPDATE CASCADE
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ACCIONES_PREVENTIVAS (
        id_accion SERIAL PRIMARY KEY,
        nombre_accion VARCHAR(150) NOT NULL,
        descripcion TEXT,
        fecha_inicio DATE,
        fecha_fin DATE,
        estado VARCHAR(30) NOT NULL DEFAULT 'Planificada',
        resultado TEXT,
        id_analisis INT NOT NULL,
        id_instituto INT NOT NULL,
        FOREIGN KEY (id_analisis)
            REFERENCES ANALISIS(id_analisis)
            ON DELETE RESTRICT
            ON UPDATE CASCADE,
        FOREIGN KEY (id_instituto)
            REFERENCES INSTITUTOS(id_instituto)
            ON DELETE RESTRICT
            ON UPDATE CASCADE
    )
    """,
]


def crear_en_mysql_o_mariadb(nombre_motor, configuracion):
    """Ejecuta las sentencias compatibles con MySQL/MariaDB."""
    try:
        import mysql.connector
    except ImportError:
        print(
            f"[ERROR] Falta el conector de {nombre_motor}. "
            "Instálalo con: python3 -m pip install mysql-connector-python"
        )
        return False

    conexion = None
    try:
        conexion = mysql.connector.connect(**configuracion)
        cursor = conexion.cursor()

        for sentencia in SQL_MYSQL_MARIADB:
            cursor.execute(sentencia)

        conexion.commit()
        cursor.close()
        print(f"[OK] {nombre_motor}: 12 tablas creadas o ya existentes.")
        return True

    except Exception as error:
        if conexion is not None:
            conexion.rollback()
        print(f"[ERROR] {nombre_motor}: {error}")
        return False

    finally:
        if conexion is not None and conexion.is_connected():
            conexion.close()


def crear_en_postgres():
    """Ejecuta las sentencias específicas de PostgreSQL."""
    try:
        import psycopg2
    except ImportError:
        print(
            "[ERROR] Falta el conector de PostgreSQL. "
            "Instálalo con: python3 -m pip install psycopg2-binary"
        )
        return False

    conexion = None
    try:
        conexion = psycopg2.connect(**POSTGRES_CONFIG)
        cursor = conexion.cursor()

        for sentencia in SQL_POSTGRES:
            cursor.execute(sentencia)

        conexion.commit()
        cursor.close()
        print("[OK] PostgreSQL: 12 tablas creadas o ya existentes.")
        return True

    except Exception as error:
        if conexion is not None:
            conexion.rollback()
        print(f"[ERROR] PostgreSQL: {error}")
        return False

    finally:
        if conexion is not None:
            conexion.close()


def main():
    print("=" * 62)
    print(" CREACIÓN DE TABLAS - STOP BULLYING DATA")
    print("=" * 62)
    print("Las bases de datos deben existir previamente.")
    print("Comprueba que los tres contenedores estén levantados.\n")

    resultados = {
        "MySQL": crear_en_mysql_o_mariadb("MySQL", MYSQL_CONFIG),
        "MariaDB": crear_en_mysql_o_mariadb("MariaDB", MARIADB_CONFIG),
        "PostgreSQL": crear_en_postgres(),
    }

    print("\n" + "=" * 62)
    print(" RESUMEN")
    print("=" * 62)
    for motor, correcto in resultados.items():
        print(f"{motor}: {'CORRECTO' if correcto else 'ERROR'}")

    if all(resultados.values()):
        print("\nLas 12 tablas están creadas en los tres motores.")
    else:
        print(
            "\nNo se pudo completar la operación en uno o varios motores. "
            "Revisa los errores anteriores y la configuración."
        )


if __name__ == "__main__":
    main()
