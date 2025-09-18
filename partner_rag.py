"""
Partner RAG System - Adapted from WhatsApp RAG for couples app
"""

import os
from typing import List, Optional
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
import streamlit as st


class PartnerRAG:
    """RAG system for partner conversation context"""
    
    def __init__(self, partner_name: str = "Partner"):
        self.partner_name = partner_name
        self.vectorstore = None
        self.retriever = None
        self.rag_chain = None
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo-0125", 
            temperature=0.7,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
    def load_chats(self, chat_directory: str = "./chats"):
        """Load WhatsApp chat files from directory"""
        try:
            import glob
            import os
            from langchain_community.document_loaders import TextLoader
            
            # Manually load files to avoid DirectoryLoader issues
            chat_files = glob.glob(os.path.join(chat_directory, "*.txt"))
            docs = []
            
            for file_path in chat_files:
                try:
                    loader = TextLoader(file_path, encoding='utf-8')
                    file_docs = loader.load()
                    docs.extend(file_docs)
                    st.success(f"✅ Loaded: {os.path.basename(file_path)}")
                except Exception as e:
                    st.warning(f"⚠️ Could not load {os.path.basename(file_path)}: {str(e)}")
                    continue
            
            if not docs:
                st.error(f"No valid chat files found in {chat_directory}")
                return False
                
            # Filter out empty documents
            docs = [doc for doc in docs if doc.page_content.strip()]
            
            if not docs:
                st.error("All chat files appear to be empty or invalid")
                return False
                
            # Split documents into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, 
                chunk_overlap=200
            )
            splits = text_splitter.split_documents(docs)
            
            # Create vector store
            self.vectorstore = Chroma.from_documents(
                documents=splits, 
                embedding=OpenAIEmbeddings(api_key=os.getenv("OPENAI_API_KEY"))
            )
            
            # Set up retriever
            self.retriever = self.vectorstore.as_retriever(
                search_type="similarity", 
                search_kwargs={"k": 6}
            )
            
            self._setup_rag_chain()
            return True
            
        except Exception as e:
            st.error(f"Error loading chats: {str(e)}")
            return False
    
    def _setup_rag_chain(self):
        """Set up the RAG chain for generating partner responses"""
        template = f"""You are {self.partner_name}, responding in a loving, intimate conversation with your long-distance partner.

Use the following chat history context to understand your relationship dynamics, communication style, and shared memories:

{{context}}

Current message from your partner: {{message}}

Instructions:
- Respond as {self.partner_name} would, using the same tone, expressions, and communication style from the chat history
- Reference shared memories, inside jokes, or ongoing conversations when relevant
- Be loving, supportive, and maintain the intimate connection despite the distance
- Keep responses natural and conversational (1-3 sentences)
- Include emojis if that matches your typical communication style
- If the context doesn't provide enough information, respond warmly but ask for clarification

Response:"""

        custom_rag_prompt = PromptTemplate.from_template(template)
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        self.rag_chain = (
            {"context": self.retriever | format_docs, "message": RunnablePassthrough()}
            | custom_rag_prompt
            | self.llm
            | StrOutputParser()
        )
    
    def get_response(self, message: str) -> str:
        """Generate partner response using RAG"""
        if not self.rag_chain:
            return "Please load chat history first to enable contextual responses."
        
        try:
            response = self.rag_chain.invoke(message)
            return response
        except Exception as e:
            st.error(f"Error generating response: {str(e)}")
            return f"Sorry, I'm having trouble responding right now. Can you try again?"
    
    def get_relevant_context(self, message: str, k: int = 3) -> List[str]:
        """Get relevant chat context for a message"""
        if not self.retriever:
            return []
        
        try:
            docs = self.retriever.get_relevant_documents(message)
            return [doc.page_content for doc in docs[:k]]
        except Exception as e:
            st.error(f"Error retrieving context: {str(e)}")
            return []


# Utility functions for the Streamlit app
def initialize_rag_system(partner_name: str) -> PartnerRAG:
    """Initialize the RAG system with partner name"""
    if 'rag_system' not in st.session_state:
        st.session_state.rag_system = PartnerRAG(partner_name)
    return st.session_state.rag_system


def load_chat_history(rag_system: PartnerRAG, chat_directory: str) -> bool:
    """Load chat history into the RAG system"""
    return rag_system.load_chats(chat_directory)
