# Guía de uso de SCA

> **Cargue únicamente el plano de encofrado de hormigón armado de una sola planta. Cargar planos de arquitectura, secciones, detalles de armado o láminas mixtas puede producir resultados de análisis incorrectos.** Preparar el plano como archivo DWG/DXF independiente en AutoCAD (WBLOCK) es responsabilidad del usuario.

SCA (Structural CAD Analyzer) encuentra **pilares**, **muros** y **vigas** candidatos en plantas de encofrado de hormigón armado (DXF/DWG). Lee la geometría y los textos del plano.

Los resultados son **candidatos**. No los use para el cálculo, las mediciones ni decisiones normativas hasta que un ingeniero los haya revisado.

## Índice

1. Qué hace y qué no hace el programa
2. Inicio rápido
3. Disposición de la ventana
4. Abrir un dibujo
5. Elegir la zona de análisis
6. Unidad y escala
7. Capas
8. Análisis y resultados
9. Significado de las clases
10. Perfil normativo
11. Exportación
12. Teclado y ratón
13. Situaciones frecuentes
14. Línea de comandos
15. Privacidad y seguridad

## 1. Qué hace y qué no hace el programa

**Hace**
- Encuentra las secciones de pilares (rectángulos, círculos y secciones compuestas en L/T/U) en la planta elegida y mide su lado corto y su lado largo.
- Separa los elementos verticales en **pilares candidatos** y **tipos de muro candidatos**. La separación se basa en la relación lado largo / lado corto y en las etiquetas del plano (S1, P3, SW2, PB…).
- Encuentra pares de líneas de vigas y asocia las etiquetas de vigas (p. ej. K101 25/60) y sus anchos.
- Lee los ejes y sus etiquetas. Si el origen no tiene ejes, los estima a partir de los centros de los pilares.
- Comprueba la unidad del dibujo (mm / cm / m) con las dimensiones de las secciones y las etiquetas de los pilares.
- Entrega el resultado en un DXF aparte (dibujo marcado) y en una tabla CSV.

**No hace**
- **Nunca** modifica el DWG/DXF de origen. Cada salida es un archivo aparte.
- Cálculo estructural, comprobación de armaduras ni decisiones de conformidad normativa.
- Contar planos de arquitectura, secciones, detalles y cuadros como plantas. En su lugar, avisa.
- Indicar en la lista de contornos de extremo si una viga toca un muro: la lista solo examina las capas del rol **pilar**, no las de muros. Que falte un muro no significa que no haya contacto. Un contacto es una observación geométrica, no un apoyo verificado.
- Proponer una escala a partir de textos dentro de bloques. En esos planos elija la unidad a mano o calibre.
- Medir correctamente con una sola escala un plano mixto (plantas y detalles a escalas distintas): si la propuesta de escala ve escalas en conflicto, se detiene. Limite la zona de análisis a una sola planta.

## 2. Inicio rápido

1. **Archivo → Abrir DXF / DWG…** (Ctrl+O), o arrastre el archivo a la ventana.
2. Si el plano contiene varias plantas, elija una en la **lista de plantas** de la barra de herramientas. Si no hay lista, use **1 · Elegir zona** y arrastre un rectángulo alrededor de una planta.
3. Pulse **2 · Analizar zona**.
4. Lea primero la fila **Resumen** del panel de resultados. Un doble clic en una fila lleva al elemento.
5. Guarde el resultado con **Archivo → Exportar lista de elementos (CSV)…** o **Exportar DXF de análisis…**.

## 3. Disposición de la ventana

- **Centro:** el dibujo. La rueda del ratón amplía bajo el puntero; arrastrar con el botón central desplaza la vista.
- **Izquierda: Capas de origen**
  - *Capas de entrada del análisis*, arriba, fija la capa que usa cada rol (Pilares, Vigas, Muros, Ejes). *Automático* basta en la mayoría de los planos.
  - El árbol de capas de abajo cambia **solo la visibilidad**; no afecta al análisis.
  - Con el botón derecho sobre una capa aparece *Mostrar solo esta capa* (como LAYISO en AutoCAD).
- **Derecha: Propiedades:** detalles del objeto o resultado seleccionado.
- **Abajo: Resultados del análisis:** resumen, lista de elementos, hallazgos. Ctrl+F busca en los resultados.
- **Barra de estado:** coordenadas del puntero (unidades brutas del dibujo), estado de la unidad, zona elegida, archivo abierto. Mientras se lee o se analiza un dibujo, el progreso y el tiempo transcurrido ocupan el lugar de las coordenadas; durante un análisis aparece a su lado el botón **Cancelar el análisis**. Allí aparecen también los mensajes breves (paso siguiente, resultado de la exportación).
- **Ver → Tema:** colores de la ventana *Seguir el sistema*, *Claro* u *Oscuro*; la elección se guarda. El fondo del área de dibujo es una elección aparte: **Ver → Zona de trabajo →** *Claro* u *Oscuro*.
- **Primer inicio:** el *Inicio rápido* se muestra una vez la primera vez que se abre el programa; después está en el menú *Ayuda*.

## 4. Abrir un dibujo

- El **DXF** se lee directamente.
- El **DWG** se convierte en un DXF temporal con el lector ACadSharp incluido. No se escribe nada en el DWG de origen. Si falta el lector, el programa lo indica; guarde el DWG como DXF en AutoCAD y abra ese archivo.
- **Archivo → Archivos recientes** guarda los ocho últimos archivos.
- **Ver → Información del dibujo…** muestra el número de capas, los tipos de objetos y la cabecera de unidades ($INSUNITS).

## 5. Elegir la zona de análisis

Un plano suele contener varias plantas, secciones, detalles y cuadros. El programa analiza solo los objetos **dentro de la zona elegida**. Los objetos que cruzan el borde de la zona quedan fuera.

- **Lista de plantas:** si se encuentran títulos como «… KAT KALIP PLANI» y los pilares sobre ellos, las plantas aparecen en la barra de herramientas. Al elegir una se marca su marco. Antes del análisis compruebe que el marco cubre toda la planta.
- **1 · Elegir zona:** arrastre un rectángulo en el dibujo. Esc cancela.
- **Todo el dibujo = una planta:** si el archivo contiene una sola planta, analiza todo el dibujo sin zona.

Sin zona elegida y sin declarar planta única, el programa no da dimensiones físicas. En un plano mixto, las secciones y los detalles se contarían si no como pilares.

## 6. Unidad y escala

El campo **Unidad** de la barra de herramientas:

- **Auto (seguro):** la unidad sale de la cabecera DXF y de las secciones medidas. Si se contradicen, o los indicios no bastan, el análisis se detiene e indica lo que encontró.
- **mm / cm / m:** usted elige la unidad. Los resultados la muestran como *hipótesis del usuario*.

**Escala de papel (p. ej. 1/50, metros de papel):** algunos planos se dibujan en metros sobre el papel; a 1/50 un pilar de 30 cm mide entonces 0,006 unidades. En ese caso el programa lee las etiquetas de los pilares (p. ej. S1 30/60) y propone una escala. Acéptela **solo si coincide con la escala del cajetín**.

**Calibrar:** elija dos puntos cuya distancia conozca e introduzca la longitud real. Hay referencia a extremos y puntos medios. La calibración vale solo para la zona elegida y se guarda con la huella del archivo (SHA-256). **Borrar calibración** quita la escala activa.

## 7. Capas

El programa busca las capas de pilares, vigas, muros y ejes por su nombre y su contenido (KOLON, COLUMN, PILAR, PERDE, WALL, PANTALLA, KIRIS, BEAM, VIGA, EJE…).

Si la elección automática es errónea, elija la capa correcta en *Capas de entrada del análisis* en el panel izquierdo. La elección se usa en el análisis siguiente.

La palabra «muro» no se usa para elegir capas automáticamente: en los planos de prueba, las capas MUROS eran muros de arquitectura.

Algunos planos de Sta4CAD nombran las capas por número de pluma (PENC1, PENC2…). En ellos el programa encuentra los pilares a partir de rectángulos de LINE y puntos de referencia, y toma como capa de vigas la que lleva las etiquetas de vigas.

## 8. Análisis y resultados

**2 · Analizar zona** ejecuta el análisis en segundo plano. Si tarda mucho, **Cancelar el análisis** (botón de la barra de estado, o Análisis → Cancelar el análisis) lo detiene en un punto seguro.

En el panel de resultados:
- **Resumen:** número de pilares candidatos, tipos de muro candidatos, casos límite, elementos inciertos y vigas; estado de la unidad y la escala.
- **Lista de elementos:** para cada elemento la etiqueta, la sección (corto × largo), la relación, la clase y el motivo. Un doble clic en una fila lleva al elemento.
- **Incierto siguiente ▶ / ◀ Incierto anterior** (F3 / Shift+F3): recorre uno a uno los elementos inciertos y los casos límite y acerca el dibujo a cada uno. Siga este orden para la revisión manual.
- **Columna Revisión:** clic derecho en una fila, o Ctrl+1 / Ctrl+2, para marcar el resultado como **correcto (✓)** o **erróneo (✗)**; Ctrl+0 quita la marca. Las marcas se guardan en este ordenador con la huella del dibujo (SHA-256) y vuelven a aparecer cuando se analiza de nuevo el mismo dibujo. No se guardan ni el nombre del archivo ni el contenido del dibujo.
- **Hallazgos:** avisos como un conflicto de unidad, una etiqueta sin asociar u objetos dibujados uno encima de otro.
- **Superposiciones:** los resultados de pilares, muros, vigas y ejes se muestran u ocultan por separado. *Ver → Atenuar el dibujo de origen detrás de los resultados* destaca los resultados.

## 9. Significado de las clases

| Clase | Significado |
|---|---|
| Pilar candidato | La relación de la sección está dentro del límite de pilares; una etiqueta o la geometría respalda un pilar. |
| Tipo de muro candidato | La relación supera el límite de muros (≥ 6 según TBDY 2018), o hay una etiqueta o un detalle de muro. |
| Hay que revisar el contorno | La relación está muy cerca del límite o los indicios se contradicen; revíselo a mano. |
| Incierto | La geometría no se pudo verificar como sección cerrada, o los indicios no bastan. |

Para las vigas:
- **Etiqueta del dibujo de origen asociada:** se encontró una etiqueta de viga única en la misma capa y dentro de la franja de la viga.
- **Geometría de líneas emparejadas:** se encontró un par de líneas paralelas, pero sin etiqueta.

La columna **motivo** de cada fila indica en qué indicios se basa la decisión.

## 10. Perfil normativo

Se elige en **Análisis → Norma de cálculo**. Se aplica al análisis siguiente.

**Dibujos europeos** (también los planos de ejemplo `demo_IT.dxf`, `demo_ES.dxf` y `demo_SV.dxf`): elija aquí **EN 1998-1** antes del análisis. Las etiquetas europeas de vigas (familias T, V y B) y los nombres de capa de muros (p. ej. BETONGVAGG, Stahlbetonwand, MURO + HA) solo se reconocen con este perfil; con el perfil por defecto, un dibujo así puede no mostrar ninguna viga emparejada.

- **TBDY 2018 (Reglamento sísmico turco de edificación, 2018)**, por defecto. Definición de muro: lado largo / espesor **al menos 6** (7.6.1.2). Una relación de exactamente 6,0 es un tipo de muro candidato. Preselección de pilares: lado corto 300 mm, diámetro de pilares circulares 350 mm (7.3.1.1).
- **EN 1998-1:2004 (Eurocódigo 8, experimental).** Muro: lw/bw **mayor que 4** (5.1.2). Preselección de sección de pilares DCH 250 mm (5.5.1.2.2). Aún no validado con planos europeos.
  El nombre *Eurocódigo* cambia según el idioma; cada país publica la misma norma por su organismo nacional: UNE-EN 1998-1 (España, «Eurocódigo 8»), DIN EN 1998-1 (Alemania, «Eurocode 8»), NF EN 1998-1 (Francia, «Eurocode 8»), UNI EN 1998-1 (Italia, «Eurocodice 8»), SS-EN 1998-1 (Suecia, «Eurokod 8»), TS EN 1998-1 (Turquía). Este programa no usa los valores de los Anejos Nacionales (AN).

Las preselecciones de dimensiones de pilares *no son hallazgos de incumplimiento*. La clase física del elemento y su ductilidad no se pueden saber a partir del plano.

## 11. Exportación

- **Exportar DXF de análisis…:** el dibujo de origen con los resultados marcados en capas aparte encima. El archivo de origen no se sobrescribe.
- **Exportar lista de elementos (CSV)…:** una fila por elemento. Las cabeceras de columna están en el idioma de la interfaz. Se abre en Excel, LibreOffice o Numbers.
- **Exportar las marcas de revisión (JSON)…:** los resultados marcados como correctos o erróneos en este dibujo, con los datos de su fila. No se escribe el nombre del archivo; el dibujo se identifica por su huella (SHA-256). Sirve para medir la precisión del programa.
- **Escribir los ejes estimados en el DXF (AKS_TAHMIN):** si el origen no tiene ejes, añade en una capa aparte los ejes estimados a partir de los centros de los pilares.

## 12. Teclado y ratón

| Tecla | Acción |
|---|---|
| Ctrl+O | Abrir un dibujo |
| F | Ajustar el dibujo |
| + / − | Acercar / alejar |
| Rueda del ratón | Acercar bajo el puntero |
| Arrastrar con el botón central | Desplazar la vista |
| Esc | Cancelar la interacción en curso (elección de zona, calibración) |
| Ctrl+F | Buscar en los resultados |
| Doble clic en una fila | Ir al elemento |
| F3 / Shift+F3 | Elemento incierto siguiente / anterior |
| Ctrl+1 / Ctrl+2 / Ctrl+0 | Marcar el resultado elegido correcto / erróneo, quitar la marca |
| F1 | Esta guía |
| Ctrl+Q | Salir |

## 13. Situaciones frecuentes

**«No se pudo determinar la unidad»**
La cabecera DXF y las dimensiones de las secciones se contradicen. Compruebe la escala del cajetín y después elija la unidad a mano o calibre.

**Demasiados pilares**
La zona contiene probablemente también una sección, un detalle o un cuadro de pilares. Reduzca la zona a la planta.

**No se encontraron vigas**
Puede que la capa de vigas no se haya encontrado automáticamente. Elija la capa correcta para *Vigas* en el panel izquierdo.

**Muros dibujados con líneas simples**
Una línea simple no verifica el espesor de un muro. Esos registros quedan inciertos y no se cuentan como muros.

**El plano es de detalles o de cuadros**
Si el programa lo reconoce por los títulos, avisa. SCA analiza plantas de encofrado.

**Un DWG no se abre**
Guarde el DWG como DXF (2013 o posterior) en AutoCAD y abra ese archivo.

## 14. Línea de comandos

El análisis también funciona sin el programa de escritorio:

```
pafta-gui --dil es                                      # abrir la interfaz en un idioma
pafta-temizle planta.dxf resultado.dxf --tek-plan       # archivo con una sola planta
pafta-temizle plano.dxf resultado.dxf --bolge X1 Y1 X2 Y2 --birim cm
pafta-temizle plano.dwg resultado.dxf --dwg-okuyucu acadsharp --tek-plan
pafta-temizle planta.dxf resultado.dxf --tek-plan --yonetmelik EN1998-1 --json
pafta-temizle planta.dxf resultado.dxf --tek-plan --etiket-olcegi
```

`--bolge` es la zona de análisis en coordenadas universales. `--etiket-olcegi` acepta la escala leída de las etiquetas de los pilares. `--json` escribe el informe en JSON.

La variable de entorno `SCA_MOTOR_DILI` elige el idioma de los mensajes del análisis: tr, en, de, fr, it, es, sv.

## 15. Privacidad y seguridad

- Los dibujos **no se envían** fuera de su ordenador. No hace falta conexión a Internet.
- El archivo de origen se abre en modo de solo lectura. Su huella puede compararse antes y después del análisis.
- La configuración (idioma, archivos recientes, disposición de la ventana) se guarda solo en este ordenador.
- Si se produce un error inesperado o un cierre, los detalles se escriben en un **registro de errores** local (**Ayuda → Abrir la carpeta del registro de errores**). La ruta y el nombre del dibujo se sustituyen por `<drawing>` y la carpeta de usuario por `~`; no se envía nada. Puede adjuntar este archivo a un informe de error.
