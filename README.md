KNOWLY - RAG Application that will take the documents for specific organization and answere the user queries specific to the documents provided.

Project structure: 

.venv - virtual environment - have dependencies isolated for this specific project
data -> 
    1. processed - contains json files processed from the raw files with list of document structure - document structure is a json object with two fields - page content and metadata
    2. raw - raw files storage that will store the files uploaded by the user
    3. sample - sample of files used for develpment and testing

scripts - this has testing scripts for testing different functionalities
    1. ingest_samples.py - script to test ingesting files of different formats 
        what it does? - take files from sample directory and call ingest_file service to ingest the file
    2. verify_db.py - call init_db() and connect with the engine to check if the tables are created.
    3. chunk_document.py - test the chunk_document service
    4. test_chunking.py - test the chunker.chunk function
    5. debug_retrieval.py - debug the retrieval of context as the threshold was too low to get the results
    6. test_context_building.py - tests the context building service
    7. test_generation.py - test overall generating response from llm by providing it the context and query
    8. test_groq.py - test if the model is loading and generating responses
    9. test_retrieval.py - test if the retrieval service is working correctly
src\knowly
    1. api
        1. routes 
            - health.py - gets the session using get_db and executes select 1 query to check if the database is connected
    2. core
        1. config.py - that has the configuration settings - a class is implemented inhering the BaseSettings and an obect of the same is created.
        the properties of the object includes - Appname, groq api key, app env, etc.
    3. db
        1. repositories - it has functions that executes sql queries to interact with database
            document.py - it contains functions interacting with the database
        2. base.py - a class that will be inherited by all the model subclasses
        3. init_db.py - it contains the function that connects with the db engine and create all the tables using the Base class
        4. models.py - contains all the ORM models defined as class in python that inherits the base class and will be used to create tables in db
        5. session.py - creates db engine, session factory and a dependency that provides session, also a listener event function that helps to explicitly implement foreign keys as it is not by default by the sqllite
    4. embeddings
        1. base.py - base class to be inhereted by any embedding model
        2. sentence_transformer.py - embed documents using sentence transformer model
    5. evaluation
    6. generation
        1. prompts.py - prepared user and system prompts
        2. schemas.py - defined a schema for the response after generation
        3. service.py - that basically performs the generation - retrieve the context, handle empty context, build context , call the llm model to generate response, prepare the source and return the response in the GenerationResponse schema.
    7. ingestion
        1. loaders - contains all the different types of document loaders
            1. html_loader.py - reads the file content - use Beautiful soap to parse the html content - remove the scripts and styles and noscripts - create a list of document structure of this content seperating it into sections on the basis of tags and also adding the section heading.
            2. markdown_loader.py - read the content and provides a list of document structure by segrating it into sections on the basis of headings 
            3. pdf_loader - if the document only has .pdf extension but is actually a text file the it will be read as a text document and a single document structure is returned. otherwise pdfreader will read the file and then create a list of document structure divided on the basis of pages. each page has a seperate document structure.
            4. text_loader.py - it will simply read the file and return a single document structure in the list.
        2. base.py - it is a base class that will be inherited by all the document laoders. it has an abstract method load that compels each loader to have this function implemented.
        3. factory.py - it has a class with get_loader method that gives the loader class dependending on the suffix of the file path
        4. normalizer.py - it nomarlizes the content by removing the extra spaces, tabs, lines and normalizing the mac and windows endlines
        5. service.py - it contains function to ingest file - it creates hash of the file, check for duplicacy, finds the correct loader using get_loader, load the document, normalizes the content, save the raw and processed data and create document record in db.
    8. retrieval
    9. main.py - initialize the fastapi app , lifespan and include routers.
    10. chunking - performs the chunking process
        1. strategies
            1. fixed.py - performs fixed chunking
            2. recursive.py - performs recursive chunking
            3. semantic.py - performs sementic chunking
        2. base.py - base interface that makes a contract for all the chunking strategies to implement function chunk
        3. config.py - it has all the chunking configurations which are used for different chunking strategies including chunk size, chunk overlap, etc.
        4. factory.py - it returns the correct chunker class as per the strategy used
        5. service.py - it implements the chunk_document function irrespective of the chunking strategy used.
    11. retrieval 
        1. config.py - it contains the retrieval configurations including - threshold, top_k, reranking_topk
        2. context_builder.py - build the context string to be passed to the generation model in prompts
        3. reranker.py - rerank the chunks and return the reranked chunks with reranker score
        4. schemas.py - contains the retrieved chunk schema
        5. service.py - perform retrieve_context service - retrieve candidates by embedding (semantic search) - apply distance filtering - rerank the chunks using cross-encoder
    12. vectorstore - managing the vector storage
        1. client.py - get the chromadb client and the collection
        2. repository.py - it interacts with the vector db - implements upsert_chunks and delete_stale_document_vectors
        3. search.py - performs semantic search using the embedding models

storage - 
    1. knowly.db - sqllite db
tests 