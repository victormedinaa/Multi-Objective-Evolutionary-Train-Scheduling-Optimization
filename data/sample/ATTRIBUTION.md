# Attribution

Origen de los datos: Renfe Operadora.

`c3_northbound_20261215/` is an extract of the Renfe Cercanías static GTFS feed "Horarios cercanías", published on Renfe's open data portal at https://data.renfe.com/dataset/horarios-cercanias and downloaded from https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip.

- Date of the last update of the source: 12 December 2026. The server reported `Last-Modified: Sat, 12 Dec 2026 03:12:30 GMT`, the files inside the archive are dated 2026-12-12, and the dataset page showed "Última actualización: Diciembre 12, 2026".
- Downloaded: 2026-12-12 17:30 UTC. SHA-256 of the archive: `ce39a215f67e0f5bffb0ddc87167d38e7f98252f2887f204278495e3df4536cc` (15,622,457 bytes). The same record is in `c3_northbound_20261215/SOURCE.json`.
- Licence: the dataset page states "Licencia: Creative Commons Attribution 4.0" (https://creativecommons.org/licenses/by/4.0/), and the datos.gob.es catalogue entry links the same licence. Reuse is also subject to the general conditions at https://data.renfe.com/legal.
- Changes: this is an extract, not the whole feed. It keeps only route `10T0008C3` (line C3, Aranjuez to Madrid-Chamartín-Clara Campoamor) and service `1048M` (Tuesday 15 December 2026): `agency.txt` and the matching rows of `routes.txt`, `calendar.txt`, `trips.txt`, `stop_times.txt` and `stops.txt`. Each kept line is copied byte for byte, padding included. No value was changed.

Renfe Operadora does not participate in, sponsor or endorse this project.

The general reuse conditions on https://data.renfe.com/legal, as read on 2026-12-12, include the following (quoted verbatim):

> Está prohibido desnaturalizar el sentido de la información.
>
> Debe citarse la fuente de los documentos objeto de la reutilización. Esta cita podrá realizarse de la siguiente manera: “Origen de los datos: Renfe Operadora”.
>
> Debe mencionarse la fecha de la última actualización de los documentos objeto de la reutilización, siempre cuando estuviera incluida en el documento original.
>
> No se podrá indicar, insinuar o sugerir que la [órgano administrativo, organismo o entidad del sector público estatal de que se trate] titular de la información reutilizada participa, patrocina o apoya la reutilización que se lleve a cabo con ella.
>
> Deben conservarse, no alterarse ni suprimirse los metadatos sobre la fecha de actualización y las condiciones de reutilización aplicables incluidos, en su caso, en el documento puesto a disposición para su reutilización.

The scenario parameters, infrastructure values and passenger weights in `instances/` are my assumptions, not Renfe data.
