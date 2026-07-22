import os
import numpy as np
from typing import List
from google import genai
from google.genai.errors import APIError
from dotenv import load_dotenv

# Load environmental variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

class GeminiEmbedder:
    def __init__(self, model_name: str = "gemini-embedding-2"):
        self.model_name = model_name
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        
        if self.api_key:
            try:
                # Initialize GenAI Client
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"Warning: Failed to initialize Gemini GenAI client: {e}")
        else:
            print("Warning: GEMINI_API_KEY not found in environment. Embedding generation will fall back to dummy vectors.")

    def embed_text(self, text: str) -> List[float]:
        """Generates embedding for a single string."""
        if not text:
            dimension = 3072 if "gemini-embedding-2" in self.model_name else 768
            return [0.0] * dimension

        if self.client:
            try:
                response = self.client.models.embed_content(
                    model=self.model_name,
                    contents=text
                )
                return response.embeddings[0].values
            except Exception as e:
                print(f"Gemini embedding API failed ({e}). Disabling API client and falling back to local vectors.")
                self.client = None
                
        # Fallback to dummy vector if Gemini is unavailable
        return self._generate_dummy_vector(text)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generates embeddings for a batch of strings."""
        if not texts:
            return []

        if self.client:
            try:
                response = self.client.models.embed_content(
                    model=self.model_name,
                    contents=texts
                )
                return [emb.values for emb in response.embeddings]
            except Exception as e:
                print(f"Gemini batch embedding API failed ({e}). Disabling API client and falling back to local vectors.")
                self.client = None

        # Fallback to dummy vectors
        return [self._generate_dummy_vector(t) for t in texts]

    def _generate_dummy_vector(self, text: str) -> List[float]:
        """Generates a deterministic pseudo-embedding vector for offline testing."""
        # Dynamic dimension based on model
        dimension = 3072 if "gemini-embedding-2" in self.model_name else 768
        state = hash(text) % 1000
        np.random.seed(state)
        vector = np.random.normal(0.0, 0.1, dimension).tolist()
        return vector

if __name__ == "__main__":
    embedder = GeminiEmbedder()
    test_vec = embedder.embed_text("Test embedding function")
    print(f"Embedding length: {len(test_vec)}, sample: {test_vec[:5]}")
