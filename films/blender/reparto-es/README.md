# East Quay · Reparto de doblaje para España

El criterio de la serie es **español de España neutro**, con dicción natural y sin marcar una región. La personalidad de cada personaje se distingue por el timbre, el ritmo y la intención.

| Personaje | Voz de catálogo | Identificador de ElevenLabs | Referencia sin efectos |
| --- | --- | --- | --- |
| E · Elena Marín | Amaia | `f9DFWr0Y8aHd6VNMEdTt` | [Datos históricos](elena.flac) |
| T · Tom Ellis | JIRMoronta Pro | `1L0ubPimgT4w6tFx3EmH` | [El lunes](tom.flac) |
| M · Ruth Shaw | Natalia · Direct and Polished | `jQrhxsqzG6CPKo3ll0w9` | [Cubrir costes](ruth.flac) |

Usa los identificadores de [reparto.json](reparto.json) en las siguientes películas, avances y versiones verticales. Los nombres visibles pueden variar. En la generación, ElevenLabs mostró «Roger - Calm, Clear and Neutral» para Tom y «Amaia - Fast-spoken and Juvenile» para Elena. Los identificadores coincidieron con los del catálogo en todas las tomas finales. La clave M corresponde a Ruth en los guiones de la serie. Maya tiene la clave A.

## Dirección de voces

- **Elena** habla con cercanía y agilidad. Explica los datos como si estuviera mirando la pantalla con Tom. En «Tom. Espera.» baja el ritmo y da peso a la segunda palabra.
- **Tom** es un ingeniero veterano. Mantiene un tono cálido y conversacional, con humor seco. Al hablar de su hija baja la voz. En las preguntas técnicas deja una pausa para pensar.
- **Ruth** es la directora de planta. Habla con precisión y firmeza. Mantiene un ritmo regular al comunicar cifras y suaviza el tono al dar la noticia final.

## Continuidad en los siguientes vídeos

1. Carga [reparto.json](reparto.json) y busca el personaje por su clave. Comprueba el `voice_id` en el catálogo de ElevenLabs y escucha la referencia. Si la voz deja de estar disponible, revisa el cambio de reparto antes de usar otra.
2. En el MCP de ElevenLabs usa `creative_generate_speech`, modelo `eleven_v4`, con el identificador de ese personaje. Graba cada voz por separado. El guion va en español de España. Usa `[pause]` para separar intervenciones y marca la intención cuando cambie. El [registro de tomas](../three-points/es/tomas.json) conserva las instrucciones de cada fragmento seleccionado.
3. Contrasta el timbre y la pronunciación de la toma nueva con la muestra sin efectos. Si se repite una frase, reutiliza la misma interpretación cuando encaje en el montaje. Aplica la radio y las reflexiones en la mezcla. Conserva la música y los efectos en sus propios canales.
4. Guarda la toma, el texto, el personaje y los tiempos del nuevo montaje juntos en el guion. Añade las nuevas voces a la ficha cuando aparezcan personajes nuevos.

## Vocabulario

Para los registros pasados de la planta, usa **datos históricos**. En la primera película, Elena dice «Por los datos históricos de la planta» y «Abre los datos históricos de presión». Mantén también «rendimiento», «caudal», «reflujo», «bosque aleatorio» y «régimen estacionario». En las cifras, lee la coma decimal y distingue puntos porcentuales de porcentajes.
