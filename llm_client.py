"""
LLM Client for Knowledge Duel Agent
Handles OpenRouter API calls and provides local model fallback stub
"""
import os
import requests
from typing import Dict, Optional, Any
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """
    Client for interfacing with language models via OpenRouter API
    
    Args:
        api_key: OpenRouter API key
        model: Model identifier (default: deepseek/deepseek-chat-v3.1:free)
        base_url: OpenRouter API base URL
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        model: str = "deepseek/deepseek-chat-v3.1:free",
        base_url: str = "https://openrouter.ai/api/v1"
    ):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.model = model
        self.base_url = base_url
        
        if not self.api_key:
            raise ValueError(
                "OpenRouter API key required. Set OPENROUTER_API_KEY "
                "environment variable or pass api_key parameter."
            )
    
    def generate_completion(
        self,
        prompt: str,
        max_tokens: int = 1500,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """
        Generate completion using OpenRouter API
        
        Args:
            prompt: Input prompt for the model
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0.0-1.0)
            **kwargs: Additional parameters for the API
            
        Returns:
            Generated text response
            
        Raises:
            Exception: If API call fails
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/debagent",
            "X-Title": "Knowledge Duel Agent"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
            **kwargs
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"].strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"OpenRouter API request failed: {e}")
        except KeyError as e:
            raise Exception(f"Unexpected API response format: {e}")
    
    def test_connection(self) -> bool:
        """
        Test API connection with a simple prompt
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self.generate_completion(
                "Say 'Hello' in one word.",
                max_tokens=10,
                temperature=0.1
            )
            return bool(response.strip())
        except Exception:
            return False


class LocalModelClient:
    """
    Stub for local model integration (future implementation)
    This would integrate with llama.cpp or similar for offline inference
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model_path = model_path or os.getenv("LOCAL_MODEL_PATH")
        self._is_loaded = False
    
    def generate_completion(
        self,
        prompt: str,
        max_tokens: int = 1500,
        temperature: float = 0.7,
        **kwargs: Any
    ) -> str:
        """
        Stub for local model completion
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Placeholder response
        """
        # TODO: Implement llama.cpp integration for local inference
        # This is a stub for future 6GB GPU fallback functionality
        return (
            "Local model not implemented yet. "
            "Please use OpenRouter API or implement llama.cpp integration."
        )
    
    def test_connection(self) -> bool:
        """Test local model availability"""
        return False  # Not implemented yet


def get_llm_client(use_local: bool = False) -> LLMClient:
    """
    Factory function to get appropriate LLM client
    
    Args:
        use_local: Whether to use local model (not implemented yet)
        
    Returns:
        Configured LLM client instance
        
    Raises:
        ValueError: If no valid client configuration found
    """
    if use_local:
        return LocalModelClient()
    
    try:
        return LLMClient()
    except ValueError as e:
        raise ValueError(
            f"Failed to initialize LLM client: {e}. "
            "Check your .env file or API key configuration."
        )


if __name__ == "__main__":
    # Test the client
    try:
        client = get_llm_client()
        print("Testing OpenRouter connection...")
        
        if client.test_connection():
            print("✓ Connection successful!")
            
            # Test with a simple debate prompt
            test_response = client.generate_completion(
                "In one sentence, explain what makes a good debate.",
                max_tokens=50
            )
            print(f"Test response: {test_response}")
        else:
            print("✗ Connection failed!")
            
    except Exception as e:
        print(f"Error: {e}")
