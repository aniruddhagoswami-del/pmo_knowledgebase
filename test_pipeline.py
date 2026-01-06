from langchain_text_splitters import RecursiveCharacterTextSplitter
from datasets import load_dataset
import tempfile

def test_full_pipeline():
    with open("dummy_sop.txt", "r") as f:
        raw_text = f.read()

    print(f"Raw text length: {len(raw_text)}")
    print(f"Raw text first 500 chars:\n{raw_text[:500]}\n")

    splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=300)
    
    # Method from our code for txt files
    all_chunks = splitter.split_text(raw_text)
    print(f"Direct split: {len(all_chunks)} chunks")
    
    for i, chunk in enumerate(all_chunks):
        print(f"\n--- Chunk {i} (length: {len(chunk)}) ---")
        print(f"First 200 chars: {chunk[:200]}")
        print(f"Contains 'Pre-Deployment': {'Pre-Deployment' in chunk}")
        print(f"Contains 'Ensure all code': {'Ensure all code' in chunk}")

    # Convert to structured dict (like our code does)
    dataset = [{"text": chunk} for chunk in all_chunks]
    print(f"\nDataset length: {len(dataset)}")
    print(f"First dataset item keys: {list(dataset[0].keys())}")
    print(f"First dataset item text length: {len(dataset[0]['text'])}")

if __name__ == "__main__":
    test_full_pipeline()
