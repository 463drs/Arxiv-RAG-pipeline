import sys
from rich.console import Console
from rich.prompt import Prompt
from llm import generate_response
from rag_db import populate_db, get_db

console = Console()

def main():
    db = get_db()
    console.print("Welcome to arxiv downloader + RAG pipeline program \n to view available commands type 'help'\n type 'exit', 'quit' or 'q' to close program")     
    while(True):
        
        query = Prompt.ask("[bold cyan]Input[/bold cyan]")
        if query.lower() in ['exit', 'quit', 'q']:
            console.print("\n[bold red]Shutting down.[/bold red]")
            sys.exit()
        if query.lower() == 'help':
            console.print("""\nAvailable commands:
    'populate', 'populate_db', 'pop', 'p' [PARMAS](theme,n_articles(default=5))
        theme - theme for the articles searched
        n_articles - number of articles downloaded
        
        populates db with n articles from arxiv for the theme
        
    'generate_answer', 'answer', 'generate_response', 'generate', 'g'[PARAMS](query,res_count(default=3),judgement(default=False)
        query - query for RAG pipeline with previously populated db
        res_count - count of results that llm uses to generate answers
        judgement - enables or disables llm judge for the response
    
        generates response to query from RAG pipeline, please populate db first""")
        if query.strip() in ['populate', 'populate_db', 'pop', 'p']:
            console.print("Enter parameters:")
            theme = Prompt.ask("[bold cyan]theme(string)[/bold cyan]")
            n_articles = Prompt.ask("[bold cyan]n_articles(int)[/bold cyan]")
            db = populate_db(theme, int(n_articles))
        if query.strip() in['generate_answer', 'answer', 'generate_response', 'generate', 'g'] :
            console.print("Enter parameters:")
            query = Prompt.ask("[bold cyan]query(string):[/bold cyan]")
            res_count = Prompt.ask("[bold cyan]res_count(int)[/bold cyan]")
            judgement = Prompt.ask("[bold cyan]judgement(bool)[/bold cyan]")
            if(judgement == "True"):
                judgement = True
            if(judgement == "False"):
                judgement = False
            response = generate_response(query, db, int(res_count), judgement)
            console.print(response)
        
try:
    main()
except KeyboardInterrupt:
    console.print("\n[bold red]Shutting down.[/bold red]")