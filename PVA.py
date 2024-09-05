"""
Autora Intelectual, Dirección Científica y Concepción del Proyecto: Lic. en Biotecnología Donato, María Soledad
Desarrollo e Implementación de Software: Demasi, Maximiliano 
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import math

image = cv2.imread("c:\PVA\Muestra.jpg")
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# %% Filtrado
gauss = cv2.GaussianBlur(gray, (5,5), 0)
mediana = cv2.medianBlur(gray, 5)

cv2.imshow('Filtrado',mediana)
cv2.waitKey(0)
cv2.destroyAllWindows()

#%% Detecto contorno externo y creo mascara
imagen=mediana.copy()

# Umbralización
_,thresh = cv2.threshold(imagen,0,255,cv2.THRESH_BINARY_INV + cv2.THRESH_TRIANGLE)

# Busco el contorno con el área mas grande
cnts,_ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
cone=[]
con=0
for c in cnts:
    per = cv2.arcLength(c, True)    # Perimetro
    area = cv2.contourArea(c)       # Area
    cone.append([con,area])
    con+=1 # Número de contorno
    
idx, max_value= max(cone, key=lambda item: item[1])
idx=int(idx)

epsilon = 0.001*cv2.arcLength(cnts[idx],True)
approx = cv2.approxPolyDP(cnts[idx],epsilon,True)
x,y,w,h = cv2.boundingRect(approx) 
#cv2.drawContours(gauss2, [approx], 0, (0,255,0),1)
cv2.rectangle(image,(x,y),(x+w,y+h),(0,255,0),2)
cv2.imshow('Contorno',image)
cv2.waitKey(0)
cv2.destroyAllWindows()

#Creo mascara

#Circular
#diam = int(round((w+h)/2,0))
#radioext=int(round(diam/2,0))
#redborde=0.93  #0.94
#radioint=int(round(radioext*redborde,0))
#centroxy = int(round(radioext/2,0))
#cv2.circle(mask,(x+radioext,y+radioext), radioext,255, -1)
#cv2.circle(mask,(x+radioext,y+radioext), radioint,255, -1)

#Elipse
rex=int(round(w/2,0))
rey=int(round(h/2,0))
redborde=0.92  #0.94
rix=int(round(rex*redborde,0))
riy=int(round(rey*redborde,0))

mask = np.zeros((imagen.shape[0],imagen.shape[1]),dtype=np.uint8)
#cv2.ellipse(imagen, (x+rex,y+rey), (rex,rey), 0, 0, 360, 255, -1)
cv2.ellipse(mask, (x+rex,y+rey), (rix,riy), 0, 0, 360, 255, -1)
cv2.imshow('Mascara',mask)
mascara=mask<255

cv2.waitKey(0)
cv2.destroyAllWindows()

#%% Umbralización

_,thresh = cv2.threshold(mediana,0,255,cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
np.putmask(thresh,mascara,0)

cv2.imshow('Binarizacion',thresh)
#cv2.moveWindow('Binarizacion', 40,30)
cv2.waitKey(0)
cv2.destroyAllWindows()

#%% Calculo de área promedio de una colonia simple

cnts,_ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)

medarea=[]
for c in cnts:    
    epsilon = 0.001*cv2.arcLength(c,True)
    approx = cv2.approxPolyDP(c,epsilon,True)
    #x,y,w,h = cv2.boundingRect(approx)
    
    per = cv2.arcLength(approx, True)    # Perimetro
    area = cv2.contourArea(approx)       # Area
   
    medarea.append([area])
    
# Mediana
# Toma simplemente el valor del calculo de mediana sobre el array de areas
#medarea = np.array(medarea) # Convierto la lista en array
#marea=np.median(medarea) # Calculo mediana y lo fijo como area de una colonia simple

# Promedio de Valores centrales
# Divide el array ordenado de areas en N partes, y toma alguna parte centrales
# y realiza el promedio de sus valores, elimiando asi valores extremos.

medarea=sorted(medarea)
arr = np.array_split(medarea, 3)
g=0
for array in arr:
    if (g==1):
        mare=array
        break
    g+=1
marea = np.mean(mare)
marea = round(marea,2)
# ---------------------------------

# Corrección manual del área de una colonia simple
Correccion = -2

if Correccion + marea > 0: 
    marea += Correccion
# ---------------------------------
    
print("El área de una colonia simple es:", marea)

#%% Separo colonias simples de colonias multiples y las marco
con=0
conta=0
datos=[]
medcol=[]
otros=[]
for c in cnts:   
    M = cv2.moments(c)
    if M["m00"] != 0:
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
    else:
        cx, cy = 0, 0
    
    epsilon = 0.001*cv2.arcLength(c,True)
    approx = cv2.approxPolyDP(c,epsilon,True)
    #x,y,w,h = cv2.boundingRect(approx)
    
    per = cv2.arcLength(approx, True)    # Perimetro
    area = cv2.contourArea(approx)       # Area
    
    # Calculo de Descriptor - Circularidad
    if per != 0:
        circu = 4 * np.pi * area/per**2
    else:
        circu = 0   
    #print(circu) 
    #-------------------------------------
    
    # Calculo de area relativa
    arearel = area/marea # area de colonia / area de colonia simple (estimada)
    #-------------------------------------
    
    limitinf=0.2 # Limite inferior
    limitsup=1.6 # Limite superior
    limmax=20 # Limite maximo N veces el area de una colonia simple
    ab=0
    
    # Filtro - Colonias simples
    if (arearel > limitinf and arearel < limitsup and circu > 0.01):
        cv2.drawContours(image, [approx], 0, (0,255,0),1)
        cv2.circle(image,(cx, cy), 2, (255,0,0), -1)
        medcol.append([area]) # Lista de colonias simples
        conta+=1
        ab=1
        
    # Filtro - Colonias multiples
    if arearel > limitsup and arearel < limmax and circu < 0.95:
        cv2.drawContours(image, [approx], 0, (0,0,255),1)
        cv2.circle(image,(cx, cy), 2, (255,0,0), -1)
        datos.append([cx,cy,area]) # Lista de colonias multiples
        ab=1
    
    # Otros contornos - Descartados
    if ab==0:
        otros.append([area,circu]) #No se usa es para ver los que quedan fuera de los filtros
        espureos = image.copy()
        cv2.drawContours(espureos, [approx], 0, (0,0,255),1)
        
#%% Estimo el número de colonias simples en las colonias multiples

# Area estimada de colonia simple (Segunda aproximacion)
#promarea = marea # Area estimada con primera aproximacion
medcol = np.array(medcol) # Convierto la lista en array de areas de colonias simples
promarea=np.mean(medcol) # Promedio de las areas de colonias simples luego del filtrado
#-------------------------------------

datos = np.array(datos) # Convierto la lista en array de areas de colonias multiples
conta2=0 # Contador de colonias simples dentro de colonias multiples
for a in range(datos.shape[0]):
    con3=datos[a][2]/promarea # Estimo la cantidad de colonias simples
    #con3=math.ceil(con3) # Redondeo hacia arriba
    con3=int(round(con3,0))
    conta2+=con3
    cantidad=str(con3)
    dx=int(datos[a][0])
    dy=int(datos[a][1])   
    cv2.putText(image,cantidad,(dx,dy-15),1,1,(0,255,0),1)
    
# Sumo colonias simples detectadas y las simples estimadas de colonias multiples
total = conta + conta2    
#cv2.imshow('Contornos Descartados',espureos)
cv2.imshow('Colonias',image)
#cv2.imwrite("Colonias.jpg", image)
print("Se ha encontrado {} colonias".format(total))
    
cv2.waitKey(0)
cv2.destroyAllWindows()



