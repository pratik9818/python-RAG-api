from fastapi import FastAPI , File ,UploadFile ,HTTPException , Query
from pypdf import PdfReader
from pinecone import Pinecone
from langchain_text_splitters import RecursiveCharacterTextSplitter
import uuid
import cohere
from dotenv import load_dotenv
import os
load_dotenv()
cohere_api_key = os.getenv("C_K")
pinecone_api_key = os.getenv("P_K")
print(cohere_api_key)
co = cohere.ClientV2(
    api_key=cohere_api_key
)
pc = Pinecone(
    api_key = pinecone_api_key
        )

app = FastAPI()
index_name = "pdfchatpython"
if not pc.has_index(index_name):
    pc.create_index_for_model(
        name=index_name,
        cloud="aws",
        region="us-east-1",
        embed={
            "model":"llama-text-embed-v2",
            "field_map":{"text": "chunk_text"}
        }
    )
@app.post('/upload')
async def uploadPdf(file:UploadFile = File(...)):
        if file.content_type != "application/pdf":
                raise HTTPException(
                        status_code = 404,
                        detail='only pdf accept here'
                )
        # content = await file.read()h
        # print(content)
        reader = PdfReader(file.file)
        # print(reader.pages)
        # print(reader.pages[0].extract_text())

        splitter = RecursiveCharacterTextSplitter(
          chunk_size=1000,
         chunk_overlap=200
            )

        chunks = splitter.split_text(reader.pages[0].extract_text())
        records = []
        for i , chunk in enumerate(chunks):
               records.append({
                      "_id":str(uuid.uuid4()),
                      "chunk_text": chunk,
               })

        print(records)

        # Target the index
        dense_index = pc.Index(index_name)

# Upsert the records into a namespace
        dense_index.upsert_records(namespace="pdfchat",records=records)

        return {
         "pages": len(reader.pages),
        "status": 200
        }



@app.get("/search")
def searchquery(query:str = Query(...)):
            #get the query
            
            if query == '' :
                    raise HTTPException(
                            status_code = 400,
                            detail="search query is not persent"
                    )
            #search it in vector db 
            index = pc.Index(index_name)

            results = index.search(
            namespace="pdfchat",
    top_k=2,
    inputs={
        "text": query
    }

)
            print(results.result)
           
            response = co.chat(
    model="command-a-03-2025",
    messages=[
            {
                    "role":"user",
            "content":results.result.hits[0].fields['chunk_text']
            }
    ]
)

            print(response)
            #pass it to llm
            #response llm response
            
            return {
              "query": query,
              "result":response
        }












#post api to upload pdf 
    # get file
    # chunk it 
    # uplod in vector db 
    # save data in db
    # return status

#get api to chat  