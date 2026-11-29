# Especificación de Requisitos de Software (SRS)
## Proyecto: "Kelu: El Rojo que No Brilló"
### Animación inmersiva sobre el sistema binario de enanas marrones Kelu-1

| Versión | Fecha | Autor | Estado |
| :--- | :--- | :--- | :--- |
| 1.1 | 2026-11-29 | Felipe Lopez | Implementado: escala solar compuesta |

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
1.  **Simulación del cielo nocturno del 15 de marzo de 1997** desde una ubicación en Chile, con posiciones planetarias calculadas astronómicamente.
2.  **Navegación de cámara** desde una vista terrestre (estilo planetario) hasta la posición de Kelu-1, pasando por una vista general del Sistema Solar y culminando en un primer plano del sistema binario.
3.  **Animación orbital** de las dos enanas marrones (Kelu-1A y Kelu-1B) con una progresión temporal que se acelera al final.
4.  **HUD (Heads-Up Display)** con un medidor de velocidad de reproducción del tiempo.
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

### RF-02: Módulo de Cielo Astronómico (Fecha 1997-03-15)
- **Descripción:** El sistema debe generar una representación visual del cielo nocturno correspondiente al **15 de marzo de 1997**, con las posiciones de los planetas del Sistema Solar calculadas para esa fecha y una ubicación de observación en Chile (ej. Observatorio La Silla: Latitud ≈ -29.26°, Longitud ≈ -70.73°).
- **Herramienta:** `astropy.coordinates.get_body` y `EarthLocation` para obtener las coordenadas ecuatorianas (RA/Dec) de los planetas en la fecha especificada.
- **Criterio de aceptación:** Las posiciones de los planetas en la escena coinciden con las efemérides calculadas por Astropy dentro de un margen de error visual aceptable (±1°).

### RF-03: Posicionamiento de Kelu-1
- **Descripción:** El sistema debe ubicar el objeto Kelu-1 en las coordenadas astronómicas correctas.
- **Datos de entrada:**
    - **Ascensión Recta (RA):** 13h 05m 40.196s (J2000.0)
    - **Declinación (Dec):** −25° 41′ 05.99″ (J2000.0)
    - **Constelación:** Hidra
- **Criterio de aceptación:** Kelu-1 aparece en la escena en la posición relativa correcta respecto a las estrellas de fondo y los planetas.

### RF-04: Secuencia de Cámara (Guion Visual)
La cámara debe seguir la siguiente secuencia narrativa, con duraciones aproximadas:

| Fase | Descripción | Tiempo estimado |
| :--- | :--- | :--- |
| **F1: Búsqueda** | Vista desde la Tierra (estilo Stellarium). La cámara explora el cielo sin un objetivo visible. | 0 – 9 s |
| **F2: Foco** | La cámara se detiene y hace foco en la región de Hidra donde se encuentra Kelu-1 (aún invisible). | 9 – 10 s |
| **F3: Acercamiento lento** | La cámara avanza lentamente hacia la posición de Kelu-1. El cielo de fondo se mantiene fijo. | 10 – 25 s |
| **F4: Paso por Neptuno** | Al cruzar la órbita de Neptuno, la enana marrón comienza a insinuarse tenuemente. | ~25 – 30 s |
| **F5: Vista General** | La cámara "mira hacia atrás" y "sube", mostrando una vista general del Sistema Solar desde fuera. | 30 – 38 s |
| **F6: Regreso y Aceleración** | La cámara vuelve a su posición anterior y acelera bruscamente hacia Kelu-1. | 38 – 45 s |
| **F7: Revelación Binaria** | Primer plano de Kelu-1. Se revela que es un sistema binario (dos enanas marrones). | 45 – 50 s |
| **F8: Órbita Acelerada** | Las dos enanas marrones parecen estáticas, pero el medidor de velocidad aumenta y se hace evidente su órbita. | 50 – 60 s |

### RF-05: Simulación de la Órbita Binaria
- **Descripción:** El sistema debe animar la órbita de Kelu-1A y Kelu-1B utilizando los siguientes parámetros físicos:
    - **Semieje mayor:** 6.4 UA (con incertidumbre de +2.4/-1.3 UA).
    - **Período orbital:** ~40 años (se usará un valor de 40 años para la simulación visual).
    - **Inclinación orbital:** >81° (se usará 84.9° como referencia).
    - **Excentricidad:** Se asumirá una órbita elíptica moderada (se puede ajustar visualmente).
- **Criterio de aceptación:** La órbita visual es coherente con los parámetros y la separación angular proyectada es creíble para la distancia de 61 años luz.

### RF-08: Proporciones del Modelo Solar
- **Descripción:** La vista general del Sistema Solar debe usar semiejes mayores
  reales como entrada, comprimiendo las distancias mediante una función continua
  para que sean legibles a escala de cámara.
- **Datos de entrada:** Mercurio 0,387 UA; Venus 0,723 UA; Tierra 1 UA;
  Marte 1,524 UA; Júpiter 5,203 UA; Saturno 9,537 UA; Urano 19,191 UA;
  Neptuno 30,070 UA.
- **Escala de cuerpos:** Los radios planetarios deben conservar las relaciones
  de diámetro físico respecto al diámetro terrestre. El Sol puede usar una
  representación artística separada por legibilidad.
- **Criterio de aceptación:** Las órbitas mantienen el orden y una compresión
  monotónica realista, y Júpiter no aparece desproporcionadamente pequeño frente
  a los planetas terrestres.

### RF-06: Medidor de Velocidad de Reproducción (HUD)
- **Descripción:** Debe existir un elemento gráfico superpuesto (texto o barra) que indique la "velocidad de reproducción" del tiempo simulado. Este medidor debe:
    - Permanecer oculto o en un valor bajo (ej. "1x") durante las fases F1–F6.
    - Aumentar progresivamente durante F7–F8, mostrando valores como "10x", "100x", "1000x" o "Tiempo acelerado".
- **Criterio de aceptación:** El medidor es legible en el video final y su cambio es perceptible.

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
- Los datos astronómicos (posiciones, masas, distancias, temperaturas) deben provenir de fuentes confiables (SIMBAD, NASA/IPAC, publicaciones revisadas por pares).
- Las libertades artísticas (colores, iluminación) deben ser claramente distinguibles de los datos científicos en la documentación del proyecto.

### RNF-05: Calidad Visual
- La animación debe tener una estética coherente y profesional, adecuada para un concurso de divulgación científica.
- El HUD debe ser legible y no intrusivo.

---

## 5. Arquitectura del Sistema


### 5.2 Flujo de Datos
1.  `config.py` define la fecha (`1997-03-15`), la ubicación del observador y los parámetros orbitales.
2.  `cielo.py` usa `astropy` para calcular las coordenadas de los planetas y de Kelu-1 en la fecha dada.
3.  `camara.py` genera una secuencia de transformaciones (posición y rotación) basada en el guion visual (RF-04).
4.  `kelu.py` crea la geometría de las enanas marrones y anima su órbita.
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
3.  El cielo del 15 de marzo de 1997 es reconocible y las posiciones planetarias son correctas.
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
