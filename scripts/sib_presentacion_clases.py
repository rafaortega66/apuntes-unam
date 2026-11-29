"""Lo que se dijo en clase y no está en el Repaso (páginas clase-NN.html y .txt).
build_sib_presentacion.py llama a agregar(); cada bloque se inserta al final de su sección."""
from contextlib import contextmanager


def agregar(base):
    globals().update(base)

    @contextmanager
    def en(n):
        """Las diapositivas creadas dentro se mueven al final de la sección n."""
        marca = f'<div class="tema">{n} · '
        ultima = max(i for i, x in enumerate(diapos) if x.startswith(marca))
        tema = diapos[ultima][len('<div class="tema">'):diapos[ultima].index("</div>")]
        antes = len(diapos)
        yield tema
        nuevas = diapos[antes:]
        del diapos[antes:]
        diapos[ultima + 1:ultima + 1] = nuevas

    def t(cab, *filas):
        return cols(tabla(cab, *filas), "compacta")

    def lista(*xs):
        return cols(ul(*xs), "denso")

    def nums(*xs):
        return cols(ol(*xs), "denso")

    # ---------------------------------------------------------------- Clases 1 y 2-9
    with en(1) as T:
        d(T, "Ideas base (Clase 1)", lista(
            "<b>Riesgo:</b> la posibilidad de cualquier daño o pérdida.",
            "<b>Esquema de seguridad:</b> identificar los bienes y garantizar su resguardo.",
            "<b>Amenaza:</b> puede pasar. <b>Ataque:</b> ya se materializó.",
            "<b>Bien tangible</b> (el ojo) e <b>intangible</b> (la vista).",
            "Pérdida <b>parcial</b> o <b>nula</b> (sí hay pérdida, pero insignificante).",
            "Si las 3 preguntas no se contestan a fondo, las medidas no sirven."))
        d(T, "Caso: fraude en el examen de admisión de la UNAM",
          lista("Falló la planeación: no se analizaron a fondo las 3 preguntas.",
                "Se supuso que los aspirantes no tenían intención ni recursos para pagar fraudes.",
                "Mecanismo: profesores de tiempo completo a supervisar. Mitigó en parte, sin análisis de riesgos."))
        repaso(T, [("¿Amenaza o ataque: cuál ya ocurrió?", "El ataque"),
                   ("¿Qué falló en el caso del examen de admisión?", "No analizar a fondo las 3 preguntas")])

    with en(2) as T:
        d(T, "PDCA con ejemplos (Clase 1)",
          t(["Fase", "En clase"],
            ("<b>Planear</b>", "Jerarquizar bienes; plan con personal, presupuesto y métodos"),
            ("<b>Hacer</b>", "Llevarlo a la práctica con simulacros (19 de septiembre)"),
            ("<b>Verificar</b>", "Escenarios simulados; si algo falla: actualizar, cambiar o retirar la medida"),
            ("<b>Actuar</b>", "Decidir qué se mantiene y qué se cambia; reiniciar el ciclo")))

    with en(3) as T:
        d(T, "Quién audita y cómo",
          lista("<b>Interna:</b> alguien de la organización que conozca los estándares y no trabaje a diario con lo auditado.",
                "Herramientas: checklist, charlas guiadas, preguntas directas.",
                "Que FES Aragón audite a CU sigue siendo <b>interna</b>: misma legislación.",
                "<b>2.º nivel:</b> ensayo o segunda opinión.",
                "<b>3.º nivel:</b> certificación o recertificación; es un servicio pagado, no se «compra»."))
        d(T, "Certificación: reglas que preguntan",
          lista("Si <b>un solo departamento</b> no cumple, se retira el certificado a <b>toda</b> la empresa; por eso se define bien el alcance.",
                "<b>Observación:</b> lo documentado no coincide con lo que se hace (falta evidencia de la capacitación).",
                "<b>No conformidad:</b> plazo para justificar y corregir; si no, se niega, no se amplía o se revoca.",
                "La vigencia está ligada a la <b>versión</b> del estándar (ISO 9001:2015 agregó impactos ambientales).",
                "En la Facultad hay 31 laboratorios certificados; se busca llegar a 33."))
        repaso(T, [("Un departamento no cumple: ¿qué pasa?", "Toda la empresa pierde el certificado"),
                   ("FES Aragón audita a CU: ¿interna o externa?", "Interna"),
                   ("¿De qué depende la vigencia?", "De la versión del estándar")])

    with en(4) as T:
        d(T, "Detalles del contexto",
          lista("<b>Propietario o responsable:</b> quien usa el bien no siempre es su dueño (el cañón del salón).",
                "Un usuario puede ser agente amenazante <b>sin querer</b>.",
                "<b>Control mal balanceado:</b> 50 chapas y barrotes bajan el riesgo de robo, pero impiden salir en un sismo.",
                "Un mecanismo puede <b>crear</b> vulnerabilidades."))
        d(T, "No confundir",
          t(["Término", "Qué es"],
            ("<b>Agente amenazante</b>", "Podría causar un daño; puede quedarse latente"),
            ("<b>Atacante</b>", "El que ya ejecuta la acción ilícita; al terminar vuelve a ser agente amenazante"),
            ("<b>Ataque</b>", "La acción: el daño que ya ocurrió o está ocurriendo")),
          p("La profesora lo recalcó después de que el diagrama salió en el examen."))
        repaso(T, [("¿Cuándo un agente amenazante es atacante?", "Cuando ejecuta la acción ilícita"),
                   ("Ejemplo de control que crea vulnerabilidad", "Muchas chapas que impiden evacuar")])

    with en(5) as T:
        d(T, "El porqué de cada conclusión",
          t(["Conclusión", "Porque…"],
            ("No hay 100 %", "Todos los bienes, también las personas, tienen vulnerabilidades"),
            ("Inversión", "La redundancia (2 administradores) previene incidentes y ahorra correcciones"),
            ("Ser humano", "No está consciente de lo que provocan sus actos y decisiones"),
            ("Dinámica", "Lo que pasa una vez suele repetirse, y peor: hay que evitarlo o reducir el impacto")))

    with en(6) as T:
        d(T, "Norma contra estándar",
          cajas(3, ("Norma", "Obligatoria."), ("Estándar", "Recomendación."),
                ("Normatividad", "Leyes, reglamentaciones, procedimientos o criterios que se siguen para implementar algo.")),
          lista("<b>México:</b> NOM es obligatoria; NMX es recomendación.",
                "La obligatoriedad depende del país (Reino Unido obligaba con BS 7799).",
                "Ejemplo: un switch de capa 2 debe cumplir la capa de enlace de OSI (ISO 7498)."))
        d(T, "TCSEC: divisiones",
          t(["Nivel", "Nombre", "Clave"],
            ("D", "Protección mínima", "No cumple nada superior"), ("C1", "Discrecional", "Acceso por usuario o grupo"),
            ("C2", "Acceso controlado", "Auditorías (bitácoras)"), ("B1", "Etiquetada", "Control obligatorio, etiquetas"),
            ("B2", "Estructurada", "Módulos; canales encubiertos"), ("B3", "Dominios de seguridad", "A prueba de manipulación"),
            ("A1", "Verificada", "Verificación matemática del diseño")),
          p("EE. UU., Defensa, 1983. Enfoque militar: confidencialidad. Cancelado en 2002."))
        d(T, "ITSEC y CTCPEC",
          cajas(2, ("ITSEC (Europa)", "Separa <u>funcionalidad</u> (f1–f10) de <u>garantía</u> (E0–E6).<br>Evalúa productos y sistemas completos.<br>Ya no vigente."),
                ("CTCPEC (Canadá)", "Cubre confidencialidad, integridad, disponibilidad y controlabilidad.<br>Separa funcionalidad y garantía.<br>Ya no vigente.")),
          p("TCSEC + ITSEC + CTCPEC se unificaron en los Criterios Comunes."))
        d(T, "Criterios Comunes (ISO/IEC 15408)",
          t(["Concepto", "Qué es"],
            ("<b>TOE</b>", "Objeto que se evalúa"), ("<b>PP</b>", "Requisitos de seguridad para una clase de productos"),
            ("<b>ST</b>", "La meta: lo que se quiere lograr con un producto"),
            ("<b>Partes</b>", "1 introducción y modelo general · 2 requisitos funcionales (F) · 3 requisitos de garantía"),
            ("<b>Públicos</b>", "Desarrolladores, evaluadores y usuarios"),
            ("<b>EAL</b>", "EAL1 análisis básico … EAL7 el más estricto"),
            ("<b>Certificación</b>", "ST → laboratorio acreditado → pruebas → organismo certificador")))
        d(T, "BS 7799 y su descendencia",
          lista("<b>BS 7799</b> parte 1: código de prácticas. Parte 2: especificación certificable (origen del <b>SGSI</b>).",
                "<b>ISO 27001</b> = parte 2, certificable. <b>ISO 27002</b> = parte 1, guía, no certificable.",
                "<b>ISO 17799:2005:</b> 11 dominios, 39 objetivos de control, 133 controles.",
                "Dominios: 10 (2000) → 11 (2005) → 14 (2013, entra criptografía).",
                "<b>ISO 27000:</b> visión general y conceptos del SGSI."))
        d(T, "ISO/IEC 27002:2022",
          lista("De 14 dominios a <b>4 secciones de control y 2 anexos</b>.",
                "Las buenas prácticas empiezan en la <b>cláusula 5</b>.",
                "Motivo: nuevas amenazas y teletrabajo."),
          t(["Categoría", "Controles"], ("Organizacionales", "37"), ("Humanos", "8"), ("Físicos", "14"), ("Tecnológicos", "34")))
        d(T, "ISO/IEC 27001: cláusulas",
          cols(ol("Alcance", "Referencias normativas", "Términos y definiciones", "Contexto de la organización", "Liderazgo",
               "Planificación", "Apoyo", "Operación", "Evaluación del desempeño", "Mejora")),
          p("Requisitos del SGSI con enfoque basado en riesgos. Versión 2022."))
        d(T, "HIPAA, NIST y COBIT: más datos",
          t(["Marco", "Datos"],
            ("<b>HIPAA</b>", "Protege información de salud (PHI y ePHI); salvaguardas administrativas, físicas y técnicas; vigente"),
            ("<b>NIST</b>", "1901; agencia no reguladora; publicaciones SP 800 y FIPS; marco de ciberseguridad 2.0 (2024)"),
            ("<b>COBIT</b>", "ISACA, 1996; gobierno de TI; dominios EDM, APO, BAI, DSS, MEA; 40 objetivos; COBIT 2019")),
          p("Colores en matrices: rojo crítico, naranja alto, amarillo medio, verde bajo."))
        d(T, "Casos de la clase",
          lista("<b>UNAM 2001–2005:</b> intrusiones; al auditar contra las 11 áreas de ISO 17799 se cumplía a lo más 25 %. Motivó el CERT.",
                "WhatsApp cifra el canal, pero se vulnera si fotografían tu pantalla.",
                "Firma digital: metadatos y QR para comprobar que el documento no cambió.",
                "<b>Si creas algo con tu dinero y tiempo, patenta a tu nombre antes de mostrarlo a la empresa.</b>"))
        repaso(T, [("¿Cuál es obligatoria, NOM o NMX?", "NOM"), ("¿En qué división de TCSEC no se cumple nada?", "D"),
                   ("¿Cuál es certificable, 27001 o 27002?", "27001"),
                   ("Secciones de 27002:2022", "4 de control y 2 anexos"),
                   ("TOE, PP y ST", "Objeto evaluado, perfil de protección, meta de seguridad")])

    with en(7) as T:
        d(T, "Cada componente del esquema",
          t(["Componente", "En clase"],
            ("<b>Entorno</b>", "Todo lo que rodea al activo: equipos, usuarios, instalaciones, clima, agua, sismos, polvo"),
            ("<b>Hipótesis</b>", "Cómo debería operar («el cañón funcionará siempre») y su mantenimiento"),
            ("<b>Amenazas, riesgos, vulnerabilidades</b>", "No se eliminan al 100 %, se mitigan"),
            ("<b>Políticas</b>", "Error común: reglamentos obsoletos o sin quien los haga cumplir"),
            ("<b>Objetivos</b>", "Salen de hipótesis, amenazas y políticas"),
            ("<b>Requerimientos</b>", "Lo que debe cubrir el objeto o su entorno"),
            ("<b>Implementación</b>", "Por partes y con apoyo de la dirección")))
        d(T, "Cómo se redacta un objetivo",
          cajas(3, ("Verbo en infinitivo", "Es una acción."), ("Específico y claro", "Sin ambigüedades."),
                ("Máximo 2 renglones", "Corto.")))
        repaso(T, [("3 reglas de un objetivo", "Verbo en infinitivo, específico, máximo 2 renglones"),
                   ("¿Qué es una hipótesis?", "Supuesto de cómo debería operar el activo")])

    with en(8) as T:
        d(T, "Las 11 partes: qué va en cada una",
          t(["Parte", "Clave"],
            ("1 Introducción", "Lenguaje claro para directivos no técnicos"),
            ("2 Descripción del TOE", "Sin comprometer herramientas específicas"),
            ("3 y 4 Entorno e hipótesis", "Dónde y cómo se usará; supuestos y mantenimiento"),
            ("5 Amenazas", "<b>Agente + ataque + bien</b>"),
            ("6 Políticas", "Las que el objeto debe cumplir"),
            ("7 y 8 Objetivos y requerimientos", "Infinitivo; funcionales y de garantía (ISO 15408)"),
            ("9 Justificación", "Evidencia de que el perfil está completo"),
            ("10 y 11 Arquitectura e implementación", "Elegir mecanismos; instalar según manuales y políticas")),
          p("No nombres marcas o herramientas concretas: describe la necesidad."))
        repaso(T, [("¿Cómo se describe una amenaza?", "Agente + ataque + bien"),
                   ("¿Para quién se redacta la introducción?", "Directivos o dueños no técnicos")])

    with en(9) as T:
        d(T, "Autenticación: algo que se sabe, se tiene o se es",
          t(["Tipo", "Ejemplos y cuidados"],
            ("<b>Se sabe</b>", "Contraseñas: cambiar las de fábrica, rotarlas, no repetirlas; compartirlas reparte la responsabilidad"),
            ("<b>Se tiene</b>", "Lógico (firma digital, inode) o físico (credencial, tarjeta)"),
            ("<b>Se es</b>", "Huella e iris (la huella antes se consideraba «se tiene»); un ID irrepetible de un proceso")),
          lista("También se autentican procesos, servicios, hardware y animales.",
                "Sensor biométrico de nivel 7: comprueba que esté vivo (pulso). La sangre se descarta."))
        d(T, "Síndrome del bolero",
          p("Minimizar el riesgo creyendo que quienes te rodean son inofensivos o no entienden."),
          lista("Hablar de la empresa en pasillos, elevadores o comidas.",
                "Dejar pasar a «personal de mantenimiento» sin autenticarlo.",
                "Espionaje pasivo de horarios; apps de ejercicio que publican rutas (Strava).",
                "<b>Egosurfing:</b> buscarte en internet para ver qué hay publicado."))
        d(T, "Integridad, no repudio y disponibilidad",
          t(["Servicio", "En clase"],
            ("<b>Integridad</b>", "También del factor humano: un empleado descontento es la principal amenaza interna; golpes o traumas cambian conductas"),
            ("<b>No repudio</b>", "Acuse de recibo, peritaje de firma, firma digital, registro de comandos"),
            ("<b>Disponibilidad</b>", "En los días y horarios estipulados; hay que definirlos"),
            ("<b>Equilibrio</b>", "Según el negocio: Liverpool muestra el catálogo sin autenticar y exige autenticar para pagar y recoger")),
          p("OSI es el estándar ISO 7498-2 (en los apuntes aparece como «74»)."))
        repaso(T, [("¿Qué es el síndrome del bolero?", "Minimizar el riesgo del entorno al manejar información"),
                   ("¿Qué comprueba un sensor de nivel 7?", "Que la muestra sea de tejido vivo"),
                   ("¿La huella es algo que…?", "Se es"), ("Principal amenaza interna", "El empleado descontento")])

    with en(10) as T:
        d(T, "Más sobre amenazas",
          lista("También: cualquier actividad, evento o circunstancia que <b>intenta o puede</b> causar daño a la información o a un bien (incluidas las personas).",
                "Describirla con <b>precisión</b>: no «robo» ni «que tiemble», sino qué modalidad o magnitud.",
                "No descartar las muy raras (un meteorito).",
                "Evaluar la <b>frecuencia</b> y jerarquizar las pérdidas irrecuperables.",
                "Desastres naturales = «actos de Dios». Todos los orígenes se relacionan con el factor humano.",
                "Las externas suelen necesitar complicidad o descuido interno."))
        repaso(T, [("¿Cómo se debe describir una amenaza?", "Con precisión: modalidad o magnitud"),
                   ("Origen principal", "El factor humano")])

    with en(12) as T:
        d(T, "Nombrar una vulnerabilidad: «falta de…» o «carece de…»",
          t(["No así", "Así"],
            ("Los materiales son malos", "Carece de materiales de calidad"),
            ("No tiene funda", "Falta de funda"),
            ("No tuve cuidado", "Falta de cuidado"),
            ("Es muy confiado", "Carece de desconfianza"),
            ("Se enferma seguido", "Carece de buena salud")),
          p("Si no se puede decir así, no es vulnerabilidad. «Falta personal» ya es vulnerabilidad."))
        d(T, "Parejas del ejercicio de clase",
          t(["Amenaza", "Vulnerabilidad"],
            ("Que entren a mi Facebook", "Sin contraseña segura ni verificación de dos pasos"),
            ("Que me suplanten por teléfono", "No verificar quién llama"),
            ("Reprobar un examen", "No haber estudiado"),
            ("Resbalar en el pasillo", "Piso mojado sin señalización"),
            ("Perder el proyecto", "Sin respaldo"),
            ("Que un incendio se propague", "Falta de pintura no inflamable"),
            ("Que se dañen equipos", "Sin protección contra filtraciones")))
        d(T, "Vulnerabilidades humanas y casos",
          lista("<b>Sin vulnerabilidad, la amenaza no se materializa.</b>",
                "Sesiones abiertas en equipos compartidos.",
                "Subir tu foto a modas de IA; publicar fotos de menores.",
                "Ceder contraseñas por teléfono por miedo a «el jefe».",
                "Lo subido a internet casi no se puede retirar (prestigio).",
                "Casos: Línea 12 del Metro (decisión política sobre técnica), recorte de seguros médicos.",
                "Escudo de vulnerabilidades: reconocerlas es la primera defensa (gustos, colores, equipos)."))
        repaso(T, [("Convierte «es confiado»", "Carece de desconfianza"),
                   ("Sin vulnerabilidad, ¿la amenaza daña?", "No se materializa"),
                   ("¿1 a 1 entre amenaza y vulnerabilidad?", "No: muchas a muchas")])

    with en(14) as T:
        d(T, "En la práctica del análisis",
          lista("Es periódico: cada 6 meses o al menos una vez al año.",
                "No confiar en un solo escaneo; <b>reportar por escrito</b> pruebas, método, resultados y límites.",
                "Nunca prometer «de palabra» que no hay vulnerabilidades.",
                "<b>Dinámico:</b> meter datos raros o carga (inscripciones UNAM).",
                "<b>SCA:</b> cargar 20 bibliotecas cuando se usa una abre huecos.",
                "<b>Confianza:</b> un switch nuevo inicia alto y mal configurado baja; un empleado nuevo inicia bajo."))
        repaso(T, [("¿Cada cuánto?", "Cada 6 meses o al menos anual"),
                   ("¿Cómo se reportan los resultados?", "Por escrito, con método y limitaciones"),
                   ("Confianza de un empleado nuevo", "Baja")])

    with en(16) as T:
        d(T, "Al usar CVE y CVSS",
          lista("Explicar al cliente <b>en lenguaje de negocio</b> qué área o proceso se afecta.",
                "La IA suele <b>inventar</b> números CVE: verificar.",
                "No usar solo la escala v2, que está superada.",
                "Ejemplo de identificador: CVE-2022-10001."),
          cols(p("<b>Ciberterrorismo</b> (como se dio en clase): difundir información falsa o alarmista por medios digitales para sembrar miedo y dañar (vacunas con microchips)."), "denso"))

    # ---------------------------------------------------------------- segundo parcial
    with en(17) as T:
        d(T, "Físico ↔ lógico y prevención",
          lista("<b>De lógico a físico:</b> publicar fotos sensibles provoca un infarto.",
                "<b>De físico a lógico:</b> tras un pleito, publicar datos privados.",
                "Más de la mitad de quienes pagan un rescate de ransomware no reciben la clave.",
                "Recuperarse trae costos ocultos: tiempo, personal, datos y confianza.",
                "Sismos 1985 contra 2017: la prevención redujo muertes; entrar sin revisión del DRO causó daños."))

    with en(18) as T:
        d(T, "Lo que se preguntó en clase",
          lista("Los <b>pasivos pueden ser más peligrosos</b>: no se notan y se reacciona meses después.",
                "<b>Activos:</b> evidentes; alteran o destruyen de inmediato.",
                "Todo ataque <b>externo tiene que volverse interno</b> (llegar por una ruta física o virtual) para dañar.",
                "<b>Intencionado:</b> lleva planeación y recursos; <b>no intencionado:</b> descuido o accidente."))
        repaso(T, [("¿Por qué el pasivo es más peligroso?", "No se nota y se reacciona tarde"),
                   ("¿Qué necesita un ataque externo?", "Volverse interno")])

    with en(19) as T:
        d(T, "Ejemplo: incidente en «SaludIntegral»",
          t(["Etapa", "En el caso"],
            ("<b>Preparación</b>", "Objetivo de lucro con historiales clínicos; externos y personal sin capacitación"),
            ("<b>Activación</b>", "Adjuntos aparentemente inofensivos instalan malware y abren puertos"),
            ("<b>Ejecución</b>", "Balance de pérdidas; monitoreo, aislar la red y rehacer respaldos")),
          p("La preparación es la etapa más larga. Error común: confundir activación (disparo) con ejecución (resultados)."))

    with en(20) as T:
        d(T, "Tipos de atacantes",
          t(["Atacante", "Rasgo"],
            ("<b>Hacker</b>", "Se impone retos técnicos; no lo mueve el encargo ni el dinero"),
            ("Sombrero blanco", "Ético: reporta y corrige"), ("Sombrero negro", "Quiere dañar"),
            ("Sombrero gris", "Cambia de postura"), ("Sombrero azul", "Evaluadores en corporativos como Microsoft"),
            ("<b>Cracker</b>", "Ataca a cambio de algo (dinero, fama)"),
            ("<b>Hacktivista</b>", "Causas políticas, sociales o ideológicas"),
            ("<b>Script kiddie / lamer</b>", "Corre scripts ajenos sin entenderlos")))
        d(T, "Internos, externos y equipos",
          lista("<b>Internos:</b> conocen las debilidades; muchos daños son por descuido o ignorancia.",
                "<b>Externos:</b> casi siempre se apoyan en un interno (engaño, ingeniería social).",
                "<b>Red Team:</b> ofensivo, imita al atacante.",
                "<b>Blue Team:</b> defensivo; monitorea, bloquea y responde."))
        repaso(T, [("Hacker contra cracker", "Reto técnico contra ataque a cambio de algo"),
                   ("Sombrero ético", "Blanco"), ("¿Qué hace el Blue Team?", "Defiende y recupera")])

    with en(21) as T:
        d(T, "Cada técnica y su defensa",
          t(["Técnica", "Qué hace → defensa"],
            ("Escaneo de puertos", "Busca puertos abiertos → abrir solo los necesarios"),
            ("Man-in-the-Middle", "Intercepta en redes abiertas → IDS/IPS"),
            ("Sniffing", "Escucha la red en modo promiscuo → segmentar"),
            ("DoS / DDoS", "Satura con peticiones → firewall"),
            ("Exploits, búfer, SQL", "Aprovechan fallas → parches y sandboxing"),
            ("<b>Phishing</b>", "Masivo e impersonal"), ("<b>Spear phishing</b>", "Dirigido, tras investigar a la víctima"),
            ("<b>Pretexting</b>", "Inventa un escenario para sacar información")),
          p("<b>Hoax:</b> alerta falsa para que el usuario se dañe solo (borrar un archivo del sistema)."))
        d(T, "Malware y ataques físicos",
          lista("<b>Troyano:</b> parece legítimo. <b>Ransomware:</b> cifra y pide rescate.",
                "<b>Spyware:</b> espía. <b>Rootkit:</b> se oculta y da privilegios totales. Virus y gusanos se replican.",
                "<b>Un solo antivirus:</b> varios chocan y alentan.",
                "<b>Lista blanca</b> (lo autorizado) y <b>lista negra</b>; USB bloqueados por software.",
                "Físicos: robo, keyloggers, «robo hormiga» → torniquetes, bitácoras, cámaras, cifrado, bloqueo de sesión.",
                "No dejar credenciales de fábrica."))
        repaso(T, [("Phishing contra spear phishing", "Masivo contra dirigido"),
                   ("¿Qué es un hoax?", "Alerta falsa que hace que te dañes"),
                   ("¿Cuántos antivirus?", "Uno"), ("Defensa contra sniffing", "Segmentar la red")])

    with en(23) as T:
        d(T, "Ejemplos de cada clasificación",
          t(["Clase", "Ejemplo"],
            ("Requerido / discrecional", "Puerta y chapa / dos chapas extra"),
            ("General / específico", "Gafete para todos / gafete solo para TI"),
            ("Preventivo / correctivo", "Vacuna (antes) / penicilina (durante o después)"),
            ("Detector / disuasivo", "Identifica anomalías / convence de no hacerlo"),
            ("1:1 y 1:N", "Una puerta / puerta, chapa, biométrico y guardia"),
            ("N:1 y N:M", "Biométrico para acceso y autenticación / multifactor para ambos")))
        for parte_, filas in [
            ("1 de 2", [("Firma digital", "Autenticación, no repudio", "Requerido · específico · preventivo"),
                        ("Candado", "Control de acceso", "Requerido · general · preventivo"),
                        ("Chip en animales", "Identificación", "Discrecional · detector"),
                        ("Rejas", "Control de acceso", "Discrecional · específico · preventivo/disuasivo"),
                        ("Vacuna", "Integridad", "Requerido · específico · preventivo"),
                        ("Reglamentos", "Integridad, acceso", "Requerido · general · disuasivo/preventivo"),
                        ("Lentes oscuros", "Confidencialidad", "Discrecional · general · preventivo")]),
            ("2 de 2", [("Calcio / agua", "Integridad, disponibilidad", "Requerido · general · preventivo"),
                        ("Limitar carbohidratos", "Integridad", "Discrecional · general · preventivo"),
                        ("Contraseñas", "Autenticación, acceso", "Requerido · específico · preventivo"),
                        ("Firewall", "Acceso, confidencialidad", "Requerido · específico · preventivo/detector"),
                        ("VPN", "Confidencialidad, autenticación", "Discrecional o requerido · preventivo"),
                        ("Cámaras", "—", "Discrecional · general · detector/disuasivo"),
                        ("Penicilina", "Integridad", "Requerido · específico · correctivo")])]:
            d(T, f"Ejercicio de clase: clasificar mecanismos ({parte_})",
              t(["Mecanismo", "Servicio", "Clasificación"], *filas),
              p("Respuestas dadas en clase, no clave oficial: se aceptaban otras con justificación."))
        repaso(T, [("Vacuna y penicilina", "Preventivo y correctivo"),
                   ("La puerta y su chapa son…", "Requeridos"), ("Un gafete solo para TI es…", "Específico")])

    with en(25) as T:
        d(T, "Marco, alcance y lenguaje",
          lista("Primero políticas <b>organizacionales</b>; la PSI es un subconjunto.",
                "Se subordinan a normas superiores (legislación universitaria).",
                "<b>«Laborar»</b> no es cobrar sueldo: incluye servicio social, becarios, auditores e invitados.",
                "Lenguaje incluyente: «el alumnado», «la persona usuaria».",
                "Deben estar por escrito y haber quien vigile que se cumplan.",
                "No copiar el reglamento de otra organización."))
        repaso(T, [("¿Quiénes «laboran»?", "Todos los que hacen una actividad, aunque no cobren"),
                   ("¿PSI es parte de…?", "Las políticas organizacionales")])

    with en(26) as T:
        d(T, "No es por calendario",
          lista("Fijar plazos (cada año, cada semestre) es <b>error</b>.",
                "También cambian por <b>eventos extraordinarios</b> (examen de admisión en línea).",
                "Ejemplos: llegada del Wi-Fi; hoy, la inteligencia artificial.",
                "Se adaptan los artículos afectados; no se tira todo."))

    with en(27) as T:
        d(T, "Sanciones",
          lista("De la amonestación verbal y los oficios a la <b>suspensión o baja</b>.",
                "También puede haber premios o incentivos.",
                "Ninguna sanción puede ir contra la <b>Constitución</b> ni discriminar.",
                "Lo que no está por escrito no se puede sancionar (comer sobre los equipos).",
                "Otras ventajas: normar compras y exigir capacitación."))
        repaso(T, [("Límite de las sanciones", "La Constitución"), ("Ejemplos", "Amonestación, oficio, suspensión, baja")])

    with en(28) as T:
        d(T, "Qué exige cada principio",
          t(["Principio", "La regla debe…"],
            ("Autorización", "Decir qué se permite o prohíbe y en qué contexto"),
            ("Mínimo privilegio", "Dar solo los accesos que el puesto necesita"),
            ("Separación de funciones", "No dejar tareas críticas en una sola persona; definir suplentes"),
            ("Redundancia", "Obligar a respaldar: cómo, cada cuánto y quién"),
            ("Reducción del riesgo", "Ser preventiva y definir quién es «personal autorizado»"),
            ("Responsabilidad individual", "<b>Estar en todas</b>: decir a quién le toca")),
          p("Auditoría está en la presentación; el audio no la explica."))
        repaso(T, [("¿Cuál va en todas las políticas?", "Responsabilidad individual"),
                   ("Tener suplentes es…", "Separación de funciones")])

    with en(29) as T:
        d(T, "Errores de redacción",
          lista("Sin <b>sujeto</b>: «no corro», «se cierra a las 8».",
                "En <b>futuro</b>: «se sancionará».",
                "Siglas sin definir: la primera vez van completas.",
                "Poner el nombre del principio como título de la regla.",
                "Decir «una persona» en vez del cargo o rol.",
                "«A menos que esté autorizado» sin decir quién autoriza.",
                "Olvidar a quienes no están en el organigrama (servicio social, visitantes, auditores)."))
        d(T, "Entrada en vigor",
          cajas(2, ("La aprueba tu entidad", "Fecha exacta."),
                ("La aprueba una autoridad superior", "«Entra en vigor al día siguiente de su aprobación» (o el mismo día)."))),
        repaso(T, [("3 errores de redacción", "Sin sujeto, en futuro, siglas sin definir"),
                   ("Si aprueba Rectoría, ¿qué fecha pones?", "Al día siguiente de su aprobación")])

    with en(30) as T:
        d(T, "Qué aporta cada integrante",
          t(["Integrante", "Aporta"],
            ("Persona con autoridad", "Visión e información sensible"),
            ("Representante jurídico", "Que nada contravenga leyes superiores"),
            ("Redactor", "Claridad y ortografía"),
            ("Psicólogo", "Tono sin dañar; sin sanciones absurdas"),
            ("Administrador de sistemas", "Conocimiento técnico"),
            ("Usuario típico", "Cómo lo entiende la gente real")),
          p("El peor error: que las escriba una sola persona."))

    with en(31) as T:
        d(T, "Rubros y alcance",
          lista("Rubros, p. ej. «manejo de contraseñas», para encontrar rápido.",
                "Nombrar el <b>puesto exacto</b> al que aplica.",
                "Caso: cambió el nombre de un puesto sin actualizar el reglamento y la empresa no pudo aplicarlo en un juicio."))

    with en(32) as T:
        d(T, "Qué pasa en cada paso",
          t(["Paso", "Clave"],
            ("Preparación", "Armar el grupo; cada quien llega con propuestas"),
            ("Redacción", "Discutir las propuestas, no empezar de cero"),
            ("Edición", "Formato y ortografía"),
            ("Aprobación", "Una comisión; quien redacta no se autoaprueba"),
            ("Difusión", "Firma de recibido, portal, contrato, carteles o cuestionarios"),
            ("Revisión y actualización", "Control de versiones y auditoría ante cambios")),
          p("Los protocolos que ya existen (sismo, incendio) se referencian, no se reescriben."))

    with en(34) as T:
        d(T, "Los modelos con más detalle",
          t(["Modelo", "Detalle"],
            ("<b>Abstracto / concreto</b>", "«Sujeto A, objeto X» / «Juan puede crear la base de datos»"),
            ("<b>Matriz</b>", "Filas: sujetos; columnas: objetos; celdas: derechos"),
            ("<b>HRU</b>", "La matriz con condiciones de estado y tiempo (dentro del horario)"),
            ("<b>Take-Grant</b>", "Grafo: nodos sujetos u objetos, aristas derechos"),
            ("<b>Bell-LaPadula</b>", "Solo confidencialidad: no clasificado, confidencial, secreto, ultrasecreto")))

    with en(35) as T:
        d(T, "Entropía: relación inversa",
          lista("<b>Más</b> incertidumbre, menos información útil para el atacante.",
                "<b>Menos</b> incertidumbre, ataque más fácil.",
                "Ejemplo: «cuestionari_» se adivina; «____a» no.",
                "Por eso: no pegar contraseñas en el monitor ni usar usuario = contraseña."))
        repaso(T, [("A mayor entropía…", "Menos información útil para el atacante")])

    with en(36) as T:
        d(T, "Biba y Clark-Wilson a detalle",
          cajas(2, ("Biba (1977)", "Solo integridad. Modifica <u>solo su mismo nivel</u>: ni inferiores ni superiores."),
                ("Clark-Wilson", "Transacciones bien formadas (por programas autorizados) y <u>separación de funciones</u>; integridad y confidencialidad.")))

    with en(37) as T:
        d(T, "Fases y procedimientos",
          t(["Fase o tipo", "Qué es"],
            ("Evaluación", "Diagnosticar, inventariar, ver si lo anterior está obsoleto"),
            ("Planeación", "Acciones según análisis de riesgos; responsables"),
            ("Ejecución", "Aplicarlo cuando ocurre"),
            ("Pruebas de viabilidad", "Simulacros para ver si sirve"),
            ("<b>Preventivo</b>", "Revisar el extintor, capacitar"),
            ("<b>Correctivo planificado</b>", "Usar el extintor con protocolo"),
            ("<b>Correctivo no planificado</b>", "Reacción por pánico; puede causar más daño")),
          p("Sismos, incendios y hackeos van en documentos separados."))
        repaso(T, [("¿Cuál correctivo estorba?", "El no planificado"),
                   ("¿En qué fase hay simulacros?", "Pruebas de viabilidad")])

    with en(39) as T:
        d(T, "Ejemplos de los 3 subplanes",
          t(["Subplan", "Base de datos", "Incendio"],
            ("Respaldo", "Copias en la nube y versiones", "Revisar extintor y cables; capacitar"),
            ("Emergencia", "Desconectar el servidor y avisar", "La persona designada ataca el fuego"),
            ("Recuperación", "Verificar el respaldo y restaurar", "Recargar extintor, seguros, reparar")))
        d(T, "Planificar e implementar: 5 pasos",
          nums("Identificar o analizar riesgos (3 preguntas)", "Evaluar riesgos (magnitud y probabilidad)",
               "Desarrollar estrategias (prioridades)", "Desarrollar procedimientos (paso a paso)",
               "Pruebas, mantenimiento y documentación"),
          cols(ul("<b>Estrategia:</b> planeada, y no genera más problemas de los que resuelve.",
                  "<b>Prioridad:</b> quien ayuda se asegura primero (mascarilla del avión)."), "denso"))
        repaso(T, [("Los 5 pasos", "Analizar, evaluar, estrategias, procedimientos, pruebas y documentación"),
                   ("¿Quién se pone a salvo primero?", "La persona capacitada o adulta que va a auxiliar"),
                   ("¿Saltar por la ventana es estrategia?", "No: causa más daño")])

    # ---------------------------------------------------------------- riesgos, auditoría y ética
    with en(40) as T:
        d(T, "Reglas del manejo del riesgo",
          lista("El orden de las 3 preguntas no se cambia: si no, compras antes de entender.",
                "Si el riesgo no se acepta, se maneja.",
                "El manejo <b>no debe costar más que el bien</b> (excepción: personas).",
                "<b>Aceptación:</b> el dueño asume las consecuencias.",
                "Sin controles asumes el 100 % de la pérdida; supón el peor caso.",
                "Avisar riesgos <b>por escrito</b>.",
                "Evaluar contra el <b>último</b> análisis, no el primero."))
        repaso(T, [("¿Cuánto puede costar el manejo?", "No más que el bien"),
                   ("¿Con cuál análisis se compara?", "El último")])

    with en(41) as T:
        d(T, "Buenos cuestionarios",
          lista("Lenguaje amigable, sin tecnicismos.", "Cortos: después de la pregunta 20 se contesta al azar.",
                "Dar seguimiento; que conteste quien corresponde.", "Incluir «cero» y «otro»; sin preguntas sesgadas.",
                "La alta dirección autoriza con oficio o junta; avisos de privacidad."))

    with en(42) as T:
        d(T, "Se usan juntos",
          cajas(2, ("Cualitativo", "Lectura rápida y lo que no tiene precio."),
                ("Cuantitativo", "Costos reales, incluidos los ocultos.")),
          p("No entregar solo etiquetas a la dirección: necesitan saber cuánto."))

    with en(43) as T:
        d(T, "El informe",
          lista("Introducción, conclusiones, referencias, imágenes y <b>evidencia</b>.",
                "Recomendaciones <b>sin marcas ni proveedores</b>.",
                "No titular las secciones con las 3 preguntas.",
                "Bienes, amenazas y vulnerabilidades descritos con detalle."))
        repaso(T, [("¿Se recomiendan marcas?", "No: características o perfiles"),
                   ("¿Qué respalda el informe?", "La evidencia")])

    with en(44) as T:
        d(T, "FODA, tamaño y cotización",
          lista("<b>FODA:</b> fortalezas, oportunidades, debilidades y amenazas; resumen rápido, no sustituye el análisis.",
                "Organizaciones grandes: por departamento, de abajo hacia arriba.",
                "No cotizar sin conocer tamaño, personal, traslados y equipo."))

    with en(46) as T:
        d(T, "Infraestructura y procesos críticos",
          lista("<b>Infraestructura crítica:</b> lo vital para operar (luz, internet, agua, gas).",
                "Procesos críticos de un McDonald's: refrigeración, pedidos, preparación, inventario y <b>cobranza</b>.",
                "Un escenario supone lo peor y describe consecuencias y opciones; no es una sola frase."))

    with en(47) as T:
        d(T, "Cómo se aplican",
          lista("<b>What if:</b> preguntas encadenadas.", "<b>APR:</b> permite comparar antes y después.",
                "<b>Cinco porqués:</b> exactamente 5, hasta la causa raíz.",
                "<b>FMEA:</b> frecuencia, gravedad y cómo se detectó.", "<b>Checklist:</b> verificar con sí o no."))

    with en(48) as T:
        d(T, "Errores en una matriz",
          lista("<b>Rangos traslapados</b> (1–5 y 5–12): deben ser excluyentes.",
                "El mismo número con distinto color.", "Solo colores o palabras, sin números.",
                "Colores NIST: rojo alto, amarillo moderado, verde bajo (naranja si hay 4 niveles).",
                "La escala 1–5 es común, no obligatoria; la matriz depende del contexto."))
        repaso(T, [("Un error de rangos", "Traslaparlos"), ("¿La escala debe ser 1 a 5?", "No")])

    with en(49) as T:
        d(T, "Lo que se recalcó",
          lista("La auditoría es <b>preventiva</b>, no reactiva.",
                "Auditor de calidad (<b>ISO 9000</b>) no es auditor informático (<b>ISO 27000</b>).",
                "Versiones de formatos: usar la 3.1 cuando ya hay 3.2 es <b>observación</b>; si es falla generalizada, no conformidad.",
                "ROI: los recursos deben dar retorno real."))
        repaso(T, [("¿Qué norma estudia un auditor informático?", "Familia ISO 27000"),
                   ("Formato en versión vieja", "Observación (puede escalar a no conformidad)")])

    with en(50) as T:
        d(T, "El equipo auditor",
          cajas(3, ("Auditor líder", "Coordina y consensúa el informe."), ("Auditores", "Entrevistan y revisan evidencias."),
                ("Observadores", "En entrenamiento: solo observan.")),
          p("Las externas se planean hasta con un año de anticipación."))
        d(T, "Si te auditan",
          nums("Contesta <b>solo lo que se pregunta</b>.", "No contestes por un compañero.",
               "No prometas lo que la empresa no puede pagar.", "Si no entiendes, dilo; no inventes."))
        repaso(T, [("Regla de oro ante el auditor", "No dar información de más"),
                   ("¿Qué hace el observador?", "Solo observa")])

    with en(51) as T:
        d(T, "Problemas actuales y controles",
          lista("Noticias falsas y lucro con el dolor ajeno.", "Clonación de voz con IA: cuidado con ceder biométricos.",
                "Imágenes de menores sin autorización.",
                "Controles: bloquear internet y puertos, restringir privilegios, acuerdos de confidencialidad y avisos de privacidad."))

    with en(52) as T:
        d(T, "En México y convenios",
          lista("«Deontológico» viene del <b>deber</b> profesional.",
                "No hay un código informático único obligatorio; cada organización o gremio puede hacer el suyo.",
                "Armonizan convenios: UNAM–Cisco tuvo que ajustar cláusulas."))

    with en(53) as T:
        d(T, "Mandamientos y decálogo",
          lista("Se presentaron los <b>10 mandamientos de la ética informática</b> (Computer Ethics Institute).",
                "<b>Decálogo:</b> 10 puntos claros y obligatorios para un área, proyecto o profesión.",
                "Lealtad no es aguantar jornadas que dañan la salud; cambiar de trabajo no es deslealtad.",
                "En México la ley de propiedad intelectual tiene huecos en software."))


def prioridad():
    """Lo que las páginas de clase marcan como probable de examen, por número de sección."""
    bloques = [
        ("Si tienes poco tiempo: primer parcial",
         ["<b>1–3:</b> 3 preguntas, PDCA continuo, auditorías y hallazgos",
          "<b>4:</b> diagrama; agente amenazante ≠ atacante",
          "<b>5–6:</b> eslabón humano; norma contra estándar, TCSEC, ITSEC, 27002",
          "<b>7–9:</b> objetivos, 11 partes, 6 servicios y autenticación",
          "<b>10–13:</b> riesgo, 85–95 %, vulnerabilidad como carencia, 6 tipos",
          "<b>14–16:</b> 5 análisis, CVE, CVSS"]),
        ("Si tienes poco tiempo: segundo parcial y final",
         ["<b>17–19:</b> ataque, pasivos y activos, 3 y 2 etapas",
          "<b>20–24:</b> atacantes, intrusión y mitigación, 4 clasificaciones",
          "<b>25–32:</b> políticas: actualización, redacción, grupo, fases",
          "<b>33–39:</b> modelos, contingencia, 3 subplanes",
          "<b>40–48:</b> 3 preguntas, ALE, 8 pasos, Ca &gt; Cr &gt; Cs, técnicas, matriz",
          "<b>49–52:</b> 4 objetivos, 8 pasos, ante el auditor, códigos"]),
    ]
    return [f'<div class="tema">Prioridad</div><h1>{titulo}</h1><div class="cuerpo">{ul(*xs)}</div>'
            for titulo, xs in bloques]
