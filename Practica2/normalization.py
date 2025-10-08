import pandas as pd
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from nltk import pos_tag
from nltk.corpus import wordnet as wn
import nltk
import re
import os

pubmed_input = os.path.join(".", "pubmed_raw_corpus.csv")
pubmed_output = os.path.join(".", "pubmed_normalized_corpus.csv")
arxiv_input = os.path.join(".", "arxiv_raw_corpus.csv")
arxiv_output = os.path.join(".", "arxiv_normalized_corpus.csv")

nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
nltk.download('averaged_perceptron_tagger_eng')
nltk.download('punkt')
nltk.download('punkt_tab')
lemmatizer = WordNetLemmatizer()

def get_wordnet_pos(treebank_tag):
    if treebank_tag.startswith('J'):
        return wn.ADJ
    elif treebank_tag.startswith('V'):
        return wn.VERB
    elif treebank_tag.startswith('R'):
        return wn.ADV
    else:
        return wn.NOUN

def is_stop_word_category(pos_tag):
    # Articles: DT (determiner)
    # Prepositions: IN (preposition or subordinating conjunction)
    # Conjunctions: CC (coordinating conjunction)
    # Pronouns: PRP (personal pronoun), PRP$ (possessive pronoun), WP (wh-pronoun), WP$ (possessive wh-pronoun)
    stop_categories = ['DT', 'IN', 'CC', 'PRP', 'PRP$', 'WP', 'WP$']
    return pos_tag in stop_categories

def normalize_text(text):
    if pd.isna(text) or text == '':
        return text
    
    text = text.lower()
    tokens = word_tokenize(text)
    # tokens = [token for token in tokens if re.match(r'^[a-zA-Z0-9-]*[a-zA-Z0-9][a-zA-Z0-9-]*$', token)]
    
    tagged_tokens = pos_tag(tokens)
    filtered_tokens = [(token, tag) for token, tag in tagged_tokens if not is_stop_word_category(tag)]
    
    lemmatized_tokens = [lemmatizer.lemmatize(token, get_wordnet_pos(tag)) for token, tag in filtered_tokens]    
    
    return ' '.join(lemmatized_tokens)

def process_corpus(input_file, output_file):
    df = pd.read_csv(input_file, sep='\t')
    
    if 'Title' in df.columns:
        df['Title'] = df['Title'].apply(normalize_text)
    
    if 'Abstract' in df.columns:
        df['Abstract'] = df['Abstract'].apply(normalize_text)
    
    df.to_csv(output_file, index=False, sep='\t')
    print(f"Todos los datos guardados en {output_file}")

try:
    process_corpus(pubmed_input, pubmed_output)
    process_corpus(arxiv_input, arxiv_output)
    print("Archivos procesados correctamente")
except Exception as e:
    print(f"Error al procesar los archivos: {e}")