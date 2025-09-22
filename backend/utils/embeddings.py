import os
from typing import List, Dict, Any, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings # Changed to HuggingFaceEmbeddings
from supabase import create_client, Client
from langchain.schema import Document # Added Document import
from dotenv import load_dotenv # Added load_dotenv

load_dotenv() # Load environment variables

class SupabaseVectorStore:
    """Vector store using Supabase pgvector"""
    
    def __init__(self):
        # Initialize Supabase client
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
        
        self.client: Client = create_client(supabase_url, supabase_key)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2" # Using a common open-source model
        )
        
        # Table name for vector storage
        self.table_name = "codex_code_chunks"
    
    async def add_texts(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> List[str]:
        """Add texts to vector store"""
        if not texts:
            return []
        
        # Generate embeddings
        embeddings = await self.embeddings.aembed_documents(texts)
        
        # Prepare data for insertion
        data = []
        for i, (text, embedding) in enumerate(zip(texts, embeddings)):
            item = {
                "content": text,
                "embedding": embedding
            }
            
            # Add metadata if provided
            if metadatas and i < len(metadatas):
                item.update(metadatas[i])
            
            # Add id if provided
            if ids and i < len(ids):
                item["id"] = ids[i]
            
            data.append(item)
        
        # Insert into Supabase
        result = self.client.table(self.table_name).upsert(data).execute()
        
        # Return inserted IDs
        return [r.get("id") for r in result.data] if result.data else []
    
    async def similarity_search_with_score(
        self,
        query: str,
        k: int = 4,
        filter: Optional[Dict[str, Any]] = None
    ) -> List[Any]:
        """Search for similar texts using vector similarity"""
        # Generate query embedding
        query_embedding = await self.embeddings.aembed_query(query)
        
        # Execute RPC for similarity search
        # The 'match_documents' function is a custom Supabase function (RPC)
        # that should handle the vector similarity search and filtering.
        # It's assumed to return documents with content, metadata, and similarity score.
        rpc_params = {
            "query_embedding": query_embedding,
            "match_count": k,
            "filter": filter # Pass filter to the RPC function
        }
        
        result = self.client.rpc("match_documents", rpc_params).execute()
        
        # Convert results to Langchain Document objects
        documents = []
        if result.data:
            for doc_data in result.data:
                # Assuming doc_data contains 'content', 'metadata', and 'similarity'
                metadata = doc_data.get("metadata", {})
                metadata["similarity"] = doc_data.get("similarity", 0.0)
                documents.append(
                    Document(
                        page_content=doc_data.get("content", ""),
                        metadata=metadata
                    )
                )
        return documents
