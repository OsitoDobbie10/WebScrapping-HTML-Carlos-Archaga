# ═══════════════════════════════════════════════════════════════════════════
# 1. IMPORTACIÓN DE LIBRERÍAS
# ═══════════════════════════════════════════════════════════════════════════
print("=" * 80)
print("🚀 INICIANDO WEB SCRAPING PARA ANÁLISIS ESTADÍSTICO")
print("=" * 80)

# Librerías de Web Scraping
import requests
from bs4 import BeautifulSoup
import time
import warnings
warnings.filterwarnings('ignore')

# Librerías de Procesamiento de Datos
import pandas as pd
import numpy as np
#Libreria para simbolos 
import re
url_guitar = "https://es.wikipedia.org/wiki/Anexo:Los_100_mejores_solos_de_guitarra_por_Guitar_World"
def extraer_data(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        }
    try:
        response = requests.get(url,headers=headers, timeout=10)
        if response.status_code == 200:
            print(f"✅ Conexión exitosa - Status Code: {response.status_code}")
        else:
            print(f"❌ Error - Status Code: {response.status_code}")
            return None
        time.sleep(2)
        soup = BeautifulSoup(response.content, 'lxml')
        tablaGuitar = soup.find_all('table',{'class': 'wikitable'})
        if not tablaGuitar:
            print("❌ No se encontró la tabla de datos")
            return None
        table = None
        max_rows = 0
        #encabezados columnas del DATAFRAME 
        encabezados = []
        for idx, t in enumerate(tablaGuitar):
            rows = len(t.find_all('tr'))
            print(f"   Tabla {idx+1}: {rows} filas")
            if rows > max_rows:
                max_rows = rows
                table = t

        if not table or max_rows < 10:
            print("❌ No se encontró una tabla con suficientes datos")
            return None
        
        print(f"✅ Seleccionada tabla con {max_rows} filas")
        encabezados_columnas = table.find('tr')
        if encabezados_columnas:
            for head in encabezados_columnas.find_all(['th','td']):
                encabezados.append(head.text.strip())

        #obetener las filas 
        solos = []
        todas_filas = table.find_all('tr')
        for row in todas_filas:
            cells = row.find_all(['td'])
            for i in cells:
                text = i.get_text(separator=' ', strip=True)
                solos.append(text)

        print(f"✅ Extraídas {len(solos)} filas válidas")
        
        if len(solos) == 0:
            print("❌ No se pudieron extraer filas con datos válidos")
            return None
        #ERxtraer el arreglo y subdividirlo en pares de 6 segun la longitud de los encabezados
        n = len(encabezados)
        rows = [solos[i:i + n] for i in range(0,len(solos),n)]
        df = pd.DataFrame(rows,columns=encabezados)
        return df
    except Exception as e:
        print(f"❌ Error durante la extracción: {str(e)}")
        return None

# ═══════════════════════════════════════════════════════════════════════════
# 3. LIMPIEZA Y TRANSFORMACIÓN DE DATOS
# ═════════════════════════════════════════════════════════════════════
def limpiarDF(df):
    print("🧹 FASE 2: LIMPIEZA DE DATOS")
    print("-" * 80)
    if df is None or len(df) == 0:
        print("❌ ERROR: DataFrame vacío o None")
        return None
    df_clean = df.copy()
    #Columna Canción quitar comas
    df_clean['Canción'] = df_clean['Canción'].str.replace(r'^"\s*|\s*"$', '', regex=True)
    #Columna País quitar texto repetido
    df_clean['País'] = df_clean['País'].str.split().apply(lambda x: ' '.join(dict.fromkeys(x)))
    #Columna N.º' formatear texto y convertirlo a entero
    def limpiar_datos(valor):
        match = re.match(r'(\d+)', str(valor).strip())
        if match:
            return int(match.group(1))
        return valor
    df_clean['N.º'] = df_clean['N.º'].apply(limpiar_datos)
    return df_clean

def exportarCSV(df):
     df.to_csv('Data-Mejores-Solos.csv', encoding='utf-8-sig', index=False)
     print("✅ CSV guardado: 'Data-Mejores-Solos.csv'")

def main():
    print(f"✅ EXtraer informacion de la web DF")
    soup = extraer_data(url_guitar)
    print(f"✅ Limpiar errores en DataFrame")
    df = limpiarDF(soup)
    print(f"✅ Exportar DataFrame a csv para ser consumido en Power Bi")
    csv = exportarCSV(df)

# ═══════════════════════════════════════════════════════════════════════════
# EJECUTAR PROGRAMA
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    main()





    
