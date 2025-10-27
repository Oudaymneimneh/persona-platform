"""
PostgreSQL client for Marcus Aurelius AI
Drop-in replacement for Astra DB client
"""

import os
from typing import List, Dict, Optional, Any
from datetime import datetime
import json
import logging

import psycopg2
from psycopg2.extras import RealDictCursor, Json
from psycopg2.pool import SimpleConnectionPool

logger = logging.getLogger(__name__)

# PostgreSQL configuration from environment or defaults
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://marcus:marcus_dev_2025@localhost:5432/marcus_ai"
)


class PostgreSQLClient:
    """PostgreSQL client with Astra DB-compatible API"""
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize PostgreSQL client with connection pooling.
        
        Args:
            database_url: PostgreSQL connection URL
        """
        self.database_url = database_url or DATABASE_URL
        
        # Parse connection string
        self._parse_connection_string()
        
        # Create connection pool (min 1, max 10 connections)
        try:
            self.pool = SimpleConnectionPool(
                1, 10,
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            logger.info("PostgreSQL connection pool created")
        except Exception as e:
            logger.error(f"Failed to create connection pool: {e}")
            raise
    
    def _parse_connection_string(self):
        """Parse PostgreSQL connection URL"""
        # Format: postgresql://user:password@host:port/database
        url = self.database_url
        
        if url.startswith('postgresql://'):
            url = url.replace('postgresql://', '')
        
        # Split user:password@host:port/database
        if '@' in url:
            auth, location = url.split('@', 1)
            if ':' in auth:
                self.user, self.password = auth.split(':', 1)
            else:
                self.user = auth
                self.password = ''
            
            if '/' in location:
                hostport, self.database = location.split('/', 1)
            else:
                hostport = location
                self.database = 'marcus_ai'
            
            if ':' in hostport:
                self.host, port_str = hostport.split(':', 1)
                self.port = int(port_str)
            else:
                self.host = hostport
                self.port = 5432
        else:
            # Defaults
            self.host = 'localhost'
            self.port = 5432
            self.database = 'marcus_ai'
            self.user = 'marcus'
            self.password = 'marcus_dev_2025'
    
    def _get_connection(self):
        """Get a connection from the pool"""
        return self.pool.getconn()
    
    def _put_connection(self, conn):
        """Return a connection to the pool"""
        self.pool.putconn(conn)
    
    # Profile operations
    def save_profile(self, profile_data: Dict) -> str:
        """
        Save a philosophical profile.
        
        Args:
            profile_data: Profile data dict
            
        Returns:
            Profile ID (string)
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Extract fields from profile_data
            cursor.execute("""
                INSERT INTO profiles 
                (user_id, name, life_stage, life_situation, primary_focus, 
                 virtues_to_develop, life_challenges, wisdom_preference, 
                 meditation_frequency, journaling_habit, reflection_time, reading_practice)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING profile_id
            """, (
                profile_data.get('user_id'),
                profile_data.get('name'),
                profile_data.get('life_stage'),
                profile_data.get('life_situation'),
                profile_data.get('primary_focus', []),
                profile_data.get('virtues_to_develop', []),
                profile_data.get('life_challenges', []),
                profile_data.get('wisdom_preference'),
                profile_data.get('meditation_frequency'),
                profile_data.get('journaling_habit'),
                profile_data.get('reflection_time'),
                profile_data.get('reading_practice')
            ))
            
            result = cursor.fetchone()
            profile_id = str(result['profile_id'])
            conn.commit()
            
            logger.info(f"Profile saved with ID: {profile_id}")
            return profile_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving profile: {e}")
            raise
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def get_profile(self, profile_id: str) -> Optional[Dict]:
        """Get a profile by ID"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT * FROM profiles WHERE profile_id = %s", (int(profile_id),))
            result = cursor.fetchone()
            
            if result:
                # Convert to dict and add _id for compatibility
                profile = dict(result)
                profile['_id'] = str(profile['profile_id'])
                return profile
            return None
            
        except Exception as e:
            logger.error(f"Error getting profile: {e}")
            return None
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def update_profile(self, profile_id: str, update_data: Dict) -> bool:
        """Update a profile"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            
            # Build dynamic update query
            set_clauses = []
            values = []
            
            for key, value in update_data.items():
                if key not in ['profile_id', '_id', 'created_at']:
                    set_clauses.append(f"{key} = %s")
                    values.append(value)
            
            if not set_clauses:
                return False
            
            # Add updated_at
            set_clauses.append("updated_at = CURRENT_TIMESTAMP")
            
            query = f"UPDATE profiles SET {', '.join(set_clauses)} WHERE profile_id = %s"
            values.append(int(profile_id))
            
            cursor.execute(query, values)
            conn.commit()
            
            return cursor.rowcount > 0
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error updating profile: {e}")
            return False
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM profiles WHERE profile_id = %s", (int(profile_id),))
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deleting profile: {e}")
            return False
        finally:
            cursor.close()
            self._put_connection(conn)
    
    # Reflection operations
    def save_reflection(self, reflection_data: Dict) -> str:
        """Save a personal reflection"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                INSERT INTO reflections 
                (profile_id, user_id, text, category, mood, tags, word_count)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING reflection_id
            """, (
                reflection_data.get('profile_id'),
                reflection_data.get('user_id'),
                reflection_data.get('text'),
                reflection_data.get('category'),
                reflection_data.get('mood'),
                reflection_data.get('tags', []),
                len(reflection_data.get('text', '').split())
            ))
            
            result = cursor.fetchone()
            reflection_id = str(result['reflection_id'])
            conn.commit()
            
            logger.info(f"Reflection saved with ID: {reflection_id}")
            return reflection_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving reflection: {e}")
            raise
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def get_user_reflections(self, profile_id: str, limit: int = 50) -> List[Dict]:
        """Get all reflections for a user"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("""
                SELECT * FROM reflections 
                WHERE profile_id = %s 
                ORDER BY created_at DESC 
                LIMIT %s
            """, (int(profile_id), limit))
            
            results = cursor.fetchall()
            reflections = []
            for result in results:
                reflection = dict(result)
                reflection['_id'] = str(reflection['reflection_id'])
                reflections.append(reflection)
            
            return reflections
            
        except Exception as e:
            logger.error(f"Error getting reflections: {e}")
            return []
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def search_similar_reflections(self, query_text: str, profile_id: str, limit: int = 5) -> List[Dict]:
        """
        Search for similar reflections.
        Note: This uses simple text search. For true semantic search, use ChromaDB.
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            # Use PostgreSQL full-text search
            cursor.execute("""
                SELECT * FROM reflections 
                WHERE profile_id = %s 
                AND text ILIKE %s
                ORDER BY created_at DESC 
                LIMIT %s
            """, (int(profile_id), f'%{query_text}%', limit))
            
            results = cursor.fetchall()
            reflections = []
            for result in results:
                reflection = dict(result)
                reflection['_id'] = str(reflection['reflection_id'])
                reflections.append(reflection)
            
            return reflections
            
        except Exception as e:
            logger.error(f"Error searching reflections: {e}")
            return []
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def delete_reflection(self, reflection_id: str) -> bool:
        """Delete a reflection"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM reflections WHERE reflection_id = %s", (int(reflection_id),))
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deleting reflection: {e}")
            return False
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def get_reflection(self, reflection_id: str) -> Optional[Dict]:
        """Get a reflection by ID"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SELECT * FROM reflections WHERE reflection_id = %s", (int(reflection_id),))
            result = cursor.fetchone()
            
            if result:
                reflection = dict(result)
                reflection['_id'] = str(reflection['reflection_id'])
                return reflection
            return None
            
        except Exception as e:
            logger.error(f"Error getting reflection: {e}")
            return None
        finally:
            cursor.close()
            self._put_connection(conn)
    
    # Note operations
    def save_note(self, note_data: Dict) -> str:
        """Save a note"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                INSERT INTO notes 
                (profile_id, user_id, reflection_id, text, note_type)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING note_id
            """, (
                note_data.get('profile_id'),
                note_data.get('user_id'),
                note_data.get('reflection_id'),
                note_data.get('text'),
                note_data.get('note_type', 'general')
            ))
            
            result = cursor.fetchone()
            note_id = str(result['note_id'])
            conn.commit()
            
            logger.info(f"Note saved with ID: {note_id}")
            return note_id
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error saving note: {e}")
            raise
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def get_user_notes(self, profile_id: str, note_type: Optional[str] = None) -> List[Dict]:
        """Get all notes for a user"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            if note_type:
                cursor.execute("""
                    SELECT * FROM notes 
                    WHERE profile_id = %s AND note_type = %s
                    ORDER BY created_at DESC
                """, (int(profile_id), note_type))
            else:
                cursor.execute("""
                    SELECT * FROM notes 
                    WHERE profile_id = %s 
                    ORDER BY created_at DESC
                """, (int(profile_id),))
            
            results = cursor.fetchall()
            notes = []
            for result in results:
                note = dict(result)
                note['_id'] = str(note['note_id'])
                notes.append(note)
            
            return notes
            
        except Exception as e:
            logger.error(f"Error getting notes: {e}")
            return []
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def search_notes(self, query: str, profile_id: str, top_k: int = 5) -> List[Dict]:
        """Search notes using text search"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            cursor.execute("""
                SELECT * FROM notes 
                WHERE profile_id = %s AND text ILIKE %s
                ORDER BY created_at DESC 
                LIMIT %s
            """, (int(profile_id), f'%{query}%', top_k))
            
            results = cursor.fetchall()
            notes = []
            for result in results:
                note = dict(result)
                note['_id'] = str(note['note_id'])
                notes.append(note)
            
            return notes
            
        except Exception as e:
            logger.error(f"Error searching notes: {e}")
            return []
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def delete_note(self, note_id: str) -> bool:
        """Delete a note"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notes WHERE note_id = %s", (int(note_id),))
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error deleting note: {e}")
            return False
        finally:
            cursor.close()
            self._put_connection(conn)
    
    # Utility methods
    def health_check(self) -> bool:
        """Check if database connection is healthy"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about collections (tables)"""
        conn = self._get_connection()
        try:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            stats = {}
            
            # Count profiles
            cursor.execute("SELECT COUNT(*) as count FROM profiles")
            stats['profiles'] = cursor.fetchone()['count']
            
            # Count reflections
            cursor.execute("SELECT COUNT(*) as count FROM reflections")
            stats['reflections'] = cursor.fetchone()['count']
            
            # Count notes
            cursor.execute("SELECT COUNT(*) as count FROM notes")
            stats['notes'] = cursor.fetchone()['count']
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {"profiles": 0, "reflections": 0, "notes": 0}
        finally:
            cursor.close()
            self._put_connection(conn)
    
    def close(self):
        """Close all connections in the pool"""
        if hasattr(self, 'pool'):
            self.pool.closeall()
            logger.info("PostgreSQL connection pool closed")


# Global client instance
_postgres_client_instance = None


def get_postgres_client() -> PostgreSQLClient:
    """Get or create PostgreSQL client instance."""
    global _postgres_client_instance
    if _postgres_client_instance is None:
        _postgres_client_instance = PostgreSQLClient()
    return _postgres_client_instance

