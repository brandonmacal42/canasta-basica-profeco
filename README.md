# Radar de Precios PROFECO 2026

    ## 1. Descripción del proyecto

    Proyecto de análisis de precios a partir de archivos CSV de PROFECO
    correspondientes a enero, febrero y marzo de 2026.

    El objetivo es construir una herramienta que permita analizar los
    precios de productos de la canasta básica, comparar establecimientos y
    regiones, y observar la evolución de los precios a lo largo del tiempo.

    La solución prevista contempla:

    -   **Procesamiento y análisis:** Python, Pandas y NumPy.
    -   **Base de datos:** PostgreSQL y SQLAlchemy.
    -   **Backend:** FastAPI.
    -   **Frontend:** React, TypeScript y Vite.
    -   **Estilos:** SCSS.
    -   **Visualizaciones:** Plotly.
    -   **Pruebas:** Pytest.

    > El proyecto se encuentra en una etapa inicial de exploración y
    > diagnóstico de datos. Todavía no se ha implementado la base de datos,
    > el backend ni el dashboard.

    ------------------------------------------------------------------------

    ## 2. Datos de entrada

    Los archivos originales se encuentran en `data/2026/`.

    Se han identificado seis archivos CSV:

    Archivo                  Registros
    ------------------ ---------------
    `01-2026_Q1.csv`           496,726
    `01-2026_Q2.csv`           630,371
    `02-2026_Q1.csv`           496,645
    `02-2026_Q2.csv`           547,811
    `03-2026_Q1.csv`           558,146
    `03-2026_Q2.csv`           501,776
    **Total**            **3,231,475**

    Cada archivo contiene las siguientes 15 columnas:

    ``` text
    producto
    presentacion
    marca
    categoria
    catalogo
    precio
    fecha_registro
    cadena_comercial
    giro
    nombre_comercial
    direccion
    estado
    municipio
    latitud
    longitud
    ```

    ### Observaciones iniciales

    -   `precio`, `latitud` y `longitud` se identificaron como columnas
        numéricas.
    -   `fecha_registro` está almacenada como texto y deberá convertirse y
        validarse durante el procesamiento.
    -   Se encontraron seis valores nulos en `03-2026_Q2.csv`, distribuidos
        entre `nombre_comercial`, `direccion`, `estado`, `municipio`,
        `latitud` y `longitud`.
    -   Los datos incluyen productos de diferentes tipos: alimentos,
        bebidas, medicamentos, electrodomésticos, útiles escolares,
        artículos de cuidado personal, entre otros.
    -   Los archivos contienen observaciones de fechas específicas; no debe
        suponerse que existe cobertura diaria continua.

    Los archivos originales deben conservarse sin modificaciones. Los
    procesos de limpieza y transformación deben generar archivos derivados
    en `data/processed/`.

    ------------------------------------------------------------------------

    ## 3. Estructura de trabajo

    Estructura utilizada hasta ahora:

    ``` text
    canastaBasica/
    ├── data/
    │   ├── 2026/
    │   │   ├── 01-2026_Q1.csv
    │   │   ├── 01-2026_Q2.csv
    │   │   ├── 02-2026_Q1.csv
    │   │   ├── 02-2026_Q2.csv
    │   │   ├── 03-2026_Q1.csv
    │   │   └── 03-2026_Q2.csv
    │   └── processed/
    ├── scripts/
    └── README.md
    ```

    `data/2026/` contiene los archivos originales. `data/processed/`
    contiene resultados generados por los scripts. `scripts/` contiene los
    programas de exploración, diagnóstico y procesamiento.

    ------------------------------------------------------------------------

    ## 4. Trabajo realizado: exploración y diagnóstico

    ### 4.1 Exploración general

    Se revisó la estructura de los CSV, el número de registros, las
    columnas, los tipos de datos, los valores nulos, las categorías, los
    catálogos y las cadenas comerciales.

    Esto permitió conocer el volumen y la heterogeneidad de los datos antes
    de diseñar un proceso de transformación.

    ### 4.2 Catálogos y categorías

    Se identificaron 11 catálogos:

    -   Básicos
    -   Electrodomésticos
    -   Especial
    -   Frutas y Legumbres
    -   Juguetes
    -   Medicamentos
    -   Mercados
    -   Navideños
    -   PACIC
    -   Pescados y Mariscos
    -   Útiles Escolares

    También se encontraron 101 combinaciones distintas de catálogo y
    categoría.

    **Hallazgo:** un mismo producto puede aparecer en más de un catálogo y,
    en algunos casos, en más de una categoría. Por ejemplo, el agua con gas
    Peñafiel de 600 ml aparece en `Especial` y `Básicos`, con
    clasificaciones distintas.

    Por lo tanto, catálogo y categoría no deben tratarse como atributos
    únicos e invariables de un producto. Deben conservarse asociados a la
    observación o clasificación correspondiente.

    ### 4.3 Duplicados exactos

    El script `analyze_duplicates.py` detectó 90 copias adicionales exactas
    dentro de los archivos analizados.

    Archivo              Copias adicionales exactas
    ------------------ ----------------------------
    `01-2026_Q1.csv`                              0
    `01-2026_Q2.csv`                              0
    `02-2026_Q1.csv`                              0
    `02-2026_Q2.csv`                             59
    `03-2026_Q1.csv`                              8
    `03-2026_Q2.csv`                             23
    **Total**                                **90**

    Estas cifras representan copias adicionales, no el total de filas que
    pertenecen a grupos duplicados.

    La búsqueda se realizó dentro de cada archivo; no constituye una
    comprobación exhaustiva de duplicados exactos entre archivos diferentes.

    **Decisión:** no eliminar registros automáticamente. Antes de excluirlos
    se debe determinar si son duplicados técnicos o registros que
    representan observaciones distintas.

    ------------------------------------------------------------------------

    ## 5. Análisis de discrepancias de precios

    Se investigaron grupos que comparten características de producto,
    clasificación, establecimiento y fecha, pero presentan más de un precio.

    ### 5.1 Primera agrupación

    El script `calculate_average_prices.py` agrupó por producto,
    presentación, marca, establecimiento y fecha, sin incluir catálogo ni
    categoría.

    Resultado:

    Métrica                           Resultado
    ------------------------------- -----------
    Registros originales              3,231,475
    Grupos consolidados               3,172,983
    Grupos con varios registros          58,409
    Grupos con precios diferentes         3,563

    Esta agrupación podía combinar observaciones clasificadas en catálogos o
    categorías diferentes. Por eso no se considera una consolidación
    definitiva.

    ### 5.2 Agrupación conservando la clasificación

    Posteriormente se utilizó `calculate_average_prices_by_catalog.py`, que
    incluye catálogo y categoría en las columnas de agrupación.

    Columnas utilizadas:

    ``` python
    group_columns = [
        "producto",
        "presentacion",
        "marca",
        "catalogo",
        "categoria",
        "cadena_comercial",
        "nombre_comercial",
        "direccion",
        "estado",
        "municipio",
        "fecha_registro",
    ]
    ```

    Resultado:

    Métrica                           Resultado
    ------------------------------- -----------
    Registros originales              3,231,475
    Grupos consolidados               3,229,447
    Grupos con varios registros           1,983
    Grupos con precios diferentes         1,894

    La consolidación calcula métricas como:

    -   Precio promedio.
    -   Precio mínimo.
    -   Precio máximo.
    -   Cantidad de registros.
    -   Cantidad de precios diferentes.
    -   Archivos de origen.
    -   Diferencia porcentual.
    -   Indicador de discrepancia.

    **Importante:** esta agrupación es una regla provisional de análisis. La
    combinación de nombre de producto, presentación, marca y datos del
    establecimiento no garantiza por sí sola que se haya identificado un SKU
    o una sucursal de manera inequívoca.

    ### 5.3 Distribución de las discrepancias

    El análisis de los 1,894 grupos con precios diferentes produjo estos
    resultados:

    **Cantidad de registros por grupo**

        Registros en el grupo   Grupos
    ----------------------- --------
                            2    1,849
                            3       45

    **Diferencia porcentual**

    Rango               Grupos
    ----------------- --------
    Hasta 1%                68
    Entre 1% y 5%          284
    Entre 5% y 10%         274
    Entre 10% y 30%        843
    Más de 30%             425

    Estadísticas de la diferencia porcentual:

    Estadística             Resultado
    --------------------- -----------
    Promedio                   30.82%
    Desviación estándar         44.47
    Mínimo                      0.00%
    Percentil 25                6.13%
    Mediana                    14.42%
    Percentil 75               25.14%
    Máximo                    342.11%

    La diferencia porcentual es una medida calculada por el script; para
    interpretar sus resultados debe consultarse la fórmula implementada en
    dicho archivo.

    ### 5.4 Productos con más grupos discrepantes

    Producto                                Grupos
    ------------------------------------- --------
    Protector Solar                            617
    Cubrebocas                                 356
    Sacapuntas                                 112
    Leche Ultrapasteurizada                     47
    Refresco                                    39
    Papas Fritas y Similares                    36
    Mole Rojo en Pasta                          26
    Alimento Preparado para Niños               22
    Cerveza                                     19
    Pastelillos y Pan Dulce Empaquetado         17

    Los tres primeros productos concentran aproximadamente el 57.3% de los
    grupos discrepantes.

    ### 5.5 Establecimientos con más grupos discrepantes

    Establecimiento                             Grupos
    ----------------------------------------- --------
    Walmart Express Sucursal Virreyes               89
    Soriana Hiper Sucursal la Villa (255)           68
    Mercado Soriana Sucursal Center Plaza           67
    Walmart Sucursal Interlomas                     58
    Soriana Hiper Sucursal Aragon (268)             46
    Soriana Hiper Sucursal Miramontes (300)         32
    Lacomer Sucursal el Dorado                      26
    Mega Soriana Sucursal Coacalco                  24

    Estos conteos no demuestran que un establecimiento tenga peor calidad de
    datos. Para comparar establecimientos se necesitaría calcular la
    proporción de discrepancias respecto de su volumen total de
    observaciones.

    ### 5.6 Inspección de registros originales

    Se inspeccionaron ejemplos de discrepancias directamente en los CSV
    originales.

    En los primeros 15 grupos revisados se recuperaron 30 registros. En los
    ejemplos observados, las parejas de registros tenían:

    -   El mismo producto, presentación y marca.
    -   La misma clasificación.
    -   El mismo establecimiento y fecha.
    -   Las mismas coordenadas.
    -   Diferentes precios.
    -   El mismo archivo de origen.

    Ejemplos:

    Producto                  Establecimiento            Fecha          Precio 1   Precio 2
    ------------------------- -------------------------- ------------ ---------- ----------
    Agua Ciel 1 L             Soriana Perinorte          13/01/2026      \$11.30    \$12.00
    Aceite Sabrosano 850 ml   UNAM                       22/01/2026      \$36.40    \$36.64
    Aciclovir                 Soriana Center Plaza       30/01/2026      \$54.00    \$54.90
    Agua oxigenada            Soriana Center Plaza       30/01/2026      \$22.50    \$28.50
    Acarbosa                  Walmart Express Virreyes   23/02/2026      \$83.00    \$99.00

    Esto muestra que algunas diferencias no se explican simplemente por
    haber combinado archivos de distintas fechas.

    Sin embargo, no se ha determinado la causa de estas diferencias. No
    deben etiquetarse automáticamente como errores, ni debe asumirse cuál de
    los precios es correcto.

    ------------------------------------------------------------------------

## 6. Inventario de scripts

Los scripts creados hasta ahora se organizan por función.

---

Script Función Estado / uso

---

`analyze_duplicates.py` Detecta duplicados Herramienta de
exactos dentro de cada diagnóstico
archivo. reutilizable.

`inspect_catalogs.py` Explora catálogos y Herramienta de
categorías. consulta.

`analyze_price_conflicts.py` Detecta grupos con Diagnóstico.
precios diferentes.

`inspect_price_conflict.py` Inspecciona un caso Investigación puntual.
particular de  
 discrepancia.

`analyze_conflict_origins.py` Examina archivos y Diagnóstico.
coordenadas asociados a
discrepancias.

`inspect_penafiel_price_differences.py` Inspecciona diferencias Investigación puntual.
de clasificación y  
 precio de Peñafiel.

`calculate_average_prices.py` Primera consolidación Resultado exploratorio;
de precios sin no usar como
conservar catálogo y consolidación
categoría en la definitiva.
agrupación.

`inspect_average_prices.py` Examina los grupos de Diagnóstico.
la primera  
 consolidación.

`analyze_average_price_groups.py` Compara grupos con Diagnóstico.
precios iguales y  
 diferentes.

`analyze_price_variations.py` Analiza la magnitud Diagnóstico.
porcentual de las  
 diferencias.

`inspect_extreme_price_variations.py` Recupera registros Investigación puntual.
originales de  
 variaciones extremas.

`calculate_average_prices_by_catalog.py` Consolida precios Resultado provisional
conservando catálogo y reutilizable.
categoría.

`inspect_discrepancy_records.py` Recupera registros Herramienta de
originales de grupos investigación.
discrepantes.

`analyze_all_discrepancies.py` Resume la distribución Diagnóstico.
de las discrepancias.

---

**Análisis final** (ejecutar en este orden, desde la raíz del proyecto):

| Script | Función  
| `mas_barato.py` | Une los CSV, filtra supermercados, selecciona las presentaciones de referencia de 16 productos, aparta precios sospechosos y genera `canasta_limpia.csv`. |
| `recuperar_productos.py` | Agrega 8 productos con presentaciones equivalentes y genera `canasta_completa.csv` (24 productos). |
| `indice_relativo.py` | Cambio de precios enero-marzo y ranking por cadena y estado (precio relativo al mercado). |
| `graficas_v2.py` | Gráficas en Plotly (HTML en `data/processed/`). |

**Exploración** (`scripts/exploracion/`): scripts de diagnóstico,
investigación de discrepancias y versiones anteriores del análisis.
Se conservan como documentación; no son necesarios para reproducir
los resultados finales.

---

No es necesario ejecutar todos estos scripts en cada proceso. Algunos
fueron creados para investigar casos específicos y pueden conservarse
como documentación reproducible.

---

## 7. Archivos procesados generados

Hasta ahora se han generado los siguientes archivos:

---

Archivo Contenido

---

`data/processed/precios_promedio.csv` Primera consolidación de precios.

`data/processed/grupos_con_diferencias.csv` Grupos con diferencias de precio de
la primera consolidación.

`data/processed/precios_promedio_por_clasificacion.csv` Consolidación que conserva catálogo
y categoría.

`data/processed/registros_variaciones_extremas.csv` Registros originales de variaciones
extremas.

`data/processed/registros_originales_discrepancias.csv` Registros originales de los
primeros 15 grupos inspeccionados.

`data/processed/resumen_discrepancias.csv` Resumen de los 1,894 grupos
discrepantes.

---

Estos archivos son resultados intermedios. Si se modifican los scripts o
los criterios de agrupación, deberán regenerarse.

---

## 8. Decisiones metodológicas actuales

1.  **Conservar los archivos originales.** No modificar ni sobrescribir
    los CSV de entrada.
2.  **No eliminar precios discrepantes automáticamente.** Se deben
    preservar los registros y documentar las reglas de tratamiento.
3.  **Conservar catálogo y categoría.** Un mismo producto puede aparecer
    en diferentes clasificaciones.
4.  **No considerar la primera consolidación como definitiva.**
    `precios_promedio.csv` puede mezclar clasificaciones.
5.  **Tratar la identidad del producto y del establecimiento como
    provisional.** Los campos actuales no garantizan una identificación
    inequívoca de SKU o sucursal.
6.  **Separar observación y cálculo.** El promedio, mínimo y máximo son
    métricas derivadas; no sustituyen los precios originales.
7.  **No llamar inflación oficial a la variación observada.** Los
    cambios calculados con estos archivos no equivalen por sí solos al
    INPC ni a una medición oficial de inflación.

---

## 9. Alcance actualizado: análisis de la canasta básica

## 9. Alcance actualizado: análisis de la canasta básica

El objetivo se ha acotado. No se pretende analizar todos los productos de PROFECO en el dashboard principal, sino construir un análisis enfocado en una canasta básica de 24 productos.

Se definieron los siguientes productos de referencia:

1. Aceite vegetal
2. Arroz
3. Atún
4. Azúcar
5. Carne de res (bistec)
6. Carne de cerdo (chuleta)
7. Carne de pollo (entero)
8. Cebolla blanca
9. Chile jalapeño
10. Frijol negro
11. Huevo blanco
12. Jabón de tocador
13. Jitomate saladet
14. Leche de vaca
15. Limón
16. Manzana
17. Pan blanco de caja
18. Papa
19. Papel higiénico
20. Pasta para sopa
21. Plátano
22. Sardina en lata
23. Tortilla de maíz
24. Zanahoria

Los productos como protectores solares, cubrebocas y sacapuntas no serán prioritarios para la investigación actual de discrepancias. Esto no significa eliminarlos de los CSV originales; se excluirán del conjunto analítico principal mediante criterios de selección documentados.

No se debe asumir que todos los productos del catálogo `Básicos` pertenecen automáticamente a la canasta. La búsqueda de candidatos se realizó en todos los catálogos disponibles.

### 9.1 Identificación de productos en los CSV

Se desarrollaron scripts para buscar los productos de referencia dentro de los seis archivos originales.

Resultados obtenidos hasta ahora:

- Aproximadamente 1,200 filas candidatas en la búsqueda inicial.
- 23 etiquetas de producto de referencia identificadas en el filtrado.
- 75 nombres diferentes de productos encontrados.
- 764 filas después del filtrado por nombres seleccionados.
- El producto `Chile jalapeño` todavía requiere una identificación correcta dentro de los datos.

Se generaron los siguientes archivos:

- `candidatos_canasta_basica.csv`: resultados de búsqueda inicial.
- `candidatos_validos_revision.csv`: candidatos filtrados por nombres seleccionados.
- `presentaciones_canasta_revision.csv`: combinaciones de producto, presentación, marca, categoría y catálogo.

Estos resultados todavía no representan el dataset definitivo de la canasta. Las 764 filas corresponden a candidatos para revisión, no a observaciones de precios ni a productos ya validados.

### 9.2 Validación de presentaciones

Se debe verificar que las presentaciones encontradas correspondan realmente al producto de referencia.

Por ejemplo:

- Para carne de res, distinguir bistec de otros cortes.
- Para pollo, distinguir pollo entero de pechuga, pierna y otras piezas.
- Para frijol, distinguir frijol negro seco de frijoles preparados.
- Para leche, distinguir leche líquida de leche en polvo, condensada y evaporada.
- Para tortilla, excluir tortilla de harina.
- Para papel higiénico, considerar número de rollos y características de cada presentación.

También será necesario definir criterios para normalizar presentaciones a las cantidades de referencia de la canasta.

### Próximas etapas

1. Validar los nombres y presentaciones de los 24 productos.
2. Documentar los criterios de inclusión y exclusión.
3. Construir un catálogo de referencia de la canasta.
4. Aplicar controles de calidad al subconjunto seleccionado.
5. Revisar fechas, precios, establecimientos y registros duplicados.
6. Definir cómo se tratarán las discrepancias sin perder los precios originales.
7. Construir métricas de comparación de precios.
8. Analizar diferencias por establecimiento y región.
9. Analizar la evolución temporal dentro de las fechas disponibles.
10. Definir una canasta con productos y cantidades fijas para calcular su costo.
11. Diseñar el modelo de PostgreSQL y el backend FastAPI.
12. Construir el dashboard con React, TypeScript, SCSS y Plotly.

---

#### 10. Resultados adicionales del diagnóstico de datos

Se profundizó en el análisis de discrepancias conservando catálogo y categoría dentro de los criterios de agrupación.

Resultados:

- 3,231,475 registros originales.
- 3,229,447 grupos consolidados.
- 1,983 grupos con múltiples registros.
- 1,894 grupos con precios diferentes.
- 89 grupos con múltiples registros y el mismo precio.

Los 1,894 grupos con diferencias de precio se distribuyeron de la siguiente manera:

| Diferencia porcentual  | Grupos |
| ---------------------- | -----: |
| Hasta 1%               |     68 |
| Más de 1% y hasta 5%   |    284 |
| Más de 5% y hasta 10%  |    274 |
| Más de 10% y hasta 30% |    843 |
| Más de 30%             |    425 |

Se inspeccionaron registros originales de diferentes casos y se encontraron observaciones con los mismos datos de producto, presentación, establecimiento y fecha, pero con precios distintos.

Estos resultados corresponden al conjunto completo de productos de PROFECO, no exclusivamente a los productos de la canasta básica.

## Las discrepancias no se eliminarán automáticamente. Se conservarán los precios originales y se definirán criterios para su tratamiento en los análisis posteriores.

## 11. Estado actual del proyecto

**Etapa actual:** exploración, diagnóstico de datos e identificación de productos de la canasta básica.

**Completado:**

- Lectura y perfilado inicial de los seis CSV.
- Identificación de columnas y valores faltantes.
- Exploración de catálogos y categorías.
- Detección inicial de duplicados exactos.
- Análisis preliminar de discrepancias de precios.
- Primera consolidación de precios.
- Consolidación alternativa conservando catálogo y categoría.
- Definición de los 24 productos de referencia de la canasta.
- Búsqueda inicial de productos candidatos en los seis CSV.
- Filtrado inicial de candidatos por nombre de producto.
- Generación de un resumen de presentaciones para revisión.

**En proceso:**

- Validación de los candidatos encontrados.
- Identificación del producto Chile jalapeño.
- Definición de presentaciones válidas y equivalencias.
- Construcción del catálogo definitivo de la canasta.

**Pendiente:**

- Dataset final de análisis.
- Modelo entidad-relación de la base de datos.
- Creación de PostgreSQL.
- Proceso de importación de los datos.
- API con FastAPI.
- Dashboard con React.
- Pruebas automatizadas del pipeline completo.

---

## 12. Cómo ejecutar los scripts

Desde la raíz del proyecto y con el entorno virtual activado:

```bash
python scripts/nombre_del_script.py
```

Ejemplo:

```bash
python scripts/analyze_duplicates.py
```

Los scripts que leen los archivos originales esperan encontrar los CSV
en `data/2026/`. Los resultados procesados se guardan en
`data/processed/`.

Antes de ejecutar un script, verifica que el entorno virtual esté activo
y que las dependencias necesarias estén instaladas.

---

## 13. Nota de reproducibilidad

Los números documentados corresponden a las ejecuciones compartidas
durante esta etapa de trabajo. Si cambian los archivos de entrada, el
código, las columnas de agrupación o los criterios de selección, los
resultados pueden cambiar.

Para mantener la trazabilidad, conviene registrar en futuras etapas:

- Fecha de ejecución.
- Archivos de entrada.
- Versión del script.
- Criterios de filtrado y agrupación.
- Cantidad de registros antes y después del procesamiento.
- Archivos de salida generados.

## 14. Resultados: canasta básica, enero a marzo de 2026

### Alcance

- 24 productos de referencia. Los 16 de presentación única y 8 con varias
  presentaciones equivalentes (azúcar, huevo, frijol, pollo, res, cerdo,
  pasta, papel higiénico). Cada precio se compara solo contra su misma
  presentación.
- Solo establecimientos con giro "Supermercado / Tienda de Autoservicio".
- Se usa la mediana por tienda. Los precios muy fuera de lo normal
  (menos de la mitad o más del doble de la mediana de su presentación)
  se apartan en archivos aparte, sin borrarlos de los datos originales.
- Las presentaciones con menos de 80 tiendas se descartaron.

### Hallazgos

1. **Los precios cambiaron en los frescos y casi no en los empacados.**
   Misma tienda, misma presentación, enero contra marzo: jitomate +90%,
   papa +43%, limón +36%, plátano +21%, cebolla -24%, atún -14%,
   huevo blanco -13%, zanahoria -6%, pollo entero -4%. Aceite, arroz,
   azúcar, leche, pan de caja, tortilla, res, pasta y papel higiénico
   no cambiaron en su mediana.
2. **La cadena importa más que el estado.** Con precios relativos a la
   mediana de cada presentación y mes: Chedraui (-4.4%) y Bodega Aurrera
   (-3.6%) quedan más baratas; Walmart Express (+7.8%) más cara.
   Los estados se mueven en un rango de -4.4% a +1.4%, casi todos dentro
   de ±2%.
3. Los resultados de cadenas con pocas tiendas (Ley, La Comer, H.E.B.,
   Superissste) y de estados con 5 a 9 tiendas son indicativos, no concluyentes.

### Limitaciones

- Tres meses de datos, en fechas específicas, sin cobertura diaria.
- No es inflación oficial ni equivale al INPC.
- Las presentaciones elegidas son una decisión de análisis; otras
  podrían dar resultados distintos. En pasta y papel higiénico se
  mezclan marcas y calidades.
- Las cadenas y los estados se mezclan en parte: Ley, por ejemplo, está
  casi toda en el noroeste.
- No se determinó la causa de las discrepancias de precio dentro de una
  misma tienda y fecha.
- Los índices son relativos al mercado, no son precios en pesos.
