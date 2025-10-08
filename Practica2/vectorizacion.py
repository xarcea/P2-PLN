from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
import pandas as pd
import os
import pickle

def load_corpus_data(file_path):
    try:
        df = pd.read_csv(file_path, sep='\t')
        return df
    except Exception as e:
        print(f"Error al cargar el archivo {file_path}: {e}")
        return None

def create_vectorizer(representation_type, n_gram_range):
    # token_pattern = r'[a-zA-Z0-9-]*[a-zA-Z0-9][a-zA-Z0-9-]*'
    
    if representation_type == 'freq':
        # return CountVectorizer(token_pattern=token_pattern, ngram_range=n_gram_range)
        return CountVectorizer(ngram_range=n_gram_range)
    elif representation_type == 'binary':
        # return CountVectorizer(binary=True, token_pattern=token_pattern, ngram_range=n_gram_range)
        return CountVectorizer(binary=True, ngram_range=n_gram_range)
    elif representation_type == 'tfidf':
        # return TfidfVectorizer(token_pattern=token_pattern, ngram_range=n_gram_range)
        return TfidfVectorizer(ngram_range=n_gram_range)

def save_vectorization_results(X, vectorizer, source, column, char, representation):
    pkl_dir = "./pkl_files"
    os.makedirs(pkl_dir, exist_ok=True)
    
    pkl_filename = os.path.join(pkl_dir, f"{source}_{column}_{char}_{representation}.pkl")
    
    data = {
        'matrix': X,
        'vectorizer': vectorizer
    }
    
    with open(pkl_filename, 'wb') as f:
        pickle.dump(data, f)
    
    print(f"Archivo {pkl_filename} generado correctamente")

def process_corpus(source):
    file_path = os.path.join(".", f"{source}_normalized_corpus.csv")
    
    if not os.path.exists(file_path):
        print(f"No se encontró el archivo: {file_path}")
        return
    
    df = load_corpus_data(file_path)
    if df is None:
        return
    
    columns = ['Title', 'Abstract']
    characteristics = {'unigrams': (1, 1), 'bigrams': (2, 2)}
    representations = ['freq', 'binary', 'tfidf']
    
    for column in columns:
        if column not in df.columns:
            print(f"No se encontró la columna {column} en el corpus {source}")
            continue
        
        texts = df[column].astype(str).tolist()
        
        if not texts:
            print(f"No se encontraron elementos válidos en la columna {column} del archivo {source}")
            continue
        
        for char_name, n_gram_range in characteristics.items():
            for representation in representations:
                try:
                    # Create vectorizer
                    vectorizer = create_vectorizer(representation, n_gram_range)
                    
                    # Fit and transform
                    # vectorizador que se reutilizará para transformar nuevos textos
                    vectorizer.fit(texts)
                    
                    X = vectorizer.transform(texts)
                    
                    # Save results
                    column_name = column.lower()
                    save_vectorization_results(X, vectorizer, source, column_name, char_name, representation)
                    
                except Exception as e:
                    print(f"Error al procesar {source}_{column}_{char_name}_{representation}: {e}")

sources = ['arxiv', 'pubmed']

for source in sources:
    process_corpus(source)

print("Se generaron los archivos pkl en ./pkl_files")