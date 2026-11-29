# Kelu: El tenue astro descubierto en Chile

Animación científica procedural de aproximadamente 60 segundos sobre el
sistema de enanas marrones Kelu-1. Toda la escena se construye con Python y la
API `bpy`; no utiliza imágenes, modelos ni vídeos externos. El vídeo se genera
sin audio para permitir la mezcla posterior de narración y ambiente.

## Requisitos

- Blender 4.x, ejecutable como `blender`.
- Python incluido con Blender y los paquetes `astropy` y `numpy`.
- FFmpeg incluido en la compilación de Blender para exportar MP4.

Instala las dependencias en el intérprete de Blender. La ruta exacta varía con
la versión:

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

El resultado es `output/kelu_el_rojo_que_no_brillo.mp4`, en H.264/MPEG-4,
1280 × 720 y 24 fps. Una vista previa de menor resolución:

```sh
blender --background --python main.py -- --preview --output-dir output-preview
```

Para obtener PNG numerados, que se pueden volver a renderizar o reanudar por
tramos:

```sh
blender --background --python main.py -- --frames --output-dir output
# Por ejemplo, renderiza el tramo que falta:
blender --background --python main.py -- --frames --start-frame 721 --end-frame 1440 --output-dir output
```

La secuencia queda en `output/frames/`. El programa renderiza el timeline
completo (1.440 fotogramas) por defecto; la exportación no requiere
intervención en la interfaz gráfica.

## Arquitectura

- `config.py`: fecha, ubicación, parámetros orbitales, paleta y guion temporal.
- `cielo.py`: efemérides topocéntricas de los planetas y posición de Kelu-1.
- `stars.py`: campo estelar y marcadores planetarios procedurales.
- `camara.py`: movimientos de cámara y compresión temporal de la órbita.
- `kelu.py`: sistema binario, modelo solar, rotulación y HUD.
- `render.py`: configuración Eevee y exportación MP4/PNG.
- `main.py`: montaje de escena y punto de entrada headless.

## Decisiones y límites científicos

El cielo planetario se calcula con Astropy para el 15 de marzo de 1997 a las
00:00 UTC desde el Observatorio La Silla. La hora se fija explícitamente porque
el SRS solo especificaba la fecha; las posiciones son topocéntricas y se
transforman al marco horizontal local. La rotulación de los planetas se
mantiene en la esfera celeste mientras la cámara se acerca.

Las escalas de cámara se comprimen deliberadamente para contar la historia en
un minuto. En el modelo del Sistema Solar se separan dos escalas:

- Las distancias se comprimen con una función continua de potencia que conserva
  el orden y la diferencia relativa entre los semiejes mayores de 0,387 a
  30,07 UA; no representan una escala lineal ni una escala 1:1.
- Los diámetros planetarios conservan sus proporciones físicas respecto al
  diámetro terrestre. El Sol mantiene una representación artística independiente,
  ya que combinar sin compresión su diámetro real con las distancias del modelo
  haría invisible la estructura completa.

La órbita de Kelu-1 usa 6,4 UA de semieje mayor relativo,
40 años, inclinación de 84,9° y excentricidad asumida de 0,20; se supone
igual masa para repartir la órbita entre los componentes. Los tamaños de las
enanas marrones y su brillo rojizo están exagerados como recurso visual: las
enanas marrones emiten principalmente en infrarrojo y no se verían así a simple
vista. La aceleración final es una compresión narrativa, no una integración
del tiempo real.

## Fuentes de datos

Las coordenadas, distancia y parámetros de Kelu-1 son los valores de entrada
del SRS (SIMBAD; Dahn et al. 2002; Stumpf et al.; Dupuy et al.). Las efemérides
planetarias se calculan localmente con el ephemeris integrado de Astropy/ERFA.
Véase [FICHA_CIENTIFICA.md](FICHA_CIENTIFICA.md) para fuentes y limitaciones.
