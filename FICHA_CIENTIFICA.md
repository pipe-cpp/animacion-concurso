# Ficha científica: Kelu-1 y el Sistema Solar

## Convenciones y época

| Dato | Valor empleado |
| --- | --- |
| Época inicial | 1997-03-15 00:00 UTC |
| Observatorio para el plano inicial | La Silla, Chile |
| Coordenadas del observatorio | 29,26° S; 70,73° O; 2.400 m |
| Unidad de escena | 1 unidad Blender = 1 UA |
| Distancia Kelu-1 | 18,6 pc ≈ 60,7 años luz (rotulado ≈ 61) |

El tiempo de inicio es explícito para que el cielo sea reproducible. Kelu-1 se
ubica con RA 13 h 05 min 40,196 s y Dec −25° 41′ 05,99″ (J2000). Astropy
transforma esa dirección a AltAz para La Silla y a ICRS para construir la
posición relativa al Sol. No se aplica movimiento propio a Kelu-1, porque no
está incluido en los datos de entrada del proyecto.

## Sistema Solar: estado inicial y propagación

`cielo.py` obtiene con
[`get_body_barycentric_posvel`](https://docs.astropy.org/en/stable/api/astropy.coordinates.get_body_barycentric_posvel.html)
los vectores de posición y velocidad del Sol y los planetas en el instante
inicial. Al restar el estado del Sol, cada planeta queda en coordenadas
heliocéntricas ICRS. Astropy convierte estos estados a AU y AU/año y
proporciona `G` y `M_sun`.

El semieje mayor, la excentricidad, el plano orbital y la fase se derivan de
esos estados osculantes mediante las ecuaciones de Kepler. La animación resuelve
la anomalía excéntrica y propaga cada órbita con su período kepleriano derivado.
La posición inicial reconstruida coincide con la efeméride de Astropy dentro
del error numérico de las pruebas.

El ephemeris `builtin` se consulta solo en 1997. No se extrapola fuera de su
rango: el avance de siglos usa el modelo analítico kepleriano iniciado en esa
época. Es una aproximación de dos cuerpos; no integra perturbaciones entre
planetas, precesión secular ni encuentros cercanos. Por ello, los períodos y
la escala orbital son el objetivo científico de la visualización, no una
efeméride de navegación para el año 2327 o posteriores.

En fotogramas 1–840, el reloj se acelera suavemente y Neptuno completa
exactamente dos períodos keplerianos antes de que la cámara salga del borde
del Sistema Solar. Esto equivale a unos 329,6 años y sitúa el hito cerca de
2327. La velocidad máxima queda alrededor de 10 años simulados por segundo. El
reloj continúa avanzando durante la travesía a Kelu-1 y el acercamiento final.

## Tamaños físicos

Los radios planetarios equatorial/polar son datos de entrada procedentes de
NASA/NSSDC; no son una base de datos incluida en Astropy. `cielo.py` convierte
los km a AU con `astropy.units`. El Sol usa `astropy.constants.R_sun`. Las
dimensiones del modelo son radios, por lo que la escala de malla aplica estos
radios directamente como semiejes:

| Cuerpo | Radio ecuatorial (km) | Radio polar (km) |
| --- | ---: | ---: |
| Sol | constante nominal de Astropy | igual al ecuatorial |
| Mercurio | 2.439,7 | 2.439,7 |
| Venus | 6.051,8 | 6.051,8 |
| Tierra | 6.378,1 | 6.356,8 |
| Marte | 3.396,2 | 3.376,2 |
| Júpiter | 71.492 | 66.854 |
| Saturno | 60.268 | 54.364 |
| Urano | 25.559 | 24.973 |
| Neptuno | 24.764 | 24.341 |
| Kelu-1A/B | ≈71.492 | ≈71.492 |

Para Kelu-1A/B se adopta `astropy.constants.R_jup` por componente. Es una
estimación físicamente plausible, no una medición
del radio de cada objeto en la órbita aquí utilizada. Los planetas y el Sol
no se agrandan en el plano general. La cámara alterna planos generales y
acercamientos reales; las curvas de órbita son guías gráficas, no geometría
de los cuerpos.

## Parámetros de Kelu-1

| Parámetro | Valor de escena | Estado |
| --- | --- | --- |
| Componentes | Kelu-1A y Kelu-1B | Enanas marrones L2 + L4 |
| Distancia | 18,6 pc (~61 años luz) | Valor de entrada del SRS |
| Semieje mayor relativo | 6,4 UA | Valor de referencia citado por el SRS |
| Período | 40 años | Valor redondeado usado para la animación |
| Inclinación | 84,9° | Referencia citada por el SRS |
| Excentricidad | 0,20 | Suposición visual; no se trata como dato medido |
| Reparto orbital | 3,2 UA por componente | Simplificación de masas iguales |
| Fase y nodo ascendente | Elegidos para la escena | No especificados en los datos del proyecto |

El período se conserva en 40 años simulados por revolución. Semieje y período
implican por la tercera ley de Kepler una masa total de aproximadamente
0,164 masas solares; ese valor es una consecuencia de los parámetros
adoptados, no una masa independiente medida de Kelu-1. La igualdad de masas,
la orientación completa del plano y la fase inicial son hipótesis para cerrar
los datos orbitales incompletos.

## Libertades visuales y límites

- Los radios y distancias geométricas de los astros no se comprimen ni amplían.
- La escala del trazo de las órbitas y los rótulos sí se elige para que puedan
  leerse; no representa material físico.
- La cámara recorre 18,6 pc en pocos segundos. Es una transición narrativa,
  no un modelo de velocidad de nave o tiempo de viaje luminoso.
- El Sistema Solar se propaga con elipses de dos cuerpos. Después de varios
  siglos, las diferencias frente a una integración N-cuerpos se acumulan.
- Los colores y el resplandor de Kelu-1 son decisiones artísticas. Las enanas
  marrones emiten principalmente en infrarrojo y no se verían así a simple
  vista.
- El fondo estelar procedural no es un catálogo de estrellas a distancias
  medidas.

## Fuentes

- NASA/NSSDC, [Planetary Fact Sheet – Metric](https://nssdc.gsfc.nasa.gov/planetary/factsheet/):
  diámetros, masas y parámetros de referencia planetarios.
- Astropy, [`get_body_barycentric_posvel`](https://docs.astropy.org/en/stable/api/astropy.coordinates.get_body_barycentric_posvel.html):
  vectores de estado planetarios y solares.
- Astropy, [unidades y constantes](https://docs.astropy.org/en/stable/constants/index.html):
  conversiones a AU y constante nominal del radio solar.
- SIMBAD Astronomical Database, entrada de Kelu-1: coordenadas y clasificación.
- Dahn et al. (2002), paralajes trigonométricos de enanas L/T: distancia citada
  por el SRS.
- Stumpf et al., análisis de la órbita de Kelu-1AB: semieje, período e
  inclinación citados por el SRS.
- Dupuy et al., caracterización del sistema binario: tipos espectrales.

Las referencias de Kelu-1 heredadas del SRS requieren DOI/enlaces bibliográficos
verificados antes de una entrega pública. No se descargan imágenes, texturas,
modelos ni vídeo.
