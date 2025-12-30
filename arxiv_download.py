import arxiv
import requests
import os

def arxiv_download(query, max_results):
    # User inputs
    download_dir = "arxiv_papers"
    downloaded_files=[]

    # Create directory to save PDFs
    os.makedirs(download_dir, exist_ok=True)
    
    # Search arXiv papers by topic
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
        sort_order=arxiv.SortOrder.Descending,
    )
    
    print(f"Found papers for query '{query}'. Downloading up to {max_results} PDFs...")
    
    # Download each paper PDF
    for result in search.results():
        pdf_url = result.pdf_url
        paper_id = result.entry_id.split('/')[-1]  # Extract arXiv paper ID
        file_path = os.path.join(download_dir, f"{paper_id}.pdf")
        
        try:
            # Download PDF file
            response = requests.get(pdf_url)
            response.raise_for_status()
            
            with open(file_path, "wb") as f:
                f.write(response.content)
            downloaded_files.append(file_path)
            print(f"Downloaded: {paper_id}")
        except requests.exceptions.RequestException as e:
            print(f"Failed to download {pdf_url}: {e}")
            
    return downloaded_files
