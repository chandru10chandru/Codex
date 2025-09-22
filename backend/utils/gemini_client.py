import os
from typing import List, Dict, Any
import google.generativeai as genai
import ast
import re
from dotenv import load_dotenv # Added load_dotenv

load_dotenv() # Load environment variables

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_AI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')   

async def extract_code_elements(content: str) -> List[Dict[str, Any]]:
    """Extract functions, classes, and docstrings from code"""
    try:
        # Parse code into AST
        tree = ast.parse(content)
        elements = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                elements.append({
                    "type": "function",
                    "name": node.name,
                    "docstring": ast.get_docstring(node),
                    "lineno": node.lineno
                })
            elif isinstance(node, ast.ClassDef):
                elements.append({
                    "type": "class",
                    "name": node.name,
                    "docstring": ast.get_docstring(node),
                    "lineno": node.lineno
                })
        
        return elements
    except:
        # If parsing fails, try regex-based extraction
        elements = []
        
        # Find functions
        func_pattern = r"(async\s+)?def\s+(\w+)\s*\("
        for match in re.finditer(func_pattern, content):
            elements.append({
                "type": "function",
                "name": match.group(2),
                "lineno": content[:match.start()].count('\n') + 1
            })
        
        # Find classes
        class_pattern = r"class\s+(\w+)\s*[:\(]"
        for match in re.finditer(class_pattern, content):
            elements.append({
                "type": "class",
                "name": match.group(1),
                "lineno": content[:match.start()].count('\n') + 1
            })
        
        return elements

async def generate_answer(query: str, context: str) -> str:
    """Generate an answer using Gemini API"""
    system_prompt = """You are an expert code assistant. Using the provided code context, 
    answer the user's question accurately and concisely. Include relevant code snippets 
    and explain your reasoning. If you can't find enough context to answer, say so."""
    
    prompt = f"{system_prompt}\n\nContext:\n{context}\n\nQuestion: {query}\n\nAnswer:"
    
    try:
        response = model.generate_content(prompt)
        return response.text if response else "Sorry, I couldn't generate an answer."
    except Exception as e:
        return f"Error generating answer: {str(e)}"
