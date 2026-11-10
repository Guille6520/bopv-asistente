# Informe de evaluación

Generado el 2026-11-10 19:20 UTC. Asistente evaluado: `bopv_assistant.answer.answer`.

## Validez de esta medición

- Preguntas (112): 112 verificadas por código y revisor automático. Cómo se construyó cada batería: `docs/evaluacion.md`.
- Línea base: un asistente que se abstiene siempre acertaría **29% (32/112)** de estas preguntas.
- Juez LLM: desactivado: la corrección se decide solo con las comprobaciones automáticas.

## Resultados

| Métrica | Valor |
|---|---|
| Exactitud (todas las preguntas) | 72% (81/112) |
| Exactitud en preguntas con respuesta | 61% (49/80) |
| Cita correcta (preguntas con respuesta) | 78% (62/80) |
| Cita correcta (solo cuando responde) | 93% (62/67) |
| Abstención correcta (preguntas sin respuesta) | 100% (32/32) |
| Abstención indebida (preguntas con respuesta) | 16% (13/80) |

## Por tipo de pregunta

| Tipo | Preguntas | Correctas |
|---|---|---|
| cifra | 13 | 54% (7/13) |
| fecha | 17 | 53% (9/17) |
| fuera_de_corpus | 20 | 100% (20/20) |
| organismo | 36 | 64% (23/36) |
| premisa_falsa | 12 | 100% (12/12) |
| requisito | 14 | 71% (10/14) |

## Fallos (31)

| Id | Pregunta | Motivo |
|---|---|---|
| e002 | zenbat pertsona laneratu zizten hitzarmenaren lehen hiru urteetan adimen desgaitasunak dituztenak | se abstuvo en una pregunta con respuesta en el corpus |
| e003 | zenbat da euskal autonomia erkidegoko partzialtasuna eta zenbat da horren erdia borondatezkoa ez dena | faltan en la respuesta: % 17koa|17 %; erdia inguru ez da borondatezkoa|erdia inguru ez da borondatezkoa |
| e011 | nork izendatu du 2026ko ekainaren 26ko aginduaren lehiaketa espezifikoko mereizteak baloratzeko batzordeko kideak | faltan en la respuesta: María Jesús Carmen San José López |
| e013 | Zer ebazpen indargabetzen du 1734/2026 zenbakiko ebazpena uztailaren 24ko 754/2018koa? | faltan en la respuesta: 754/2018; bi ariketen probak errepikatzea |
| e015 | zenbat plaza eskaintzen dira 2027ko udan ingeleseko frantseseko eta alemaneko ikastaroetarako | faltan en la respuesta: 532 plaza |
| e016 | zein da idazkariaren izena eta potsua | se abstuvo en una pregunta con respuesta en el corpus |
| e017 | Non eta noiz arte eskabideak bidali behar dira Zaldibarko Ospitaleko lanpostu horretarako? | cita incorrecta: citó 2026/10/4203; esperadas 2026/09/3865 |
| e019 | noiz hasiko da baimena Loiuko Padre Andres de Urdaneta ikastetxean Hezkuntza Bereziko gela egonkor bat gehitzeko | se abstuvo en una pregunta con respuesta en el corpus |
| e020 | nor da 2026ko balorazio batzordearen lehendakaria | se abstuvo en una pregunta con respuesta en el corpus |
| e025 | nola den data hasiera ordezkapena 2026ko irailaren 15ean | se abstuvo en una pregunta con respuesta en el corpus |
| e031 | Zer lanpostu da bete gabe geratzen eta izendapen askeko sistemaren bidez betetzeko deialdia egin dena? | cita incorrecta: citó 2026/09/3969; esperadas 2026/09/4008 |
| e032 | Pediatriako espezialista naiz eta Osakidetzeko hautaketa-prozesu batean parte hartu nuen. Zenbat egun daukazu ebazpen hau gora jotzeko Administrazio Kontseiluari erreklamazioa presentatzeko? | cita incorrecta: citó 2026/10/4213; esperadas 2026/10/4287; faltan en la respuesta: hilabeteko epea|hila beteko epea |
| e034 | nor da maitane luna vizcaino eta zer postura hartuko du | faltan en la respuesta: Kabineteko zuzendari |
| e038 | Artxanda Mazarredo 132 kV linea elektrikoa 30002 eta 30006 euskarrien artean berrindartzeko proiektuaren xedea zer da | faltan en la respuesta: 795 m |
| e041 | Zer da Ikasiker lankidetza-bekak eskaintzen dituen bi modalitate eta noiz hasieratzen dira? | faltan en la respuesta: A modalitatea 2027ko urtarriletik ekainera|B modalitatea 2027ko ekainetik irailera |
| e043 | zenbat laguntza lerro ditu deialdi hau eta zein da lehenengoan | se abstuvo en una pregunta con respuesta en el corpus |
| e046 | Osakidetza-n lanpostu bat lortzeko deialdi publiko batean parte hartu nuen eta Amaya Goicoechea Amiano izeneko pertsona bat izendatu dute. Nor izan zen izendapen hori proposatzen duen batzordea? | se abstuvo en una pregunta con respuesta en el corpus |
| e062 | Ni Ongizate, Gazteria eta Erronka Demografikoaren sailburuaren idazkaritza lan egiten dut eta gure sailburua, Nerea Melgosa Vega, dekreto hau sinatu du. Zein beste cargo batek ere sinatu du dekreto hau? | se abstuvo en una pregunta con respuesta en el corpus |
| e068 | Nire aitaren lagun bat, Itziar Peña Laustalet, Hirugarren Sektore Soziala eta Ekintza Komunitarioa Sustatzeko zuzendaria izan zen. Noiz zein data zein kargutik kendu zuten ofizialki? | faltan en la respuesta: 2026ko urriaren 6an|6 de octubre de 2026 |
| e072 | nork bidali behar du eskabideak eta non Vitoria-Gasteizko helbidea? | cita incorrecta: citó 2026/08/3691; esperadas 2026/10/4386 |
| e074 | nola deitzen da kategoria informatikako teknikariaren lanpostu funtzionala duen hauteskunde prozesuaren epaimahaia | faltan en la respuesta: Teknikari Espezialista Profesionala |
| e077 | zein da Jarindo parke eolikoaren baimen-eskaera atzera egindako data | faltan en la respuesta: 2026ko urriaren 6a|6 de octubre de 2026 |
| e078 | Zer erabilera-kategoriak baimenduko dira LipperHeide Etxean eta SG-LC4 orubearen erabilera baimendutzat? | faltan en la respuesta: 1.5.31 artikuluan|1.5.31 artikulu |
| e083 | zenbat urte lan esperientzia behar duzu familiako medikozko lanpostu hori hartzeko? | se abstuvo en una pregunta con respuesta en el corpus |
| e087 | Ni ekintzaile bat naiz eta 2026ko dirulaguntzen deialdia nola eta non argitaratu den jakin nahi dut, zer aldizkarian eta noiz agertuko den? | se abstuvo en una pregunta con respuesta en el corpus |
| e088 | nola osatzen da 2026ko balorazio batzordearen idazkaritza | cita incorrecta: citó 2026/09/3937; esperadas 2026/10/4488; faltan en la respuesta: Alex Aginagalde Lopez |
| e099 | Ingurumen Administrazioaren Zuzendarriak proiektuari buruzko ingurumen-inpaktuaren txostena noiz egin zuen | se abstuvo en una pregunta con respuesta en el corpus |
| e101 | nor izan da izendatu gorlizko ospitalean administrazioko eta kudeaketako a ataleko burua | se abstuvo en una pregunta con respuesta en el corpus |
| e102 | Ertzaintzako buruaren 10011 lanpostua betetzeko prozedura zein sistema erabiliko du? | faltan en la respuesta: hornikuntza-sistema izendapen askekoa |
| e105 | nork osatzen du Balorazio Batzordearen burua Zaldibarko Ospitaleko buru lanpostu deialdian | faltan en la respuesta: BOMSeko zuzendari medikoa |
| e112 | bidasoko esiko admiistrazioko taldeko buru lanpostuari deialdia egin denean eskabideak nora eta non bidali behar dira | se abstuvo en una pregunta con respuesta en el corpus |
