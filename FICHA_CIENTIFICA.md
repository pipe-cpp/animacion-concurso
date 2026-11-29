# Ficha científica: Kelu-1

## Posición del cielo representada

| Dato | Valor empleado |
| --- | --- |
| Objeto | Kelu-1 (sistema de enanas marrones) |
| Ascensión recta (J2000) | 13 h 05 min 40,196 s |
| Declinación (J2000) | −25° 41′ 05,99″ |
| Distancia | 61 años luz (18,6 pc) |
| Lugar de referencia | Observatorio La Silla, Chile |
| Coordenadas del lugar | 29,26° S; 70,73° O; 2.400 m |
| Instante de cálculo | 1997-03-15 00:00 UTC |

El instante exacto fue fijado para hacer reproducible la escena, porque el SRS
especifica el día pero no la hora. `cielo.py` transforma la posición J2000 de
Kelu-1 al marco horizontal local y calcula las posiciones aparentes
topocéntricas de Mercurio, Venus, Marte, Júpiter, Saturno, Urano y Neptuno con
Astropy. Se utiliza el ephemeris integrado (`builtin`) sin descargas de
efemérides ni tablas IERS durante la ejecución. El error angular práctico es
adecuado para esta visualización divulgativa; no se presenta como efeméride de
navegación de precisión.

## Sistema binario

| Parámetro | Valor de escena | Nota |
| --- | --- | --- |
| Componentes | Kelu-1A y Kelu-1B | Enanas marrones de tipos L2 y L4 |
| Semieje mayor relativo | 6,4 UA (+2,4/−1,3 UA) | El dato publicado corresponde a la órbita relativa |
| Período | 40 años | Valor redondeado para la animación |
| Inclinación | 84,9° | Referencia del SRS (>81°) |
| Excentricidad | 0,20 | Suposición visual; no se afirma como medición |
| Reparto orbital | Mitad del semieje por componente | Simplificación de masas iguales |

La posición orbital se obtiene resolviendo la ecuación de Kepler y proyectando
la elipse con la inclinación especificada. El final comprime tres revoluciones
en pocos segundos para hacer visible el movimiento; no es una simulación a
tiempo real ni pretende representar la incertidumbre orbital.

## Fuentes

- SIMBAD Astronomical Database, entrada de Kelu-1: coordenadas y clasificación.
- Dahn et al. (2002), paralajes trigonométricos de enanas L/T: distancia.
- Stumpf et al., análisis de la órbita de Kelu-1AB: separación, período e
  inclinación citados por el SRS.
- Dupuy et al., caracterización del sistema binario: tipos espectrales.
- Astropy Collaboration, documentación de `astropy.coordinates`, `get_body`,
  `EarthLocation` y ephemeris integrado: posiciones planetarias.

Los valores específicos de Kelu-1 se toman de las referencias enumeradas en el
SRS de este proyecto; se recomienda añadir DOI/enlaces bibliográficos
verificados antes de la entrega pública. No se descargan imágenes, texturas,
modelos ni vídeo.

## Escala del modelo Solar

| Cuerpo | Semieje mayor real (UA) | Diámetro relativo a la Tierra |
| --- | ---: | ---: |
| Mercurio | 0,387 | 0,383 |
| Venus | 0,723 | 0,949 |
| Tierra | 1,000 | 1,000 |
| Marte | 1,524 | 0,532 |
| Júpiter | 5,203 | 11,209 |
| Saturno | 9,537 | 9,449 |
| Urano | 19,191 | 4,007 |
| Neptuno | 30,070 | 3,883 |

Las distancias de órbita se representan con una compresión continua de potencia
(`r ∝ a^0,45`) entre Mercurio y Neptuno. Esto reduce la separación narrativa
sin convertir visualmente el Sistema Solar en una distribución uniforme: la
cámara recorre el modelo, pero nunca se muestra como una escala lineal real.
Los radios planetarios se calculan a partir de los diámetros relativos a la
Tierra con una unidad común. La representación del Sol conserva una escala
artística independiente para mantener su legibilidad en el plano general.
La geometría, fondo estelar, órbitas y rótulos son generados por código.

## Licencias artísticas y límites

- La escala del modelo solar y la distancia recorrida por cámara no son
  lineales; el metraje es una visualización narrativa.
- Los radios de las enanas marrones y su emisión rojiza están aumentados para
  que se distingan. En realidad son objetos fríos, débiles en luz visible y
  detectados principalmente en el infrarrojo.
- El SRS no da masa individual ni excentricidad medida; se adoptan masas
  iguales y `e = 0,20` como supuestos gráficos.
- El día del cielo no determina por sí solo un cielo único: se documenta la
  hora UTC elegida para que el resultado pueda reproducirse.
