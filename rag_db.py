from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from pypdf import PdfReader
from arxiv_download import arxiv_download
import hashlib
import os
import re

def cut_references(text):
    patterns = [
        r'\nReferences\n', 
        r'\nREFERENCES\n', 
        r'\nBibliography\n',
        r'References',
        r'REFERENCES',
        r'Bibliography'
    ]
    for pattern in patterns:
        split_text = re.split(pattern, text)
        if len(split_text) > 1:
            return split_text[0] 
    return text

def clean_text(text):
    text = cut_references(text)
    #change letter - hyphen - whitespace - letter pattern to letter - letter
    text = re.sub(r'(\w+)-\n\s*(\w+)', r'\1\2', text)
    #change line break to whitespace, except for doublewhitespace
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    #change multiple whitespaces to whitespace
    text = re.sub(r'\s+', ' ', text)
    #clear arxiv headers
    text = re.sub(r'arXiv:\d+\.\d+v\d+\s*\[.*?\]', '', text)
    #clear urls
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    return text.strip()


#preprocess pdf files (clean + extract text into Document objects)
def pdf_preprocess(pdf_paths):
    articles = []
    for path in pdf_paths:
        if not os.path.exists(path): 
            print('file not found')
        try:
            #read every pdf file in paths
            reader = PdfReader(path)
            full_text = ''
            id = path.split('\\')[1]
            #extracting and saving text from every page
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text+= text + '\n'
            full_text = clean_text(full_text)
            #saving text as Document for using with langchain library for chunk splitting with metadata saving
            doc = Document(
                page_content=full_text,
                metadata={'source': id})
            articles.append(doc)
        except Exception as e:
            print(f"Error reading {path}: {e}")
    return articles
            
def split_articles(articles):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=['\n\n', '\n', '. ', ' ', 's']
    )
    chunks = text_splitter.split_documents(articles)
    #splitting articles into chunks
    for chunk in chunks:
        #truncate '. ' start for chunks
        if chunk.page_content.startswith(". "):
            chunk.page_content = chunk.page_content[2:]
    
    chunk.page_content = chunk.page_content.strip()
    
    return chunks

#make embeddings from chunks and save them into vector db, saving only unique chunks
def create_vector_db(chunks):
    print('Starting embedding')
    db_path = './chroma_db'
    embedding_model = HuggingFaceEmbeddings(
        model_name='sentence-transformers/all-MiniLM-L6-v2',
        model_kwargs={'device': 'cuda'}
    )
    #creating hash ids to avoid duplicates
    chunk_ids = [hashlib.md5(d.page_content.encode()).hexdigest() for d in chunks]
    #creating chroma object with embedding model and set path
    db = Chroma(
        embedding_function=embedding_model,
        persist_directory=db_path
    )   
    #adding documents with unique ids
    db.add_documents(documents=chunks, ids=chunk_ids)
    print('Finished embedding')
    return db

# populate db with articles for the set theme and set number of articles
def populate_db(theme, n_articles):
    articles = pdf_preprocess(arxiv_download(theme, n_articles))
    chunks = split_articles(articles)
    db = create_vector_db(chunks)
    return db
def get_db():
    db_path = './chroma_db'
    embedding_model = HuggingFaceEmbeddings(
        model_name='sentence-transformers/all-MiniLM-L6-v2',
        model_kwargs={'device': 'cuda'}
    )
    db = Chroma(
        embedding_function=embedding_model,
        persist_directory=db_path
    )   
    return db


def get_response_string(db, query, res_count):
    results = db.similarity_search(query, res_count)
    full_text = ''
    for result in results:
        full_text += f'Article id: {result.metadata["source"]}\n' + result.page_content + '\n\n'
    return full_text

