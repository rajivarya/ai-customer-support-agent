"""
Knowledge base retrieval using keyword matching and optional embeddings.
"""
from typing import List, Dict, Tuple
import json
from pathlib import Path

class KnowledgeRetriever:
    """Retrieves relevant articles from knowledge base"""
    
    def __init__(self, kb_path: str = "config/knowledge_base.json", use_embeddings: bool = False):
        """
        Initialize knowledge base.
        
        Args:
            kb_path: Path to knowledge base JSON file
            use_embeddings: Whether to use semantic search (requires sentence-transformers)
        """
        self.kb_path = Path(kb_path)
        self.use_embeddings = use_embeddings
        self.articles = self._load_knowledge_base()
        
        if use_embeddings:
            try:
                from sentence_transformers import SentenceTransformer
                import numpy as np
                
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
                self.article_embeddings = self._compute_embeddings()
                print("Initialized semantic search with sentence-transformers")
            except ImportError:
                print("sentence-transformers not available, falling back to keyword search")
                self.use_embeddings = False
                self.model = None
                self.article_embeddings = None
    
    def _load_knowledge_base(self) -> List[Dict]:
        """Load knowledge base from JSON file"""
        try:
            with open(self.kb_path, 'r') as f:
                data = json.load(f)
            return data['articles']
        except FileNotFoundError:
            raise FileNotFoundError(f"Knowledge base not found at {self.kb_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in knowledge base: {e}")
    
    def _compute_embeddings(self):
        """Compute embeddings for all articles"""
        if not self.use_embeddings or not self.model:
            return None
        
        # Combine title, content, and keywords for embedding
        article_texts = []
        for article in self.articles:
            text = f"{article['title']} {article['content']} {' '.join(article['keywords'])}"
            article_texts.append(text)
        
        return self.model.encode(article_texts)
    
    def retrieve(self, email_text: str, topic: str, top_k: int = 3) -> Tuple[List[str], float]:
        """
        Retrieve most relevant knowledge base articles.
        
        Strategy:
        1. Filter by topic (exact match)
        2. If use_embeddings: semantic similarity ranking
        3. Else: keyword matching and scoring
        4. Return top_k most relevant articles
        
        Args:
            email_text: Customer email text
            topic: Classified topic
            top_k: Number of articles to return
            
        Returns:
            Tuple of (List of article contents, relevance score)
        """
        # Step 1: Filter articles by topic
        topic_articles = [article for article in self.articles if article['topic'] == topic]
        
        if not topic_articles:
            # No articles for this topic, return empty
            return [], 0.0
        
        # Step 2: Score and rank articles
        if self.use_embeddings and self.article_embeddings is not None:
            scored_articles = self._semantic_search(email_text, topic_articles)
        else:
            scored_articles = self._keyword_search(email_text, topic_articles)
        
        # Step 3: Sort by score and return top_k
        scored_articles.sort(key=lambda x: x[1], reverse=True)
        top_articles = scored_articles[:top_k]
        
        # Step 4: Extract content and calculate average relevance
        article_contents = [article[0]['content'] for article in top_articles]
        avg_relevance = sum(score for _, score in top_articles) / len(top_articles) if top_articles else 0.0
        
        return article_contents, avg_relevance
    
    def _semantic_search(self, email_text: str, topic_articles: List[Dict]) -> List[Tuple[Dict, float]]:
        """Semantic similarity search using embeddings"""
        import numpy as np
        
        # Get indices of topic articles in the original articles list
        topic_indices = []
        for i, article in enumerate(self.articles):
            if article in topic_articles:
                topic_indices.append(i)
        
        # Encode the email text
        email_embedding = self.model.encode([email_text])
        
        # Calculate similarities
        similarities = []
        for idx in topic_indices:
            article_embedding = self.article_embeddings[idx]
            similarity = np.dot(email_embedding, article_embedding) / (
                np.linalg.norm(email_embedding) * np.linalg.norm(article_embedding)
            )
            similarities.append((topic_articles[len(similarities)], float(similarity[0])))
        
        return similarities
    
    def _keyword_search(self, email_text: str, topic_articles: List[Dict]) -> List[Tuple[Dict, float]]:
        """Keyword-based search and scoring"""
        email_lower = email_text.lower()
        scored_articles = []
        
        for article in topic_articles:
            score = self._keyword_score(email_lower, article)
            scored_articles.append((article, score))
        
        return scored_articles
    
    def _keyword_score(self, email_text: str, article: Dict) -> float:
        """Calculate keyword-based relevance score"""
        # Combine all searchable text from article
        article_text = f"{article['title']} {article['content']} {' '.join(article['keywords'])}"
        article_lower = article_text.lower()
        
        # Extract keywords from email (simple approach: words that appear in article)
        email_words = set(email_text.split())
        article_words = set(article_lower.split())
        
        # Calculate overlap
        matching_words = email_words.intersection(article_words)
        
        # Score based on word overlap and keyword importance
        base_score = len(matching_words) / max(len(email_words), 1)
        
        # Boost score for exact keyword matches
        keyword_boost = 0
        for keyword in article['keywords']:
            if keyword.lower() in email_text:
                keyword_boost += 0.2
        
        # Boost for title matches (titles are important)
        title_boost = 0
        title_words = set(article['title'].lower().split())
        title_matches = email_words.intersection(title_words)
        if title_matches:
            title_boost = len(title_matches) * 0.1
        
        # Combine scores with normalization
        total_score = min(base_score + keyword_boost + title_boost, 1.0)
        
        return total_score