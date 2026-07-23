import os
import re

class RepositoryContextManager:
    """
    Manages semantic and keyword retrieval of context from the Obsidian Vault.
    This ensures that the LLM only receives relevant markdown files and code snippets,
    reducing token usage dramatically.
    """
    
    def __init__(self, vault_dir: str):
        self.vault_dir = vault_dir
        
    def _read_markdown_file(self, filename: str) -> str:
        filepath = os.path.join(self.vault_dir, filename)
        if not os.path.exists(filepath):
            return ""
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()

    def keyword_search(self, keyword: str) -> dict:
        """
        Searches the vault for files containing the keyword.
        """
        results = {}
        for dirpath, _, filenames in os.walk(self.vault_dir):
            for filename in filenames:
                if filename.endswith('.md'):
                    filepath = os.path.join(dirpath, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if keyword.lower() in content.lower():
                            # Rel path for key
                            rel_path = os.path.relpath(filepath, self.vault_dir)
                            results[rel_path] = content
        return results
        
    def module_lookup(self, module_name: str) -> str:
        """
        Looks up the documentation for a specific module or file.
        """
        # Convert module_name to potential filename
        filename = f"{module_name}.md"
        return self._read_markdown_file(filename)

    def function_lookup(self, function_name: str) -> dict:
        """
        Looks up documentation for files that mention a specific function.
        """
        # A simple implementation is to do a keyword search for the function name
        return self.keyword_search(function_name)
        
    def class_lookup(self, class_name: str) -> dict:
        """
        Looks up documentation for files that mention a specific class.
        """
        return self.keyword_search(class_name)

    def get_context_for_query(self, query: str) -> str:
        """
        Intelligent router that determines the best context based on a user query.
        """
        # Simple extraction of possible keywords (in a real system, use an LLM or NLP here)
        words = query.split()
        relevant_content = {}
        for word in words:
            if len(word) > 4:  # Ignore small words
                results = self.keyword_search(word)
                relevant_content.update(results)
                
        # Limit context to avoid blowing up token limits
        context = "### Relevant Repository Context ###\n"
        count = 0
        for path, content in relevant_content.items():
            if count > 5:  # max 5 files
                break
            context += f"\n--- {path} ---\n{content}\n"
            count += 1
            
        return context
