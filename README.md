# Contabilización de Colonias en Placa mediante Visión Artificial (PVA)

Implementación en Python con **OpenCV** para la detección, segmentación, clasificación y estimación de colonias bacterianas en placas de cultivo a partir de imágenes digitales. El desarrollo se enmarca en el cálculo de eficiencia para protocolos de transferencia horizontal (transformación por shock térmico y electroporación de *Escherichia coli* electrocompetente) en el contexto de la **Universidad Nacional de Quilmes (UNQ)**.

## 📋 Tabla de Contenidos

* [Descripción General](#️-descripción-general)
* [Marco Teórico y Flujo de Procesamiento](#️-marco-teórico-y-flujo-de-procesamiento)
  * [1. Preprocesamiento y Filtrado](#1-preprocesamiento-y-filtrado)
  * [2. Detección de Placa y Máscara Booleana](#2-detección-de-placa-y-máscara-booleana)
  * [3. Binarización y Contornos Interiores](#3-binarización-y-contornos-interiores)
  * [4. Estimación de Área Simple y Clasificación](#4-estimación-de-área-simple-y-clasificación)
* [Requisitos e Instalación](#-requisitos-e-instalación)
* [Estructura del Proyecto](#-estructura-del-proyecto)
* [Uso](#-uso)

## 🌩️ Descripción General

En protocolos de clonado y transferencia horizontal de ADN plasmídico —como la transformación de bacterias electrocompetentes (*Escherichia coli*) y el plaqueo de diluciones seriadas— determinar la cantidad de colonias (Unidades Formadoras de Colonias, $\text{UFC}$) es clave para evaluar la eficiencia de transformación ($\text{UFC}/\mu\text{g DNA}$).

El script `PVA.py` automatiza el análisis de la placa mediante visión artificial para:

* Reducir el ruido de imagen y aislar el interior útil de la placa de Petri evitando bordes y artefactos externos.
* Segmentar las colonias mediante umbralización adaptativa.
* Distinguir entre **colonias simples** y **colonias múltiples** (agrupamientos o colonias fusionadas) a partir de su área relativa y circularidad.
* Estimar el número de colonias simples contenidas en colonias múltiples para obtener el conteo total.

## ⚙️ Metodología y Flujo de Procesamiento

El flujo de procesamiento de imágenes se organiza en cuatro etapas principales:

```
[Imagen de Placa] ──► 1. Escala de Grises + Filtro Gaussiano + Filtro de Mediana (5x5)
                               │
                               ▼
                       2. Umbralización TRIANGLE + Contorno Mayor Área (BoundingRect)
                          + Máscara Elíptica Booleana (reducción de borde 0.92)
                               │
                               ▼
                       3. Umbralización OTSU + Aplicación de Máscara
                          + Búsqueda de Contornos Interiores (RETR_TREE)
                               │
                               ▼
                       4. Estimación Área Colonia Simple (tercio central + corrección)
                          + Filtros de Circularidad y Área Relativa
                          + Estimación en Colonias Múltiples ──► [Conteo Total de Colonias]
```

### 1. Preprocesamiento y Filtrado

* **Conversión a escala de grises:** La imagen cargada en `BGR` se convierte a escala de grises (`cv2.cvtColor(..., cv2.COLOR_BGR2GRAY)`).
* **Suavizado y eliminación de ruido:** Se aplican un filtro gaussiano (`cv2.GaussianBlur` con kernel $5 \times 5$) y un filtro de mediana (`cv2.medianBlur` con kernel $5$) para atenuar variaciones puntuales y ruido impulsivo.

### 2. Detección de Placa y Máscara Booleana

* **Localización de la placa:** Se aplica umbralización binaria invertida con método **TRIANGLE** (`cv2.THRESH_BINARY_INV + cv2.THRESH_TRIANGLE`) y se busca el contorno de mayor área para obtener su rectángulo envolvente (`cv2.boundingRect`).
* **Máscara elíptica:** Se genera una máscara booleana elíptica centrada en el contorno detectado, aplicando un factor de reducción de borde (`redborde = 0.92`) para excluir el borde de la placa y zonas no deseadas.

### 3. Binarización y Contornos Interiores

* **Umbralización por OTSU:** Sobre la imagen filtrada se aplica `cv2.threshold(..., 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)` y se anulan las regiones excluidas por la máscara booleana (`np.putmask`).
* **Extracción de contornos:** Se obtienen los contornos de las regiones segmentadas (`cv2.findContours` con `cv2.RETR_TREE`) y se calculan momentos, centroides, perímetros y áreas.

### 4. Estimación de Área Simple y Clasificación

* **Estimación inicial del área de colonia simple:** Se ordenan las áreas detectadas, se divide el arreglo en tres partes (`np.array_split(..., 3)`), se toma el segmento central para descartar valores extremos, se calcula su media (`np.mean`) y se aplica un ajuste manual (`Correccion = -2`).
* **Clasificación mediante descriptores:** A partir de la circularidad ($\text{Circularidad} = 4\pi \cdot \text{Área} / \text{Perímetro}^2$) y el área relativa ($\text{Área}_{\text{rel}} = \text{Área} / \text{Área}_{\text{simple}}$):
  * **Colonias simples:** contornos dentro de los rangos de área relativa (`0.2` a `1.6`) y circularidad (`> 0.01`), marcados en verde y promediados para refinar el área de referencia (`promarea`).
  * **Colonias múltiples:** contornos con área relativa entre `1.6` y `20` y circularidad `< 0.95`, marcados en rojo; se estima cuántas colonias simples agrupan (`round(area / promarea, 0)`) y se anota el valor sobre la imagen.
  * **Descartados:** contornos fuera de los criterios de filtrado.

## 💻 Requisitos e Instalación

El proyecto utiliza **Python 3** y las librerías listadas en `requirements.txt`:

* `opencv-python`
* `numpy`
* `matplotlib`

*(Nota: `math` forma parte de la biblioteca estándar de Python).*

### Pasos de instalación

1. Clonar el repositorio:

   ```bash
   git clone https://github.com/usuario/conteo-colonias-pva.git
   cd conteo-colonias-pva
   ```

2. Crear y activar un entorno virtual (recomendado):

   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux/macOS:
   source venv/bin/activate
   ```

3. Instalar las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

## 📁 Estructura del Proyecto

```text
├── Imagenes/
│   ├── Binarizacion.jpg
│   ├── Colonias.jpg
│   ├── Contorno.jpg
│   ├── Contornoss.jpg
│   ├── Filtrado.jpg
│   ├── Imask.jpg
│   └── mask.jpg
├── Marco Teorico/
│   └── Marco_Teorico.pdf
├── PVA.py
├── requirements.txt
└── README.md
```

## 🚀 Uso

1. Verificar o actualizar la ruta de la imagen de entrada en `PVA.py`:

   ```python
   image = cv2.imread("c:\PVA\Muestra.jpg")
   ```

2. Ejecutar el script:

   ```bash
   python PVA.py
   ```

Durante la ejecución se muestran las ventanas de filtrado, contorno de la placa, máscara, binarización y resultado final con las colonias identificadas y la estimación en colonias múltiples, imprimiendo en consola el total de colonias detectadas.

## 👩‍🔬 Autoría y Créditos del Proyecto

* **Autora Intelectual, Dirección Científica y Concepción del Proyecto:** Lic. en Biotecnología Donato, María Soledad - Responsable del diseño conceptual, el diseño experimental, el fundamento biotecnológico y la validación científica del método.
* **Desarrollo e Implementación de Software:** Demasi, Maximiliano — Implementación del algoritmo de visión artificial en Python/OpenCV.