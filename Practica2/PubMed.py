import requests
import csv
import time
from xml.etree import ElementTree
import re
from datetime import datetime

# Configuración inicial
num_articles = 300  # Cantidad total de artículos que queremos obtener
batch_size = 50  # Cantidad de artículos por solicitud
#search_term = "Trending Section"  # Término de búsqueda en PubMed
csv_filename = "pubmed_raw_corpus.csv"

# Endpoint de la API de PubMed (NCBI E-utilities)
base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

# Diccionario de meses en formato texto a número
month_mapping = {
    "January": "01", "Feb": "02", "February": "02", "Mar": "03", "March": "03", "Apr": "04",
    "April": "04", "May": "05", "Jun": "06", "June": "06", "Jul": "07", "July": "07",
    "Aug": "08", "August": "08", "Sep": "09", "September": "09", "Oct": "10", "October": "10",
    "Nov": "11", "November": "11", "Dec": "12", "December": "12"
}

# Hacer la búsqueda en PubMed para obtener los IDs de los artículos de la sección Trending
search_url = f"{base_url}esearch.fcgi?db=pubmed&term=trending&sort=relevance&retmax={num_articles}&retmode=json"
search_response = requests.get(search_url)
search_data = search_response.json()
article_ids = search_data.get("esearchresult", {}).get("idlist", [])

if not article_ids:
    print("No se encontraron artículos para la búsqueda.")
else:
    print(f"Se encontraron {len(article_ids)} artículos en (Trending).")

    # Abrir archivo CSV
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, delimiter="\t")
        writer.writerow(["DOI", "Title", "Authors", "Abstract", "Journal", "Date"])

        # Procesar los artículos en lotes
        for i in range(0, len(article_ids), batch_size):
            batch_ids = ",".join(article_ids[i:i+batch_size])
            fetch_url = f"{base_url}efetch.fcgi?db=pubmed&id={batch_ids}&retmode=xml"
            print(f"Obteniendo detalles de artículos {i+1} a {i+batch_size} de la sección Trending...")

            response = requests.get(fetch_url)
            if response.status_code != 200:
                print(f"Error al obtener detalles: {response.status_code}")
                continue

            # Parsear XML de PubMed
            root = ElementTree.fromstring(response.content)
            
            for article in root.findall(".//PubmedArticle"):  
                try:
                    # Extraer DOI
                    doi_elem = article.find(".//ArticleId[@IdType='doi']")
                    doi = doi_elem.text if doi_elem is not None else "No available"
                    
                    # Extraer título
                    title_elem = article.find(".//ArticleTitle")
                    title = title_elem.text if title_elem is not None else "No available"
                    
                    # Extraer autores
                    authors_list = article.findall(".//Author")
                    authors = ", ".join([ 
                        f"{a.find('ForeName').text} {a.find('LastName').text}" if a.find('ForeName') is not None and a.find('LastName') is not None else "Unknown"
                        for a in authors_list
                    ]) if authors_list else "No available"
                    
                    # Extraer resumen (abstract)
                    abstract_elem = article.find(".//AbstractText")
                    abstract = abstract_elem.text if abstract_elem is not None else "No available"
                    
                    # Extraer fecha de publicación
                    pub_date_elem = article.find(".//PubDate")
                    if pub_date_elem is not None:
                        # Obtener componentes de fecha
                        year = pub_date_elem.find("Year")
                        month = pub_date_elem.find("Month")
                        day = pub_date_elem.find("Day")

                        year_text = year.text if year is not None and year.text else "0000"
                        
                        # Convertir el mes (si existe) de texto a número usando el diccionario
                        month_text = month.text if month is not None and month.text else "00"
                        month_num = month_mapping.get(month_text, month_text) 
                        # Si es un mes tipo estación (ex: 'Spring'), lo tratamos como no disponible
                        if not month_num.isdigit() or len(month_num) > 2:
                            month_num = "00" 
                        
                        day_text = day.text if day is not None and day.text.isdigit() else "00"

                        # Formatear la fecha como dd/mm/yyyy. Usamos "01" como valor por defecto si falta
                        # para cumplir con un formato de fecha válido, a menos que el año falte.
                        final_day = day_text if day_text != "00" else "01"
                        final_month = month_num if month_num != "00" else "01"

                        if year_text != "0000":
                            pub_date = f"{final_day}/{final_month}/{year_text}"
                        else:
                            pub_date = "00/00/0000"
                    else:
                        pub_date = "00/00/0000"
                    
                    # Extraer journal
                    journal_elem = article.find(".//Journal/Title")
                    journal = journal_elem.text if journal_elem is not None else "No available"
                    
                    is_valid = (
                        doi != "No available" and
                        title != "No available" and
                        authors != "No available" and
                        abstract != "No available" and
                        journal != "No available" and
                        pub_date != "00/00/0000" # Usa tu marcador de fecha no disponible
                    )
                    if is_valid:
                        # Guardar en CSV solo si es válido
                        writer.writerow([doi, title, authors, abstract, journal, pub_date])
                        time.sleep(1)
                    else:
                        # Si no es válido, se omite
                        print(f"OMITIDO: Artículo incompleto. DOI={doi}, Title={title}, Authors = {authors}, Abstract = {abstract}, Journal = {journal}, Date={pub_date}.")
                        time.sleep(1) # Mantenemos el retardo aunque no se escriba

                except Exception as e:
                    print(f"Error procesando el artículo: {e}")

    print(f"Datos guardados en {csv_filename}")
