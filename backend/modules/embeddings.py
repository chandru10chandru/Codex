"""
Embeddings utility module for Codex
Handles Supabase connection and embedding operations
"""

import os
import asyncio
from typing import List, Dict, Any, Optional
import numpy as np
from supabase import create_client, Client
from langchain_openai import OpenAIEmbeddings
import openai
from dotenv import load_dotenv

load_dotenv()

class SupabaseEmbeddings:
    """Custom embeddings class for Supabase integration"""
    
    def __init__(self):
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_ANON_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("Supabase URL and key must be provided")
        
        if not self.openai_api_key:
            raise ValueError("OpenAI API key must be provided")
        
        # Initialize Supabase client
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        
        # Initialize OpenAI embeddings
        self.embeddings = OpenAIEmbeddings(openai_api_key=self.openai_api_key)
    
    async def create_embeddings(self, text: str) -> List[float]:
        """Create embeddings for text using OpenAI"""
        try:
            # Use OpenAI embeddings
            embedding = await self.embeddings.aembed_query(text)
            return embedding
        except Exception as e:
            print(f"Error creating embeddings: {str(e)}")
            # Fallback to a simple embedding (not recommended for production)
            return self._fallback_embedding(text)
    
    def _fallback_embedding(self, text: str) -> List[float]:
        """Fallback embedding method (simple hash-based)"""
        import hashlib
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        # Convert to float list
        embedding = [float(b) / 255.0 for b in hash_bytes]
        # Pad or truncate to 1536 dimensions (OpenAI embedding size)
        if len(embedding) < 1536:
            embedding.extend([0.0] * (1536 - len(embedding)))
        else:
            embedding = embedding[:1536]
        return embedding
    
    async def store_embeddings(
        self,
        content: str,
        embedding: List[float],
        metadata: Dict[str, Any],
        user_id: str
    ) -> bool:
        """Store embeddings in Supabase"""
        try:
            # Prepare data for insertion
            data = {
                'content': content,
                'embedding': embedding,
                'metadata': metadata,
                'user_id': user_id,
                'created_at': 'now()'
            }
            
            # Insert into Supabase
            result = self.supabase.table('codex_code_chunks').insert(data).execute()
            
            if result.data:
                return True
            else:
                print(f"Failed to store embedding: {result}")
                return False
                
        except Exception as e:
            print(f"Error storing embeddings: {str(e)}")
            return False
    
    async def retrieve_similar_chunks(
        self,
        query_embedding: List[float],
        user_id: str,
        limit: int = 5,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Retrieve similar chunks using vector similarity search"""
        try:
            # Use Supabase's vector similarity search
            # Note: This requires the pgvector extension and proper setup
            result = self.supabase.rpc(
                'match_code_chunks',
                {
                    'query_embedding': query_embedding,
                    'user_id_param': user_id,
                    'match_threshold': similarity_threshold,
                    'match_count': limit
                }
            ).execute()
            
            if result.data:
                return result.data
            else:
                # Fallback to simple text search if vector search fails
                return await self._fallback_search(query_embedding, user_id, limit)
                
        except Exception as e:
            print(f"Error retrieving similar chunks: {str(e)}")
            # Fallback to simple text search
            return await self._fallback_search(query_embedding, user_id, limit)
    
    async def _fallback_search(
        self,
        query_embedding: List[float],
        user_id: str,
        limit: int
    ) -> List[Dict[str, Any]]:
        """Fallback search method using simple text matching"""
        try:
            # Get all chunks for the user
            result = self.supabase.table('codex_code_chunks').select('*').eq('user_id', user_id).limit(limit * 2).execute()
            
            if not result.data:
                return []
            
            # Simple similarity calculation (cosine similarity)
            chunks_with_similarity = []
            for chunk in result.data:
                if chunk.get('embedding'):
                    similarity = self._cosine_similarity(query_embedding, chunk['embedding'])
                    chunk['similarity_score'] = similarity
                    chunks_with_similarity.append(chunk)
            
            # Sort by similarity and return top results
            chunks_with_similarity.sort(key=lambda x: x['similarity_score'], reverse=True)
            return chunks_with_similarity[:limit]
            
        except Exception as e:
            print(f"Error in fallback search: {str(e)}")
            return []
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
        except Exception as e:
            print(f"Error calculating cosine similarity: {str(e)}")
            return 0.0
    
    async def delete_user_embeddings(self, user_id: str) -> bool:
        """Delete all embeddings for a user"""
        try:
            result = self.supabase.table('codex_code_chunks').delete().eq('user_id', user_id).execute()
            return True
        except Exception as e:
            print(f"Error deleting user embeddings: {str(e)}")
            return False
    
    async def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a user's embeddings"""
        try:
            # Get total count
            count_result = self.supabase.table('codex_code_chunks').select('id', count='exact').eq('user_id', user_id).execute()
            total_chunks = count_result.count if count_result.count else 0
            
            # Get unique files
            files_result = self.supabase.table('codex_code_chunks').select('metadata').eq('user_id', user_id).execute()
            unique_files = set()
            for chunk in files_result.data:
                if chunk.get('metadata', {}).get('file_path'):
                    unique_files.add(chunk['metadata']['file_path'])
            
            return {
                'total_chunks': total_chunks,
                'unique_files': len(unique_files),
                'files': list(unique_files)
            }
        except Exception as e:
            print(f"Error getting user stats: {str(e)}")
            return {
                'total_chunks': 0,
                'unique_files': 0,
                'files': []
            }

# Global instance
embeddings_client = SupabaseEmbeddings()

# Convenience functions
async def create_embeddings(text: str) -> List[float]:
    """Create embeddings for text"""
    return await embeddings_client.create_embeddings(text)

async def store_embeddings(
    content: str,
    embedding: List[float],
    metadata: Dict[str, Any],
    user_id: str
) -> bool:
    """Store embeddings in database"""
    return await embeddings_client.store_embeddings(content, embedding, metadata, user_id)

async def retrieve_similar_chunks(
    query_embedding: List[float],
    user_id: str,
    limit: int = 5
) -> List[Dict[str, Any]]:
    """Retrieve similar chunks"""
    return await embeddings_client.retrieve_similar_chunks(query_embedding, user_id, limit)

async def delete_user_embeddings(user_id: str) -> bool:
    """Delete all embeddings for a user"""
    return await embeddings_client.delete_user_embeddings(user_id)

async def get_user_stats(user_id: str) -> Dict[str, Any]:
    """Get user statistics"""
    return await embeddings_client.get_user_stats(user_id)
