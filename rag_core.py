"""
RAG System Core Module
=====================

This module implements the core RAG (Retrieval-Augmented Generation) system
using LlamaIndex, ChromaDB for vector storage, and Ollama for LLM inference.

Key Components:
- Document ingestion with hash-based deduplication
- Vector embeddings using mxbai-embed-large
- LLM inference using Llama 3 8B
- Persistent storage with ChromaDB

Author: RAG API Project
License: MIT
"""

import os
import hashlib
from typing import List, Optional, Dict

from llama_index.core import (
    VectorStoreIndex,
    StorageContext,
    Settings,
    SimpleDirectoryReader,
)
from llama_index.core.schema import Document
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama
import chromadb
from llama_index.vector_stores.chroma import ChromaVectorStore


class RAGSystem:
    """
    RAG (Retrieval-Augmented Generation) System
    
    This class encapsulates the entire RAG pipeline including:
    - Document loading and preprocessing
    - Vector embedding generation
    - Semantic search via vector database
    - LLM-based response generation
    
    Attributes:
        doc_dir (str): Directory containing source documents
        chroma_db_path (str): Path to ChromaDB persistent storage
        collection_name (str): Name of the ChromaDB collection
        client: ChromaDB client instance
        collection: ChromaDB collection for storing embeddings
        vector_store: LlamaIndex vector store wrapper
        index: Vector index for semantic search
        query_engine: Query engine for RAG operations
    """
    
    def __init__(
        self, 
        doc_dir: str = "./docs", 
        chroma_db_path: str = "./chroma_db", 
        collection_name: str = "rag_collection"
    ):
        """
        Initialize the RAG system with specified configuration.
        
        Args:
            doc_dir: Directory path for source documents (.txt, .md files)
            chroma_db_path: Path for ChromaDB persistent storage
            collection_name: Name for the document collection in ChromaDB
            
        Note:
            - Requires Ollama to be running with 'llama3' and 'mxbai-embed-large' models
            - Creates doc_dir if it doesn't exist
            - Uses persistent storage to maintain embeddings across restarts
        """
        self.doc_dir = doc_dir
        self.chroma_db_path = chroma_db_path
        self.collection_name = collection_name
        
        # Configure LlamaIndex global settings
        # Embedding model: mxbai-embed-large (669MB, optimized for retrieval)
        Settings.embed_model = OllamaEmbedding(model_name="mxbai-embed-large")
        # LLM model: Llama 3 8B (4.7GB, balanced performance/memory)
        Settings.llm = Ollama(model="llama3")
        
        # Initialize ChromaDB with persistent storage
        # This ensures embeddings are saved to disk and persist across restarts
        self.client = chromadb.PersistentClient(path=self.chroma_db_path)
        self.collection = self.client.get_or_create_collection(self.collection_name)
        
        # Create LlamaIndex vector store wrapper around ChromaDB
        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
        
        # Initialize vector index from existing embeddings (if any)
        self.index = VectorStoreIndex.from_vector_store(self.vector_store)
        self.query_engine = self.index.as_query_engine()
        
        # Ensure document directory exists
        if not os.path.exists(self.doc_dir):
            os.makedirs(self.doc_dir)

    def _file_hash(self, path: str) -> Optional[str]:
        """
        Calculate MD5 hash of a file for change detection.
        
        This is used to detect if a document has been modified since last ingestion,
        preventing duplicate processing of unchanged files.
        
        Args:
            path: Absolute or relative path to the file
            
        Returns:
            MD5 hash string if file exists, None otherwise
            
        Note:
            MD5 is sufficient for change detection (not cryptographic security)
        """
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()

    def ingest_documents(self) -> Dict[str, str]:
        """
        Scan document directory and ingest new/modified documents.
        
        This method:
        1. Scans doc_dir for .txt and .md files
        2. Calculates hash for each file
        3. Compares against existing hashes in ChromaDB
        4. Ingests only new or modified documents
        5. Updates the vector index
        
        Returns:
            Dictionary with 'status' and 'message' keys indicating result
            
        Supported file types:
            - .txt: Plain text files
            - .md: Markdown files
            
        Note:
            - Uses hash-based deduplication to avoid re-processing unchanged files
            - Automatically refreshes the query engine after ingestion
        """
        # Validate document directory exists
        if not os.path.exists(self.doc_dir):
            return {
                "status": "error", 
                "message": f"Directory {self.doc_dir} not found."
            }
        
        # Manual file discovery (workaround for SimpleDirectoryReader issues)
        # Scan directory for supported file types
        files = []
        for f in os.listdir(self.doc_dir):
            if f.endswith(".txt") or f.endswith(".md"):
                files.append(os.path.join(self.doc_dir, f))
        
        if not files:
            return {
                "status": "success", 
                "message": "No documents found in directory."
            }
        
        # Retrieve existing document hashes from ChromaDB
        # This allows us to skip documents that haven't changed
        existing_hashes = set()
        metadata_list = self.collection.get(include=["metadatas"])["metadatas"]
        for m in metadata_list:
            if isinstance(m, dict) and "file_hash" in m:
                existing_hashes.add(m["file_hash"])
        
        # Identify new or modified documents
        docs_to_embed_paths = []
        for f_path in files:
            f_hash = self._file_hash(f_path)
            if f_hash and f_hash not in existing_hashes:
                docs_to_embed_paths.append(f_path)
        
        # Process new documents if any found
        if docs_to_embed_paths:
            # Load documents using SimpleDirectoryReader
            new_docs = SimpleDirectoryReader(input_files=docs_to_embed_paths).load_data()
            
            # Add file hash to metadata for future deduplication
            for doc in new_docs:
                doc_hash = self._file_hash(doc.metadata.get('file_path'))
                if doc_hash:
                    doc.metadata["file_hash"] = doc_hash
                    # Clean up default metadata keys for consistency
                    if 'file_path' in doc.metadata:
                        del doc.metadata['file_path']
                    if 'file_name' in doc.metadata:
                        del doc.metadata['file_name']
            
            # Generate embeddings and store in ChromaDB
            VectorStoreIndex.from_documents(
                new_docs, 
                storage_context=self.storage_context
            )
            
            # Refresh index and query engine to include new documents
            self.index = VectorStoreIndex.from_vector_store(self.vector_store)
            self.query_engine = self.index.as_query_engine()
            
            return {
                "status": "success", 
                "message": f"Ingested {len(docs_to_embed_paths)} new documents."
            }
        
        return {
            "status": "success", 
            "message": "No new documents to ingest."
        }

    def query(self, query_text: str) -> str:
        """
        Execute a RAG query against the indexed documents.
        
        This method:
        1. Embeds the query using mxbai-embed-large
        2. Performs semantic search in ChromaDB
        3. Retrieves relevant document chunks
        4. Generates response using Llama 3 with retrieved context
        
        Args:
            query_text: Natural language question or query
            
        Returns:
            Generated response string from the LLM
            
        Note:
            - Returns empty string for empty queries
            - Automatically handles context window management
            - Uses LlamaIndex's default retrieval settings (top-k=2)
        """
        if not query_text.strip():
            return ""
        
        # Execute RAG pipeline: retrieve + generate
        response = self.query_engine.query(query_text)
        return str(response)
