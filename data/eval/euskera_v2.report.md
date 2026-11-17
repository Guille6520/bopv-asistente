# Informe de evaluación

Generado el 2026-11-17 13:23 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (112): 112 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **29% (32/112)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 77% (86/112) |
| Exactitud en preguntas con respuesta | 68% (54/80) |
| Cita correcta (preguntas con respuesta) | 80% (64/80) |
| Cita correcta (solo cuando responde) | 97% (64/66) |
| Abstención correcta (preguntas sin respuesta) | 100% (32/32) |
| Abstención indebida (preguntas con respuesta) | 18% (14/80) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 13 | 69% (9/13) |
| fecha | 17 | 71% (12/17) |
| fuera_de_corpus | 20 | 100% (20/20) |
| organismo | 36 | 72% (26/36) |
| premisa_falsa | 12 | 100% (12/12) |
| requisito | 14 | 50% (7/14) |

## Fallos (26)

| Id | Pregunta | Motivo |
|---|---|---|
| e002 | zenbat pertsona laneratu zizten hitzarmenaren lehen hiru urteetan adimen desgaitasunak dituztenak | se abstuvo en una pregunta con respuesta en el corpus |
| e003 | zenbat da euskal autonomia erkidegoko partzialtasuna eta zenbat da horren erdia borondatezkoa ez dena | faltan en la respuesta: erdia inguru ez da borondatezkoa|erdia inguru ez da borondatezkoa |
| e011 | nork izendatu du 2026ko ekainaren 26ko aginduaren lehiaketa espezifikoko mereizteak baloratzeko batzordeko kideak | faltan en la respuesta: María Jesús Carmen San José López |
| e013 | Zer ebazpen indargabetzen du 1734/2026 zenbakiko ebazpena uztailaren 24ko 754/2018koa? | faltan en la respuesta: bi ariketen probak errepikatzea |
| e016 | zein da idazkariaren izena eta potsua | se abstuvo en una pregunta con respuesta en el corpus |
| e017 | Non eta noiz arte eskabideak bidali behar dira Zaldibarko Ospitaleko lanpostu horretarako? | se abstuvo en una pregunta con respuesta en el corpus |
| e019 | noiz hasiko da baimena Loiuko Padre Andres de Urdaneta ikastetxean Hezkuntza Bereziko gela egonkor bat gehitzeko | se abstuvo en una pregunta con respuesta en el corpus |
| e020 | nor da 2026ko balorazio batzordearen lehendakaria | se abstuvo en una pregunta con respuesta en el corpus |
| e030 | zein da agindu honen helburu nagusia STEAM proiektuekiko | faltan en la respuesta: pentsamendu zientifiko|arrazoibidea ebidentzian |
| e031 | Zer lanpostu da bete gabe geratzen eta izendapen askeko sistemaren bidez betetzeko deialdia egin dena? | cita incorrecta: citó 2026/09/3969; esperadas 2026/09/4008 |
| e041 | Zer da Ikasiker lankidetza-bekak eskaintzen dituen bi modalitate eta noiz hasieratzen dira? | faltan en la respuesta: A modalitatea 2027ko urtarriletik ekainera|B modalitatea 2027ko ekainetik irailera |
| e042 | zer da lanpostu hori betetzeko deialdian parte hartzeko gutxienezko lan-esperientzia A1 lanbide-taldean | se abstuvo en una pregunta con respuesta en el corpus |
| e043 | zenbat laguntza lerro ditu deialdi hau eta zein da lehenengoan | se abstuvo en una pregunta con respuesta en el corpus |
| e046 | Osakidetza-n lanpostu bat lortzeko deialdi publiko batean parte hartu nuen eta Amaya Goicoechea Amiano izeneko pertsona bat izendatu dute. Nor izan zen izendapen hori proposatzen duen batzordea? | se abstuvo en una pregunta con respuesta en el corpus |
| e054 | nork kudeatuko du deialdia eta zein fundazioarekin du hitzarmena | se abstuvo en una pregunta con respuesta en el corpus |
| e057 | Egun on, 2026ko ekitaldian 30.000 biztanletik beherako udalerriei, kuadrillei eta mankomunitateei bideratutako dirulaguntzen deialdian zein da dirulaguntzak lortzeko lehentasun-kriterio nagusia? | faltan en la respuesta: hasitako berdintasun-politiken jarraitutasuna bermatzeko |
| e072 | nork bidali behar du eskabideak eta non Vitoria-Gasteizko helbidea? | cita incorrecta: citó 2026/08/3691, 2026/09/4000; esperadas 2026/10/4386 |
| e074 | nola deitzen da kategoria informatikako teknikariaren lanpostu funtzionala duen hauteskunde prozesuaren epaimahaia | faltan en la respuesta: Teknikari Espezialista Profesionala |
| e077 | zein da Jarindo parke eolikoaren baimen-eskaera atzera egindako data | faltan en la respuesta: 2026ko urriaren 6a|6 de octubre de 2026 |
| e078 | Zer erabilera-kategoriak baimenduko dira LipperHeide Etxean eta SG-LC4 orubearen erabilera baimendutzat? | faltan en la respuesta: 1.5.31 artikuluan|1.5.31 artikulu |
| e083 | zenbat urte lan esperientzia behar duzu familiako medikozko lanpostu hori hartzeko? | se abstuvo en una pregunta con respuesta en el corpus |
| e087 | Ni ekintzaile bat naiz eta 2026ko dirulaguntzen deialdia nola eta non argitaratu den jakin nahi dut, zer aldizkarian eta noiz agertuko den? | se abstuvo en una pregunta con respuesta en el corpus |
| e088 | nola osatzen da 2026ko balorazio batzordearen idazkaritza | se abstuvo en una pregunta con respuesta en el corpus |
| e099 | Ingurumen Administrazioaren Zuzendarriak proiektuari buruzko ingurumen-inpaktuaren txostena noiz egin zuen | se abstuvo en una pregunta con respuesta en el corpus |
| e102 | Ertzaintzako buruaren 10011 lanpostua betetzeko prozedura zein sistema erabiliko du? | faltan en la respuesta: hornikuntza-sistema izendapen askekoa |
| e107 | nola da ordezkapen egikaritzen zerbitzu zuzendaria gaixorik dagoenean | se abstuvo en una pregunta con respuesta en el corpus |
