-- =====================================================
-- Supabase Schema for Marcus AI Persona Platform
-- =====================================================
-- This schema supports the full extraction pipeline:
-- documents → jobs → chunks → metrics
-- with RLS policies for secure multi-user access

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- for text search

-- =====================================================
-- TABLES
-- =====================================================

-- Documents: uploaded source files or URLs
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL, -- from Supabase Auth
    title TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('file', 'url', 'text')),
    source_url TEXT,
    file_path TEXT, -- path in Supabase storage bucket
    content_preview TEXT, -- first 500 chars
    content_length INTEGER,
    mime_type TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);

-- Jobs: pipeline execution runs
CREATE TABLE jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    status TEXT NOT NULL CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    stage TEXT, -- 'chunking', 'ner', 'semantic', 'llm', 'dedup', 'export'
    config JSONB NOT NULL DEFAULT '{}', -- extraction config snapshot
    progress_percent INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    duration_ms INTEGER, -- computed on completion
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_jobs_user_id ON jobs(user_id);
CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_document_id ON jobs(document_id);
CREATE INDEX idx_jobs_created_at ON jobs(created_at DESC);

-- Chunks: extracted text segments with scores
CREATE TABLE chunks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    start_pos INTEGER NOT NULL,
    end_pos INTEGER NOT NULL,
    chunk_index INTEGER, -- order in the document
    
    -- Extraction scores
    ner_score FLOAT,
    semantic_score FLOAT,
    llm_score FLOAT,
    final_score FLOAT, -- composite/weighted
    
    -- Metadata
    extractor_type TEXT, -- 'ner', 'semantic', 'llm'
    entities JSONB DEFAULT '[]', -- [{text, type, count}]
    relevance_reason TEXT,
    metadata JSONB DEFAULT '{}',
    
    -- Full-text search
    search_vector TSVECTOR,
    
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_chunks_job_id ON chunks(job_id);
CREATE INDEX idx_chunks_document_id ON chunks(document_id);
CREATE INDEX idx_chunks_final_score ON chunks(final_score DESC NULLS LAST);
CREATE INDEX idx_chunks_search_vector ON chunks USING gin(search_vector);

-- Auto-update search vector
CREATE OR REPLACE FUNCTION chunks_search_vector_update()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector := to_tsvector('english', COALESCE(NEW.text, ''));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER chunks_search_vector_trigger
BEFORE INSERT OR UPDATE ON chunks
FOR EACH ROW
EXECUTE FUNCTION chunks_search_vector_update();

-- Metrics: aggregated pipeline statistics
CREATE TABLE metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
    metric_type TEXT NOT NULL, -- 'active_modules', 'system_health', 'latency', 'cost'
    metric_name TEXT NOT NULL,
    metric_value NUMERIC NOT NULL,
    metric_unit TEXT, -- 'count', 'percent', 'ms', 'usd'
    metadata JSONB DEFAULT '{}',
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_metrics_user_id ON metrics(user_id);
CREATE INDEX idx_metrics_job_id ON metrics(job_id);
CREATE INDEX idx_metrics_type_name ON metrics(metric_type, metric_name);
CREATE INDEX idx_metrics_recorded_at ON metrics(recorded_at DESC);

-- Brain Map Nodes: for graph visualization
CREATE TABLE brain_nodes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
    node_type TEXT NOT NULL, -- 'memory', 'knowledge', 'dialogue', 'profiling', 'belief', 'emotion'
    label TEXT NOT NULL,
    description TEXT,
    chunk_ids UUID[] DEFAULT '{}', -- related chunks
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_brain_nodes_user_id ON brain_nodes(user_id);
CREATE INDEX idx_brain_nodes_job_id ON brain_nodes(job_id);
CREATE INDEX idx_brain_nodes_type ON brain_nodes(node_type);

-- Brain Map Edges: relationships between nodes
CREATE TABLE brain_edges (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
    source_node_id UUID NOT NULL REFERENCES brain_nodes(id) ON DELETE CASCADE,
    target_node_id UUID NOT NULL REFERENCES brain_nodes(id) ON DELETE CASCADE,
    edge_type TEXT, -- 'influences', 'contains', 'related_to'
    weight FLOAT DEFAULT 1.0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_brain_edges_user_id ON brain_edges(user_id);
CREATE INDEX idx_brain_edges_job_id ON brain_edges(job_id);
CREATE INDEX idx_brain_edges_source ON brain_edges(source_node_id);
CREATE INDEX idx_brain_edges_target ON brain_edges(target_node_id);

-- =====================================================
-- ROW LEVEL SECURITY (RLS)
-- =====================================================

ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
ALTER TABLE metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE brain_nodes ENABLE ROW LEVEL SECURITY;
ALTER TABLE brain_edges ENABLE ROW LEVEL SECURITY;

-- Documents policies
CREATE POLICY documents_user_read ON documents
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY documents_user_insert ON documents
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY documents_user_update ON documents
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY documents_user_delete ON documents
    FOR DELETE USING (auth.uid() = user_id);

-- Jobs policies
CREATE POLICY jobs_user_read ON jobs
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY jobs_user_insert ON jobs
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY jobs_user_update ON jobs
    FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY jobs_user_delete ON jobs
    FOR DELETE USING (auth.uid() = user_id);

-- Chunks policies
CREATE POLICY chunks_user_read ON chunks
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM jobs WHERE jobs.id = chunks.job_id AND jobs.user_id = auth.uid()
        )
    );

CREATE POLICY chunks_user_insert ON chunks
    FOR INSERT WITH CHECK (
        EXISTS (
            SELECT 1 FROM jobs WHERE jobs.id = chunks.job_id AND jobs.user_id = auth.uid()
        )
    );

-- Metrics policies
CREATE POLICY metrics_user_read ON metrics
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY metrics_user_insert ON metrics
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Brain nodes policies
CREATE POLICY brain_nodes_user_read ON brain_nodes
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY brain_nodes_user_insert ON brain_nodes
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Brain edges policies
CREATE POLICY brain_edges_user_read ON brain_edges
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY brain_edges_user_insert ON brain_edges
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- =====================================================
-- FUNCTIONS & TRIGGERS
-- =====================================================

-- Auto-update updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER jobs_updated_at BEFORE UPDATE ON jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Auto-compute job duration on completion
CREATE OR REPLACE FUNCTION compute_job_duration()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.status IN ('completed', 'failed', 'cancelled') AND NEW.started_at IS NOT NULL THEN
        NEW.duration_ms := EXTRACT(EPOCH FROM (NEW.completed_at - NEW.started_at)) * 1000;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER jobs_compute_duration BEFORE UPDATE ON jobs
    FOR EACH ROW EXECUTE FUNCTION compute_job_duration();

-- =====================================================
-- VIEWS FOR DASHBOARD
-- =====================================================

-- Recent jobs summary
CREATE OR REPLACE VIEW recent_jobs_summary AS
SELECT 
    j.id,
    j.user_id,
    j.status,
    j.stage,
    j.progress_percent,
    j.duration_ms,
    j.created_at,
    j.completed_at,
    d.title as document_title,
    COUNT(c.id) as chunk_count,
    AVG(c.final_score) as avg_chunk_score
FROM jobs j
LEFT JOIN documents d ON j.document_id = d.id
LEFT JOIN chunks c ON j.id = c.job_id
GROUP BY j.id, d.title
ORDER BY j.created_at DESC;

-- Dashboard metrics aggregation (last 24 hours)
CREATE OR REPLACE VIEW dashboard_metrics_24h AS
SELECT
    user_id,
    COUNT(DISTINCT CASE WHEN status = 'running' THEN id END) as active_modules,
    COUNT(DISTINCT CASE WHEN status = 'completed' THEN id END) as completed_jobs_24h,
    AVG(CASE WHEN status = 'completed' THEN duration_ms END) as avg_latency_ms,
    SUM(CASE WHEN status IN ('completed', 'failed') THEN 1 ELSE 0 END)::FLOAT / 
        NULLIF(COUNT(*), 0) * 100 as system_health_percent
FROM jobs
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY user_id;

-- =====================================================
-- STORAGE BUCKETS (create via Supabase dashboard or API)
-- =====================================================
-- Create these buckets in Supabase:
-- 1. 'documents' - for uploaded files
-- 2. 'exports' - for generated outputs (JSON, CSV)
-- 3. 'models' - for cached model artifacts (optional)

-- Enable RLS on storage buckets and set policies via Supabase dashboard

-- =====================================================
-- SEED DATA (optional for testing)
-- =====================================================

-- Insert sample metric types
INSERT INTO metrics (user_id, metric_type, metric_name, metric_value, metric_unit, metadata)
VALUES 
    ('00000000-0000-0000-0000-000000000000', 'system_health', 'uptime', 100, 'percent', '{"source": "system"}'),
    ('00000000-0000-0000-0000-000000000000', 'active_modules', 'count', 6, 'count', '{"modules": ["chunker", "ner", "semantic", "llm", "dedup", "export"]}')
ON CONFLICT DO NOTHING;

-- =====================================================
-- REALTIME PUBLICATIONS
-- =====================================================
-- Enable realtime for live dashboard updates
-- Run in Supabase SQL editor:
-- ALTER PUBLICATION supabase_realtime ADD TABLE jobs;
-- ALTER PUBLICATION supabase_realtime ADD TABLE metrics;
-- ALTER PUBLICATION supabase_realtime ADD TABLE chunks;

