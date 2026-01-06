from langchain_text_splitters import RecursiveCharacterTextSplitter

def test_chunking():
    with open("dummy_sop.txt", "r") as f:
        raw_text = f.read()

    splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=300)
    chunks = splitter.split_text(raw_text)

    print(f"Total chunks: {len(chunks)}")
    for i, chunk in enumerate(chunks):
        print(f"--- Chunk {i} ---")
        print(chunk)
        print("-----------------")

if __name__ == "__main__":
    test_chunking()
