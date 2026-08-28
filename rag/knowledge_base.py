from database.models import KnowledgeArticle
from rag.vector_store import VectorStore
from app import create_app

def initialize_knowledge_base():
    """Reads articles from DB and indexes them in ChromaDB if not already indexed."""
    app = create_app()
    with app.app_context():
        articles = KnowledgeArticle.query.all()
        
        vs = VectorStore.get_instance()
        
        # Check if DB has documents by a dummy query or count
        # In a real app we'd track what's indexed, here we just do a simple check
        existing = vs.similarity_search("test", k=1)
        if len(existing) > 0 and len(articles) > 0:
            print("Vector store appears to be populated already.")
            # return
            
        print("Indexing knowledge articles into Vector Store...")
        
        texts = []
        metadatas = []
        
        for article in articles:
            # We index a combination of title and content
            text = f"Title: {article.title}\nCategory: {article.category}\nContent: {article.content}"
            texts.append(text)
            
            metadata = {
                "id": article.id,
                "title": article.title,
                "category": article.category,
                "source": article.source
            }
            metadatas.append(metadata)
            
        if texts:
            # Simple clear and replace for demo
            vs.db.delete_collection()
            # Recreate with same config
            vs.__init__()
            vs.add_texts(texts=texts, metadatas=metadatas)
            print(f"Indexed {len(texts)} articles.")
        else:
            print("No articles found to index.")

def retrieve_knowledge(query, k=2):
    vs = VectorStore.get_instance()
    results = vs.similarity_search(query, k=k)
    return results

if __name__ == "__main__":
    initialize_knowledge_base()
