-- Create database
CREATE DATABASE IF NOT EXISTS omnilingual_bridge
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE omnilingual_bridge;

-- ─────────────────────────────────────────────────────────────────────────────
-- Table 1: Documents
-- Tracks every PDF that has been ingested into the system
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS documents (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  filename      VARCHAR(255)  NOT NULL,
  language_code VARCHAR(5)    NOT NULL,         -- 'en', 'ml', 'ta', 'hi', 'de'
  page_count    INT           NOT NULL DEFAULT 0,
  chunk_count   INT           NOT NULL DEFAULT 0,
  file_size_kb  INT,
  ingested_at   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_language (language_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ─────────────────────────────────────────────────────────────────────────────
-- Table 2: Queries
-- Logs every user question with metadata
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS queries (
  id                  INT AUTO_INCREMENT PRIMARY KEY,
  query_text          TEXT          NOT NULL,
  detected_language   VARCHAR(5),               -- langdetect result
  selected_language   VARCHAR(5),               -- user's dropdown choice
  llm_backend         VARCHAR(20),              -- 'ollama' or 'groq'
  response_time_ms    INT,
  num_chunks_retrieved INT          DEFAULT 0,
  created_at          DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_language (detected_language),
  INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ─────────────────────────────────────────────────────────────────────────────
-- Table 3: Retrieved Chunks
-- Which chunks were returned for each query (for eval and debugging)
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS retrieved_chunks (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  query_id        INT           NOT NULL,
  chunk_rank      TINYINT       NOT NULL,        -- 1 = top result, 2 = second, etc.
  source_document VARCHAR(255),
  chunk_text      TEXT,
  similarity_score FLOAT,
  chunk_language  VARCHAR(5),
  FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE,
  INDEX idx_query (query_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ─────────────────────────────────────────────────────────────────────────────
-- Table 4: Answers
-- Stores the LLM-generated answer for each query
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS answers (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  query_id        INT           NOT NULL UNIQUE,
  answer_text     TEXT,
  was_useful      TINYINT(1),                   -- NULL = no feedback, 1 = yes, 0 = no
  feedback_at     DATETIME,
  FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;