# Especificación de Requisitos de Software (SRS)
## Proyecto: "Kelu: El Rojo que No Brilló"
### Animación inmersiva sobre el sistema binario de enanas marrones Kelu-1

| Versión | Fecha | Autor | Estado |
| :--- | :--- | :--- | :--- |
| 1.2 | 2026-11-29 | Felipe Lopez | Escala física y reloj orbital acelerado |

---

## 1. Introducción

### 1.1 Propósito
Este documento especifica los requisitos funcionales y no funcionales para la creación de una animación inmersiva de aproximadamente 60 segundos de duración sobre el sistema binario de enanas marrones **Kelu-1**. La animación será producida íntegramente mediante código Python y la API `bpy` de Blender en modo *headless* (sin interfaz gráfica), y estará narrada por una voz humana grabada externamente.

### 1.2 Alcance
El producto final será un archivo de video **MP4 (H.264)** que combina:
- Una secuencia visual 3D renderizada en Blender.
- Una pista de audio (narración y ambiente) producida externamente en un DAW.
- Un medidor de "velocidad de reproducción" visible en pantalla durante la fase final.

El proyecto **no** incluye la generación de imágenes o videos mediante inteligencia artificial. Toda la geometría, iluminación y movimiento serán generados proceduralmente mediante código.

### 1.3 Definiciones y Acrónimos
- **SRS:** Software Requirements Specification.
- **bpy:** Módulo de Python que expone la API de Blender.
- **Headless:** Ejecución de Blender sin interfaz gráfica (`blender --background`).
- **AU / UA:** Unidad Astronómica (distancia media Tierra-Sol).
- **DAW:** Digital Audio Workstation.
- **FPS:** Frames por segundo.

---

## 2. Descripción General

### 2.1 Perspectiva del Producto
El proyecto es una pieza de **comunicación científica creativa** destinada al concurso "Chile Re-Descubre". Se ejecutará en un entorno de cómputo con recursos limitados (PC personal de gama baja/media), por lo que la eficiencia del pipeline de render es un requisito crítico. No existirá una interfaz de usuario interactiva para el espectador; el producto es un video lineal de reproducción pasiva.

### 2.2 Funciones Principales
1.  **Inicio en el 15 de marzo de 1997** con estados planetarios calculados astronómicamente y un plano inicial junto a la Tierra.
2.  **Navegación de cámara** desde la Tierra a un plano general del Sistema Solar y, respetando la distancia real, hasta Kelu-1.
3.  **Animación orbital** del Sistema Solar y de Kelu-1 en una escala común de UA, con el tiempo acelerado desde el inicio.
4.  **HUD (Heads-Up Display)** con el ritmo de tiempo simulado y el hito de dos órbitas de Neptuno.
5.  **Renderizado** de la secuencia a un archivo MP4.

### 2.3 Características de los Usuarios
- **Productor/Ejecutor:** Un único desarrollador (tú), con conocimientos de Python y acceso a Blender en línea de comandos.
- **Audiencia:** Público general del concurso, que visualizará el video final en un navegador o reproductor multimedia.

### 2.4 Restricciones Generales
- **Hardware:** PC de recursos limitados; se debe priorizar el renderizado por CPU o GPU de gama baja.
- **Software:** Blender instalado y accesible desde la CLI. No se utilizará la interfaz gráfica para el render final.
- **Formato:** Duración objetivo de 60 segundos; salida en MP4 (H.264).
- **Audio:** Producido externamente; el video se entregará sin audio o con una pista de referencia para sincronización.
- **Contenido:** Sin uso de imágenes o videos generados por IA.

---

## 3. Requisitos Funcionales (RF)

### RF-01: Configuración del Entorno y Ejecución Headless
- **Descripción:** El sistema debe ser capaz de ejecutarse mediante el comando `blender --background --python main.py`.
- **Criterio de aceptación:** El script `main.py` se ejecuta sin errores en un entorno sin interfaz gráfica y produce una salida de video o una secuencia de frames.

### RF-02: Efeméride y estado orbital inicial (1997-03-15)
- **Descripción:** El Sistema Solar inicia el 15 de marzo de 1997 a las 00:00 UTC. Los estados heliocéntricos iniciales de posición y velocidad de los planetas se calculan con Astropy para esa época.
- **Herramienta:** `astropy.coordinates.get_body_barycentric_posvel`, `astropy.units` y las constantes gravitacionales de Astropy.
- **Criterio de aceptación:** Las órbitas analíticas deben reconstruir los estados iniciales de Astropy y conservar semiejes y períodos compatibles con las órbitas planetarias reales. La extrapolación secular se documenta como modelo kepleriano de dos cuerpos, no como efeméride de navegación.

### RF-03: Posicionamiento de Kelu-1
- **Descripción:** El sistema debe ubicar el objeto Kelu-1 en las coordenadas astronómicas correctas.
- **Datos de entrada:**
    - **Ascensión Recta (RA):** 13h 05m 40.196s (J2000.0)
    - **Declinación (Dec):** −25° 41′ 05.99″ (J2000.0)
    - **Constelación:** Hidra
- **Criterio de aceptación:** Kelu-1 aparece en su dirección J2000 y a 18,6 pc del Sol, en la misma escala espacial que el Sistema Solar. No se inventa movimiento propio.

### RF-04: Secuencia de Cámara y tiempo simulado
La cámara debe seguir esta secuencia narrativa, con duraciones aproximadas:

| Fase | Descripción | Tiempo estimado |
| :--- | :--- | :--- |
| **F1: Inicio** | La cámara parte junto a la Tierra, muestra el Sol a corta distancia y se aleja hasta un plano del Sistema Solar. | 0 – 5 s |
| **F2: Traslaciones** | El reloj acelera; los planetas orbitan en escala física. Neptuno completa dos períodos antes de la salida hacia Kelu-1. | 0 – 35 s |
| **F3: Borde y giro** | La cámara llega al borde exterior del Sistema Solar y orienta la vista hacia Kelu-1. | 35 – 37,5 s |
| **F4: Travesía interestelar** | La cámara recorre la distancia real de ~18,6 pc hasta Kelu-1; no se presenta como tiempo de viaje físico. | 37,5 – 45 s |
| **F5: Sistema binario** | Plano general del binario durante varias revoluciones simuladas y acercamiento final a una enana marrón. | 45 – 60 s |

El reloj simulado parte del instante de 1997, acelera suavemente durante 5 s y
luego mantiene un ritmo que permite dos revoluciones de Neptuno hasta el
fotograma 840. El reloj sigue avanzando durante la travesía y la órbita de
Kelu-1; no se altera su período orbital para ajustarlo a un medidor decorativo.

### RF-05: Simulación de la Órbita Binaria
- **Descripción:** El sistema debe animar la órbita de Kelu-1A y Kelu-1B utilizando los siguientes parámetros físicos:
    - **Semieje mayor:** 6.4 UA (con incertidumbre de +2.4/-1.3 UA).
    - **Período orbital:** ~40 años (se usará un valor de 40 años para la simulación visual).
    - **Inclinación orbital:** >81° (se usará 84.9° como referencia).
    - **Excentricidad:** 0,20 como supuesto de visualización, no como medición.
- **Criterio de aceptación:** Con 1 unidad de escena por UA, la órbita relativa mide 6,4 UA y cada componente recorre la mitad bajo la hipótesis de masas iguales. Una revolución representa 40 años simulados.

### RF-08: Escala física de astros y órbitas
- **Descripción:** La escena debe usar 1 unidad de Blender por UA. Semiejes,
  excentricidades, orientaciones y fases iniciales proceden de estados
  heliocéntricos calculados con Astropy en 1997. El Sol usa `astropy.constants.R_sun`;
  los radios ecuatoriales/polares planetarios se convierten de km a UA con
  `astropy.units`.
- **Criterio de aceptación:** La posición reconstruida en el epoch coincide con
  Astropy; Neptuno mide aproximadamente 30 UA de semieje mayor y su diámetro
  mantiene su escala física respecto a la órbita. No se agrandan los cuerpos
  para hacerlos visibles; la cámara y las guías no físicas proporcionan
  legibilidad.

### RF-06: Medidor de Velocidad de Reproducción (HUD)
- **Descripción:** Un elemento gráfico debe mostrar el ritmo del tiempo simulado
  en años por segundo, y el hito de dos órbitas de Neptuno (~330 años) antes de
  abandonar el Sistema Solar.
- **Criterio de aceptación:** La tasa indicada debe corresponder al reloj
  calculado; el hito aparece solo durante el time-lapse solar.

### RF-07: Renderizado y Exportación
- **Descripción:** El sistema debe renderizar la secuencia de frames y empaquetarla en un archivo MP4.
- **Configuración de salida:**
    - **Contenedor:** MPEG-4.
    - **Códec:** H.264.
    - **Resolución:** 1920×1080 (o 1280×720 si el rendimiento es limitado).
    - **FPS:** 24 o 30.
- **Criterio de aceptación:** Se genera un archivo `.mp4` reproducible que contiene la secuencia completa.

---

## 4. Requisitos No Funcionales (RNF)

### RNF-01: Rendimiento y Eficiencia
- El script debe evitar el uso de `bpy.ops` en bucles; se priorizará el acceso directo a datos mediante `bpy.data` para reducir el tiempo de ejecución.
- Se recomienda renderizar a una **secuencia de imágenes PNG** y luego unirlas con FFmpeg, para permitir la reanudación en caso de interrupción.

### RNF-02: Mantenibilidad y Modularidad
- El código debe estar organizado en módulos separados:
- Cada módulo debe poder probarse de forma independiente en modo headless.

### RNF-03: Compatibilidad
- El código debe ser compatible con **Blender 4.x** (idealmente 4.2 LTS o superior) y **Python 3.10+**.
- Las dependencias externas (`astropy`, `numpy`) deben instalarse en el entorno de Python de Blender o en un entorno virtual separado.

### RNF-04: Fidelidad Científica
- Los estados iniciales y conversiones de unidades deben calcularse con Astropy. Los radios planetarios y demás datos que Astropy no proporcione deben provenir de fuentes verificables (NASA/NSSDC, SIMBAD o publicaciones revisadas por pares).
- Las libertades artísticas (colores, iluminación) deben ser claramente distinguibles de los datos científicos en la documentación del proyecto.
- La propagación kepleriana de varios siglos debe identificarse como aproximación de dos cuerpos, sin perturbaciones N-cuerpos.

### RNF-05: Calidad Visual
- La animación debe tener una estética coherente y profesional, adecuada para un concurso de divulgación científica.
- El HUD debe ser legible y no intrusivo.

---

## 5. Arquitectura del Sistema


### 5.2 Flujo de Datos
1.  `config.py` define epoch, radios de referencia, parámetros orbitales y storyboard.
2.  `cielo.py` usa Astropy para construir estados heliocéntricos en el epoch, obtener órbitas keplerianas y convertir dimensiones a AU.
3.  `camara.py` calcula el reloj acelerado y rebasa ambos sistemas respecto a la cámara sin alterar sus distancias.
4.  `kelu.py` crea cuerpos con dimensiones físicas y anima el sistema binario.
5.  `render.py` recorre los frames, aplica la configuración de render y guarda los archivos.

---

## 6. Restricciones de Diseño

- **Sin interfaz gráfica:** Todo el flujo de trabajo debe ser scriptable. No se permite la intervención manual en la GUI de Blender para el render final.
- **Sin assets externos:** No se utilizarán modelos 3D, texturas o imágenes descargadas de internet; toda la geometría debe ser procedural.
- **Audio externo:** El video se renderizará sin audio. La sincronización con la narración se realizará en postproducción.
- **Tiempo de render:** Dado el hardware limitado, se debe optimizar la escena (baja poligonización, iluminación simple, muestras de render moderadas).

---

## 7. Entregables

| Entregable | Descripción | Formato |
| :--- | :--- | :--- |
| **E1: Código fuente** | Repositorio con los módulos Python y el script `main.py`. | `.py` |
| **E2: Video animado** | Secuencia visual completa sin audio. | `.mp4` (H.264) |
| **E3: Documento de diseño** | Breve explicación de la arquitectura y las decisiones técnicas. | `.md` / `.pdf` |
| **E4: Ficha científica** | Documento con los datos astronómicos utilizados y sus fuentes. | `.md` / `.pdf` |

---

## 8. Criterios de Aceptación Globales

1.  El video final tiene una duración de **60 ± 2 segundos**.
2.  La secuencia visual sigue el guion descrito en **RF-04** sin cortes abruptos no intencionados.
3.  El estado inicial corresponde al 15 de marzo de 1997 y las órbitas planetarias parten de los vectores de posición/velocidad de Astropy.
4.  El medidor de velocidad es visible y cambia durante la fase final.
5.  El archivo MP4 se reproduce sin errores en reproductores estándar (VLC, navegador).
6.  El código se ejecuta de principio a fin sin intervención manual en un entorno headless.

---

## 9. Anexos

### Anexo A: Datos Científicos de Kelu-1 (Resumen)
| Parámetro | Valor | Fuente |
| :--- | :--- | :--- |
| Tipo | Sistema binario de enanas marrones (L2 + L4) | Dupuy et al. |
| Distancia | ~61 años luz (18.6 pc) | Dahn et al. (2002) |
| Constelación | Hidra | SIMBAD |
| RA (J2000) | 13h 05m 40.196s | SIMBAD |
| Dec (J2000) | −25° 41′ 05.99″ | SIMBAD |
| Semieje mayor | 6.4 +2.4/−1.3 UA | Stumpf et al. |
| Período orbital | ~40 años (38 +8/−6) | Stumpf et al. |
| Inclinación | >81° (84.9° +1°) | Stumpf et al. |
| Rotación (variabilidad) | 1.8 horas | Clarke et al. (2002) |

### Anexo B: Referencias Técnicas
- **Blender Headless:** Documentación oficial de `blender --background` y `bpy`.
- **Astropy:** `astropy.coordinates.get_body`, `EarthLocation`, `SkyCoord`.
- **FFmpeg:** Configuración de `scene.render.ffmpeg.format = 'MPEG4'` y `codec = 'H264'`.
- **Orbital Mechanics:** `orbitronomy` (librería opcional para integración con Blender).

---

*Fin del documento.*
