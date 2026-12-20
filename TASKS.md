# TASKS.md

## Phase 1: Setup
- [x] Create the repository structure.
- [x] Add `CLAUDE.md`, `PROJECT_REQUIREMENTS.md`, `ARCHITECTURE.md`, and `TASKS.md`.
- [x] Set up environment variables and `.env.example`.
- [x] Add `.gitignore`.
- [x] Create the backend and frontend folders.

## Phase 2: Backend Foundation
- [x] Initialize FastAPI project.
- [x] Add CORS configuration.
- [x] Add health check endpoint.
- [x] Add file upload endpoint.
- [x] Add basic error handling.
- [x] Add logging.

## Phase 3: PDF Processing
- [x] Extract text from uploaded PDFs.
- [x] Handle multi-page documents.
- [x] Detect and preserve page numbers.
- [ ] Add fallback handling for scanned or low-quality PDFs.
- [x] Validate file size and file type.

## Phase 4: Chunking And Embeddings
- [x] Split extracted text into chunks.
- [x] Decide chunk size and overlap.
- [x] Generate embeddings with a multilingual model.
- [x] Store chunk text and embeddings in Supabase.
- [x] Save document metadata.

## Phase 5: Retrieval
- [x] Embed user queries.
- [x] Run similarity search with pgvector.
- [x] Return top-k relevant chunks.
- [x] Add optional filters by document or session.
- [x] Test retrieval for Tamil, English, and mixed-language queries.

## Phase 6: Answer Generation
- [x] Build prompt template for grounded answers.
- [x] Send retrieved context to Ollama.
- [x] Make the model cite source chunks.
- [x] Return answer plus supporting references.
- [x] Handle "not found in document" cases.

## Phase 7: Viva Questions
- [x] Build viva question prompt.
- [x] Generate easy, medium, and hard questions.
- [x] Tie questions to retrieved content.
- [x] Return formatted viva output.

## Phase 8: Frontend
- [x] Create upload UI.
- [x] Create chat UI.
- [x] Show citations clearly.
- [x] Add viva question page.
- [x] Improve layout and responsiveness.

## Phase 9: Evaluation
- [x] Create test set for Tamil queries.
- [x] Create test set for English queries.
- [x] Create test set for mixed-language queries.
- [x] Measure retrieval quality.
- [x] Measure citation accuracy.
- [x] Record failure cases.
- [x] Compare against a baseline if possible.

## Phase 10: Polish
- [x] Improve prompts.
- [x] Tune chunk size and top-k values.
- [ ] Add caching if needed.
- [x] Improve error messages.
- [x] Clean up code and documentation.

## Priority Order
1. Backend foundation.
2. PDF processing.
3. Chunking and embeddings.
4. Retrieval.
5. Answer generation.
6. Viva questions.
7. Frontend.
8. Evaluation.
9. Polish.

## Done Criteria
A task is done only when:
- It works end to end.
- It is tested.
- It does not break existing functionality.
- It matches the project requirements.

## Remaining Work
- [ ] Add OCR/fallback handling for scanned or low-quality PDFs.
- [ ] Add authentication and chat history.
- [ ] Add screenshots and a short demo video to the README.
- [ ] Deploy a public demo.
- [ ] Select and add a license.
