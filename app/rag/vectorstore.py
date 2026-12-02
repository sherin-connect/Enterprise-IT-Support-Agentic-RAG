from app.core.config import Settings
from langchain_pinecone import PineconeVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from pinecone import Pinecone, ServerlessSpec
import time





settings= Settings()

# print(settings.GROQ_API_KEY)
indx_name = settings.PINECONE_INDEX_NAME
name_space = settings.PINECONE_NAMESPACE
model = settings.EMBEDDING_MODEL

def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name=settings.EMBEDDING_MODEL
        
    )

def get_vectorstore():
    pc = Pinecone(api_key=settings.PINECONE_API_KEY)
    indexes = [index_info["name"] for index_info in pc.list_indexes()]

    if indx_name not in indexes:
        pc.create_index(
            name = indx_name,
            dimension=384,
            metric='cosine',
            spec=ServerlessSpec(
                cloud='aws',
                region="us-east-1"
            )
        )
        while not pc.describe_index(indx_name).status["ready"]:
                time.sleep(5)
    print("Pinecone index ready:", indx_name)

    return PineconeVectorStore(
         index= pc.Index(indx_name),
         embedding= get_embeddings(),
         namespace=name_space
    )

def get_retriver():
     return get_vectorstore().as_retriever(
          search_kwargs =  {
               "k" :4,
               "namespace": name_space 
          }
     )


def add_documents(chunks):
     store_obj= get_vectorstore()
     return store_obj.add_documents(chunks)
     


