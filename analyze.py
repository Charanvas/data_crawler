import json
from collections import Counter

def analyze_scraped_data(json_file='output/scraped_data.json'):
    """Analyze the scraped data and print statistics"""
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("="*60)
    print("Data Analysis")
    print("="*60)
    
    pages = data['pages']
    print(f"Total Pages: {len(pages)}")
    
    # Analyze content
    total_h1 = sum(len(page['headings']['h1']) for page in pages)
    total_h2 = sum(len(page['headings']['h2']) for page in pages)
    total_h3 = sum(len(page['headings']['h3']) for page in pages)
    total_paragraphs = sum(len(page['paragraphs']) for page in pages)
    total_tables = sum(len(page['tables']) for page in pages)
    total_lists = sum(
        len(page['lists']['ordered_lists']) + len(page['lists']['unordered_lists']) 
        for page in pages
    )
    
    print(f"\nContent Statistics:")
    print(f"  H1 Headings: {total_h1}")
    print(f"  H2 Headings: {total_h2}")
    print(f"  H3 Headings: {total_h3}")
    print(f"  Paragraphs: {total_paragraphs}")
    print(f"  Tables: {total_tables}")
    print(f"  Lists: {total_lists}")
    
    # Pages with most content
    print(f"\nTop 5 Pages by Paragraph Count:")
    sorted_pages = sorted(pages, key=lambda x: len(x['paragraphs']), reverse=True)
    for i, page in enumerate(sorted_pages[:5], 1):
        print(f"  {i}. {page['title'][:50]}... ({len(page['paragraphs'])} paragraphs)")
    
    print("="*60)

if __name__ == "__main__":
    analyze_scraped_data()