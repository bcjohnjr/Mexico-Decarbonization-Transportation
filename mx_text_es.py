"""Edición en español de México del manuscrito MX V1.2. Cada resultado se formatea desde las salidas del modelo (N)."""
from mx_text_en import REFERENCES, resumen as _res

TITLE = ("Mitigación de gases de efecto invernadero con un transporte sin petróleo en México hacia 2050: rutas renovables, "
         "de fisión nuclear y de fusión con combustibles de bambú, cáñamo, residuos agrícolas y macroalgas")
RUNNING = "Transporte sin petróleo en México"


def highlights(N):
    return [f"Sin petróleo, las emisiones del transporte de México caen {N['red_min']}-{N['red_max']}% en 2050 (límite parcial)",
            f"Sistema de mínimo costo: {N['LC_cost']} mil MDD/año frente a {N['pet_low']}-{N['pet_high']} con petróleo; el ahorro "
            f"desaparece si un auto eléctrico cuesta más de {N['bev_be']} USD/año adicionales",
            f"Sin nueva nuclear cuesta {N['NNN_dLC']} mil MDD/año más; solo con generación nueva, {N['NEWGEN_dLC']} más",
            f"El uranio mexicano alcanza {N['lv_yrs']} años para Laguna Verde y {N['nuc_yrs']} para una flota nuclear",
            f"Un recorte proporcional a la NDC 3.0 en 2035 exige {N['ndc_x_lo']}-{N['ndc_x_hi']}% de adopción, no {N['ndc_x_lin']}%"]


resumen = _res


def abstract_en(N):
    from mx_text_en import abstract
    return abstract(N)


KEYWORDS = "descarbonización del transporte; México; mitigación de gases de efecto invernadero; energía nuclear; fusión; energías renovables; bioenergía"


def body(N):
    B = []
    h = lambda t: B.append(("h1", t)); h2 = lambda t: B.append(("h2", t)); p = lambda t: B.append(("p", t))
    h("1. Introducción")
    p("El transporte es la mayor fuente de gases de efecto invernadero asociada a la energía en México. El inventario nacional "
      "reporta 757.29 Mt CO2e en 2022 sin uso del suelo, de las cuales el autotransporte aportó 23.7% (INECC, 2025), y el sector "
      "transporte consumió 2,567.72 PJ en 2023, 48.8% del consumo energético total (SENER, 2025a). Las gasolinas aportan 62.9% de esa "
      "energía y el diésel 27% (SENER, 2025a). Además del dióxido de carbono, los escapes vehiculares dominan los precursores de "
      "ozono y las partículas finas en las ciudades mexicanas, de modo que la elección de combustibles del transporte también "
      "moldea la atmósfera regional. Los escenarios mexicanos llevan años mostrando el tamaño del problema y el margen de "
      "mitigación: Chávez-Baeza y Sheinbaum-Pardo (2014) construyeron un modelo de abajo hacia arriba de los vehículos de "
      "pasajeros de la Zona Metropolitana del Valle de México y mostraron que la eficiencia, el control de emisiones y el paso del "
      "auto al autobús de tránsito rápido reducirían el consumo de combustible, los contaminantes criterio y los gases de efecto "
      "invernadero hacia 2028, y Solís Ávila y Sheinbaum Pardo (2016) construyeron escenarios nacionales base y de mitigación de "
      "energía y CO2 del autotransporte hacia 2050. La NDC 3.0 fija ahora emisiones netas nacionales de 364-404 Mt CO2e en 2035 "
      "(meta no condicionada), en una trayectoria hacia cero emisiones netas en 2050 (SEMARNAT, 2025). México tiene recursos solares y eólicos excepcionales, una central nucleoeléctrica (Laguna "
      "Verde, 1,552 MWe netos; WNA, 2026a), grandes volúmenes de residuos agrícolas, una flora nativa de bambú y dos litorales con "
      "macroalgas, mientras importa cerca de tres cuartas partes de su gas natural (MBN, 2026).")
    p("La política federal se apoya en las renovables: el Plan de Desarrollo del Sector Eléctrico 2025-2039 agrega capacidad "
      "renovable y de almacenamiento, pero ningún reactor nuevo (SENER, 2025b; WNA, 2026a). Al mismo tiempo, ha crecido el interés en "
      "los reactores modulares pequeños y en la fusión tras la ignición repetida en la National Ignition Facility (LLNL, 2026), los "
      "récords de pulso largo en tokamaks superconductores (Banks, 2025) y el inicio de la construcción de plantas privadas de fusión "
      "en el extranjero (S&P Global, 2025; Virginia Office of the Governor, 2024). Hasta donde sabemos, ningún estudio nacional publicado para México "
      "compara el suministro renovable, de fisión y de fusión para todo un sistema de transporte sin petróleo junto con los recursos "
      "nacionales de combustible nuclear y la biomasa terrestre y marina que requieren la aviación y los combustibles líquidos pesados.")
    p("Este trabajo llena ese vacío. Adaptamos un modelo de tamizaje de Estados Unidos (J.K. Bily, C. Pahl y P. Valdés Bacallao, "
      "datos no publicados) que acopla el transporte electrificado con una cascada de calor de reactores de alta temperatura, la "
      "pirólisis de metano, la licuefacción hidrotérmica (HTL, por sus siglas en inglés) de residuos, plantaciones dedicadas de bambú "
      "y cáñamo, y macroalgas cultivadas en parques eólicos marinos. Planteamos cinco preguntas: (i) cuánto costaría y emitiría en "
      "2050 un sistema de transporte mexicano sin petróleo frente a seguir con el petróleo; (ii) cómo se comparan el suministro "
      "renovable y el nuclear en costo, tierra, gas importado y uranio; (iii) si el uranio y el torio propios de México podrían "
      "abastecer una opción nuclear; (iv) a qué costo entraría la fusión, y (v) qué tan rápida debe ser la adopción para cumplir "
      "la NDC 3.0 en 2035. \"Sin petróleo\" no significa \"sin combustibles fósiles\": el sistema de mínimo costo aún usa gas fósil "
      "para el hidrógeno de pirólisis y los compresores de ductos, y reportamos ese uso de manera explícita.")
    h("2. Métodos")
    h2("2.1 Estructura del modelo")
    p("El modelo es un programa lineal anual de mínimo costo para el año 2050, resuelto con el método símplex dual de HiGHS "
      "(Huangfu y Hall, 2018) mediante SciPy (Virtanen et al., 2020). Las variables de decisión son la electricidad por fuente, los "
      "nodos de reactores de alta temperatura enfriados por gas (HTGR), el hidrógeno por ruta, la biomasa por insumo, los "
      "combustibles líquidos por ruta de conversión, la eólica marina con macroalgas, el sargazo del Caribe y la asignación del "
      "carbono de pirólisis a mercados. Las restricciones equilibran la electricidad, tres niveles de calor del reactor, el "
      "hidrógeno, los líquidos (con una subrestricción de turbosina), el etanol y la biomasa, y limitan cada recurso. Los módulos "
      "contables agregan transmisión, recarga, entrega de hidrógeno, diferenciales de propiedad de vehículos, capital de carreteras "
      "eléctricas y de electrificación ferroviaria, un programa de metano agropecuario y emisiones parciales de ciclo de vida. El "
      "código es un repositorio plano de Python que regenera cada número y figura (Disponibilidad de datos).")
    p("Cada nodo HTGR de 800 MWt (cuatro módulos de 200 MWt) reparte su calor entre helio a 750 °C para la pirólisis de metano, vapor "
      "de proceso para la HTL, calor de secado, electricidad y calor residual de baja temperatura (40-90 °C), que se vende a la "
      "industria alimentaria mexicana cercana a un nodo (sección 2.3). El capital del nodo sigue una curva de aprendizaje de Wright "
      "(Wright, 1936) a partir de estimaciones de costo de primera unidad revisadas por el Idaho National Laboratory (Abou-Jaoude et "
      "al., 2024) con 200 unidades mundiales acumuladas, lo que da 2,327 USD por kWt incluidos los intereses durante la construcción. "
      "La pirólisis de metano (Sánchez-Bastardo et al., 2021) usa gas importado por ducto a 4.7 USD por MMBtu entregado y vende el "
      "carbono sólido a mercados mexicanos acotados; la electrólisis de vapor sigue a Wendt et al. (2022).")
    h2("2.2 Demanda")
    p(f"La línea base del transporte se reconstruye por modo con el Cuadro 3.17 del Balance Nacional de Energía 2023 (SENER, "
      f"2025a): 2,567.72 PJ en total, de los cuales {N['b_road']} PJ son autotransporte, {N['b_air']} PJ aviación ({N['b_air_share']}%; "
      f"turbosina {N['b_kero']} PJ) y {N['b_resid']} PJ ferrocarril y navegación nacional. La energía carretera se divide en "
      f"gasolinas ({N['b_gaso']} PJ), gas LP ({N['b_lpg']} PJ) y diésel ({N['b_dsl']} PJ) con las participaciones por combustible "
      f"del balance, y el residuo ferroviario-marítimo en {N['b_rail']} y {N['b_marine']} PJ con la proporción modal compilada por "
      f"el Instituto Mexicano del Transporte (Mendoza-Sánchez et al., 2023); esa división se sustituirá con el Cuadro 3.18 cuando "
      f"se capture. La versión anterior usaba participaciones modales más antiguas que daban a la aviación {N['b_air_old_share']}%. "
      f"La maquinaria agrícola, la de construcción y minería, los montacargas y la compresión en ductos se agregan como supuestos "
      f"porque el balance los reporta en otros sectores. El total reconstruido del transporte coincide con el balance (Cuadro I). La demanda de servicio crece por un factor de 1.30 hacia 2050 (1.10-1.50 en sensibilidad), hasta "
      f"{N['d2050']} TWh equivalentes de combustible. Los usos finales pasan a autos eléctricos de batería (90% de la energía de "
      f"vehículos ligeros), carreteras eléctricas con catenaria (35% de la energía de camiones pesados en {N['ers_km']} km de "
      f"{N['ers_n']} corredores trazados sobre la red federal de carreteras (Natural Earth, 2026) y alineados con el programa federal de "
      f"trenes de pasajeros (SICT, 2025)), camiones de batería y de autonomía "
      f"extendida, celdas de combustible de hidrógeno y líquidos renovables. El resultado es {N['eu_el']} TWh de electricidad de uso "
      f"final, {N['eu_h2']} Mt de hidrógeno directo y {N['eu_liq']} TWh de líquidos, de los cuales {N['eu_jet']} TWh deben ser "
      f"turbosina.")
    h2("2.3 Recursos de suministro de México")
    p("La fotovoltaica usa el costo de capital del Plan de Desarrollo del Sector Eléctrico (1,017 USD por kW; SENER, 2025b) y un "
      "factor de planta de 28% con seguimiento en un eje, típico de Sonora y Chihuahua; la eólica terrestre representa el Istmo de "
      "Tehuantepec y Tamaulipas (40%). La hidroeléctrica existente (30 TWh) y las centrales geotérmicas (5.5 TWh más 9.5 TWh de "
      "ampliación) son despachables. Laguna Verde aporta 12 TWh con su capacidad autorizada hasta 2050. Los nuevos reactores de agua "
      "ligera o modulares pequeños cuestan 120 USD por MWh. Al menos 15% de la electricidad debe ser firme (hidroeléctrica, "
      "geotérmica, nuclear, fusión o almacenamiento a 55 USD por MWh), y la solar se limita a la mitad de la generación.")
    p("La biomasa terrestre usa primero residuos y después tierra nueva. Los residuos de campo siguen los inventarios nacionales "
      "(Valdez-Vázquez et al., 2010; Molina-Guerrero et al., 2020): 30 Mt secas al año con 35% de remoción sustentable, con precios "
      "que incluyen la reposición de nutrientes. Ahora se nombran por separado once corrientes agroindustriales mexicanas: el "
      "bagazo de agave (unas 0.76 Mt húmedas en 2024; Líder Empresarial, 2025) y las pencas que quedan en la jima de los 2.1 Mt de "
      "agave usados para 583 millones de litros de tequila en 2025 (Líder Empresarial, 2026), el bagazo excedente y la paja de las "
      "51 Mt de caña molidas cada año (SHCP, 2025), la pulpa de café, la cáscara de mazorca de cacao, la cáscara de naranja, la "
      "estopa de coco, los residuos de henequén, el aguacate de rezaga con hueso y cáscara, y la poda de huertas. La paja de caña se "
      "recupera con cosecha en verde en lugar de la quema antes del corte, que aporta cerca de una quinta parte de las partículas "
      "finas en poblaciones cañeras como Córdoba (Mugica-Álvarez et al., 2024). Los demás residuos de proceso (4.9 Mt), los "
      "forestales (6 Mt) y la caña energética (10 Mt) completan el suministro. Las plantaciones de bambú y cáñamo siguen el diseño "
      "estadounidense. El bambú usa solo especies amacolladas, el otate nativo Guadua aculeata y Bambusa oldhamii de plantación, que "
      "ya se cultivan en Veracruz y Puebla (Aguirre-Cadena et al., 2018), en 1.25 Mha de potreros degradados y antiguas huertas en "
      "cuatro regiones húmedas, con 15 t secas por ha al año. El cáñamo de doble propósito (aceite de semilla y tallo) se limita a "
      f"{N['hemp_cap']} Mha en el Bajío y Tamaulipas-Nuevo León; se excluyen las zonas áridas de Chihuahua, Durango, Sinaloa y "
      "Sonora porque requerirían riego, y no se supone desalación ni cultivo en desiertos. El cáñamo supone una regulación general "
      "del cáñamo industrial con menos de 1% de THC, que la COFEPRIS hasta ahora solo ha otorgado mediante licencias individuales "
      "derivadas de resoluciones de la Suprema Corte (SCJN, 2025).")
    p("Las opciones marinas usan solo especies nativas: el alga gigante (kelp) Macrocystis pyrifera y Eisenia arborea frente a Baja "
      "California (Ramírez-Valdez et al., 2017; Zertuche-González et al., 2022), Gracilariopsis lemaneiformis en el alto Golfo de "
      "California (Arellano-Carbajal et al., 1999), y Gracilaria (Hydropuntia) cornea con Eucheumatopsis isiformis en el Banco de "
      "Campeche (Freile-Pelegrín y Robledo, 1997; López Yllescas et al., 2026). No se encontró una cepa nativa cultivada para las "
      "plataformas de Tehuantepec y Tamaulipas, por lo que esas zonas quedan marcadas hasta contar con una candidata nativa. Cada "
      "zona se liga a eólica marina y se cosecha con Grid Harvesters solares y embarcaciones de batería y vela (Material "
      "Suplementario). El sargazo pelágico, cuya biomasa en el Atlántico alcanzó un récord de 38 Mt en julio de 2025 y que tuvo "
      "arribazones récord en el Caribe mexicano en 2026 (MND, 2025; Gaceta UNAM, 2026), puede interceptarse frente a Quintana Roo "
      "hasta 0.30 Mt secas al año, con remoción de arsénico antes de la HTL.")
    p("El calor residual de los reactores solo se vende a la industria alimentaria a unos 30 km de un sitio de nodo que realmente se "
      "construye. Los sitios candidatos (El Salto, Jalisco; Salamanca; Tula; Cadereyta; Tuxpan; Dos Bocas y Salina Cruz) se abren "
      "en ese orden de demanda alimentaria alcanzable; el número construido es el número de nodos redondeado hacia arriba, y el "
      "mercado de calor se vuelve a resolver hasta que es congruente con él. Se definieron diecinueve usos a partir de la "
      "producción nacional: secado de chile seco (133,868 t), café (0.74 Mt de cereza), cacao (28 kt), vainilla, granos y cultivos "
      "menores (SIAP, 2024; INEGI, 2025b); vapor de proceso para tequila (583 millones de litros; Líder Empresarial, 2026), mezcal de "
      "categoría industrial (COMERCAM, 2025), evaporadores de jugo de naranja, ingenios, pasteurización de leche y nixtamalización; "
      "enfriamiento por absorción en empacadoras de berries (0.89 Mt; Portal Frutícola, 2025), aguacate (2.9 Mt; SADER, 2025), "
      "limón y hortalizas; calefacción nocturna de casas sombra del "
      "Bajío; y laboratorios de larvas de camarón y harina de subproductos (269,694 t de camarón de granja; CONAPESCA, 2026). El "
      "vapor a 110-130 °C se obtiene con bombas de calor (coeficiente de desempeño 2.5) y el frío con enfriadores de absorción "
      "(0.7). Cada uso se valora frente al combustible que quema hoy (gas LP, gas natural, combustóleo, leña o bagazo), descontando "
      "la electricidad de las bombas de calor, la entrega y el equipo; solo los usos con valor positivo entran al mercado, y el "
      "calor vendido va primero a los de mayor valor. La electricidad de las bombas de calor es una carga del sistema eléctrico "
      "modelado, la pagan los compradores y sus emisiones se restan del CO2 evitado. El calor de los tanques del suplemento de "
      "Asparagopsis (sección 3.7) debe venir del calor residual de los nodos o de bombas de calor (coeficiente de desempeño 3) y se "
      "costea en el programa. El mezcal artesanal y ancestral conserva sus procesos a fuego directo. Los "
      "ahorros del sector alimentario se reportan junto a los totales del transporte, no dentro de ellos. Un balance de nitrógeno, "
      "fósforo y potasio sigue los nutrientes que salen con los residuos, el bambú y el cáñamo, la parte que devuelve cada ruta de "
      "conversión (fase acuosa y carbón de la HTL, cenizas de gasificación) y el resto que debe comprarse como fertilizante. Los "
      "precios de los residuos de campo ya incluyen la reposición de nutrientes; para el bambú y el cáñamo, el nitrógeno, fósforo y "
      "potasio comprados (55% de lo extraído con el tallo y todo lo de la semilla) se cargan en la función objetivo, de modo que "
      "nada se cuenta dos veces.")
    h2("2.4 Escenarios")
    p("Once escenarios abarcan la cuestión renovable-nuclear (Cuadro II). LC (mínimo costo) permite todas las opciones. NNN (sin "
      "nueva nuclear) refleja la política federal actual: Laguna Verde sigue operando pero no se agrega ningún reactor. RE100 retira "
      "Laguna Verde y prohíbe el hidrógeno de gas fósil. NUC50 exige que al menos la mitad de la generación sea nuclear. SOV "
      "(soberanía energética) prohíbe la pirólisis con gas importado pero permite la nuclear. SF (fisión sustentable) construye solo "
      "nodos reproductores a 950 °C con hidrógeno por el ciclo azufre-yodo y sin gas, con un sobrecosto de capital de 25%. DES "
      "(construcción de diseño) impone el programa completo de bambú, cáñamo, macroalgas y sargazo del diseño estadounidense. "
      "NEWGEN y NNN_NEWGEN abastecen el transporte solo con generación nueva, sin la hidroeléctrica, la geotérmica ni Laguna Verde "
      "existentes, que ya necesitan otros usuarios. MODAL traslada 15% del servicio de vehículos ligeros a autobuses eléctricos, "
      "autobuses de tránsito rápido y metro (con una décima parte de la energía del auto) y 10% de la carga por camión al "
      "ferrocarril eléctrico (con 12%), con 2.5 y 1.5 mil millones de dólares al año de costo de transporte público y ferroviario "
      "por cada 10% trasladado. JETQ cuenta la turbosina solo de rutas aprobadas por ASTM D7566 (HEFA, alcohol a turbosina) más "
      "hasta 5% de coprocesamiento de biocrudo (ASTM D1655). La fracción de turbosina de cada ruta lleva 10 USD por MWh y 0.8 kg "
      "de H2 por MWh de fraccionamiento, hidroisomerización y certificación. Cuatro corridas adicionales agregan fusión a 150, 100, "
      "80 y 45 USD por MWh, limitada a 15% de la generación total, y un barrido cubre todo el intervalo de costos de la fusión.")
    h2("2.5 Costos, contrafactual petrolero y emisiones")
    p(f"Doce palancas de costo (capital solar y eólico, firmeza, transmisión, recarga, almacenamiento, pirólisis, HTL, gasificación, "
      f"capital de carreteras eléctricas, entrega de hidrógeno y electrólisis) se mueven de valores de referencia hacia extremos "
      f"inferiores con una fracción de progreso f, como en el modelo estadounidense; los resultados se reportan con f = 0.75 (meta), "
      f"con casos de referencia (f = 0) y fuerte (f = 1). El diferencial de propiedad no energético de un auto eléctrico es de +100 "
      f"(referencia), -250 (meta) y -350 (fuerte) USD por vehículo al año. El contrafactual petrolero suministra los mismos servicios "
      f"de 2050 con gasolinas, diésel, turbosina, combustóleo, gas LP y gas natural a precios antes de impuestos derivados de los "
      f"promedios nacionales del 23 de noviembre de 2026 (CNE, 2026), sin IVA ni la cuota aplicable del IEPS (para el diésel, los "
      f"0.7981 pesos por litro que quedan tras el estímulo semanal del Acuerdo 173/2026; SHCP, 2026), convertidos al tipo de "
      f"cambio FIX de 19.92 pesos por dólar (Banxico, 2026): {N['gas_l']} USD por litro de gasolina y {N['dsl_l']} USD por litro de "
      f"diésel. Las sensibilidades usan el tipo de cambio de mediados de 2026 y 0.7 y 1.3 veces esos precios. Las emisiones son "
      f"parciales del pozo a la rueda: combustibles petrolíferos a 89-96 g CO2e por MJ, electricidad con las intensidades medianas "
      f"de ciclo de vida del IPCC (Schlömer et al., 2014), pirólisis con fugas de metano aguas arriba y líquidos con intensidades "
      f"por ruta.")
    h2("2.6 Combustible nuclear, fusión e incertidumbre")
    p(f"La demanda de uranio supone 160 t U por GWe al año para reactores de agua ligera (WNA, 2025), {N['haleu']} t de uranio natural "
      f"por GWt-año para HTGR de un solo paso con HALEU de 15.5% a 160 GWd por tonelada, y {N['brd']} t de metal pesado por GWt-año "
      f"para reproductores de ciclo cerrado. Los recursos de México son 5,100 t U identificadas y recuperables por debajo de 260 USD "
      f"por kg (NEA e IAEA, 2025), otras 12,700 t U no descubiertas y 150,000 t U en fosforitas marinas de Baja California (IAEA, "
      f"2026). No se reporta ningún recurso identificado de torio para México (WNA, 2026b). La fusión se trata como electricidad "
      f"firme a un costo fijo por MWh. La incertidumbre se explora con 512 sorteos conjuntos con semilla fija del progreso de costos, "
      f"cada palanca, el diferencial de autos eléctricos (triangular, de -400 a +600 USD por vehículo al año, moda -200), el valor de "
      f"los mercados de carbono sólido (0-100% del valor central), el crecimiento de la demanda, el precio del gas, las fugas, el "
      f"caso de costo de reactores, los rendimientos de biomasa y el costo de reactores de agua ligera, resolviendo LC, NNN, RE100, "
      f"NUC50 y NEWGEN con los mismos sorteos. Un tamizaje de transición mezcla linealmente los costos petroleros y alternativos de 2026 a 2050 con una "
      f"reserva de transición de 0, 2.5 o 5 mil millones de dólares al año. Un tamizaje de 2035 compara las emisiones del "
      f"transporte en esa trayectoria con un recorte proporcional al intervalo no condicionado de la NDC 3.0 (35-41% por debajo "
      f"de 2023 para toda la economía). Como el modelo es anual, un tamizaje de días representativos (cuatro estaciones x 24 h, "
      f"perfiles estilizados solares, eólicos, hidráulicos y de carga) revisa el desplazamiento diario de almacenamiento que "
      f"necesita cada solución y cobra cualquier faltante al costo de almacenamiento del modelo.")
    h("3. Resultados")
    h2("3.1 Costo y emisiones")
    p(f"Con costos meta, todos los escenarios cuestan menos que el caso petrolero más barato y reducen las emisiones parciales del transporte "
      f"{N['red_min']}-{N['red_max']}% (Fig. 1, Cuadro III). Seguir con el petróleo cuesta {N['pet_07']}-{N['pet_13']} mil millones "
      f"de dólares al año y emite {N['pet_em']} Mt CO2e al año. El sistema de mínimo costo cuesta {N['LC_cost']} mil millones al año, "
      f"{N['LC_save']} mil millones menos que el caso de 0.7 veces el precio del petróleo, y emite {N['LC_em']} Mt CO2e al año. El "
      f"suministro cuesta {N['c_supply']} mil millones, la transmisión {N['c_td']} y la recarga {N['c_charge']}, mientras que el "
      f"término vehicular es de {N['c_veh']} mil millones porque el diferencial meta de los autos eléctricos es un ahorro. La "
      f"ventaja económica descansa sobre todo en la eficiencia unas cuatro veces mayor de la tracción eléctrica. Con costos de "
      f"referencia el sistema de mínimo costo cuesta {N['LC_reference']} mil millones al año y aún ahorra {N['LC_ref_save']}. Sin "
      f"embargo, el ahorro depende de que poseer un auto eléctrico sea más barato que uno de gasolina: sin diferencia de propiedad "
      f"LC cuesta {N['s_bev0']} mil millones al año, el diferencial de equilibrio es de +{N['bev_be']} USD por vehículo al año, y con "
      f"+300 y +600 el sistema cuesta {N['s_bev300']} y {N['s_bev600']} mil millones, más que el caso petrolero más barato. La "
      f"corrección de la línea base de 2023 elevó la demanda de turbosina de {N['old_jet']} a {N['eu_jet']} TWh en 2050 y, junto con "
      f"las correcciones del IEPS del diésel, el fertilizante, la mejora de la turbosina y el calor para Asparagopsis, movió LC de "
      f"{N['old_LC']} a {N['LC_cost']} mil millones al año.")
    B.append(("fig", "MX13_Figure_1.png", "Fig. 1. Costo anual en 2050 (a) y emisiones parciales del transporte (b) de cuatro casos "
              "petroleros y siete escenarios sin petróleo con costos tecnológicos meta. La línea discontinua marca el caso petrolero "
              "más barato."))
    h2("3.2 Suministro renovable frente a nuclear")
    p(f"El sistema eléctrico de mínimo costo es {100 - int(N['LC_nuc'])}% renovable: {N['LC_pv']} GW solares y {N['LC_wind']} GW "
      f"eólicos terrestres generan la mayor parte de {N['LC_gen']} TWh (Fig. 2a). La nuclear entra mediante Laguna Verde y "
      f"{N['LC_mod']} módulos HTGR ({N['LC_gwt']} GWt), construidos no por su electricidad sino por el calor a 750 °C que permite a "
      f"la pirólisis de metano producir {N['lc_pyro']} Mt de hidrógeno y {N['lc_carbon']} Mt de carbono vendible, con un consumo de "
      f"{N['LC_gas']} miles de millones de pies cúbicos diarios de gas importado. Quitar la opción de nuevos reactores (NNN) eleva "
      f"el costo {N['NNN_dLC']} mil millones al año y desplaza el hidrógeno a la electrólisis; SOV da un resultado idéntico, "
      f"de modo que sin gas importado el modelo no construye ningún reactor nuevo. Retirar además Laguna Verde (RE100) agrega solo "
      f"{float(N['RE100_cost']) - float(N['NNN_cost']):.2f} mil millones al año. Obligar a que la mitad de la generación sea nuclear "
      f"(NUC50) cuesta {N['NUC50_dLC']} mil millones al año más que LC: {N['NUC50_lwr']} GW de nuevos reactores de agua ligera y "
      f"{N['NUC50_mod']} módulos HTGR sustituyen toda la eólica terrestre. El sistema reproductor (SF) necesita {N['SF_mod']} módulos "
      f"y cuesta {N['SF_dLC']} mil millones al año más que LC, aunque tiene las menores emisiones ({N['SF_em']} Mt CO2e al año). La "
      f"pirólisis que abarata LC también mantiene gas fósil en el sistema: {N['fg_pyro']} TWh al año de gas para pirólisis más "
      f"{N['fg_pipe']} TWh de gas en compresores de ductos. El sistema está libre de petróleo, no de combustibles fósiles; SOV, SF y "
      f"RE100 son las opciones sin gas.")
    p(f"El uso de suelo difiere poco porque lo dominan el bambú y el cáñamo: {N['LC_land']} Mha en LC frente a {N['NNN_land']} Mha "
      f"en NNN (Fig. 2b). Las huellas directas de la solar, la eólica y los reactores son de 0.1 Mha o menos cada una. Las "
      f"diferencias físicas decisivas son el gas importado, que solo usan los escenarios con pirólisis, y el uranio, que sube de "
      f"{N['lv_tu']} t U al año (Laguna Verde) a {N['nuc_tu']} t U al año en NUC50. En los casos de sensibilidad LC sigue siendo el "
      f"escenario más barato; NUC50 iguala a NNN solo con costos bajos de reactores ({N['s_lowrx_nuc']} mil millones) o con nuevos "
      f"reactores de agua ligera a 80 USD por MWh ({N['s_lwr80_nuc']} mil millones) (Fig. S3).")
    B.append(("fig", "MX13_Figure_2.png", "Fig. 2. Generación eléctrica por fuente (a) y cuatro métricas de comparación (b): costo por "
              "encima del escenario de mínimo costo, tierra para solar, eólica, bambú y cáñamo, gas importado para pirólisis de "
              "metano y demanda de uranio."))
    h2("3.3 Líquidos renovables de bambú, cáñamo y residuos")
    p(f"Los combustibles líquidos para aviación, transporte marítimo, extensores de autonomía y vehículos residuales suman "
      f"{N['LC_liq']} TWh al año en todos los escenarios. En LC, la HTL de biomasa terrestre aporta {N['htl_twh']} TWh, el etanol de "
      f"caña {N['eth_twh']} TWh y el aceite de semilla de cáñamo {N['hempoil_twh']} TWh (Fig. 3). La biomasa proviene de "
      f"{N['bam_mt']} Mt de bambú en {N['bam_mha']} Mha, {N['hemp_mt']} Mt de tallo de cáñamo en {N['hemp_mha']} Mha, {N['res_mt']} "
      f"Mt de residuos de campo y {N['agro_mt']} Mt de residuos de proceso y agroindustriales, incluidas {N['straw_mt']} Mt de paja de "
      f"caña y {N['agave_mt']} Mt de bagazo y pencas de agave. Ambos cultivos dedicados se usan hasta sus límites regionales en LC; "
      f"sin cáñamo el sistema de mínimo costo cuesta {N['s_nohemp_lc']} mil millones al año. Mantener el cáñamo fuera de las zonas "
      f"áridas cuesta {N['s_aridhemp_d']} mil millones al año frente al diseño anterior de 1.2 Mha, y sin los residuos "
      f"agroindustriales nombrados el costo sube {N['s_nonamed_d']} mil millones al año y las emisiones llegan a {N['s_nonamed_em']} "
      f"Mt CO2e al año. Las macroalgas marinas y el sargazo no se seleccionan a mínimo costo; la "
      f"construcción de diseño agrega {N['DES_osw']} GW de eólica marina con macroalgas cultivadas y 0.30 Mt de sargazo, con "
      f"{N['DES_dLC']} mil millones al año por encima de LC (Figs. S7 y S8).")
    B.append(("fig", "MX13_Figure_3.png", "Fig. 3. Combustible líquido renovable por ruta de conversión (a) y biomasa terrestre usada "
              "por insumo (b)."))
    h2("3.4 Uranio y torio nacionales")
    p(f"El uranio identificado de México abastecería a Laguna Verde ({N['lv_tu']} t U al año) durante {N['lv_yrs']} años, a la "
      f"flota de mínimo costo durante {N['lc_yrs']} años y a la flota nuclear durante {N['nuc_yrs']} años (Fig. 4, Cuadro IV). Sumar "
      f"los recursos no descubiertos extiende NUC50 a {N['nuc_yrs_und']} años, y las fosforitas de Baja California a "
      f"{N['nuc_yrs_ph']} años, cerca de la vida de una planta, si la recuperación de uranio de fosfatos llegara a ser rentable. Un "
      f"México con predominio nuclear importaría, por tanto, combustible, como lo hace hoy Laguna Verde. Los reproductores cambian "
      f"la aritmética: la flota SF consume solo {N['sf_new']} t de metal fértil al año, que los recursos identificados podrían "
      f"aportar durante {N['sf_new_yrs']} años, pero sus {N['sf_gwe']} GWe necesitarían unas {N['sf_pu']} t de plutonio de arranque, "
      f"mientras que el combustible gastado de Laguna Verde podría contener unas {N['lv_pu']} t, suficientes para {N['lv_pu_gwe']} "
      f"GWe. El torio no puede contabilizarse: se conocen ocurrencias de allanita y monacita en Oaxaca y otros estados, pero no se ha "
      f"cuantificado ningún recurso.")
    B.append(("fig", "MX13_Figure_4.png", "Fig. 4. Años de combustible para los reactores de 2050 que podrían aportar los recursos de "
              "uranio de México en cada escenario con centrales nucleares. La línea discontinua marca una vida útil de 60 años."))
    h2("3.5 Fusión")
    p(f"La fusión solo se selecciona cuando su electricidad cuesta {N['fus_lc']} USD por MWh o menos en LC y NNN, y {N['fus_re']} USD "
      f"por MWh o menos en RE100 (Fig. 5). A 30 USD por MWh aportaría {N['fus_gw30']} GW y ahorraría {N['fus_save30']} mil millones "
      f"al año, cerca de 4% del costo del sistema. Esos umbrales están en el extremo optimista de las proyecciones publicadas: los "
      f"estudios Monte Carlo ubican la fusión madura en 110-144 USD por MWh (Böhnlein et al., 2026), y un estudio de abajo hacia "
      f"arriba de una planta tokamak tipo ARC estima 140-550 USD por MWh (Araiinejad, 2024). El progreso reciente es real (NIF "
      f"obtuvo 8.6 MJ con 2.08 MJ de energía láser; LLNL, 2026), pero ITER planea ahora la operación con deuterio-tritio en 2039 "
      f"(ITER Organization, 2024) y las primeras plantas comerciales en el extranjero apuntan a finales de la década de 2020 y "
      f"principios de la de 2030. Para el transporte mexicano de 2050 la fusión es una opción por vigilar, no un pilar.")
    B.append(("fig", "MX13_Figure_5.png", "Fig. 5. Cambio del costo del sistema en 2050 (a) y capacidad de fusión seleccionada (b) en "
              "función del costo de la electricidad de fusión para tres casos de política. La banda gris muestra el intervalo de "
              "costos maduros de Böhnlein et al. (2026); la línea discontinua marca 45 USD por MWh."))
    h2("3.6 Incertidumbre y transición")
    p(f"En los 512 sorteos conjuntos el sistema de mínimo costo cuesta {N['j_LC_cost_p5']}-{N['j_LC_cost_p95']} mil millones al año "
      f"(percentiles 5-95; mediana {N['j_LC_cost_p50']}) y ahorra {N['j_LC_saving_p5']}-{N['j_LC_saving_p95']} mil millones al año "
      f"frente al caso petrolero más barato de cada sorteo; ahorran dinero {N['j_LC_share']}% de los sorteos de LC, "
      f"{N['j_NNN_share']}% de los de NNN y {N['j_NUC50_share']}% de los de NUC50 (Fig. 6a, Cuadro V). Los sorteos que pierden son "
      f"los de costos de propiedad adversos de los autos eléctricos, que admite el intervalo más amplio de esta versión. El sobrecosto de excluir nueva nuclear es de {N['j_NNN_d_p5']}-{N['j_NNN_d_p95']} mil millones al año, el del "
      f"suministro solo renovable de {N['j_RE100_d_p5']}-{N['j_RE100_d_p95']}, el de abastecer el transporte solo con generación "
      f"nueva de {N['j_NEWGEN_d_p5']}-{N['j_NEWGEN_d_p95']} y el de un sistema con predominio nuclear de "
      f"{N['j_NUC50_d_p5']}-{N['j_NUC50_d_p95']}. En el tamizaje de transición con 0.7 veces los precios del petróleo, los ahorros "
      f"anuales sostenidos comienzan en {N['tr07_0']}, {N['tr07_25']} o {N['tr07_5']} con reservas de 0, 2.5 o 5 mil millones al "
      f"año, y los ahorros descontados hasta 2050 son de {N['tr07_d0']}-{N['tr07_d5']} mil millones (Fig. 6b).")
    B.append(("fig", "MX13_Figure_6.png", "Fig. 6. (a) Ahorro frente al caso petrolero más barato en 512 sorteos conjuntos; las barras "
              "muestran la mediana y los percentiles 5-95. (b) Ahorro anual de una transición gradual 2026-2050 frente a 0.7 veces los "
              "precios del petróleo para tres reservas de transición."))
    h2("3.7 Metano agropecuario y el sistema nacional")
    p(f"El programa de metano (suplemento alimenticio de Asparagopsis, {N['asp_kt']} kt secas al año, y digestión de estiércol "
      f"confinado y aguas residuales) abate {N['meth_tot']} Mt CO2e al año con un costo de {N['meth_cost']} mil millones al año, a "
      f"partir de emisiones entéricas que la modelación nacional ubica en unos 2 Tg CH4 al año (Castelán-Ortega et al., 2014). Sus "
      f"{N['asp_twh']} TWh al año de calor para tanques provienen {N['asp_hub']} TWh del calor residual de los nodos y {N['asp_hp']} "
      f"TWh de bombas de calor que usan {N['asp_hpel']} TWh de electricidad, ambos ahora costeados. La figura 7 muestra el sistema "
      f"de mínimo costo.")
    B.append(("fig", "MX13_Figure_7.png", "Fig. 7. Sistema nacional esquemático del escenario de mínimo costo sobre la línea de costa "
              "y las carreteras federales de Natural Earth 10m (escala 1:10,000,000); el mapa es esquemático, no un trazo de "
              "ingeniería. Los hexágonos rellenos son los sitios de nodo construidos en LC y los vacíos, candidatos; los recuadros "
              "discontinuos son zonas candidatas de eólica marina y macroalgas no seleccionadas en LC. Los estados con bambú y "
              "cáñamo van achurados."))
    h2("3.8 Calor de los reactores para la industria alimentaria mexicana")
    p(f"Los diecinueve usos alimentarios necesitan {N['ag_nat']} TWh al año de calor o frío en todo el país, de los cuales "
      f"{N['ag_reach']} TWh quedan al alcance de un sitio de nodo (Fig. 8a). Los usos que sustituyen gas LP, combustóleo o leña son "
      f"los de mayor valor: la nixtamalización ({N['ag_nix_val']} USD por MWh de calor residual), el secado de cultivos "
      f"({N['ag_dry_val']} USD) y el vapor tequilero ({N['ag_teq_val']} USD); el calor que sustituye gas natural en casas sombra del "
      f"Bajío vale menos pero sigue siendo positivo. El enfriamiento por absorción pierde {str(N['ag_cool_val']).lstrip('-')} USD "
      f"por MWh frente a enfriadores eléctricos con una red limpia, y el vapor de ingenio pierde "
      f"{str(N['ag_sugar_val']).lstrip('-')} USD porque los ingenios ya queman su propio bagazo (Fig. 8b). Los nodos de mínimo costo "
      f"se construyen en {N['sites_n']} sitios ({N['sites_names'].replace(' and ', ' y ')}), que alcanzan {N['sites_share']}% del "
      f"mercado de valor positivo. Venden {N['ag_sold']} TWh de calor residual (frente a {N['old_heat']} TWh cuando se suponían "
      f"abiertos los siete sitios) y entregan {N['ag_deliv']} TWh: "
      f"{N['ag_teq']} TWh de vapor para tequila, {N['ag_shade']} TWh a casas sombra del Bajío y {N['ag_nix']} TWh a molinos de "
      f"nixtamal, con cantidades menores para el secado de chile, café y cacao. Esto desplaza {N['ag_fuel']} TWh de combustible y "
      f"{N['ag_co2']} Mt CO2 al año en términos brutos; tras los {N['ag_hp']} TWh de electricidad de las bombas de calor el ahorro "
      f"neto es de {N['ag_co2_net']} Mt ({N['ag_co2_grid']} Mt si esa electricidad viniera de la red actual), con un valor neto de "
      f"{N['ag_val']} millones de dólares al año para el sector alimentario. La "
      f"cantidad es pequeña porque la mayoría de los productores está lejos de un nodo, no por falta de calor: los módulos de "
      f"mínimo costo liberan {N['ag_lc_supply']} TWh de calor aprovechable. El resto de la demanda de secado se atiende mejor con "
      f"secadores solares con bomba de calor en las fincas, que este tamizaje no modela.")
    p(f"El balance de nutrientes muestra que el sistema de mínimo costo extrae {N['nu_rem_n']} kt de N, {N['nu_rem_p']} kt de P y "
      f"{N['nu_rem_k']} kt de K al año con los residuos, el bambú y el cáñamo. La HTL devuelve {N['nu_rec_n']} kt de N, "
      f"{N['nu_rec_p']} kt de P y {N['nu_rec_k']} kt de K en su fase acuosa y su carbón, y quedan {N['nu_buy_n']} kt de N, "
      f"{N['nu_buy_p']} kt de P y {N['nu_buy_k']} kt de K por comprar como fertilizante ({N['nu_cost']} mil millones de dólares al "
      f"año con precios supuestos). La parte que corresponde al bambú y al cáñamo se carga en el costo del sistema; la de los "
      f"residuos de campo ya está dentro de su precio entregado.")
    B.append(("fig", "MX13_Figure_8.png", "Fig. 8. Calor residual de los reactores para la industria alimentaria. (a) Demanda de calor o "
              "frío en todo el país, a menos de 30 km de un sitio de nodo y atendida en los escenarios de mínimo costo y con "
              "predominio nuclear (escala logarítmica). (b) Valor neto por MWh de calor residual frente al combustible que cada uso "
              "quema hoy."))
    h2("3.9 Robustez: generación, carbono, turbosina, cambio modal y el hito de 2035")
    p(f"Abastecer el transporte solo con generación nueva (NEWGEN), para que la hidroeléctrica, la geotérmica y Laguna Verde "
      f"existentes sigan con sus usuarios actuales, eleva el costo de LC {N['NEWGEN_dLC']} mil millones al año y construye más nodos "
      f"HTGR; sin nueva nuclear la misma regla agrega {float(N['NNN_NEWGEN_cost']) - float(N['LC_cost']):.2f} mil millones. Valorar "
      f"las centrales existentes con un costo de oportunidad de 70 USD por MWh agrega {N['s_opp_d']} mil millones, y duplicar la "
      f"transmisión y distribución con un cargo de 10 USD por MWh a las renovables remotas agrega {N['s_tx_d']} mil millones "
      f"(Cuadro S5). El tamizaje de días representativos muestra que la solución anual necesita hasta {N['h_LC_max']} GWh diarios de "
      f"desplazamiento de almacenamiento en verano en LC ({N['h_NNN_max']} en NNN) que el programa anual no compró; cobrar "
      f"{N['h_LC_twh']} TWh al año de desplazamiento al costo de almacenamiento del modelo agrega {N['h_LC_add']} mil millones al "
      f"año (total de LC {N['h_LC_tot']} mil millones; NNN {N['h_NNN_tot']}), con un vertimiento cercano a {N['h_LC_curt']}% "
      f"(Fig. S9b). Los perfiles son estilizados, así que es una revisión de orden de magnitud, no un despacho.")
    p(f"El carbono sólido de la pirólisis genera {N['c_rev']} mil millones de dólares al año en LC. Sin valor de mercado el sistema "
      f"cuesta {N['s_c0_d']} mil millones más, con una cuarta parte del valor {N['s_c25_d']} mil millones más, y si todo el carbono "
      f"va a almacenamiento permanente {N['s_cst_d']} mil millones más; LC sigue siendo el escenario más barato en cada caso. Si el "
      f"negro de humo, el carbono metalúrgico y otros productos se quemaran u oxidaran al final de su vida sin desplazar carbono "
      f"fósil, regresarían al aire hasta {N['c_eol']} Mt CO2 al año, que el límite parcial no cuenta. Limitar la turbosina a rutas "
      f"aprobadas por ASTM más 5% de coprocesamiento (JETQ) agrega {N['JETQ_dLC']} mil millones al año y eleva las emisiones a "
      f"{N['JETQ_em']} Mt CO2e al año, porque el biocrudo hidrotérmico aún no es un componente aprobado para turbosina. Trasladar "
      f"15% del servicio de autos al transporte público y 10% de la carga por camión al ferrocarril (MODAL) reduce la energía y las "
      f"emisiones ({N['MODAL_em']} Mt CO2e al año) pero, con el costo supuesto de transporte público y ferroviario de "
      f"{N['c_modal']} mil millones al año y sin valorar tiempo, congestión ni calidad del aire, cuesta {N['MODAL_dLC']} mil "
      f"millones más que LC.")
    p(f"En el camino a 2050, una adopción lineal de 2026 a 2050 reduce las emisiones del transporte del pozo a la rueda de "
      f"{N['ndc_e23']} Mt CO2e en 2023 a {N['ndc_lin']} Mt en 2035, {N['ndc_lin_cut']}% menos. Un recorte proporcional al intervalo "
      f"no condicionado de la NDC 3.0 (SEMARNAT, 2025) requeriría {N['ndc_t_hi']}-{N['ndc_t_lo']} Mt, lo que exige convertir "
      f"{N['ndc_x_lo']}-{N['ndc_x_hi']}% de la flota y del sistema de combustibles hacia 2035 en lugar de {N['ndc_x_lin']}% (Fig. "
      f"S9a). Como el sistema alternativo es más barato por año que el petróleo con costos meta, la trayectoria más rápida también "
      f"eleva el ahorro descontado a 2050 de {N['ndc_d_lin']} a {N['ndc_d_ndc']} mil millones de dólares. La NDC 3.0 no fija una "
      f"meta separada de transporte en esta forma; el recorte proporcional es nuestra lectura.")
    h("4. Discusión")
    p(f"La comparación renovable-nuclear para México difiere de la de Estados Unidos en un punto importante: el calor firme bajo en "
      f"carbono vale sobre todo como habilitador de la pirólisis de metano, y la pirólisis depende del gas importado de Estados "
      f"Unidos. Cuando se excluye la importación de gas por razones de seguridad energética, el sistema de mínimo costo no construye "
      f"reactores nuevos y el costo de la política actual ({N['j_NNN_d_p5']}-{N['j_NNN_d_p95']} mil millones al año en los sorteos "
      f"conjuntos) es pequeño frente al ahorro de dejar el petróleo. A la inversa, un programa con predominio nuclear es asequible "
      f"frente al petróleo, pero no se abastecería con combustible nacional, y un programa reproductor con combustible nacional "
      f"requeriría material físil importado o reprocesado y una industria del ciclo de combustible que México no tiene.")
    p(f"Para la atmósfera el resultado es robusto: todos los escenarios reducen cerca de 90% o más las emisiones parciales del transporte, y "
      f"la diferencia entre el escenario más barato y el más limpio (LC frente a SF) es de "
      f"{float(N['LC_em']) - float(N['SF_em']):.1f} Mt CO2e al año. Como la electrificación elimina la combustión en el escape en la "
      f"Ciudad de México, Guadalajara y Monterrey, se espera que el cambio también reduzca los NOx urbanos, los compuestos orgánicos "
      f"volátiles y las partículas finas, aunque este tamizaje no los cuantifica. Un estudio regional de calidad del aire con el "
      f"inventario nacional de emisiones sería el siguiente paso natural. Dos cobeneficios también son atmosféricos: la cosecha en "
      f"verde de la caña elimina la quema a cielo abierto de {N['straw_mt']} Mt de paja al año, y el vapor y el calor de secado de "
      f"los reactores desplazan gas LP, combustóleo y leña en tequileras, molinos de nixtamal y secadores. La seguridad energética "
      f"mejora más en los escenarios sin gas: LC elimina las importaciones de petróleo pero conserva unos {N['fg_tot']} TWh al año de "
      f"gas mayormente importado, que SOV, SF y RE100 evitan con {N['SOV_dLC']}, {N['SF_dLC']} y {N['RE100_dLC']} mil millones al año.")
    p("Aplican varias limitaciones. El modelo es un tamizaje nacional anual; la suficiencia horaria solo se revisa con días "
      "representativos estilizados, la transmisión solo como un cargo de costo y la ubicación solo mediante sitios candidatos. Los "
      "costos dependen de un aprendizaje que aún no ha ocurrido, y el diferencial de propiedad de los autos eléctricos decide si el "
      "sistema ahorra dinero. Los límites de remoción de residuos, los rendimientos de bambú y cáñamo y la productividad de "
      "las macroalgas no se han validado en campo en México, y el cáñamo requiere un marco regulatorio. El alcance de 30 km del "
      "calor, las intensidades térmicas y las participaciones de mercado de los usos alimentarios son supuestos, y dos zonas de "
      "macroalgas aún carecen de una especie nativa cultivada confirmada. El sargazo contiene arsénico "
      "y metales pesados que deben retirarse antes de la HTL o de la aplicación de residuos al suelo. El límite parcial de emisiones "
      "omite la fabricación de vehículos y el cambio de uso del suelo.")
    h("5. Conclusiones")
    p(f"Un sistema de transporte sin petróleo para México en 2050 podría costar {N['LC_cost']} mil millones de dólares al año con "
      f"costos meta condicionales, por debajo de todos los casos petroleros evaluados, y reducir las emisiones del transporte de "
      f"{N['pet_em']} a {N['LC_em']} Mt CO2e al año, siempre que poseer un auto eléctrico no cueste más de {N['bev_be']} dólares "
      f"al año por encima de uno de gasolina. Las renovables son la columna vertebral en todos los escenarios rentables; la "
      f"energía nuclear agrega valor sobre todo como calor de proceso, y excluirla cuesta unos {N['NNN_dLC']} mil millones al año. "
      f"El uranio conocido de México no puede sostener una flota con predominio nuclear, y la fusión tendría que llegar a unos "
      f"{N['fus_lc']}-{N['fus_re']} USD por MWh para ser relevante. El bambú, el cáñamo en tierras no áridas y los residuos agrícolas "
      f"y agroindustriales pueden aportar los combustibles líquidos restantes, y el calor residual de los reactores es más útil para "
      f"las tequileras, los molinos de nixtamal y los secadores cercanos a los nodos. Cumplir una parte proporcional de la NDC 3.0 "
      f"en 2035 exige una adopción muy por delante de una trayectoria lineal.")
    return B


def tables(N):
    from mx_text_en import tables as t_en
    T = t_en(N)
    titles = ["Cuadro I. Principales datos de México y fuentes.", "Cuadro II. Definición de escenarios.",
              f"Cuadro III. Resultados de 2050 con costos meta. El ahorro es frente al caso petrolero más barato "
              f"({N['pet_low']} mil millones de USD al año).",
              "Cuadro IV. Demanda de uranio en 2050 y años de abasto con recursos mexicanos.",
              "Cuadro V. Incertidumbre conjunta, 512 sorteos condicionales (mil millones de USD al año)."]
    heads = [["Dato", "Valor", "Fuente"], ["Clave", "Nueva nuclear", "Laguna Verde", "Pirólisis con gas", "Otra regla"],
             ["Escenario", "Costo (mil MUSD/año)", "Ahorro (mil MUSD/año)", "Emisiones (Mt CO2e/año)", "Nuclear (%)", "Solar (GW)",
              "Eólica (GW)", "Módulos HTGR", "Nuevos LWR (GW)", "Gas (Bcf/d)", "Tierra (Mha)"],
             ["Escenario", "Ciclo de combustible", "Demanda de U (t/año)", "Identificado (años)", "+ no descubierto (años)", "+ fosforitas (años)"],
             ["Escenario", "Costo p5", "Costo p50", "Costo p95", "Ahorro p5", "Ahorro p50", "Ahorro p95", "Sorteos con ahorro (%)"]]
    tr = {"Transport final energy, 2023": "Energía final del transporte, 2023", "2,567.72 PJ (48.8% of final energy)": "2,567.72 PJ (48.8% del consumo final)",
          "Gasoline / diesel share of transport energy": "Participación de gasolinas / diésel", "Total GHG 2022 (excl. LULUCF); road share": "GEI totales 2022 (sin UTCUTS); autotransporte",
          "Registered motor vehicles, 2024": "Vehículos de motor registrados, 2024", "61.26 million": "61.26 millones", "Solar PV capital cost": "Costo de capital fotovoltaico",
          "1,552 MWe net; licences to 2050/2055": "1,552 MWe netos; licencias a 2050/2055", "Gas import share, 2025": "Gas importado, 2025",
          "~77% of demand": "~77% de la demanda", "Identified uranium (<USD 260 kg-1)": "Uranio identificado (<260 USD/kg)",
          "Undiscovered U; phosphate U": "U no descubierto; U en fosforitas", "Crop residues generated": "Residuos agrícolas generados",
          "75.73 Mt dry (60.13 primary)": "75.73 Mt secas (60.13 primarios)", "Pre-tax gasoline / diesel, Nov 2026": "Gasolina / diésel sin impuestos, nov. 2026",
          "2050 service growth": "Crecimiento del servicio a 2050", "Assumption": "Supuesto", "Allowed": "Permitida", "None": "Ninguna",
          "Operating": "En operación", "Retired": "Retirada", "Current federal policy": "Política federal actual", "Renewable-only": "Solo renovables",
          "Nuclear >= 50% of generation": "Nuclear >= 50% de la generación", "No imported-gas hydrogen": "Sin hidrógeno de gas importado",
          "Breeder hubs only": "Solo nodos reproductores", "950 °C, sulfur-iodine H2, nuclear >= 50%": "950 °C, H2 azufre-yodo, nuclear >= 50%",
          "Full bamboo, hemp, seaweed, Sargassum": "Bambú, cáñamo, macroalgas y sargazo completos", "once-through": "un solo paso",
          "closed breeder": "reproductor cerrado", "x1.30 (1.10-1.50)": "x1.30 (1.10-1.50)",
          "Tequila production, 2025; agave used": "Producción de tequila, 2025; agave usado", "583 million L; 2.1 Mt": "583 millones de L; 2.1 Mt",
          "Sugarcane milled (2018-2024 mean)": "Caña molida (promedio 2018-2024)", "50.98 Mt yr-1": "50.98 Mt al año",
          "Farmed shrimp, 2025": "Camarón de granja, 2025",
          "SENER (2025a), Table 3.17": "SENER (2025a), Cuadro 3.17", "Road / aviation / rail and navigation, 2023": "Autotransporte / aviación / ferrocarril y navegación, 2023",
          "Diesel IEPS cuota, 21-27 Nov 2026": "Cuota del IEPS al diésel, 21-27 nov. 2026", "0.7981 MXN L-1 (stimulus 89.16%)": "0.7981 MXN/L (estímulo 89.16%)",
          "NDC 3.0, 2035 net emissions": "NDC 3.0, emisiones netas en 2035", "364-404 Mt CO2e (unconditional)": "364-404 Mt CO2e (no condicionada)",
          "Not used": "No se usa", "No existing hydro or geothermal for transport": "Sin hidroeléctrica ni geotérmica existentes para el transporte",
          "NNN with new generation only": "NNN solo con generación nueva", "15% car service to transit, 10% freight to rail": "15% del servicio de autos al transporte público, 10% de la carga al ferrocarril",
          "Jet only from ASTM D7566 routes + 5% co-processing": "Turbosina solo de rutas ASTM D7566 + 5% de coprocesamiento"}
    out = []
    for i, (t, hd, rows) in enumerate(T):
        out.append((titles[i], heads[i], [[tr.get(c, c) if isinstance(c, str) else c for c in r] for r in rows]))
    return out
