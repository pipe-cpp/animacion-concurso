# Kelu: El tenue astro descubierto en Chile

Animación científica procedural de aproximadamente 60 segundos sobre el sistema
binario de enanas marrones Kelu-1. La escena se genera con Python, Astropy y
`bpy` de Blender; no usa modelos, texturas, imágenes ni vídeos externos. El
resultado se exporta sin audio para mezclar narración y ambiente posteriormente.

## Requisitos

- Blender 4.x, ejecutable como `blender`.
- Python incluido con Blender, con las dependencias de `requirements.txt`.
- FFmpeg incluido en Blender para exportar MP4/H.264.

Instala las dependencias en el intérprete de Blender, no solo en el Python del
sistema. La ubicación depende de la versión:

```sh
blender --background --python-expr "import sys; print(sys.executable)"
/ruta/a/blender/python/bin/python3.11 -m ensurepip
/ruta/a/blender/python/bin/python3.11 -m pip install -r requirements.txt
```

## Render

Desde la raíz del proyecto:

```sh
blender --background --python main.py -- --output-dir output
```

La salida es `output/kelu_el_rojo_que_no_brillo.mp4`, en H.264/MPEG-4,
1280 × 720 y 24 fps. Para revisar el movimiento a media resolución:

```sh
blender --background --python main.py -- --preview --output-dir output-preview
```

Para renderizar PNG numerados y reanudar por tramos:

```sh
blender --background --python main.py -- --frames --output-dir output
blender --background --python main.py -- \
  --frames --start-frame 721 --end-frame 1440 --output-dir output
```

El timeline completo tiene 1.440 fotogramas. No se requiere intervención en la
interfaz gráfica.

La cámara comienza junto a la Tierra, muestra el Sol a corta distancia y luego
se retira al plano general del Sistema Solar. Las órbitas se ven como guías; los
cuerpos mantienen sus tamaños físicos incluso cuando en ese encuadre son
subpíxel.

## Modelo astronómico y escala

- **Unidad de escena:** 1 unidad de Blender = 1 UA. El semieje, la excentricidad
  y la orientación de cada órbita solar se derivan de estados heliocéntricos de
  posición y velocidad calculados por Astropy para el 15 de marzo de 1997.
- **Propagación planetaria:** las órbitas se resuelven como elipses keplerianas
  de dos cuerpos usando `G` y la masa solar de Astropy. El estado inicial
  reproduce la efeméride de Astropy; su propagación evita extrapolar la
  efeméride integrada fuera de su intervalo de validez. No es una integración
  N-cuerpos: las perturbaciones planetarias acumuladas durante siglos no se
  modelan.
- **Tamaños:** el radio solar usa la constante nominal de Astropy. Los radios
  ecuatorial y polar planetarios proceden de NASA/NSSDC y se convierten de km a
  UA con Astropy. Las esferas mantienen sus dimensiones reales; el achatamiento
  se conserva donde hay radios polares documentados.
- **Kelu-1:** la distancia de 18,6 pc (aprox. 61 años luz), el semieje relativo
  de 6,4 UA y el período de 40 años se representan en la misma escala. La órbita
  reparte el semieje entre componentes de masas iguales; inclinación y
  excentricidad mantienen los supuestos declarados en la ficha científica.
- **Precisión numérica:** la cámara se desplaza en coordenadas globales de
  doble precisión y ambos sistemas se reubican alrededor de ella antes de
  entregar posiciones a Blender. Este origen flotante evita perder precisión
  al representar una travesía de millones de UA con órbitas de unas pocas UA.
- **Legibilidad:** las geometrías de los astros no se agrandan. La película
  alterna un plano general de órbitas con acercamientos de cámara; las curvas
  orbitales y rótulos son guías gráficas, no cuerpos a escala.

## Tiempo simulado y guion

El instante inicial es 1997-03-15 00:00 UTC. El tiempo simulado acelera
gradualmente durante los primeros cinco segundos y luego avanza a un ritmo
constante de aproximadamente 10 años por segundo. Cuando la cámara sale del
borde del Sistema Solar (fotograma 840, ~35 s), Neptuno ya completó dos órbitas:
han transcurrido aproximadamente 330 años. La simulación sigue avanzando
durante la travesía y la secuencia del binario; el período de Kelu-1 permanece
en 40 años simulados por revolución.

## Arquitectura

- `config.py`: instante, constantes narrativas, parámetros orbitales y radios
  físicos de referencia.
- `cielo.py`: posición de Kelu-1, estados iniciales Astropy, unidades y
  propagación kepleriana.
- `camara.py`: reloj simulado, origen flotante y coreografía a escala real.
- `kelu.py`: cuerpos, radios físicos, elipses, rótulos y HUD.
- `stars.py`: campo estelar procedural determinista de fondo.
- `render.py`: configuración Eevee y exportación MP4/PNG.
- `main.py`: montaje de escena y ejecución headless.
- `tests/test_scene_math.py`: pruebas de órbitas, tamaños, reloj y guion.

## Límites científicos

Astropy proporciona las coordenadas, la efeméride de época, unidades y
constantes físicas; no contiene mediciones de radio para cada cuerpo ni una
integración secular de los planetas durante siglos. Los radios se toman de
NASA/NSSDC. La propagación a largo plazo usa órbitas keplerianas inicializadas
con Astropy, por lo que ilustra períodos y traslaciones, no efemérides de
precisión para 2327 o fechas posteriores.

Los valores orbitales incompletos de Kelu-1 se señalan en
[FICHA_CIENTIFICA.md](FICHA_CIENTIFICA.md). En particular, el radio de cada
enana marrón se aproxima a un radio de Júpiter; la fase y orientación del
periastron no especificadas se eligen para la escena. El brillo y color
rojizos son una licencia visual: las enanas marrones emiten principalmente en
infrarrojo.

## Pruebas

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

Las pruebas usan el Python indicado en el comando y requieren Astropy y NumPy;
para el render, esas dependencias deben estar instaladas también en Blender.

Para verificar el render, utiliza el comando `--preview` de la sección Render
en un entorno con Blender y Astropy instalados.

Véase [FICHA_CIENTIFICA.md](FICHA_CIENTIFICA.md) para fuentes y supuestos.
