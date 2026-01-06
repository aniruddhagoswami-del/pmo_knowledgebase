from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Body
from fastapi.responses import JSONResponse
from langchain_text_splitters import RecursiveCharacterTextSplitter
import google.generativeai as genai
from groq import Groq
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()
from datasets import load_dataset
from pinecone import Pinecone
from tqdm import tqdm
import backoff
import tempfile
import uuid
import json
import csv
from PyPDF2 import PdfReader
import docx
from sentence_transformers import SentenceTransformer
from pydantic import BaseModel
from typing import List, Optional

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------ CONFIGURATION ------------------
# LLM Providers: "gemini" or "groq"
LLM_PROVIDER = "groq" 

# Gemini Setup
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

# Groq Setup
# REPLACE WITH YOUR KEY BELOW
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=GROQ_API_KEY)

# ------------------ SETUP ------------------

# Initialize SentenceTransformer (local embeddings)
model = SentenceTransformer("sentence-transformers/stsb-roberta-large")

# Initialize vector DB pinecone
# os.environ["PINECONE_API_KEY"] set via .env
PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
pc = Pinecone(api_key=PINECONE_API_KEY)

# use a single index for all context types with metadata filtering
INDEX_NAME = "knowledge-base"

# Check if index exists
if not pc.has_index(INDEX_NAME):
    # Only create if it doesn't exist
    pc.create_index_for_model(
        name=INDEX_NAME,
        cloud="aws",
        region="us-east-1",
        embed={
                "model": "llama-text-embed-v2",
                "field_map": {"text": "text"}
            }
        )
    

# Get the index reference (existing or newly created)
index = pc.Index(INDEX_NAME)

# ------------------ MODELS ------------------
class QueryRequest(BaseModel):
    prompt: str
    chat_history: List[dict] = []

# ------------------ HELPERS ------------------

@backoff.on_exception(backoff.expo, Exception, max_tries=3)
def generate_llm_content(prompt: str) -> str:
    """Unified wrapper to generate content from either Gemini or Groq."""
    if LLM_PROVIDER == "groq":
        try:
            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                # Using Llama 3 70B for high quality, or mixtral-8x7b-32768
                model="llama-3.3-70b-versatile", 
                temperature=0.7,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            print(f"Groq Error: {e}")
            # Fallback to Gemini if Groq fails (optional, but good for resilience)
            # print("Falling back to Gemini...")
            # return gemini_model.generate_content(prompt).text
            raise e
    else:
        # Default to Gemini
        response = gemini_model.generate_content(prompt)
        return response.text


def extract_text_from_file(file_path: str, filename: str) -> tuple[str, str]:
    """Extract plain text depending on file type"""
    ext = os.path.splitext(filename)[1].lower()

    try:
        if ext == ".json": 
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read() ,  "json"

        elif ext == ".csv":
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)  
                rows = [row for row in reader]  
            return json.dumps(rows, indent=2), "csv"

        elif ext == ".pdf":
            reader = PdfReader(file_path)
            return "\n".join([page.extract_text() for page in reader.pages if page.extract_text()]), "pdf"

        elif ext in [".docx", ".doc"]:
            doc = docx.Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs]), "docx"
        
        elif ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read(), "txt"

        else:
            raise ValueError(f"Unsupported file type: {ext}")
        
    except Exception as e:
        raise ValueError(f"Failed to extract text from {filename}: {e}")

def contextualize_query(chat_history: List[dict], latest_query: str) -> str:
    """Rewrite the latest query based on chat history to make it standalone."""
    if not chat_history:
        return latest_query
    
    # Keep only last 4 messages to avoid context window issues
    recent_history = chat_history[-4:]
    
    formatted_history = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent_history])
    
    prompt = f"""
    Given a chat history and the latest user question which might reference context in the chat history, 
    formulate a standalone question which can be understood without the chat history. 
    Do NOT answer the question, just reformulate it if needed and otherwise return it as is.
    
    Chat History:
    {formatted_history}
    
    Latest Question: {latest_query}
    
    Standalone Question:
    """
    
    try:
        response_text = generate_llm_content(prompt)
        standalone_query = response_text.strip()
        print(f"DEBUG: Rewrote '{latest_query}' to '{standalone_query}'")
        return standalone_query
    except Exception as e:
        print(f"Error rewriting query: {e}")
        return latest_query

@backoff.on_exception(backoff.expo, Exception, max_tries=3)
def classify_context(prompt: str) -> str:
    """Use LLM to classify which context type the query belongs to."""
    try:
        classification_prompt = f"""
        You are a classifier. Decide the most relevant context type for the query.
        Possible context types: SOP, template, governance, best_practice, project_document.
        
        Query: "{prompt}"
        
        Answer with only one word from the list above. If unsure, default to project_document.
        """
        response_text = generate_llm_content(classification_prompt)
        context_type = response_text.strip().lower()
        valid_types = ["sop", "template", "governance", "best_practice", "project_document"]
        if context_type not in valid_types:
            context_type = "project_document"
        return context_type
    except Exception as e:
        print(f"Error classifying context (defaulting to project_document): {e}")
        return "project_document"


def search_index(index, question, context_type):
    results = index.search(
        query={"inputs": {"text": question}, "top_k": 8},
        filter={"context_type": {"$eq": context_type}}
    )
    return results["result"]["hits"]

def get_embedding(text: str):
    import numpy as np
    emb = model.encode(text)
    emb = np.array(emb, dtype=np.float32)
    emb = np.nan_to_num(emb)  # Replace NaN/Inf with 0
    return emb.tolist()

#  ------------------ ENDPOINT 1: UPLOAD ------------------
CONTEXT_TYPES = ["SOP", "template", "governance", "best_practice", "project_document"]

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    context_type: str = Query(..., description="Context type", enum=CONTEXT_TYPES)
):
    try:
        # -------------------------
        # 1. Save uploaded file temp
        # -------------------------
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

        # -------------------------
        # 2. Extract text and doc type
        # -------------------------
        raw_text, doc_type = extract_text_from_file(tmp_path, file.filename)

        # -------------------------
        # 3. Chunks from raw text
        # -------------------------
        splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=300)
        
        all_chunks = []
        
        if doc_type in ["json", "csv"]:
            # Save raw text to temp JSON for HF loader
            with tempfile.NamedTemporaryFile(delete=False, suffix=".json", mode="w", encoding="utf-8") as json_tmp:
                json_tmp.write(raw_text)
                json_tmp_path = json_tmp.name

            dataset = load_dataset("json", data_files={"train": json_tmp_path})
            dataset = dataset["train"].to_list()
            
            # Split all rows into chunks
            for row in dataset:
                text = str(row)
                all_chunks.extend(splitter.split_text(text))
        else:
            # For txt, pdf, docx, we already have raw_text. 
            # Split it directly to preserve paragraph structure.
            print(f"Splitting raw text of length {len(raw_text)} for {doc_type}")
            all_chunks = splitter.split_text(raw_text)

        print(f"Total Chunks from {doc_type} file: {len(all_chunks)}")

        # Convert to structured dict
        dataset = [{"text": chunk} for chunk in all_chunks]

        # -------------------------
        # 6. Prepare records for DB
        # -------------------------
        records = [
            {
                "id": uuid.uuid4().hex,
                "text": row["text"],
                "context_type": str(context_type),
                "source_file": file.filename
            }
            for row in dataset
        ]

        print(f"DEBUG: Created {len(records)} records")
        print("DEBUG: First 3 records:")
        for i, rec in enumerate(records[:3]):
            print(f"Record {i}: {rec['text'][:200]}...")  # Print first 200 chars

        print("records generated successfully!")
        batch_size = 96

        # -------------------------
        # 7. Upsert into index (with backoff)
        # -------------------------
        @backoff.on_exception(
            backoff.expo,
            Exception,
            max_tries=3,
            max_time=80,
            on_backoff=lambda details: print(f"Backoff: {details['tries']} of 8")
        )
        def upsert_in_batches(dataset, index, batch_size):
            for start in tqdm(range(0, len(dataset), batch_size), desc="Upserting records batch"):
                batch = dataset[start:start + batch_size]
                index.upsert_records(namespace="default", records=batch)

        upsert_in_batches(records, index, batch_size)

        # -------------------------
        # FINISH
        # -------------------------
        return JSONResponse(
            content={"message": f"File {file.filename} stored successfully with {len(records)} chunks"},
            status_code=200
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


#  ------------------ ENDPOINT 2: QUERY ------------------
@app.post("/query")
async def query_docs(request: QueryRequest):
    try:
        prompt = request.prompt
        chat_history = request.chat_history
        
        print(f"DEBUG: Received query: {prompt}")
        print(f"DEBUG: History length: {len(chat_history)}")
        
        # 1. Contextualize query using history
        standalone_prompt = contextualize_query(chat_history, prompt)
        
        # 2. Let the LLM decide the context type based on rewritten query
        detected_context = classify_context(standalone_prompt)
        print(f"DEBUG: Detected context type: {detected_context}")

        print("DEBUG: Performing filtered search...")
        filtered_results = index.search(
            namespace="default", 
            query={
                "inputs": {"text": standalone_prompt}, 
                "top_k": 8,
                "filter": {"context_type": detected_context},
            },
            fields=["context_type", "text","source_file"]
        )
        # Extract text from hits
        hits = filtered_results.get("result", {}).get("hits", [])
        retrieved_doc  = []
        print("Hits:", hits)
        if not hits:
            print("⚠️ No matches with filter, retrying without filter...")
            results = index.search(
                namespace="default", 
                query={
                    # specifies number of results to return
                    "top_k": 8,
                    # specifies the query to embed and search for
                    "inputs":{
                        "text": standalone_prompt
                    }
                }
            )
            hits = results.get("result", {}).get("hits", [])
        

        for i in hits:
            retrieved_doc.append(i['fields'])
            
        # Concatenate retrieved chunks
        # Combine all keys and values from each retrieved_doc into a readable string
        retrieved_text = "\n".join([
            "; ".join([f"{k}: {v}" for k, v in doc.items()])
            for doc in retrieved_doc
        ])
        print(f"DEBUG: Retrieved Text:\n{retrieved_text}\n--------------------------------")

        # Build RAG prompt
        rag_prompt = f"""
        You are a helpful project management assistant. Use the following context, question and retrieved content to answer the question. 
        The context is enclosed within double quotes, the question is enclosed by $ symbols and the retrieved content is enclosed by # symbols.

        Context: "({detected_context})":
        Question: ${standalone_prompt}$
        Retrieved Content: #{retrieved_text}#
        
        Instructions: 
        1) Provide your answer in json format. 
        2) If citation or metadata is available, provide the metadata information in your answer.
        3) If you don't know the answer, just say that you don't know. Don't try to make up an answer.
        4) Even if the context is not in a json format, provide your answer in a json format. Follow the below format:
        Format:
        {{
            "answer": "your answer here... also include other json keys if availabe in the retrieved content",
            "metadata": {{"source_file": "file name here", "context_type": "context_type here" , "citation": "citation here"}}

        }}
        Answer:
        """

        # Ask Gemini / Groq LLM
        print("DEBUG: Sending prompt to LLM...")

        try:
            response_text = generate_llm_content(rag_prompt)
        except Exception as e:
            print(f"Final generation failed: {e}")
            provider_name = "Groq" if LLM_PROVIDER == "groq" else "Google Gemini"
            return {"answer": {"answer": f"I apologize, but I am currently experiencing issues connecting to {provider_name}. Please check your API usage or try again later.", "metadata": {}}}
            
        print("DEBUG: Received response from LLM")
        answer = response_text
        answer = answer.replace("\n", " ").strip()
        answer = answer.replace("`", "").replace("json", "").strip()
        try:
            answer = json.loads(str(answer))
        except json.JSONDecodeError:
             # Fallback if LLM doesn't return valid JSON
             answer = {"answer": answer, "metadata": {}}
             
        return {"answer": answer}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ------------------ MAIN ------------------
def main():
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()
