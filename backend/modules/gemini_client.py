"""
Gemini Client module for Codex
Handles communication with Google's Gemini API
"""

import os
import asyncio
import time
from typing import Dict, Any, Optional, List
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class GeminiClient:
    """Client for interacting with Google's Gemini API"""
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Initialize the model
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum seconds between requests
    
    async def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            await asyncio.sleep(self.min_request_interval - time_since_last)
        
        self.last_request_time = time.time()
    
    async def generate_answer_with_context(
        self,
        query: str,
        context: str,
        include_citations: bool = True
    ) -> str:
        """Generate an answer using Gemini with provided context"""
        
        await self._rate_limit()
        
        # Build the prompt
        prompt = self._build_prompt(query, context, include_citations)
        
        try:
            # Generate response
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "I apologize, but I couldn't generate a response. Please try rephrasing your question."
        
        except Exception as e:
            print(f"Error generating answer with Gemini: {str(e)}")
            return f"I encountered an error while processing your request: {str(e)}"
    
    async def generate_code_summary(self, code_content: str) -> str:
        """Generate a summary of code content"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please analyze the following code and provide a concise summary:
        
        Code:
        {code_content}
        
        Please provide:
        1. A brief description of what the code does
        2. Key functions or classes
        3. Main purpose or functionality
        4. Any notable patterns or techniques used
        
        Keep the summary concise but informative.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "Unable to generate code summary."
        
        except Exception as e:
            print(f"Error generating code summary: {str(e)}")
            return f"Error generating summary: {str(e)}"
    
    async def explain_code_section(
        self,
        code: str,
        file_path: str,
        line_numbers: str
    ) -> str:
        """Explain a specific code section"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please explain the following code section from {file_path} (lines {line_numbers}):
        
        Code:
        {code}
        
        Please provide:
        1. What this code does
        2. How it works
        3. Key concepts or patterns used
        4. Any potential issues or improvements
        
        Make the explanation clear and educational.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "Unable to explain this code section."
        
        except Exception as e:
            print(f"Error explaining code section: {str(e)}")
            return f"Error explaining code: {str(e)}"
    
    async def suggest_improvements(self, code: str, file_path: str) -> str:
        """Suggest improvements for code"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please review the following code from {file_path} and suggest improvements:
        
        Code:
        {code}
        
        Please provide:
        1. Code quality issues
        2. Performance improvements
        3. Best practices recommendations
        4. Security considerations
        5. Maintainability suggestions
        
        Be constructive and specific in your recommendations.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "Unable to suggest improvements."
        
        except Exception as e:
            print(f"Error suggesting improvements: {str(e)}")
            return f"Error suggesting improvements: {str(e)}"
    
    async def find_bugs(self, code: str, file_path: str) -> str:
        """Find potential bugs in code"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please analyze the following code from {file_path} for potential bugs:
        
        Code:
        {code}
        
        Please look for:
        1. Logic errors
        2. Runtime exceptions
        3. Edge cases not handled
        4. Type mismatches
        5. Resource leaks
        6. Security vulnerabilities
        
        Provide specific examples and explanations for any issues found.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "No obvious bugs found in the code."
        
        except Exception as e:
            print(f"Error finding bugs: {str(e)}")
            return f"Error analyzing code for bugs: {str(e)}"
    
    def _build_prompt(self, query: str, context: str, include_citations: bool) -> str:
        """Build the prompt for Gemini"""
        
        base_prompt = f"""
        You are Codex, an AI assistant specialized in analyzing and explaining code. 
        You have access to a codebase and can answer questions about it.
        
        User Query: {query}
        
        Relevant Code Context:
        {context}
        
        Please provide a comprehensive answer based on the code context provided. 
        """
        
        if include_citations:
            base_prompt += """
        
        Important: When referencing code, please include the file path and line numbers 
        from the context provided. Format citations as [File: filename.py, Lines: X-Y].
        """
        
        base_prompt += """
        
        Guidelines:
        - Be accurate and specific
        - Reference the actual code when possible
        - Explain complex concepts clearly
        - If you're unsure about something, say so
        - Focus on the code provided in the context
        """
        
        return base_prompt
    
    async def generate_documentation(self, code: str, file_path: str) -> str:
        """Generate documentation for code"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please generate comprehensive documentation for the following code from {file_path}:
        
        Code:
        {code}
        
        Please provide:
        1. Overview of the code's purpose
        2. Function/class descriptions
        3. Parameter explanations
        4. Return value descriptions
        5. Usage examples
        6. Dependencies or requirements
        
        Format the documentation in a clear, professional manner.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "Unable to generate documentation."
        
        except Exception as e:
            print(f"Error generating documentation: {str(e)}")
            return f"Error generating documentation: {str(e)}"
    
    async def compare_code(self, code1: str, code2: str, file1: str, file2: str) -> str:
        """Compare two code sections"""
        
        await self._rate_limit()
        
        prompt = f"""
        Please compare the following two code sections:
        
        Code 1 ({file1}):
        {code1}
        
        Code 2 ({file2}):
        {code2}
        
        Please provide:
        1. Similarities between the code
        2. Key differences
        3. Which approach might be better and why
        4. Potential issues in either version
        5. Recommendations for improvement
        
        Be objective and constructive in your analysis.
        """
        
        try:
            response = await asyncio.to_thread(
                self.model.generate_content,
                prompt
            )
            
            if response.text:
                return response.text.strip()
            else:
                return "Unable to compare the code sections."
        
        except Exception as e:
            print(f"Error comparing code: {str(e)}")
            return f"Error comparing code: {str(e)}"

# Global instance
gemini_client = GeminiClient()

# Convenience functions
async def generate_answer_with_context(
    query: str,
    context: str,
    include_citations: bool = True
) -> str:
    """Generate answer with context"""
    return await gemini_client.generate_answer_with_context(query, context, include_citations)

async def generate_code_summary(code_content: str) -> str:
    """Generate code summary"""
    return await gemini_client.generate_code_summary(code_content)

async def explain_code_section(code: str, file_path: str, line_numbers: str) -> str:
    """Explain code section"""
    return await gemini_client.explain_code_section(code, file_path, line_numbers)

async def suggest_improvements(code: str, file_path: str) -> str:
    """Suggest code improvements"""
    return await gemini_client.suggest_improvements(code, file_path)

async def find_bugs(code: str, file_path: str) -> str:
    """Find bugs in code"""
    return await gemini_client.find_bugs(code, file_path)

async def generate_documentation(code: str, file_path: str) -> str:
    """Generate documentation"""
    return await gemini_client.generate_documentation(code, file_path)

async def compare_code(code1: str, code2: str, file1: str, file2: str) -> str:
    """Compare two code sections"""
    return await gemini_client.compare_code(code1, code2, file1, file2)
