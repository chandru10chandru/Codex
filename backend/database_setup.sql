-- Database setup script for Codex
-- Run this in your Supabase SQL editor

-- Enable the pgvector extension for vector similarity search
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the codex_code_chunks table
CREATE TABLE IF NOT EXISTS codex_code_chunks (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    embedding VECTOR(1536), -- OpenAI embedding dimension
    metadata JSONB,
    user_id TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_codex_code_chunks_user_id ON codex_code_chunks(user_id);
CREATE INDEX IF NOT EXISTS idx_codex_code_chunks_created_at ON codex_code_chunks(created_at);
CREATE INDEX IF NOT EXISTS idx_codex_code_chunks_metadata ON codex_code_chunks USING GIN(metadata);

-- Create vector similarity search function
CREATE OR REPLACE FUNCTION match_code_chunks(
    query_embedding VECTOR(1536),
    user_id TEXT,
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 5
)
RETURNS TABLE (
    id INT,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        codex_code_chunks.id,
        codex_code_chunks.content,
        codex_code_chunks.metadata,
        1 - (codex_code_chunks.embedding <=> query_embedding) AS similarity
    FROM codex_code_chunks
    WHERE codex_code_chunks.user_id = match_code_chunks.user_id
    AND 1 - (codex_code_chunks.embedding <=> query_embedding) > match_threshold
    ORDER BY codex_code_chunks.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- Create a function to get user statistics
CREATE OR REPLACE FUNCTION get_user_stats(user_id_param TEXT)
RETURNS TABLE (
    total_chunks BIGINT,
    unique_files BIGINT,
    files TEXT[]
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*) as total_chunks,
        COUNT(DISTINCT (metadata->>'file_path')) as unique_files,
        ARRAY_AGG(DISTINCT (metadata->>'file_path')) as files
    FROM codex_code_chunks
    WHERE user_id = user_id_param;
END;
$$;

-- Create a function to delete user data
CREATE OR REPLACE FUNCTION delete_user_data(user_id_param TEXT)
RETURNS BOOLEAN
LANGUAGE plpgsql
AS $$
BEGIN
    DELETE FROM codex_code_chunks WHERE user_id = user_id_param;
    RETURN TRUE;
END;
$$;

-- Create a function to search by file path
CREATE OR REPLACE FUNCTION search_by_file(
    query_embedding VECTOR(1536),
    user_id_param TEXT,
    file_path_param TEXT,
    match_threshold FLOAT DEFAULT 0.7,
    match_count INT DEFAULT 5
)
RETURNS TABLE (
    id INT,
    content TEXT,
    metadata JSONB,
    similarity FLOAT
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        codex_code_chunks.id,
        codex_code_chunks.content,
        codex_code_chunks.metadata,
        1 - (codex_code_chunks.embedding <=> query_embedding) AS similarity
    FROM codex_code_chunks
    WHERE codex_code_chunks.user_id = user_id_param
    AND codex_code_chunks.metadata->>'file_path' = file_path_param
    AND 1 - (codex_code_chunks.embedding <=> query_embedding) > match_threshold
    ORDER BY codex_code_chunks.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- Create a function to get chunks by file
CREATE OR REPLACE FUNCTION get_chunks_by_file(
    user_id_param TEXT,
    file_path_param TEXT
)
RETURNS TABLE (
    id INT,
    content TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        codex_code_chunks.id,
        codex_code_chunks.content,
        codex_code_chunks.metadata,
        codex_code_chunks.created_at
    FROM codex_code_chunks
    WHERE codex_code_chunks.user_id = user_id_param
    AND codex_code_chunks.metadata->>'file_path' = file_path_param
    ORDER BY codex_code_chunks.created_at;
END;
$$;

-- Create a function to get recent chunks
CREATE OR REPLACE FUNCTION get_recent_chunks(
    user_id_param TEXT,
    limit_count INT DEFAULT 10
)
RETURNS TABLE (
    id INT,
    content TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        codex_code_chunks.id,
        codex_code_chunks.content,
        codex_code_chunks.metadata,
        codex_code_chunks.created_at
    FROM codex_code_chunks
    WHERE codex_code_chunks.user_id = user_id_param
    ORDER BY codex_code_chunks.created_at DESC
    LIMIT limit_count;
END;
$$;

-- Grant necessary permissions (adjust as needed for your setup)
-- GRANT USAGE ON SCHEMA public TO your_app_user;
-- GRANT ALL PRIVILEGES ON TABLE codex_code_chunks TO your_app_user;
-- GRANT USAGE, SELECT ON SEQUENCE codex_code_chunks_id_seq TO your_app_user;
-- GRANT EXECUTE ON FUNCTION match_code_chunks TO your_app_user;
-- GRANT EXECUTE ON FUNCTION get_user_stats TO your_app_user;
-- GRANT EXECUTE ON FUNCTION delete_user_data TO your_app_user;
-- GRANT EXECUTE ON FUNCTION search_by_file TO your_app_user;
-- GRANT EXECUTE ON FUNCTION get_chunks_by_file TO your_app_user;
-- GRANT EXECUTE ON FUNCTION get_recent_chunks TO your_app_user;
