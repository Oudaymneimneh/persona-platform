-- Marcus Aurelius AI - PostgreSQL Schema
-- Unified database consolidating all data sources
-- Created: October 26, 2025

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    display_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- Profiles table
CREATE TABLE profiles (
    profile_id SERIAL PRIMARY KEY,
    user_id INT UNIQUE REFERENCES users(user_id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    life_stage VARCHAR(50),
    life_situation VARCHAR(100),
    primary_focus TEXT[],
    virtues_to_develop TEXT[],
    life_challenges TEXT[],
    wisdom_preference VARCHAR(50),
    meditation_frequency VARCHAR(50),
    journaling_habit VARCHAR(50),
    reflection_time VARCHAR(50),
    reading_practice VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Reflections table
CREATE TABLE reflections (
    reflection_id SERIAL PRIMARY KEY,
    profile_id INT REFERENCES profiles(profile_id) ON DELETE CASCADE,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    category VARCHAR(50),
    mood VARCHAR(50),
    tags TEXT[],
    word_count INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Notes table
CREATE TABLE notes (
    note_id SERIAL PRIMARY KEY,
    profile_id INT REFERENCES profiles(profile_id) ON DELETE CASCADE,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    reflection_id INT REFERENCES reflections(reflection_id) ON DELETE SET NULL,
    text TEXT NOT NULL,
    note_type VARCHAR(50) DEFAULT 'general',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversations table
CREATE TABLE conversations (
    conversation_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    title VARCHAR(255),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_message_at TIMESTAMP,
    message_count INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active'
);

-- Messages table
CREATE TABLE messages (
    message_id SERIAL PRIMARY KEY,
    conversation_id INT REFERENCES conversations(conversation_id) ON DELETE CASCADE,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    tokens_used INT,
    model_used VARCHAR(50),
    response_time_ms INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics events table
CREATE TABLE analytics_events (
    event_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE SET NULL,
    profile_id INT REFERENCES profiles(profile_id) ON DELETE SET NULL,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    session_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Stoic content table
CREATE TABLE stoic_passages (
    passage_id SERIAL PRIMARY KEY,
    source VARCHAR(100),
    book VARCHAR(100),
    chapter VARCHAR(50),
    passage_text TEXT NOT NULL,
    author VARCHAR(100),
    theme VARCHAR(100),
    tags TEXT[],
    word_count INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_profiles_user_id ON profiles(user_id);
CREATE INDEX idx_reflections_profile_id ON reflections(profile_id);
CREATE INDEX idx_reflections_user_id ON reflections(user_id);
CREATE INDEX idx_reflections_created_at ON reflections(created_at DESC);
CREATE INDEX idx_notes_profile_id ON notes(profile_id);
CREATE INDEX idx_notes_user_id ON notes(user_id);
CREATE INDEX idx_notes_reflection_id ON notes(reflection_id);
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
CREATE INDEX idx_conversations_status ON conversations(status);
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_messages_user_id ON messages(user_id);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
CREATE INDEX idx_analytics_events_user_id ON analytics_events(user_id);
CREATE INDEX idx_analytics_events_type ON analytics_events(event_type);
CREATE INDEX idx_analytics_events_created_at ON analytics_events(created_at DESC);
CREATE INDEX idx_stoic_passages_theme ON stoic_passages(theme);
CREATE INDEX idx_stoic_passages_author ON stoic_passages(author);

-- Table comments for documentation
COMMENT ON TABLE users IS 'Core user accounts and authentication';
COMMENT ON TABLE profiles IS 'User philosophical profiles and preferences';
COMMENT ON TABLE reflections IS 'User reflections and journal entries';
COMMENT ON TABLE notes IS 'User notes linked to reflections';
COMMENT ON TABLE conversations IS 'AI conversation sessions';
COMMENT ON TABLE messages IS 'Individual messages in conversations';
COMMENT ON TABLE analytics_events IS 'Analytics tracking for user interactions';
COMMENT ON TABLE stoic_passages IS 'Stoic philosophy knowledge base';
