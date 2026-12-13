# Tres puntos menos · Doblaje y subtítulos en español de España

[Película · 4 min 40 s](Tres%20puntos%20menos%20-%20Blender.mp4) · [Short · 1 min 57 s](Tres%20puntos%20menos%20-%20Short.mp4) · [Proyecto de Blender](Tres%20puntos%20menos.blend) · [Reparto de la serie](../../reparto-es/README.md)

Los dos MP4 incluyen el diálogo en español de España y los subtítulos españoles integrados en la imagen. Los rótulos, los gráficos y los créditos del Short conservan el inglés original. La película cierra con los créditos en español, incluida la referencia a los [datos de la columna de destilación de OpenMV.net](https://openmv.net/info/distillation-tower) y a Kevin Dunn. La animación de las bocas sigue la interpretación original.

La película y el Short usan [fundidos encadenados](../transitions.cjs) de entre 12 y 28 fotogramas. Los vídeos sin subtítulos del canal 8 incluyen los mismos fundidos. Los subtítulos se añaden después de las transiciones y conservan sus tiempos originales.

## Subtítulos

| Montaje | Texto editable | Vídeo para montaje, sin subtítulos ni audio |
| --- | --- | --- |
| Película | [SRT · 98 entradas](widescreen/subtitulos.es.srt) | [1920 × 1080](widescreen/imagen.mp4) |
| Short | [SRT · 53 entradas](short/subtitulos.es.srt) | [1080 × 1920](short/imagen.mp4) |

Cada SRT sigue el guion de su montaje, a 24 fotogramas por segundo. Algunas intervenciones se dividen en varias entradas. Para modificar su duración o sus saltos de línea, edita el SRT correspondiente. Si cambia el diálogo, actualiza también el CSV. Para ver los MP4 finales basta con abrirlos. Cargar el SRT encima duplicaría los subtítulos.

## Material editable

| Montaje | Guion y tiempos | Voces sin música ni efectos de escena | Pistas individuales |
| --- | --- | --- | --- |
| Película · 70 intervenciones | [CSV](widescreen/guion.csv) | [Diálogo](widescreen/dialogue-es.flac) | [Elena](widescreen/elena.flac) · [Tom](widescreen/tom.flac) · [Ruth](widescreen/ruth.flac) |
| Short · 36 intervenciones | [CSV](short/guion.csv) | [Diálogo](short/dialogue-es.flac) | [Elena](short/elena.flac) · [Tom](short/tom.flac) · [Ruth](short/ruth.flac) |

Los tiempos están en segundos desde el inicio de la imagen. Cada FLAC empieza en cero, dura todo el montaje y contiene dos canales a 48 kHz. El diálogo incluye el filtro de radio y las reflexiones de la sala. El archivo `dialogue-es.flac` es la suma de las tres voces. Para evitar duplicarlas, usa la suma o las pistas individuales.

El [registro de tomas](tomas.json) vincula las intervenciones con el identificador de voz, el de generación y la dirección interpretativa utilizada en ElevenLabs. P01 designa la primera intervención de la película y S01 la primera del Short. Ambos montajes comparten 11 interpretaciones. Las otras 25 del Short proceden de su propio guion.

## En Blender

Conserva esta carpeta completa. El proyecto abre el espacio **Doblaje ES** en la escena **Tres puntos menos • Película**. Cambia a **Tres puntos menos • Short** para ver la versión vertical. La escena **East Quay • Cámara 3D** conserva las cámaras, las animaciones y los decorados.

| Canal | Contenido |
| --- | --- |
| 1, 2 y 3 | Elena, Tom y Ruth. Cada intervención se puede mover o silenciar en las dos escenas de montaje. |
| 4 | Música original |
| 5 | Ambiente de planta y sonidos de radio |
| 6 | Efectos de escena |
| 7 | Golpe de graves tras «Espera», en 152,706 s y 51,202 s |
| 8 | Imagen sin audio ni subtítulos, desde el archivo `imagen.mp4` de cada montaje. |
| 9 | Subtítulos españoles visibles y editables. Silencia este canal para ocultarlos. |

Los cuatro canales de música y efectos están empaquetados en el proyecto. Las voces y los MP4 usan rutas relativas. El editor de texto incluye copias de los guiones, de los SRT y del reparto. Los cambios manuales en las tiras de Blender se quedan en el proyecto. Para conservarlos al reconstruir, trasládalos a los archivos externos.

En Blender cada tira lleva el nombre del personaje. Los MP4 finales usan el diseño de la serie, con el nombre en color junto al diálogo. Los textos y los tiempos son los mismos en ambos casos.

## Reconstrucción local

Desde `films/blender/three-points/`, con el [entorno de la película](../README.md#rebuild-locally) preparado y Blender 5.3, ejecuta solo el paso que necesites. Estos comandos sustituyen los archivos correspondientes. Guarda antes cualquier edición manual. Ninguno genera nuevas tomas en ElevenLabs.

**Actualizar los subtítulos de los MP4 finales** requiere los fotogramas de Cycles en `work/` y Node.js en el PATH o en la variable `NODE`. [imagen.py](imagen.py) recompone la imagen desde los planos originales y conserva los paquetes de audio y los capítulos de cada MP4 español. [subtitulos.py](subtitulos.py) comprueba el texto contra el guion. Añade `--cut short` o `--cut widescreen` para trabajar en un solo montaje. Usa `--clean` únicamente para reconstruir los vídeos sin audio ni subtítulos del canal 8.

```sh
work/env/bin/python -B es/imagen.py
```

**Actualizar la mezcla de audio** con [mezcla.py](mezcla.py) suma las voces y las [cuatro pistas compartidas de cada montaje](../../../three-points/README.md#english-soundtrack-and-dubbing) a ganancia unitaria. Regenera los FLAC de diálogo combinado y el audio de los MP4 españoles. Comprueba la duración, los picos, los paquetes de vídeo, los tiempos y los capítulos.

```sh
work/env/bin/python -B es/mezcla.py
```

**Reconstruir el proyecto de Blender** con [proyecto.py](proyecto.py) carga las pistas individuales, las imágenes limpias, los CSV y los SRT en una copia de la escena original.

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --disable-autoexec --python-exit-code 1 'Three Points.blend' --python es/proyecto.py
```
