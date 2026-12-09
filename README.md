# Sistema de Gestión y Almacén de Fianzas
**Aduana Aérea Principal de Valencia - Departamento de Recaudación**
*Proyecto de Aplicación - Análisis de Sistemas (IUTEPI)*

## 📋 Resumen del Proyecto
Aplicación de escritorio desarrollada en Python con interfaz gráfica Tkinter y base de datos relacional SQLite. Diseñada para resguardar, clasificar y gestionar las fianzas aduaneras, cumpliendo con las limitaciones de hardware y normativas de seguridad de un entorno gubernamental cerrado (sin conexión a internet).

## ⚙️ Características y Funcionamiento
1. **Módulo de Alertas Automatizadas:**
   - Al iniciar el programa, el sistema consulta el motor de base de datos.
   - Despliega un panel con las fianzas que vencen en los próximos 30 días, facilitando los datos de contacto para la notificación oportuna.

2. **Directorio de Empresas (Gestión de Contactos):**
   - Centraliza la información (RIF, Nombre, Teléfono, Correo).
   - Implementa normalización de datos: es obligatorio registrar a la empresa antes de poder agendarle una fianza, evitando duplicidad e inconsistencias.

3. **Gestión de Fianzas (Operaciones):**
   - Agendamiento con cálculo automatizado de vencimiento a 1 año.
   - Clasificación por categorías (*Vigente, Traslado, Vencida, etc.*).
   - Inclusión de **Monto Asegurado** y **Observaciones** para mayor precisión administrativa.

## 🛡️ Seguridad, Auditoría e Integridad de Datos
Para asegurar la estabilidad en equipos de oficina y evitar pérdidas de información, el sistema incorpora normativas estrictas a nivel de motor SQLite:
- **Prevención de Pérdida de Datos (Journal Mode WAL):** Protege el archivo `.db` contra corrupción en caso de cortes de energía o cierres forzados.
- **Trazabilidad:** Cada registro guarda internamente una huella de tiempo exacta (`CURRENT_TIMESTAMP`).
- **Bloqueo por Integridad (RESTRICT):** Es imposible eliminar una empresa del directorio si tiene un historial de fianzas asociado, garantizando la preservación del archivo histórico.
- **Validación Estricta (CHECK):** El motor rechaza fechas mal formateadas o RIFs incompletos.
- **Rendimiento (INDEX):** La base de datos está indexada por fechas y RIF, reduciendo el consumo de memoria y CPU al mínimo durante las búsquedas.

## 📁 Arquitectura de Archivos
- `database.py`: Módulo backend que establece la conexión, crea las tablas con restricciones de seguridad y ejecuta las consultas CRUD.
- `main.py`: Módulo frontend (GUI) que gestiona la interacción del usuario, captura de datos y renderizado de tablas usando Tkinter.
- `fianzas_aduana.db`: Archivo único autogenerado donde se resguarda toda la información localmente.

## 🚀 Instrucciones de Ejecución
1. Copiar la carpeta del proyecto en el equipo local.
2. Asegurar que Python 3.8+ esté instalado en el sistema.
3. Abrir la terminal o consola de comandos en la ruta de la carpeta.
4. Ejecutar el comando: `python main.py`
