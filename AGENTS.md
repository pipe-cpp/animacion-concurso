# AGENTS.md

## Propósito del repositorio

Este proyecto genera una animación científica procedural de 60 segundos sobre
Kelu-1, un sistema binario de enanas marrones. La salida principal es
`output/kelu_el_rojo_que_no_brillo.mp4`, aunque el render también puede producir
una secuencia de PNG reiniciable.

Todo el contenido visual se crea con Python y la API `bpy` de Blender:
**no deben añadirse modelos 3D, texturas, fotografías, vídeos ni otros assets
externos**. El audio no forma parte del pipeline y se mezcla fuera de Blender.

El público objetivo es general y el producto se presenta como divulgación
científica creativa. Las simplificaciones visuales deben mantenerse separadas
de los datos medidos y documentadas.

## Contexto técnico

- Lenguaje: Python 3.10 o superior dentro del entorno de Blender.
- Motor objetivo: Blender 4.x, preferentemente 4.2 LTS o posterior.
- Render: Eevee / Eevee Next en modo `--background`.
- Ejecución: los argumentos propios del proyecto deben ir después de `--`.
- Dependencias científicas: `astropy>=6.0,<8.0` y `numpy>=1.26`.
- Exportación: MP4 MPEG-4/H.264 por defecto; PNG para render por tramos.
- Resolución configurada: 1280 × 720 a 24 FPS.
- Duración configurada: 1.440 fotogramas, es decir, 60 segundos.

Instalar dependencias significa instalarlas en el Python incluido con Blender,
no únicamente en el Python del sistema. Blender no es parte de este repositorio
y puede estar disponible en una máquina de desarrollo pero no en otra.

## Comandos autorizados y validados

Desde la raíz del proyecto:

```sh
# Ejecutar pruebas puras de matemática y guion
python3 -m unittest discover -s tests -v

# Compilar sintácticamente los módulos
python3 -m compileall -q .

# Render completo
blender --background --python main.py -- --output-dir output

# Vista previa rápida
blender --background --python main.py -- --preview --output-dir output-preview

# Secuencia PNG completa
blender --background --python main.py -- --frames --output-dir output

# Reanudar o sustituir un tramo PNG
blender --background --python main.py -- \
  --frames --start-frame 721 --end-frame 1440 --output-dir output
```

Al trabajar en entornos sin Blender instalado, no afirmes que el render fue
validado. Ejecuta primero las pruebas de Python y registra explícitamente la
limitación.

## Arquitectura del repositorio

### `main.py`

Punto de entrada headless. Debe:

1. Analizar únicamente los argumentos posteriores al separador `--`.
2. Verificar Blender 4.0 o posterior.
3. Calcular el cielo.
4. Limpiar objetos de `bpy.data`.
5. Construir el mundo, la cámara y los elementos procedurales.
6. Aplicar el compositor y lanzar el render.

Evitar cambios que dependan de operadores interactivos o de selección manual.
Preferir `bpy.data` y operaciones directas. No introducir una interfaz gráfica.

### `config.py`

Única fuente compartida para datos narrativos y parámetros:

- dimensiones y FPS;
- fases de la animación;
- instante y ubicación de observación;
- coordenadas y distancia de Kelu-1;
- parámetros orbitales;
- planetas y paleta;
- radios ecuatoriales/polares documentados;
- escala de escena (1 unidad de Blender por UA).

Si una constante se usa en más de un módulo, considerarla primero candidata a
colocarla aquí. Mantener los `dataclass` y las funciones pequeñas e inmutables.

### `cielo.py`

Calcula posiciones astronómicas y deriva órbitas planetarias con Astropy:

- marco horizontal local en coordenadas altitud/azimut;
- instante fijo del 15 de marzo de 1997 a las 00:00 UTC;
- observatorio La Silla;
- estados heliocéntricos ICRS de posición/velocidad en el epoch;
- semieje, excentricidad, plano, fase y período osculantes;
- dirección J2000 de Kelu-1 y conversión de radios km → AU.

Consultar el ephemeris integrado `builtin` únicamente en la fecha inicial.
Derivar las órbitas keplerianas de dos cuerpos desde esos vectores para evitar
extrapolar la efeméride fuera de su intervalo de validez. No sustituir los
valores por órbitas uniformes o escalas comprimidas. El código debe producir
un error accionable si faltan Astropy o NumPy.

Las coordenadas de escena usan el sistema local diestro:
`+X` este, `+Y` norte y `+Z` arriba.

### `camara.py`

Contiene la coreografía a escala real, el origen flotante y las funciones
puras del reloj:

- conversión de tiempo a fotograma;
- fase actual;
- años simulados por fotograma;
- velocidad real indicada por el HUD;
- recentrado de ambos sistemas alrededor de la cámara.

Las posiciones globales deben calcularse en doble precisión y rebajarse a un
origen local antes de asignarlas a Blender. En el fotograma 840, Neptuno debe
haber completado exactamente dos períodos; el reloj continúa avanzando después
de ese punto. Cualquier cambio debe preservar los 1.440 fotogramas y las fases
inclusivas y consecutivas.

### `kelu.py`

Construye en escala física:

- Sol y planetas con radios reales en AU;
- órbitas del Sistema Solar provenientes de Astropy;
- binario Kelu-1A/Kelu-1B y elipse relativa;
- rótulos científicos;
- título y tarjeta de capítulo;
- HUD de velocidad.

No se deben escalar los cuerpos o distancias para facilitar la lectura. Los
trazos de las órbitas y los rótulos sí son guías visuales no físicas y deben
mantenerse distinguibles de la geometría astronómica.

### `stars.py`

Genera un campo estelar determinista como malla procedural. El número y la
distribución aleatoria no deben depender del entorno. La semilla actual es
`19970315`. Los planetas visibles pertenecen al modelo físico, no a marcadores
auxiliares.

### `render.py`

Configura Eevee, la resolución, el timeline y la salida:

- PNG numerados con `--frames`;
- MP4 H.264/MPEG-4 en ejecución normal;
- rango configurable de fotogramas;
- validación de rangos antes de invocar el render.

No cambiar silenciosamente la ruta, resolución, FPS o extensión.

### `tests/test_scene_math.py`

Pruebas unitarias que no requieren Blender ni render. Cubren estados orbitales,
conversión de dimensiones, períodos keplerianos, reloj acelerado y guion.

Estas pruebas pueden ejecutarse fuera de Blender, con Astropy y NumPy instalados
en el intérprete de Python utilizado.

## Guion visual y fotogramas

Las fases compartidas con `PHASES` son:

| Fotogramas | Fase |
| ---: | --- |
| 1–48 | 1997 · Inicio: Tierra y acercamiento al Sol |
| 49–840 | Vueltas planetarias |
| 841–900 | Borde del Sistema Solar |
| 901–1.080 | Travesía de 61 años luz |
| 1.081–1.440 | Sistema binario Kelu-1 |

En el fotograma 840 han transcurrido exactamente dos períodos de Neptuno.
Cualquier cambio de fase debe actualizar `config.py`, `camara.py`, HUD,
pruebas y documentación.

## Datos científicos y libertad artística

Mantener sincronizados:

- `srs.md`: requisitos originales, alcance y criterios de aceptación;
- `FICHA_CIENTIFICA.md`: datos físicos, fuentes y límites;
- `README.md`: ejecución y descripción operativa;
- estados Astropy de 1997 y geometría en AU.

Valores de referencia vigentes:

- Kelu-1: RA 13 h 05 min 40.196 s, Dec −25° 41′ 05.99″, ~61 ly.
- Observatorio La Silla: −29.26°, −70.73°, 2.400 m.
- Instante: 1997-03-15 00:00 UTC.
- Orbita relativa: 6.4 UA, 40 años, 84.9°, excentricidad visual 0.20.
- El semieje relativo visual reparte la órbita entre componentes de igual masa.

La excentricidad y orientación orbital incompletas de Kelu-1, la estimación de
un radio de Júpiter por enana marrón, el brillo, los colores y la propagación
kepleriana de siglos son supuestos o simplificaciones. Deben quedar señalados
en la documentación. Las distancias y los radios de escena no son recursos
artísticos y no deben alterarse.

Antes de entregar datos nuevos o corregir fuentes científicas, verificar que
disponen de referencia primaria o publicación revisada por pares. Completar
DOI o enlaces bibliográficos verificables cuando estén disponibles.

## Convenciones de código

- Mantener el español existente en nombres visibles, documentación y mensajes
  orientados al usuario.
- Usar nombres técnicos en inglés solo donde sea apropiado por `bpy`,
  Blender o Python.
- Usar `snake_case` en funciones y variables; clases y datos con nombres claros.
- Mantener `dataclass(frozen=True)` para estructuras de configuración/lectura
  que no deban mutar.
- Añadir docstrings en funciones públicas y en lógica científica no obvia.
- Comentar solo una aclaración que el código no pueda expresar por sí mismo.
- Importar `bpy`, `mathutils`, Astropy y NumPy de forma diferida o explícita
  según corresponda. Esto permite que las pruebas matemáticas funcionen fuera
  de Blender.
- Evitar `bpy.ops` en bucles y transformaciones dependientes de selección.
- Evitar funciones que crean datos globales implícitos o dependen de un estado
  de escena desconocido.
- No eliminar ni modificar objetos ajenos a la tarea: `main.py` sí limpia la
  escena completa por diseño al iniciar.

## Procedimiento para cambios

1. Inspeccionar primero `git status` y leer los módulos relacionados.
2. Hacer cambios pequeños y coherentes.
3. Mantener los contratos de funciones y las constantes compartidas.
4. Añadir o actualizar tests focalizados cuando cambie una fórmula, fase,
   etiqueta o escala.
5. Ejecutar las pruebas Python sin Blender.
   Astropy y NumPy deben estar disponibles en ese intérprete.
6. Si Blender está disponible, ejecutar al menos un render de vista previa.
7. Si la salida visual cambia, comprobar por tramos antes de renderizar los
   1.440 fotogramas completos.
8. Informar claramente si no pudo validarse con Blender o un render completo.

Para cambios científicos:

- actualizar `config.py` como origen de valores;
- añadir o ajustar una prueba si el comportamiento es cuantificable;
- actualizar `FICHA_CIENTIFICA.md`;
- mencionar incertidumbres y límites;
- no representar incertidumbre no documentada como dato medido.

Para cambios de storyboard:

- actualizar `camara.py`, `kelu.py`, `config.py` y `test_scene_math.py`;
- validar los límites de `PHASES`;
- revisar título, plano real del Sistema Solar, travesía, binario y HUD;
- verificar que no exista un salto visual no previsto.

Para cambios de render:

- validar resolución, FPS, rango y formato;
- comprobar la ruta de salida;
- preservar MP4 H.264 como salida normal;
- preservar PNG como mecanismo de reanudación;
- no eliminar ni sobrescribir artefactos sin comprobar el alcance solicitado.

## Pruebas mínimas

Ejecutar al menos:

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

Cuando haya Blender disponible, ejecutar el caso mínimo:

```sh
blender --background --python main.py -- \
  --preview --output-dir output-preview
```

La prueba de render debe producir un archivo o una secuencia y finalizar sin
errores de `bpy`, Astropy o FFmpeg.

No se debe asumir que las cachés `__pycache__/` forman parte del código fuente.
No añadir artefactos de render, cachés, archivos temporales ni la carpeta
`output-preview/` al control de cambios salvo que el usuario lo solicite
explícitamente.

## Salidas y artefactos

- Archivo final normal:
  `output/kelu_el_rojo_que_no_brillo.mp4`.
- Secuencia PNG:
  `output/frames/kelu_0001.png` y sucesivos con numeración Blender.
- Vistas previas:
  preferiblemente en una carpeta de salida separada, por ejemplo
  `output-preview/`.

Antes de borrar cualquier salida, identificar el objetivo exacto y confirmar que
está dentro del alcance. No usar borrado recursivo amplio ni limpiar el
repositorio completo para resolver un problema de render.

## Criterios de aceptación generales

- Duración final: 60 ± 2 segundos.
- Timeline completo: 1.440 fotogramas a 24 FPS.
- Resolución normal: 1280 × 720.
- 1 unidad de Blender por UA, incluyendo Sol, planetas y órbita relativa de Kelu-1.
- Ejecución headless sin intervención manual.
- Posiciones planetarias generadas localmente con Astropy.
- Kelu-1 situado según las coordenadas documentadas.
- Sistema binario visible en la fase de revelación.
- HUD legible y progresivo durante la fase final.
- MP4 reproducible en reproductores estándar.
- Sin assets externos ni audio generado por el proyecto.
- Geometría planetaria y solar sin amplificación artificial.
- Dos períodos keplerianos de Neptuno completados antes de salir hacia Kelu-1.
- Libertades artísticas y límites de propagación identificados como tales.
