-- Supabase PostgreSQL + pgvector + Row Level Security (RLS) Setup
-- Run in Supabase SQL Editor after running Alembic / initial table creation.

CREATE EXTENSION IF NOT EXISTS vector;

ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE legal_documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE legal_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE legal_articles ENABLE ROW LEVEL SECURITY;
ALTER TABLE guides ENABLE ROW LEVEL SECURITY;
ALTER TABLE categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_logs ENABLE ROW LEVEL SECURITY;

-- Profiles: users can read/update only their own profile
CREATE POLICY "profiles_select_own" ON profiles
  FOR SELECT USING (supabase_user_id = auth.uid()::text);

CREATE POLICY "profiles_update_own" ON profiles
  FOR UPDATE USING (supabase_user_id = auth.uid()::text);

-- Conversations: strict ownership
CREATE POLICY "conversations_own_all" ON conversations
  FOR ALL USING (
    user_id IN (SELECT id FROM profiles WHERE supabase_user_id = auth.uid()::text)
  );

-- Messages: strict ownership via conversation
CREATE POLICY "messages_own_all" ON messages
  FOR ALL USING (
    conversation_id IN (
      SELECT c.id FROM conversations c
      JOIN profiles p ON p.id = c.user_id
      WHERE p.supabase_user_id = auth.uid()::text
    )
  );

-- Legal documents: strict ownership
CREATE POLICY "legal_documents_own_all" ON legal_documents
  FOR ALL USING (
    user_id IN (SELECT id FROM profiles WHERE supabase_user_id = auth.uid()::text)
  );

-- Public read-only tables
CREATE POLICY "categories_public_read" ON categories FOR SELECT USING (true);
CREATE POLICY "guides_public_read" ON guides FOR SELECT USING (status = 'published');
CREATE POLICY "legal_sources_public_read" ON legal_sources FOR SELECT USING (is_verified = true);
CREATE POLICY "legal_articles_public_read" ON legal_articles FOR SELECT USING (true);
