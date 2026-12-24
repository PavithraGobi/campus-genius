-- The IVFFlat index (lists = 100) on a small table can return too few or no
-- matches. At demo scale an exact scan is fast and accurate, so drop it.
-- No data is deleted and the vector(1024) column does not change.
drop index if exists idx_chunks_embedding;
