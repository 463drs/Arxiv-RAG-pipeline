import sys
from rich.console import Console
from rich.prompt import Prompt
from llm import generate_response
from rag_db import get_db

queries = ['What is the difference between object detection and image classification?', 
           'What is the purpose of pooling layers in CNN?', 
           'How does the vanishing gradient problem affect deep neural networks?',
           'What are residual connections (skip connections) and why are they useful?',
           'Explain the concept of Data Augmentation',
           'How do Vision Transformers (ViT) differ from standard CNNs?',
           'Describe the architecture of YOLO (You Only Look Once).',
           'What is Transfer Learning and when should it be used?',
           'What is transformer architecture',
           'What is dropout and why its useful']
console = Console()

db = get_db()
for query in queries:
    console.print('Query:' + query)
    console.print('---'*20 + '\n\n')
    response = generate_response(query, db, res_count=4, judgement=True)
    console.print(response)
    console.print('\n\n' + '---'*20 + '\n\n')
