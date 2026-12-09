#!/usr/bin/env python3
"""
STOP BULLYING DATA - Exportación de indicadores analíticos a JSON.

Este script NO exporta todas las tablas ni todos sus registros.
Ejecuta una consulta SQL distinta en cada motor, combinando varias tablas
y generando tres ficheros JSON con indicadores agregados y útiles:

1. MySQL: incidencias por instituto, categoría y estado.
2. MariaDB: respuestas de encuestas agrupadas por instituto y pregunta.
3. PostgreSQL: acciones preventivas por instituto, tipo de análisis y estado.

Los datos exportados son agregados. No se incluyen nombres, emails,
contraseñas ni códigos de participación de usuarios.

Dependencias:
    pip install mysql-connector-python psycopg2-binary

Ejecución:
    python exportar_analisis_json.py

Los JSON se guardan en la carpeta resultados_json, junto a este script.
"""

from datetime import date, datetime
from decimal import Decimal
import json
from pathlib import Path

import mysql.connector
import psycopg2
from psycopg2.extras import RealDictCursor


# ---------------------------------------------------------------------------
# CONFIGURACIÓN DE CONEXIÓN
# Coincide con los puertos, usuarios y contraseñas de BBDD.yml.
# ---------------------------------------------------------------------------

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3307,
    "database": "stop_bullying_data",
    "user": "root",
    "password": "mi_password_secreto",
    "charset": "utf8mb4",
}

MARIADB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "database": "stop_bullying_data",
    "user": "root",
    "password": "mi_password_secreto",
    "charset": "utf8mb4",
}

POSTGRES_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "dbname": "stop_bullying_data",
    "user": "admin",
    "password": "mi_password_secreto",
}

CARPETA_SALIDA = Path(__file__).resolve().parent / "resultados_json"


# ---------------------------------------------------------------------------
# CONSULTA 1 - MYSQL
# Indicador: distribución de incidencias por centro, categoría y estado.
#
# Une INSTITUTOS + INCIDENCIAS + CATEGORIAS_ACOSO.
# Es útil para detectar qué tipos de situaciones se comunican con más
# frecuencia en cada centro y cuántas siguen pendientes o en seguimiento.
# ---------------------------------------------------------------------------

SQL_MYSQL = """
SELECT
    i.nombre AS instituto,
    i.localidad AS localidad,
    c.nombre_categoria AS categoria_acoso,
    inc.estado AS estado_incidencia,
    inc.nivel_prioridad AS prioridad,
    COUNT(inc.id_incidencia) AS total_incidencias,
    MAX(inc.fecha_comunicacion) AS ultima_comunicacion
FROM INSTITUTOS AS i
INNER JOIN INCIDENCIAS AS inc
    ON inc.id_instituto = i.id_instituto
INNER JOIN CATEGORIAS_ACOSO AS c
    ON c.id_categoria = inc.id_categoria
GROUP BY
    i.id_instituto, i.nombre, i.localidad,
    c.id_categoria, c.nombre_categoria,
    inc.estado, inc.nivel_prioridad
ORDER BY i.nombre, total_incidencias DESC, c.nombre_categoria;
"""


# ---------------------------------------------------------------------------
# CONSULTA 2 - MARIADB
# Indicador: distribución de respuestas de las encuestas.
#
# Une INSTITUTOS + ENCUESTAS + PREGUNTAS + RESPUESTAS.
# Es útil para conocer la percepción del alumnado sobre la convivencia,
# identificar respuestas preocupantes y detectar a quién acudirían para
# pedir ayuda. COUNT(*) cuenta respuestas, no personas identificadas.
# ---------------------------------------------------------------------------

SQL_MARIADB = """
SELECT
    i.nombre AS instituto,
    e.titulo AS encuesta,
    p.texto_pregunta AS pregunta,
    p.tipo_respuesta AS tipo_respuesta,
    r.respuesta AS respuesta,
    COUNT(r.id_respuesta) AS total_respuestas,
    MIN(r.fecha_respuesta) AS primera_respuesta,
    MAX(r.fecha_respuesta) AS ultima_respuesta
FROM INSTITUTOS AS i
INNER JOIN ENCUESTAS AS e
    ON e.id_instituto = i.id_instituto
INNER JOIN PREGUNTAS AS p
    ON p.id_encuesta = e.id_encuesta
INNER JOIN RESPUESTAS AS r
    ON r.id_pregunta = p.id_pregunta
   AND r.id_encuesta = e.id_encuesta
GROUP BY
    i.id_instituto, i.nombre,
    e.id_encuesta, e.titulo,
    p.id_pregunta, p.texto_pregunta, p.tipo_respuesta,
    r.respuesta
ORDER BY i.nombre, e.titulo, p.id_pregunta, total_respuestas DESC;
"""


# ---------------------------------------------------------------------------
# CONSULTA 3 - POSTGRESQL
# Indicador: seguimiento de acciones preventivas por centro y análisis.
#
# Une INSTITUTOS + ANALISIS + ACCIONES_PREVENTIVAS.
# Es útil para comprobar qué medidas se han puesto en marcha, cuáles siguen
# planificadas o en curso y qué centros necesitan revisar su plan preventivo.
# ---------------------------------------------------------------------------

SQL_POSTGRES = """
SELECT
    i.nombre AS instituto,
    i.localidad AS localidad,
    a.tipo_analisis AS tipo_analisis,
    ap.estado AS estado_accion,
    COUNT(ap.id_accion) AS total_acciones,
    MIN(ap.fecha_inicio) AS primera_fecha_inicio,
    MAX(ap.fecha_fin) AS ultima_fecha_fin
FROM INSTITUTOS AS i
INNER JOIN ANALISIS AS a
    ON a.id_instituto = i.id_instituto
INNER JOIN ACCIONES_PREVENTIVAS AS ap
    ON ap.id_analisis = a.id_analisis
   AND ap.id_instituto = i.id_instituto
GROUP BY
    i.id_instituto, i.nombre, i.localidad,
    a.id_analisis, a.tipo_analisis,
    ap.estado
ORDER BY i.nombre, a.tipo_analisis, ap.estado;
"""


def convertir_valor_json(valor):
    """Convierte tipos devueltos por los conectores a tipos JSON válidos."""
    if isinstance(valor, (datetime, date)):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return float(valor)
    return valor


def guardar_json(nombre_archivo, contenido):
    """Guarda el resultado con codificación UTF-8 y caracteres españoles."""
    CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA_SALIDA / nombre_archivo

    with ruta.open("w", encoding="utf-8") as archivo:
        json.dump(
            contenido,
            archivo,
            ensure_ascii=False,
            indent=4,
            default=convertir_valor_json,
        )

    print(f"[OK] JSON generado: {ruta}")


def ejecutar_consulta_mysql(configuracion, consulta):
    conexion = mysql.connector.connect(**configuracion)
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(consulta)
        return cursor.fetchall()
    finally:
        conexion.close()


def ejecutar_consulta_postgres(configuracion, consulta):
    conexion = psycopg2.connect(**configuracion)
    try:
        with conexion.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(consulta)
            return [dict(fila) for fila in cursor.fetchall()]
    finally:
        conexion.close()


def exportar_mysql():
    print("\nConsultando MySQL: indicadores de incidencias...")
    filas = ejecutar_consulta_mysql(MYSQL_CONFIG, SQL_MYSQL)

    documento = {
        "proyecto": "STOP BULLYING DATA",
        "base_datos": "MySQL",
        "indicador": "Incidencias por instituto, categoría y estado",
        "importancia": (
            "Permite identificar las categorías de acoso más comunicadas "
            "en cada instituto, revisar prioridades y localizar incidencias "
            "que continúan pendientes o en seguimiento."
        ),
        "numero_de_grupos": len(filas),
        "datos": filas,
    }
    guardar_json("mysql_incidencias_por_categoria.json", documento)


def exportar_mariadb():
    print("\nConsultando MariaDB: resultados agregados de encuestas...")
    filas = ejecutar_consulta_mysql(MARIADB_CONFIG, SQL_MARIADB)

    documento = {
        "proyecto": "STOP BULLYING DATA",
        "base_datos": "MariaDB",
        "indicador": "Distribución de respuestas de encuestas",
        "importancia": (
            "Permite estudiar la percepción del alumnado sobre la seguridad "
            "y la convivencia, conocer si se observan conductas de acoso y "
            "comprobar qué vías de ayuda conoce el alumnado. Los resultados "
            "se agrupan y no identifican a participantes individuales."
        ),
        "numero_de_grupos": len(filas),
        "datos": filas,
    }
    guardar_json("mariadb_resultados_encuestas.json", documento)


def exportar_postgres():
    print("\nConsultando PostgreSQL: seguimiento de acciones preventivas...")
    filas = ejecutar_consulta_postgres(POSTGRES_CONFIG, SQL_POSTGRES)

    documento = {
        "proyecto": "STOP BULLYING DATA",
        "base_datos": "PostgreSQL",
        "indicador": "Acciones preventivas por instituto, análisis y estado",
        "importancia": (
            "Permite evaluar el grado de ejecución de las medidas preventivas, "
            "distinguir acciones planificadas, en curso o completadas y detectar "
            "centros en los que conviene reforzar el seguimiento."
        ),
        "numero_de_grupos": len(filas),
        "datos": filas,
    }
    guardar_json("postgresql_acciones_preventivas.json", documento)


def main():
    print("=" * 68)
    print("EXPORTACIÓN DE INDICADORES ANALÍTICOS A JSON")
    print("No se exportan todas las tablas ni registros individuales.")
    print("=" * 68)

    tareas = [
        ("MySQL", exportar_mysql),
        ("MariaDB", exportar_mariadb),
        ("PostgreSQL", exportar_postgres),
    ]

    errores = []
    for motor, tarea in tareas:
        try:
            tarea()
        except Exception as error:
            errores.append((motor, str(error)))
            print(f"[ERROR] No se pudo exportar {motor}: {error}")

    print("\nProceso terminado.")
    if errores:
        print("Motores con errores:")
        for motor, mensaje in errores:
            print(f" - {motor}: {mensaje}")
        print(
            "Comprueba que los contenedores están activos, que las tablas "
            "existen y que las bases de datos contienen datos."
        )
    else:
        print(f"Los tres JSON están en: {CARPETA_SALIDA}")


if __name__ == "__main__":
    main()
