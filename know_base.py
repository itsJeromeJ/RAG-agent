from agno.vectordb.pgvector import PgVector, SearchType
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.pdf_reader import PDFReader
from agno.knowledge.embedder.google import GeminiEmbedder
from agno.knowledge.chunking.fixed import FixedSizeChunking
from agno.db.postgres import PostgresDb
from os import getenv

google_api_key = getenv("GOOGLE_API_KEY")
db_url = getenv("DATABASE_URL")

EMBEDDER = GeminiEmbedder(api_key=google_api_key)

def KnowledgeBaseAgent(username: str, docsUrl: list):
    try:
        
        vector_engine = PgVector(
            table_name=username,
            db_url=db_url,
            search_type=SearchType.hybrid,
            embedder=EMBEDDER
        )
        
        reader = PDFReader(chunking_strategy=FixedSizeChunking())
        
        contents_db = PostgresDb(
                db_url=db_url,
                knowledge_table="knowledge_contents"
            )

        knowledge = Knowledge(
            vector_db=vector_engine,
            contents_db=contents_db  
        )

        for pdf_url in docsUrl:
            knowledge.add_content(
                url=pdf_url,
                reader=reader, 
                skip_if_exists=True,
                metadata={"user_id": username}
            )
        
        return {"message": "Upload successful"}
        
    except Exception as e:
        return {"message": f"Upload failed: {str(e)}"}


def get_user_kb(username: str):
    try:
        vector_engine = PgVector(
            table_name=username,
            db_url=db_url,
            search_type=SearchType.hybrid,
            embedder=EMBEDDER
        )

        contents_db = PostgresDb(
            db_url=db_url,
            knowledge_table="knowledge_contents"
        )

        knowledge = Knowledge(
            vector_db=vector_engine,
            contents_db=contents_db
        )

        return knowledge

    except Exception as e:
        print(f"KB load error for user {username}: {str(e)}")
        return None
