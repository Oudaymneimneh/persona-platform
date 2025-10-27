"""
Notes database operations for Marcus Aurelius AI.
Handles notes CRUD operations with PostgreSQL backend.
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from .postgres_client import get_postgres_client, PostgreSQLClient

logger = logging.getLogger(__name__)


class NotesDB:
    """Notes database operations"""
    
    def __init__(self, postgres_client: Optional[PostgreSQLClient] = None):
        """Initialize with PostgreSQL client"""
        self.postgres_client = postgres_client or get_postgres_client()
    
    def add_note(self, note_text: str, profile_id: str, user_id: Optional[str] = None,
                 reflection_id: Optional[str] = None, note_type: str = "general") -> Dict[str, Any]:
        """
        Add note with PostgreSQL persistence.
        
        Args:
            note_text: Note content
            profile_id: User's profile ID
            user_id: User's ID (optional)
            reflection_id: Related reflection ID (optional)
            note_type: Type of note (general, wisdom, reflection, etc.)
            
        Returns:
            Note document with ID
        """
        try:
            note_data = {
                "text": note_text,
                "profile_id": profile_id,
                "user_id": user_id,
                "reflection_id": reflection_id,
                "note_type": note_type
            }
            
            note_id = self.postgres_client.save_note(note_data)
            
            # Return note with ID
            note_doc = note_data.copy()
            note_doc["_id"] = note_id
            note_doc["note_id"] = note_id
            note_doc["created_at"] = datetime.utcnow().isoformat()
            
            logger.info(f"Note added with ID: {note_id}")
            return note_doc
            
        except Exception as e:
            logger.error(f"Failed to add note: {e}")
            raise
    
    def get_note(self, note_id: str) -> Optional[Dict[str, Any]]:
        """
        Get note by ID.
        
        Args:
            note_id: Note ID
            
        Returns:
            Note document or None if not found
        """
        try:
            # PostgreSQL client doesn't have get_note, we need to add it or query directly
            # For now, use get_user_notes and filter
            # This is a temporary workaround - should be added to postgres_client
            conn = self.postgres_client._get_connection()
            try:
                from psycopg2.extras import RealDictCursor
                cursor = conn.cursor(cursor_factory=RealDictCursor)
                cursor.execute("SELECT * FROM notes WHERE note_id = %s", (int(note_id),))
                result = cursor.fetchone()
                
                if result:
                    note = dict(result)
                    note['_id'] = str(note['note_id'])
                    return note
                return None
            finally:
                cursor.close()
                self.postgres_client._put_connection(conn)
                
        except Exception as e:
            logger.error(f"Failed to get note: {e}")
            return None
    
    def update_note(self, note_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update note.
        
        Args:
            note_id: Note ID
            updates: Fields to update
            
        Returns:
            True if updated successfully
        """
        try:
            conn = self.postgres_client._get_connection()
            try:
                cursor = conn.cursor()
                
                # Build dynamic update query
                set_clauses = []
                values = []
                
                for key, value in updates.items():
                    if key not in ['note_id', '_id', 'created_at']:
                        set_clauses.append(f"{key} = %s")
                        values.append(value)
                
                if not set_clauses:
                    return False
                
                # Add updated_at
                set_clauses.append("updated_at = CURRENT_TIMESTAMP")
                
                query = f"UPDATE notes SET {', '.join(set_clauses)} WHERE note_id = %s"
                values.append(int(note_id))
                
                cursor.execute(query, values)
                conn.commit()
                
                return cursor.rowcount > 0
            finally:
                cursor.close()
                self.postgres_client._put_connection(conn)
                
        except Exception as e:
            logger.error(f"Failed to update note: {e}")
            return False
    
    def delete_note(self, note_id: str) -> bool:
        """
        Delete note by ID.
        
        Args:
            note_id: Note ID
            
        Returns:
            True if deleted successfully
        """
        try:
            success = self.postgres_client.delete_note(note_id)
            return success
            
        except Exception as e:
            logger.error(f"Failed to delete note: {e}")
            return False
    
    def get_user_notes(self, profile_id: str, note_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all notes for a user.
        
        Args:
            profile_id: User's profile ID
            note_type: Optional filter by note type
            
        Returns:
            List of user's notes
        """
        try:
            notes = self.postgres_client.get_user_notes(profile_id, note_type)
            return notes
            
        except Exception as e:
            logger.error(f"Failed to get user notes: {e}")
            return []
    
    def search_notes(self, query: str, profile_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search user's notes using text search.
        
        Args:
            query: Search query
            profile_id: User's profile ID
            top_k: Number of results to return
            
        Returns:
            List of relevant notes
        """
        try:
            results = self.postgres_client.search_notes(query, profile_id, top_k)
            logger.info(f"Note search returned {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Failed to search notes: {e}")
            return []
    
    def get_note_statistics(self, profile_id: str) -> Dict[str, Any]:
        """
        Get statistics about user's notes.
        
        Args:
            profile_id: User's profile ID
            
        Returns:
            Note statistics
        """
        try:
            notes = self.get_user_notes(profile_id)
            
            # Count by type
            type_counts = {}
            for note in notes:
                note_type = note.get("note_type", "general")
                type_counts[note_type] = type_counts.get(note_type, 0) + 1
            
            # Calculate total words
            total_words = sum(len(note.get("text", "").split()) for note in notes)
            
            # Get date range
            dates = [note.get("created_at") for note in notes if note.get("created_at")]
            date_range = {}
            if dates:
                dates.sort()
                date_range = {
                    "first_note": dates[0],
                    "last_note": dates[-1],
                    "total_days": len(set(str(date).split("T")[0] for date in dates))
                }
            
            return {
                "total_notes": len(notes),
                "type_counts": type_counts,
                "total_words": total_words,
                "average_words_per_note": total_words / len(notes) if notes else 0,
                "date_range": date_range
            }
            
        except Exception as e:
            logger.error(f"Failed to get note statistics: {e}")
            return {
                "total_notes": 0,
                "type_counts": {},
                "total_words": 0,
                "average_words_per_note": 0,
                "date_range": {}
            }
    
    def export_notes(self, profile_id: str, format: str = "json") -> str:
        """
        Export user's notes in specified format.
        
        Args:
            profile_id: User's profile ID
            format: Export format (json, txt, csv)
            
        Returns:
            Exported notes as string
        """
        try:
            notes = self.get_user_notes(profile_id)
            
            if format == "json":
                import json
                return json.dumps(notes, indent=2, default=str)
            
            elif format == "txt":
                lines = []
                for note in notes:
                    lines.append(f"Date: {note.get('created_at', 'Unknown')}")
                    lines.append(f"Type: {note.get('note_type', 'general')}")
                    lines.append(f"Content: {note.get('text', '')}")
                    lines.append("-" * 50)
                return "\n".join(lines)
            
            elif format == "csv":
                import csv
                import io
                
                output = io.StringIO()
                writer = csv.writer(output)
                
                # Header
                writer.writerow(["Date", "Type", "Content"])
                
                # Data
                for note in notes:
                    writer.writerow([
                        note.get("created_at", ""),
                        note.get("note_type", ""),
                        note.get("text", "")
                    ])
                
                return output.getvalue()
            
            else:
                raise ValueError(f"Unsupported format: {format}")
                
        except Exception as e:
            logger.error(f"Failed to export notes: {e}")
            return f"Export failed: {str(e)}"


# Legacy function wrappers for backward compatibility
def add_note(note_text: str, profile_id: str, note_type: str = "general") -> Dict[str, Any]:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.add_note(note_text, profile_id, note_type=note_type)


def get_note(note_id: str) -> Optional[Dict[str, Any]]:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.get_note(note_id)


def update_note(note_id: str, updates: Dict[str, Any]) -> bool:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.update_note(note_id, updates)


def delete_note(note_id: str) -> bool:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.delete_note(note_id)


def get_user_notes(profile_id: str, note_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.get_user_notes(profile_id, note_type)


def search_notes(query: str, profile_id: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.search_notes(query, profile_id, top_k)


def get_note_statistics(profile_id: str) -> Dict[str, Any]:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.get_note_statistics(profile_id)


def export_notes(profile_id: str, format: str = "json") -> str:
    """Legacy function wrapper"""
    notes_db = NotesDB()
    return notes_db.export_notes(profile_id, format)
