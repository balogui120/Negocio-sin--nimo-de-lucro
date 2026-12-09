"""
Script unificado para la población de datos ficticios y coherentes en
STOP_BULLYING_DATA para MariaDB, MySQL 8.4 y PostgreSQL 17.

==============================================================================
# PROVIDERS / MÉTODOS DE FAKER UTILIZADOS EN ESTE SCRIPT (11 EN TOTAL):
# 1. fake.user_name()               -> Provider: internet  (Nombres de usuario)
# 2. fake.unique.email()            -> Provider: internet  (Correos electrónicos ficticios)
# 3. fake.sha256()                  -> Provider: misc      (Hashes ficticios de contraseñas)
# 4. fake.uuid4()                   -> Provider: misc      (Códigos únicos de participación)
# 5. fake.unique.bothify()          -> Provider: base      (Códigos de profesionales y alumnos)
# 6. fake.date_between_dates()      -> Provider: date_time (Fechas de registro y planificación)
# 7. fake.date_time_between_dates() -> Provider: date_time (Fechas y horas de respuestas/incidencias)
# 8. fake.boolean()                 -> Provider: misc      (Respuestas aleatorias Sí/No)
# 9. fake.random_int()              -> Provider: base      (Puntuaciones numéricas de encuestas)
# 10. fake.random_element()         -> Provider: base      (Selección de un elemento de catálogos)
# 11. fake.random_elements()        -> Provider: base      (Selección de múltiples acciones sin repetir)
==============================================================================
"""

import argparse
from datetime import date, datetime, time, timedelta
import random
import mysql.connector
import psycopg2
from faker import Faker


# ---------------------------------------------------------------------------
# CONFIGURACIÓN DE BASES DE DATOS
# ---------------------------------------------------------------------------

DATABASES = {
    "mariadb": {
        "motor": "mysql",
        "nombre_mostrar": "MariaDB",
        "config": {
            "host": "127.0.0.1",
            "port": 3306,
            "database": "stop_bullying_data",
            "user": "root",
            "password": "mi_password_secreto",
            "charset": "utf8mb4",
        },
    },
    "mysql": {
        "motor": "mysql",
        "nombre_mostrar": "MySQL 8.4",
        "config": {
            "host": "127.0.0.1",
            "port": 3307,
            "database": "stop_bullying_data",
            "user": "root",
            "password": "mi_password_secreto",
            "charset": "utf8mb4",
        },
    },
    "postgres": {
        "motor": "postgres",
        "nombre_mostrar": "PostgreSQL 17",
        "config": {
            "host": "127.0.0.1",
            "port": 5433,
            "dbname": "stop_bullying_data",
            "user": "admin",
            "password": "mi_password_secreto",
        },
    },
}


# ---------------------------------------------------------------------------
# CATÁLOGOS TEMÁTICOS COMPARTIDOS
# ---------------------------------------------------------------------------

INSTITUTOS = [
    ("IES Sierra de la Vega", "Sevilla", "Sevilla"),
    ("IES Almenara", "Dos Hermanas", "Sevilla"),
    ("IES Mar Mediterráneo", "Málaga", "Málaga"),
    ("IES Guadalquivir", "Córdoba", "Córdoba"),
    ("IES Los Olivos", "Granada", "Granada"),
]

ROLES = [
    ("Administrador", "Gestión completa del sistema y configuración."),
    ("Orientador", "Seguimiento de comunicaciones y acciones de convivencia."),
    ("Profesor", "Docente y colaborador en la prevención del acoso."),
    ("Alumno", "Estudiante participante en las encuestas."),
]

CATEGORIAS = [
    ("Acoso Verbal", "Insultos, burlas, motes ofensivos o amenazas verbales."),
    ("Ciberacoso", "Conductas de hostigamiento realizadas mediante medios digitales."),
    ("Exclusión Social", "Aislamiento intencionado o rechazo repetido dentro del grupo."),
    ("Acoso Físico", "Empujones, golpes o daños intencionados a pertenencias."),
    ("Intimidación", "Amenazas, coacciones o comportamientos destinados a generar miedo."),
]

GRUPOS = [
    ("1º ESO A", "1º ESO"),
    ("2º ESO A", "2º ESO"),
    ("3º ESO A", "3º ESO"),
]

PREGUNTAS_MODELO = [
    {
        "texto": "¿Te sientes seguro o segura durante los recreos?",
        "tipo": "Escala 1-5",
        "respuestas": ["1", "2", "3", "4", "5"],
    },
    {
        "texto": "¿Has observado burlas, insultos o amenazas repetidas hacia algún compañero?",
        "tipo": "Si/No",
        "respuestas": ["Sí", "No"],
    },
    {
        "texto": "¿A quién acudirías si sufrieras o presenciaras una situación de acoso?",
        "tipo": "Opción múltiple",
        "respuestas": [
            "A un tutor o tutora",
            "Al departamento de orientación",
            "A un familiar",
            "A un compañero de confianza",
            "No sabría a quién acudir",
        ],
    },
    {
        "texto": "¿Qué medida ayudaría a mejorar la convivencia en tu clase?",
        "tipo": "Texto libre",
        "respuestas": [
            "Realizar más actividades para integrar a todo el grupo.",
            "Hablar en tutoría sobre el respeto y la convivencia.",
            "Disponer de un canal confidencial para pedir ayuda.",
            "Actuar antes cuando se producen burlas o insultos.",
            "Fomentar que el alumnado apoye a quien se queda aislado.",
        ],
    },
]

INCIDENCIAS_MODELO = {
    "Acoso Verbal": [
        "Se comunica que un alumno recibe burlas y motes ofensivos de forma reiterada en los cambios de clase.",
        "Se solicita revisar comentarios humillantes que, según la comunicación, se repiten durante el recreo.",
        "Una comunicación informa de insultos frecuentes dirigidos al mismo compañero dentro del aula.",
    ],
    "Ciberacoso": [
        "Se comunica la difusión de mensajes ofensivos sobre un estudiante en un grupo de mensajería.",
        "Se solicita revisar la posible circulación de una imagen sin consentimiento acompañada de comentarios humillantes.",
        "Se informa de mensajes insistentes y desagradables recibidos por un alumno a través de una plataforma digital.",
    ],
    "Exclusión Social": [
        "Se comunica que un estudiante queda apartado repetidamente de los trabajos y actividades de grupo.",
        "Se solicita revisar una posible situación de aislamiento durante los recreos.",
        "Una comunicación indica que varios compañeros evitan deliberadamente incluir a un alumno en las actividades.",
    ],
    "Acoso Físico": [
        "Se informa de empujones repetidos en los pasillos y se solicita que el centro revise la situación.",
        "Se comunica que las pertenencias de un estudiante han sido dañadas en varias ocasiones.",
        "Se solicita investigar varios incidentes de contacto físico no deseado durante el recreo.",
    ],
    "Intimidación": [
        "Se comunica que un estudiante recibe amenazas para que no cuente determinados hechos al profesorado.",
        "Se informa de presiones reiteradas a un alumno para que entregue objetos o dinero.",
        "Se solicita revisar comportamientos intimidatorios que están generando temor en un estudiante.",
    ],
}

ANALISIS_MODELO = {
    "Clima escolar": (
        "Encuesta de convivencia",
        "Los resultados muestran que la mayoría del alumnado valora positivamente el ambiente del centro, "
        "aunque aparecen respuestas que señalan dificultades de integración en algunos grupos.",
    ),
    "Riesgo ciberacoso": (
        "Revisión de convivencia digital",
        "Se han recibido comunicaciones relacionadas con mensajes ofensivos y uso inadecuado de grupos "
        "digitales. Se recomienda reforzar la educación sobre privacidad y comunicación respetuosa.",
    ),
    "Sociograma": (
        "Análisis de integración del grupo",
        "Las respuestas reflejan que parte del alumnado tiene dificultades para participar en actividades "
        "colectivas. Conviene promover dinámicas cooperativas y observar su evolución.",
    ),
    "Trimestral": (
        "Informe trimestral de convivencia",
        "Durante el periodo analizado se han registrado comunicaciones de distinta naturaleza. "
        "Los datos deben interpretarse junto con la valoración del equipo de orientación y tutoría.",
    ),
}

ACCIONES_POR_ANALISIS = {
    "Clima escolar": [
        "Encuesta de seguimiento del clima escolar",
        "Jornada de convivencia y respeto",
        "Sesión de tutoría sobre comunicación positiva",
    ],
    "Riesgo ciberacoso": [
        "Taller de prevención del ciberacoso",
        "Campaña sobre privacidad y uso responsable de redes",
        "Charla sobre comunicación respetuosa en internet",
    ],
    "Sociograma": [
        "Dinámicas cooperativas para integrar al grupo",
        "Programa de alumnado acompañante",
        "Actividad para prevenir la exclusión social",
    ],
    "Trimestral": [
        "Reunión de seguimiento del plan de convivencia",
        "Taller de resolución pacífica de conflictos",
        "Campaña de sensibilización contra el acoso escolar",
    ],
}

DESCRIPCIONES_ACCION = {
    "Encuesta de seguimiento del clima escolar":
        "Recoger la percepción del alumnado para comprobar la evolución de la convivencia.",
    "Jornada de convivencia y respeto":
        "Organizar actividades participativas para reforzar el respeto y la colaboración entre estudiantes.",
    "Sesión de tutoría sobre comunicación positiva":
        "Trabajar la escucha activa, la empatía y la comunicación respetuosa en el aula.",
    "Taller de prevención del ciberacoso":
        "Explicar cómo reconocer, prevenir y comunicar situaciones de acoso en entornos digitales.",
    "Campaña sobre privacidad y uso responsable de redes":
        "Sensibilizar sobre la protección de datos, la difusión de imágenes y el respeto en redes sociales.",
    "Charla sobre comunicación respetuosa en internet":
        "Promover pautas para participar de forma segura y respetuosa en grupos y plataformas digitales.",
    "Dinámicas cooperativas para integrar al grupo":
        "Realizar actividades en equipos rotatorios para favorecer la participación de todo el alumnado.",
    "Programa de alumnado acompañante":
        "Facilitar apoyo entre iguales con supervisión del profesorado y del departamento de orientación.",
    "Actividad para prevenir la exclusión social":
        "Identificar barreras de participación y fomentar que nadie quede apartado de las actividades.",
    "Reunión de seguimiento del plan de convivencia":
        "Revisar los indicadores agregados y acordar medidas de mejora con el equipo responsable.",
    "Taller de resolución pacífica de conflictos":
        "Practicar estrategias de diálogo, mediación y búsqueda de soluciones no violentas.",
    "Campaña de sensibilización contra el acoso escolar":
        "Difundir mensajes preventivos y explicar cómo pedir ayuda ante una posible situación de acoso.",
}


# ---------------------------------------------------------------------------
# CAPA DE ABSTRACCIÓN PARA MOTORES SQL (MySQL/MariaDB vs PostgreSQL)
# ---------------------------------------------------------------------------

class AdaptadorDB:
    """Unifica las operaciones de inserción y recuperación de IDs entre motores."""

    CLAVES_PRIMARIAS = {
        "INSTITUTOS": "id_instituto",
        "CURSOS": "id_curso",
        "CLASES": "id_clase",
        "USUARIOS": "id_usuario",
        "ENCUESTAS": "id_encuesta",
        "PREGUNTAS": "id_pregunta",
        "ANALISIS": "id_analisis",
    }

    def __init__(self, motor, config):
        self.motor = motor
        self.config = config
        self.conn = None
        self.cur = None

    def conectar(self):
        if self.motor == "mysql":
            self.conn = mysql.connector.connect(**self.config)
        elif self.motor == "postgres":
            self.conn = psycopg2.connect(**self.config)
        else:
            raise ValueError(f"Motor no soportado: {self.motor}")
        self.cur = self.conn.cursor()

    def upsert_catalogo(self, tabla, col_clave, col_id, nombre, descripcion):
        if self.motor == "mysql":
            self.cur.execute(
                f"""
                INSERT INTO {tabla} ({col_clave}, descripcion)
                VALUES (%s, %s)
                ON DUPLICATE KEY UPDATE
                    descripcion = VALUES(descripcion),
                    {col_id} = LAST_INSERT_ID({col_id})
                """,
                (nombre, descripcion),
            )
            return self.cur.lastrowid
        else:
            self.cur.execute(
                f"""
                INSERT INTO {tabla} ({col_clave}, descripcion)
                VALUES (%s, %s)
                ON CONFLICT ({col_clave}) DO UPDATE
                    SET descripcion = EXCLUDED.descripcion
                RETURNING {col_id}
                """,
                (nombre, descripcion),
            )
            return self.cur.fetchone()[0]

    def insertar_y_obtener_id(self, tabla, columnas, valores):
        marcadores = ", ".join(["%s"] * len(valores))
        if self.motor == "mysql":
            self.cur.execute(
                f"INSERT INTO {tabla} ({columnas}) VALUES ({marcadores})",
                valores,
            )
            return self.cur.lastrowid
        else:
            pk = self.CLAVES_PRIMARIAS[tabla]
            self.cur.execute(
                f"INSERT INTO {tabla} ({columnas}) VALUES ({marcadores}) RETURNING {pk}",
                valores,
            )
            return self.cur.fetchone()[0]

    def ejecutar(self, sql, valores):
        self.cur.execute(sql, valores)

    def commit(self):
        if self.conn:
            self.conn.commit()

    def rollback(self):
        if self.conn:
            self.conn.rollback()

    def cerrar(self):
        if self.cur:
            self.cur.close()
        if self.conn:
            if self.motor == "mysql" and self.conn.is_connected():
                self.conn.close()
            elif self.motor == "postgres" and not self.conn.closed:
                self.conn.close()


# ---------------------------------------------------------------------------
# LÓGICA PRINCIPAL DE POBLACIÓN
# ---------------------------------------------------------------------------

def fecha_aleatoria(fake, inicio, fin):
    return fake.date_between_dates(date_start=inicio, date_end=fin)


def fecha_hora_aleatoria(fake, inicio, fin):
    inicio_dt = datetime.combine(inicio, time.min)
    fin_dt = datetime.combine(fin, time.max)
    return fake.date_time_between_dates(datetime_start=inicio_dt, datetime_end=fin_dt)


def poblar_base_datos(clave_db):
    info_db = DATABASES[clave_db]
    nombre_mostrar = info_db["nombre_mostrar"]
    db = AdaptadorDB(info_db["motor"], info_db["config"])

    fake = Faker("es_ES")
    Faker.seed()
    random.seed()

    print(f"\n{'=' * 60}")
    print(f"Conectando a {nombre_mostrar} ({info_db['config']['host']}:{info_db['config']['port']})...")

    try:
        db.conectar()
        print(f"Conectado a {nombre_mostrar}. Comenzando la generación de datos...")

        # 1. ROLES y 2. CATEGORIAS_ACOSO
        ids_roles = {
            nombre: db.upsert_catalogo("ROLES", "nombre_rol", "id_rol", nombre, desc)
            for nombre, desc in ROLES
        }
        ids_categorias = {
            nombre: db.upsert_catalogo("CATEGORIAS_ACOSO", "nombre_categoria", "id_categoria", nombre, desc)
            for nombre, desc in CATEGORIAS
        }

        # 3. INSTITUTOS
        ids_institutos = []
        for nombre, localidad, provincia in INSTITUTOS:
            email = fake.unique.email(domain="example.org")
            id_inst = db.insertar_y_obtener_id(
                "INSTITUTOS",
                "nombre, localidad, provincia, email_contacto, fecha_registro",
                (nombre, localidad, provincia, email, fecha_aleatoria(fake, date(2024, 1, 1), date(2025, 6, 30))),
            )
            ids_institutos.append(id_inst)

        # 4. CURSOS
        ids_cursos = []
        periodos = [
            ("2025-2026", date(2025, 9, 15), date(2026, 6, 22)),
            ("2026-2027", date(2026, 9, 15), date(2027, 6, 22)),
        ]
        for id_inst in ids_institutos:
            for nombre, inicio, fin in periodos:
                ids_cursos.append(
                    db.insertar_y_obtener_id(
                        "CURSOS",
                        "nombre, fecha_inicio, fecha_fin, id_instituto",
                        (nombre, inicio, fin, id_inst),
                    )
                )

        # 5. CLASES
        ids_clases = []
        for id_curso in ids_cursos:
            for nombre_clase, nivel in GRUPOS:
                ids_clases.append(
                    db.insertar_y_obtener_id(
                        "CLASES",
                        "nombre_clase, nivel, id_curso",
                        (nombre_clase, nivel, id_curso),
                    )
                )

        # 6. USUARIOS: 10 profesionales y 40 alumnos
        ids_responsables = []
        for _ in range(10):
            rol = fake.random_element(["Orientador", "Profesor"])
            ids_responsables.append(
                db.insertar_y_obtener_id(
                    "USUARIOS",
                    "codigo_usuario, nombre_usuario, email, contrasena_hash, fecha_registro, id_rol, id_clase",
                    (
                        fake.unique.bothify(text="PROF-####??").upper(),
                        fake.user_name()[:50],
                        fake.unique.email(domain="example.org"),
                        fake.sha256(),
                        fecha_aleatoria(fake, date(2024, 9, 1), date(2026, 10, 31)),
                        ids_roles[rol],
                        None,
                    ),
                )
            )

        for _ in range(40):
            db.insertar_y_obtener_id(
                "USUARIOS",
                "codigo_usuario, nombre_usuario, email, contrasena_hash, fecha_registro, id_rol, id_clase",
                (
                    fake.unique.bothify(text="ALU-######").upper(),
                    fake.user_name()[:50],
                    fake.unique.email(domain="example.org"),
                    fake.sha256(),
                    fecha_aleatoria(fake, date(2025, 9, 1), date(2026, 10, 31)),
                    ids_roles["Alumno"],
                    fake.random_element(ids_clases),
                ),
            )

        # 7. ENCUESTAS
        ids_encuestas = []
        for id_inst in ids_institutos:
            for numero in (1, 2):
                inicio = fecha_aleatoria(fake, date(2026, 1, 15), date(2026, 10, 1))
                fin = inicio + timedelta(days=30)
                estado = "Finalizada" if fin < date.today() else "Activa"
                titulo = (
                    "Encuesta de convivencia - diagnóstico inicial"
                    if numero == 1
                    else "Encuesta de convivencia - seguimiento"
                )
                descripcion = (
                    "Cuestionario para conocer la percepción del alumnado sobre el respeto, "
                    "la inclusión y la seguridad en el centro."
                )
                id_encuesta = db.insertar_y_obtener_id(
                    "ENCUESTAS",
                    "titulo, descripcion, fecha_inicio, fecha_fin, estado, id_instituto",
                    (titulo, descripcion, inicio, fin, estado, id_inst),
                )
                ids_encuestas.append((id_encuesta, inicio, fin))

        # 8. PREGUNTAS y 9. RESPUESTAS
        for id_encuesta, inicio_encuesta, fin_encuesta in ids_encuestas:
            for pregunta in PREGUNTAS_MODELO:
                id_pregunta = db.insertar_y_obtener_id(
                    "PREGUNTAS",
                    "texto_pregunta, tipo_respuesta, id_encuesta",
                    (pregunta["texto"], pregunta["tipo"], id_encuesta),
                )

                for _ in range(3):
                    if pregunta["tipo"] == "Escala 1-5":
                        respuesta = str(fake.random_int(min=1, max=5))
                    elif pregunta["tipo"] == "Si/No":
                        respuesta = "Sí" if fake.boolean(chance_of_getting_true=30) else "No"
                    else:
                        respuesta = fake.random_element(pregunta["respuestas"])

                    db.ejecutar(
                        """
                        INSERT INTO RESPUESTAS
                            (respuesta, fecha_respuesta, codigo_participacion, id_pregunta, id_encuesta)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            respuesta,
                            fecha_hora_aleatoria(fake, inicio_encuesta, fin_encuesta),
                            fake.uuid4().replace("-", ""),
                            id_pregunta,
                            id_encuesta,
                        ),
                    )

        # 10. INCIDENCIAS
                estados_incidencia = ["Pendiente", "En investigación", "Resuelta", "Cerrada"]
                prioridades = ["Baja", "Media", "Alta", "Crítica"]
                canales = ["Buzón confidencial", "Formulario web", "Tutoría", "App móvil"]
                nombres_categorias = list(INCIDENCIAS_MODELO.keys())

                for _ in range(25):
                    categoria = fake.random_element(nombres_categorias)
                    estado = random.choices(estados_incidencia, weights=[20, 35, 30, 15])[0]
                    prioridad = random.choices(prioridades, weights=[15, 40, 35, 10])[0]

            db.ejecutar(
                """
                INSERT INTO INCIDENCIAS
                    (fecha_comunicacion, descripcion, estado, nivel_prioridad,
                     canal_comunicacion, id_instituto, id_categoria, id_responsable)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    fecha_hora_aleatoria(fake, date(2026, 1, 1), date.today()),
                    fake.random_element(INCIDENCIAS_MODELO[categoria]),
                    estado,
                    prioridad,
                    fake.random_element(canales),
                    fake.random_element(ids_institutos),
                    ids_categorias[categoria],
                    fake.random_element(ids_responsables),
                ),
            )

        # 11. ANALISIS
        registros_analisis = []
        tipos_analisis = list(ANALISIS_MODELO.keys())
        for id_inst in ids_institutos:
            for _ in range(2):
                tipo = fake.random_element(tipos_analisis)
                descripcion, resultado = ANALISIS_MODELO[tipo]
                periodo = fake.random_element(
                    ["1er trimestre 2025-2026", "2º trimestre 2025-2026", "1er trimestre 2026-2027"]
                )
                id_analisis = db.insertar_y_obtener_id(
                    "ANALISIS",
                    "tipo_analisis, descripcion, resultado, fecha_analisis, periodo_analizado, id_instituto",
                    (
                        tipo,
                        descripcion,
                        resultado,
                        fecha_hora_aleatoria(fake, date(2026, 1, 1), date.today()),
                        periodo,
                        id_inst,
                    ),
                )
                registros_analisis.append((id_analisis, id_inst, tipo))

        # 12. ACCIONES_PREVENTIVAS
        estados_accion = ["Planificada", "En curso", "Completada", "Evaluada"]
        for id_analisis, id_inst, tipo_analisis in registros_analisis:
            acciones_elegidas = fake.random_elements(
                elements=ACCIONES_POR_ANALISIS[tipo_analisis],
                length=2,
                unique=True,
            )
            for nombre_accion in acciones_elegidas:
                fecha_inicio = fecha_aleatoria(fake, date(2026, 1, 1), date.today())
                estado = fake.random_element(estados_accion)
                resultado = (
                    "La actividad se ha realizado y se recomienda valorar su impacto "
                    "mediante una encuesta de seguimiento."
                    if estado in ("Completada", "Evaluada")
                    else None
                )

                db.ejecutar(
                    """
                    INSERT INTO ACCIONES_PREVENTIVAS
                        (nombre_accion, descripcion, fecha_inicio, fecha_fin,
                         estado, resultado, id_analisis, id_instituto)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        nombre_accion,
                        DESCRIPCIONES_ACCION[nombre_accion],
                        fecha_inicio,
                        fecha_inicio + timedelta(days=15),
                        estado,
                        resultado,
                        id_analisis,
                        id_inst,
                    ),
                )

        db.commit()
        print(f"\nPoblación de {nombre_mostrar} completada correctamente:")
        print(f"  Institutos: {len(ids_institutos)} | Cursos: {len(ids_cursos)} | Clases: {len(ids_clases)}")
        print(f"  Usuarios: 50 | Encuestas: {len(ids_encuestas)} | Preguntas: {len(ids_encuestas) * len(PREGUNTAS_MODELO)}")
        print(f"  Respuestas: {len(ids_encuestas) * len(PREGUNTAS_MODELO) * 3} | Incidencias: 25")
        print(f"  Análisis: {len(registros_analisis)} | Acciones preventivas: {len(registros_analisis) * 2}")

    except Exception as error:
        db.rollback()
        print(f"\nERROR en {nombre_mostrar}: no se han guardado los datos: {error}")
    finally:
        db.cerrar()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Poblar bases de datos de STOP_BULLYING_DATA.")
    parser.add_argument(
        "--db",
        choices=["all", "mariadb", "mysql", "postgres"],
        default="all",
        help="Base de datos a poblar (por defecto: all).",
    )
    args = parser.parse_args()

    objetivos = list(DATABASES.keys()) if args.db == "all" else [args.db]
    for objetivo in objetivos:
        poblar_base_datos(objetivo)
