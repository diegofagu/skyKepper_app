# SkyKeeper

SkyKeeper es un proyecto académico que busca facilitar la clasificación preliminar
de imágenes astronómicas mediante una interfaz accesible. La aplicación permite
cargar una imagen, agregar metadatos opcionales y consultar la respuesta de un
servicio de clasificación.

El desarrollo toma como base el ejemplo docente `simple-crud-django`. Para esto,
se reemplazó el dominio de películas por solicitudes de clasificación, manteniendo
los formularios, las vistas y la organización de Django.

## Estado del proyecto

La versión actual incluye la aplicación web, las validaciones de entrada, la
consulta por sesión y la comunicación preparada para un servicio externo del
modelo. Todavía no incluye un modelo entrenado conectado. Si ese servicio no está
configurado, se informa que el modelo no está disponible y no se presentan
predicciones ni puntuaciones inventadas.

Por otra parte, la propuesta móvil está representada mediante mockups con
navegación en [Figma](https://www.figma.com/design/h2OAyDsOvCsPrAHztZGe0B/).
Estas pantallas utilizan datos de ejemplo y todavía no están conectadas a la API.

## Funciones de la aplicación

- Cargar una imagen PNG o JPEG válida de hasta 5 MiB.
- Revisar su vista previa antes de enviarla.
- Agregar la fecha de observación, el instrumento y la procedencia, cuando estén disponibles.
- Autorizar de forma opcional la conservación de la imagen y sus metadatos.
- Solicitar una clasificación y consultar su estado desde la misma sesión.
- Mostrar la clase, las cinco puntuaciones y la versión del modelo cuando se recibe una respuesta válida.
- Informar los errores de validación, conexión o respuesta del servicio.

Se mantiene el alcance original de carga y consulta. No se incorporan cuentas,
un historial general, edición o eliminación de solicitudes, ni asignación manual
de clases.

| Clase | Descripción |
| --- | --- |
| AGN | Núcleos galácticos activos. |
| SN | Supernovas. |
| VS | Estrellas variables. |
| Asteroids | Candidatos a asteroides. |
| Bogus | Artefactos o detecciones espurias que pueden parecer un objeto astronómico sin serlo. |

Los resultados requieren una revisión especializada. Las puntuaciones no se
presentan como probabilidades científicamente confirmadas y la aplicación no
determina órbitas, tamaños ni riesgo de impacto.

## Requisitos

Se necesita Python 3.10 o superior y acceso a Internet para instalar las
dependencias. El proyecto utiliza Django 5.2.19, Pillow y SQLite. La interfaz se
construye con plantillas HTML, CSS y JavaScript. Las dependencias se encuentran
en [requirements.txt](requirements.txt).

## Instalación y ejecución local

Abre una terminal en esta carpeta, donde se encuentra `manage.py`.

### macOS o Linux

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

### Windows con PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Después de iniciar el servidor, abre <http://127.0.0.1:8000/>. Para detenerlo,
utiliza `Control+C` en la terminal. No es necesario crear una cuenta.

En macOS también se puede utilizar el script incluido:

```sh
zsh iniciar.command
```

Este script crea el entorno virtual cuando no existe, instala las dependencias,
aplica las migraciones e inicia el servidor local.

## Cómo utilizar SkyKeeper

1. Selecciona una imagen PNG o JPEG de hasta 5 MiB y revisa su vista previa.
2. Completa los metadatos si los tienes. La fecha no puede estar en el futuro; el instrumento y la procedencia admiten hasta 150 caracteres cada uno.
3. Marca la autorización únicamente si deseas conservar la imagen y sus metadatos. La opción está desmarcada por defecto.
4. Selecciona **Solicitar clasificación** y espera la respuesta del servidor.
5. Revisa el estado. Si se recibió una clasificación válida, se muestran la clase, las puntuaciones y la versión del modelo.

La consulta queda vinculada a la sesión del navegador que realizó la carga.
Conocer el identificador de una solicitud no permite consultarla desde otro
navegador o desde una sesión diferente. Si se pierde esa sesión, la aplicación
no ofrece una función para recuperar sus solicitudes.

## Conservación de los datos

Si el usuario autoriza la conservación, la imagen se guarda en `media/` y sus
metadatos en `db.sqlite3`. En caso contrario, la imagen se procesa temporalmente
y los metadatos no se guardan con la solicitud. La base conserva su ficha técnica
y, cuando existe una respuesta válida, la clase, las puntuaciones y la versión
del modelo.

Estos archivos se generan al utilizar la aplicación. No se necesita una base de
datos con registros de ejemplo para iniciar el proyecto.

## Conexión con el servicio del modelo

El servicio se ejecuta por separado y debe estar disponible antes de realizar
una clasificación real. La aplicación utiliza estas variables de entorno:

| Variable | Uso |
| --- | --- |
| `SKYKEEPER_MODEL_URL` | Dirección del servicio del modelo. Si está vacía, la solicitud queda en estado `unavailable`. |
| `SKYKEEPER_MODEL_TOKEN` | Token opcional enviado al servicio como `Authorization: Bearer`. |
| `DJANGO_SECRET_KEY` | Clave de Django. Existe un valor de respaldo para el prototipo local. |
| `DJANGO_DEBUG` | Activa la depuración con `1` y la desactiva con otro valor. Por defecto utiliza `1`. |

Por ejemplo, en macOS o Linux, con el entorno virtual activo:

```sh
export SKYKEEPER_MODEL_URL="http://127.0.0.1:9000/predict"
python manage.py runserver 127.0.0.1:8000
```

En PowerShell:

```powershell
$env:SKYKEEPER_MODEL_URL = "http://127.0.0.1:9000/predict"
python manage.py runserver 127.0.0.1:8000
```

La dirección anterior representa un servicio local de ejemplo; estos comandos
no crean ese servicio. Para una dirección externa se exige HTTPS. HTTP solo se
admite cuando el modelo se encuentra en `localhost` o `127.0.0.1`.

### Datos enviados al modelo y respuesta esperada

Django envía una petición POST con formato `multipart/form-data`, que contiene
`image`, `request_id` y `metadata`. Este último campo es un JSON con `observed_on`,
`instrument` y `source`.

El servicio debe responder con el mismo UUID que recibió. El siguiente ejemplo
solo representa el formato esperado; no corresponde a una predicción real:

```json
{
    "request_id": "00000000-0000-4000-8000-000000000001",
    "predicted_class": "Asteroids",
    "model_version": "DEMO-1.0",
    "scores": {
        "AGN": 0.12,
        "SN": 0.08,
        "VS": 0.10,
        "Asteroids": 0.64,
        "Bogus": 0.06
    }
}
```

La respuesta debe incluir las cinco clases con valores finitos entre 0 y 1, cuya
suma sea 1 con una tolerancia de 0.001. La clase estimada debe coincidir con una
de las puntuaciones máximas y la versión del modelo debe ser un texto no vacío
de hasta 100 caracteres. La respuesta no puede superar 1 MiB.

El procesamiento actual es síncrono: Django espera la respuesta del modelo antes
de responder al cliente. El tiempo configurado en `config/settings.py` es de
**60 segundos**. La ampliación a un minuto que aparece en el diagrama de la
propuesta todavía no se ha aplicado al código.

El servicio debe utilizar el preprocesamiento correspondiente al modelo entrenado.
SkyKeeper envía la imagen validada, pero no divide paneles ni adapta por sí solo
las imágenes de un conjunto de datos astronómico.

## API de la aplicación

| Método | Ruta | Función |
| --- | --- | --- |
| GET | `/` | Mostrar el formulario de carga. |
| POST | `/` | Procesar el formulario cuando no se utiliza JavaScript. |
| POST | `/api/solicitudes/` | Crear una solicitud mediante la API. |
| GET | `/solicitudes/<uuid>/` | Mostrar su estado y el resultado en la interfaz web. |
| GET | `/api/solicitudes/<uuid>/` | Consultar la solicitud en formato JSON. |
| GET | `/solicitudes/<uuid>/imagen/` | Consultar la imagen si se autorizó su conservación. |

El envío a `/api/solicitudes/` recibe `image`, `observed_on`, `instrument`, `source`
y `retain_input` como campos de formulario. Solo la imagen es obligatoria. Si se
autoriza la conservación, `retain_input` puede enviarse como `on`; en caso contrario,
se omite. Este contrato es distinto del que Django utiliza para llamar al modelo.

La respuesta incluye `request_id`, `status`, `predicted_class`, `model_version`,
`scores`, `elapsed_ms`, `error_code`, `message` y `result_url`. Cuando no hay una
predicción válida, no se presentan una clase ni puntuaciones del modelo.

| Estado | Significado |
| --- | --- |
| `processing` | Estado inicial mientras se procesa la solicitud. |
| `completed` | Se recibió una respuesta válida con sus cinco puntuaciones. |
| `unavailable` | El servicio del modelo no está configurado. |
| `failed` | Hubo una falla de conexión, tiempo de espera, configuración o respuesta. |

HTTP 201 confirma que se creó una solicitud, incluso si el modelo no está
disponible. Para conocer el resultado se debe revisar `status`. Las entradas
inválidas reciben HTTP 400, los envíos sin un token CSRF válido reciben HTTP 403
y las consultas sin acceso en esa sesión reciben HTTP 404. El detalle no admite
POST, PUT, PATCH ni DELETE.

Para una futura interfaz móvil web se propone compartir el mismo origen del
servidor, obtener el token CSRF mediante el formulario y conservar las cookies
de sesión. La aplicación actual no incluye autenticación por token de usuario
ni sincronización de solicitudes entre dispositivos.

## Organización del proyecto

| Archivo o carpeta | Responsabilidad |
| --- | --- |
| `config/` | Configuración general y rutas del proyecto. |
| `apps/classifications/models.py` | Solicitudes y puntuaciones que se guardan en la base de datos. |
| `apps/classifications/forms.py` | Validación de la imagen y los metadatos. |
| `apps/classifications/views.py` | Recepción de peticiones y preparación de respuestas HTML o JSON. |
| `apps/classifications/services.py` | Coordinación del procesamiento y del registro del resultado. |
| `apps/classifications/inference.py` | Comunicación con el servicio del modelo y validación de su respuesta. |
| `apps/classifications/urls.py` | Rutas de carga y consulta. |
| `apps/classifications/migrations/` | Creación de las tablas de la aplicación. |
| `apps/classifications/tests.py` | Pruebas del flujo, las validaciones y el cliente del modelo. |
| `templates/` | Pantallas web de carga y resultado. |
| `static/` | Estilos, vista previa y envío del formulario mediante JavaScript. |
| `iniciar.command` | Preparación e inicio local en macOS. |

## Comprobación del funcionamiento

Con el entorno virtual activo, ejecuta los siguientes comandos desde esta carpeta:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test apps.classifications --verbosity 2
```

Las pruebas utilizan imágenes y respuestas controladas para comprobar las
validaciones, el consentimiento, la consulta por sesión y el manejo de errores.
También comprueban las cinco puntuaciones cuando el modelo responde correctamente.
Esto permite verificar el software sin depender de un modelo conectado, pero no
demuestra su precisión científica.

## Prototipo móvil y siguientes etapas

El prototipo de Figma incluye inicio, carga, revisión, resultado e información,
junto con los estados de procesamiento, indisponibilidad y error de comunicación.
También presenta ejemplos de formato incorrecto, exceso de tamaño y fecha futura.
Las conexiones permiten revisar el recorrido antes de implementar la interfaz.

Como siguientes etapas se considera conectar y evaluar el modelo entrenado,
implementar la interfaz móvil aprobada y comprobar su integración con el servidor.
La configuración actual está preparada para ejecutarse de forma local. Para un
despliegue público se deben revisar la clave de Django, el modo de depuración,
los dominios permitidos, HTTPS, los archivos estáticos y el almacenamiento de datos.
