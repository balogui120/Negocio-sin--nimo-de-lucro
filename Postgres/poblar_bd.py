# ==============================================================================
# PROVIDERS / COMANDOS DE FAKER UTILIZADOS EN ESTE SCRIPT (12 EN TOTAL):
# 1. fake.company()               -> Provider: company   (Nombres de institutos)
# 2. fake.city()                  -> Provider: address   (Localidad del instituto)
# 3. fake.state()                 -> Provider: address   (Provincia del instituto)
# 4. fake.company_email()         -> Provider: internet  (Email institucional)
# 5. fake.date_between()          -> Provider: date_time (Fechas de registro y cursos)
# 6. fake.unique.bothify()        -> Provider: misc/base (Códigos únicos de usuario)
# 7. fake.user_name()             -> Provider: internet  (Nombre de usuario)
# 8. fake.unique.email()          -> Provider: internet  (Email único de usuario)
# 9. fake.sha256()                -> Provider: misc      (Hash de contraseña y códigos de participación)
# 10. fake.sentence()             -> Provider: lorem     (Títulos de encuestas, preguntas y acciones)
# 11. fake.paragraph()            -> Provider: lorem     (Descripciones, respuestas y resultados)
# 12. fake.date_time_this_year()  -> Provider: date_time (Timestamps de respuestas, incidencias y análisis)
# 13. fake.random_element()       -> Provider: misc      (Selección de estados, prioridades y canales)
# ==============================================================================

import random
from datetime import timedelta
import psycopg2
from faker import Faker

# Inicializamos Faker en español de España
fake = Faker("es_ES")

# Configuración de conexión a tu contenedor PostgreSQL
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "dbname": "stop_bullying_data",
    "user": "admin",
    "password": "mi_password_secreto",
}

def poblar_base_datos():
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        print("Conectado correctamente a PostgreSQL. Insertando datos...")

        # ----------------------------------------------------------------------
        # 1. ROLES (Catálogo fijo necesario para USUARIOS)
        # ----------------------------------------------------------------------
        roles_data = [
            ("Administrador", "Gestión completa del sistema y configuración"),
            ("Orientador", "Responsable de seguimiento de incidencias y análisis"),
            ("Profesor", "Docente tutor de grupo o clase"),
            ("Alumno", "Estudiante participante en encuestas y notificaciones"),
        ]
        ids_roles = {}
        for nombre_rol, desc in roles_data:
            cur.execute(
                """
                INSERT INTO ROLES (nombre_rol, descripcion)
                VALUES (%s, %s)
                ON CONFLICT (nombre_rol) DO UPDATE SET descripcion = EXCLUDED.descripcion
                RETURNING id_rol;
                """,
                (nombre_rol, desc),
            )
            ids_roles[nombre_rol] = cur.fetchone()[0]

        # ----------------------------------------------------------------------
        # 2. CATEGORIAS_ACOSO (Catálogo fijo necesario para INCIDENCIAS)
        # ----------------------------------------------------------------------
        categorias_data = [
            ("Acoso Verbal", "Insultos, motes ofensivos, burlas o amenazas verbales"),
            ("Ciberacoso", "Acoso a través de redes sociales, mensajería o internet"),
            ("Exclusión Social", "Aislamiento deliberado del grupo o rechazo sistemático"),
            ("Acoso Físico", "Empujones, agresiones físicas o daño a pertenencias"),
            ("Intimidación", "Coacciones, chantajes o amenazas silenciosas"),
        ]
        ids_categorias = []
        for nombre_cat, desc in categorias_data:
            cur.execute(
                """
                INSERT INTO CATEGORIAS_ACOSO (nombre_categoria, descripcion)
                VALUES (%s, %s)
                ON CONFLICT (nombre_categoria) DO UPDATE SET descripcion = EXCLUDED.descripcion
                RETURNING id_categoria;
                """,
                (nombre_cat, desc),
            )
            ids_categorias.append(cur.fetchone()[0])

        # ----------------------------------------------------------------------
        # 3. INSTITUTOS (5 centros educativos)
        # ----------------------------------------------------------------------
        ids_institutos = []
        for _ in range(5):
            nombre_inst = f"IES {fake.company()}"[:100]
            localidad = fake.city()[:100]
            provincia = fake.state()[:100]
            email_inst = fake.company_email()[:150]
            fecha_reg = fake.date_between(start_date="-3y", end_date="-1y")

            cur.execute(
                """
                INSERT INTO INSTITUTOS (nombre, localidad, provincia, email_contacto, fecha_registro)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_instituto;
                """,
                (nombre_inst, localidad, provincia, email_inst, fecha_reg),
            )
            ids_institutos.append(cur.fetchone()[0])

        # ----------------------------------------------------------------------
        # 4. CURSOS (2 cursos académicos por instituto = 10 cursos)
        # ----------------------------------------------------------------------
        ids_cursos = []
        periodos = [
            ("2024-2025", "2024-09-15", "2025-06-20"),
            ("2025-2026", "2025-09-15", "2026-06-22"),
        ]
        for id_inst in ids_institutos:
            for nombre_curso, f_ini, f_fin in periodos:
                cur.execute(
                    """
                    INSERT INTO CURSOS (nombre, fecha_inicio, fecha_fin, id_instituto)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_curso;
                    """,
                    (nombre_curso, f_ini, f_fin, id_inst),
                )
                ids_cursos.append(cur.fetchone()[0])

        # ----------------------------------------------------------------------
        # 5. CLASES (3 clases por curso = 30 clases)
        # ----------------------------------------------------------------------
        ids_clases = []
        grupos = [("1º ESO A", "1º ESO"), ("2º ESO B", "2º ESO"), ("3º ESO A", "3º ESO")]
        for id_curso in ids_cursos:
            for nombre_clase, nivel in grupos:
                cur.execute(
                    """
                    INSERT INTO CLASES (nombre_clase, nivel, id_curso)
                    VALUES (%s, %s, %s)
                    RETURNING id_clase;
                    """,
                    (nombre_clase, nivel, id_curso),
                )
                ids_clases.append(cur.fetchone()[0])

        # ----------------------------------------------------------------------
        # 6. USUARIOS (10 responsables/orientadores + 40 alumnos = 50 usuarios)
        # ----------------------------------------------------------------------
        ids_responsables = []
        # Creamos orientadores/profesores (id_clase = NULL)
        for _ in range(10):
            cod_user = fake.unique.bothify(text="PROF-####??").upper()
            username = fake.user_name()[:50]
            email = fake.unique.email()[:150]
            pass_hash = fake.sha256()
            fecha_reg = fake.date_between(start_date="-2y", end_date="today")
            rol_id = fake.random_element(elements=(ids_roles["Orientador"], ids_roles["Profesor"]))

            cur.execute(
                """
                INSERT INTO USUARIOS (codigo_usuario, nombre_usuario, email, contrasena_hash, fecha_registro, id_rol, id_clase)
                VALUES (%s, %s, %s, %s, %s, %s, NULL)
                RETURNING id_usuario;
                """,
                (cod_user, username, email, pass_hash, fecha_reg, rol_id),
            )
            ids_responsables.append(cur.fetchone()[0])

        # Creamos alumnos asignados a una clase
        for _ in range(40):
            cod_user = fake.unique.bothify(text="ALU-######").upper()
            username = fake.user_name()[:50]
            email = fake.unique.email()[:150]
            pass_hash = fake.sha256()
            fecha_reg = fake.date_between(start_date="-1y", end_date="today")
            clase_id = fake.random_element(elements=ids_clases)

            cur.execute(
                """
                INSERT INTO USUARIOS (codigo_usuario, nombre_usuario, email, contrasena_hash, fecha_registro, id_rol, id_clase)
                VALUES (%s, %s, %s, %s, %s, %s, %s);
                """,
                (cod_user, username, email, pass_hash, fecha_reg, ids_roles["Alumno"], clase_id),
            )

        # ----------------------------------------------------------------------
        # 7. ENCUESTAS (2 encuestas por instituto = 10 encuestas)
        # ----------------------------------------------------------------------
        ids_encuestas = []
        estados_encuesta = ("Borrador", "Activa", "Finalizada")
        for id_inst in ids_institutos:
            for _ in range(2):
                titulo = f"Encuesta Convivencia: {fake.sentence(nb_words=5)}"[:150]
                desc = fake.paragraph(nb_sentences=2)
                f_inicio = fake.date_between(start_date="-6m", end_date="today")
                f_fin = f_inicio + timedelta(days=30)
                estado = fake.random_element(elements=estados_encuesta)

                cur.execute(
                    """
                    INSERT INTO ENCUESTAS (titulo, descripcion, fecha_inicio, fecha_fin, estado, id_instituto)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id_encuesta;
                    """,
                    (titulo, desc, f_inicio, f_fin, estado, id_inst),
                )
                ids_encuestas.append(cur.fetchone()[0])

        # ----------------------------------------------------------------------
        # 8. PREGUNTAS (4 preguntas por encuesta = 40 preguntas)
        # ----------------------------------------------------------------------
        pares_pregunta_encuesta = []  # Guardamos (id_pregunta, id_encuesta) para la FK compuesta
        tipos_respuesta = ("Escala 1-5", "Texto libre", "Si/No", "Opción múltiple")
        for id_enc in ids_encuestas:
            for _ in range(4):
                texto_preg = fake.sentence(nb_words=10).replace(".", "?")
                tipo_resp = fake.random_element(elements=tipos_respuesta)

                cur.execute(
                    """
                    INSERT INTO PREGUNTAS (texto_pregunta, tipo_respuesta, id_encuesta)
                    VALUES (%s, %s, %s)
                    RETURNING id_pregunta;
                    """,
                    (texto_preg, tipo_resp, id_enc),
                )
                id_preg = cur.fetchone()[0]
                pares_pregunta_encuesta.append((id_preg, id_enc))

        # ----------------------------------------------------------------------
        # 9. RESPUESTAS (3 respuestas por cada pregunta = 120 respuestas)
        # ----------------------------------------------------------------------
        for id_preg, id_enc in pares_pregunta_encuesta:
            for _ in range(3):
                respuesta_txt = fake.paragraph(nb_sentences=1)
                fecha_resp = fake.date_time_this_year()
                cod_part = fake.sha256()

                cur.execute(
                    """
                    INSERT INTO RESPUESTAS (respuesta, fecha_respuesta, codigo_participacion, id_pregunta, id_encuesta)
                    VALUES (%s, %s, %s, %s, %s);
                    """,
                    (respuesta_txt, fecha_resp, cod_part, id_preg, id_enc),
                )

        # ----------------------------------------------------------------------
        # 10. INCIDENCIAS (25 incidencias repartidas entre institutos y categorías)
        # ----------------------------------------------------------------------
        estados_incidencia = ("Pendiente", "En investigación", "Resuelta", "Cerrada")
        prioridades = ("Baja", "Media", "Alta", "Crítica")
        canales = ("Buzón anónimo", "Formulario web", "Tutoría", "App móvil")

        for _ in range(25):
            fecha_com = fake.date_time_this_year()
            desc = fake.paragraph(nb_sentences=3)
            estado = fake.random_element(elements=estados_incidencia)
            prioridad = fake.random_element(elements=prioridades)
            canal = fake.random_element(elements=canales)
            id_inst = fake.random_element(elements=ids_institutos)
            id_cat = fake.random_element(elements=ids_categorias)
            id_resp = fake.random_element(elements=ids_responsables)

            cur.execute(
                """
                INSERT INTO INCIDENCIAS (
                    fecha_comunicacion, descripcion, estado, nivel_prioridad,
                    canal_comunicacion, id_instituto, id_categoria, id_responsable
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """,
                (fecha_com, desc, estado, prioridad, canal, id_inst, id_cat, id_resp),
            )

        # ----------------------------------------------------------------------
        # 11. ANALISIS (2 análisis por instituto = 10 análisis)
        # ----------------------------------------------------------------------
        registros_analisis = []  # Guardamos (id_analisis, id_instituto) para mantener coherencia
        tipos_analisis = ("Clima escolar", "Riesgo ciberacoso", "Sociograma", "Trimestral")
        periodos_analizados = ("1er Trimestre 2025", "2do Trimestre 2025", "Curso 2025-2026")

        for id_inst in ids_institutos:
            for _ in range(2):
                tipo = fake.random_element(elements=tipos_analisis)
                desc = fake.paragraph(nb_sentences=2)
                resultado = fake.paragraph(nb_sentences=3)
                fecha_an = fake.date_time_this_year()
                periodo = fake.random_element(elements=periodos_analizados)

                cur.execute(
                    """
                    INSERT INTO ANALISIS (tipo_analisis, descripcion, resultado, fecha_analisis, periodo_analizado, id_instituto)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id_analisis;
                    """,
                    (tipo, desc, resultado, fecha_an, periodo, id_inst),
                )
                id_an = cur.fetchone()[0]
                registros_analisis.append((id_an, id_inst))

        # ----------------------------------------------------------------------
        # 12. ACCIONES_PREVENTIVAS (2 acciones por cada análisis = 20 acciones)
        # ----------------------------------------------------------------------
        estados_accion = ("Planificada", "En curso", "Completada", "Evaluada")
        for id_an, id_inst in registros_analisis:
            for _ in range(2):
                nombre_acc = f"Taller: {fake.sentence(nb_words=4)}"[:150]
                desc = fake.paragraph(nb_sentences=2)
                f_ini = fake.date_between(start_date="-3m", end_date="+1m")
                f_fin = f_ini + timedelta(days=15)
                estado = fake.random_element(elements=estados_accion)
                resultado = fake.paragraph(nb_sentences=2) if estado in ("Completada", "Evaluada") else None

                cur.execute(
                    """
                    INSERT INTO ACCIONES_PREVENTIVAS (
                        nombre_accion, descripcion, fecha_inicio, fecha_fin,
                        estado, resultado, id_analisis, id_instituto
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                    """,
                    (nombre_acc, desc, f_ini, f_fin, estado, resultado, id_an, id_inst),
                )

        conn.commit()
        print("¡Todas las tablas se han poblado con éxito!")

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error al poblar la base de datos: {e}")
    finally:
        if conn:
            cur.close()
            conn.close()

if __name__ == "__main__":
    poblar_base_datos()
