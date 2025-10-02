import requests
from bs4 import BeautifulSoup
import csv
import time
import re
from datetime import datetime

sections = {
    "cs.CL": "Computation and Language",
    "cs.CV": "Computer Vision and Pattern Recognition",
    "cs.CR": "Cryptography and Security"
}
num_articles = 100   
batch_size = 50
csv_filename = "arxiv_raw_corpus.csv"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

with open(csv_filename, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file, delimiter="\t")
    writer.writerow(["DOI", "Title", "Authors", "Abstract", "Section", "Date"])

    # Recorremos las 3 secciones
    for section_code, section_name in sections.items():
        print(f"\n Descargando artículos de {section_name} ({section_code})...")

        base_url = f"https://arxiv.org/list/{section_code}/recent"

        for skip in range(0, num_articles, batch_size):
            url = f"{base_url}?skip={skip}&show={batch_size}"
            print(f" → Extrayendo: {url}")

            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"Error al acceder a ArXiv: Código {response.status_code}")
                break

            soup = BeautifulSoup(response.text, "html.parser")
            dllist = soup.find("dl")
            if not dllist:
                print("No se encontró la lista de artículos.")
                break

            dt_elements = dllist.find_all("dt")
            dd_elements = dllist.find_all("dd")

            for dt, dd in zip(dt_elements, dd_elements):
                try:
                    article_link = dt.find("a", title="Abstract")
                    if not article_link:
                        continue

                    article_id = article_link.text.strip()
                    doi = f"10.48550/arXiv.{article_id}"

                    title_element = dd.find("div", class_="list-title")
                    title = title_element.text.replace("Title:", "").strip() if title_element else "No title available"

                    authors_element = dd.find("div", class_="list-authors")
                    authors = authors_element.text.replace("Authors:", "").strip() if authors_element else "No authors available"

                    article_response = requests.get(f"https://arxiv.org/abs/{article_id}", headers=headers)
                    article_soup = BeautifulSoup(article_response.text, "html.parser")

                    abstract_element = article_soup.find("blockquote", class_="abstract mathjax")
                    abstract = abstract_element.text.replace("Abstract:", "").strip() if abstract_element else "No abstract available"

                    date_element = article_soup.find("div", class_="dateline")
                    raw_date = date_element.text.replace("Submitted on", "").strip() if date_element else None

                    pub_date = "No date available"
                    if raw_date:
                        match = re.search(r"(\d{1,2} \w+ \d{4})", raw_date)
                        if match:
                            try:
                                pub_date = datetime.strptime(match.group(1), "%d %b %Y").strftime("%d/%m/%Y")
                            except ValueError:
                                pass
                    is_valid = (
                        title != "No title available" and
                        authors != "No authors available" and
                        abstract != "No abstract available" and
                        pub_date != "No date available"
                    )
                    if is_valid:
                        writer.writerow([doi, title, authors, abstract, section_name, pub_date])
                        time.sleep(1)
                    else:
                        # Si no es válido, se omite y podemos imprimir un mensaje
                        print(f"OMITIDO: Artículo {article_id} incompleto (Título/Autores/Abstract/Fecha faltantes).")
                        time.sleep(1) # Mantenemos el retardo aunque no se escriba

                except Exception as e:
                    print(f"Error procesando el artículo {dt.text.strip() if dt else 'desconocido'}: {e}")
                    continue

print(f"\nTodos los datos guardados en {csv_filename}")
