
import sqlite3

class DatabaseManager:
    def __init__(self, db_name="data/diplora.db"):  # এখানে change
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create Q&A table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            difficulty TEXT DEFAULT 'medium'
        )
        ''')
        
        # Insert sample data
        sample_data = [
            ("computer", "What is RAM?", "Random Access Memory", "easy"),
            ("computer", "What is CPU?", "Central Processing Unit", "easy"),
            ("english", "What is Verb?", "Action word", "easy"),
            ("math", "2+2=?", "4", "easy"),
        ]
        
        for data in sample_data:
            cursor.execute('''
            INSERT OR IGNORE INTO questions (topic, question, answer, difficulty)
            VALUES (?, ?, ?, ?)
            ''', data)
        
        # Save changes
        conn.commit()
        conn.close()
        
        print(f"✅ Database '{self.db_name}' created with sample data for DipLora")
    def get_all_questions(self):
        """Get all questions from database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM questions")
        questions = cursor.fetchall()
        conn.close()
        return questions
    
    def add_question(self, topic, question, answer, difficulty="medium"):
        """Add a new question to database"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO questions (topic, question, answer, difficulty)
                VALUES (?, ?, ?, ?)
            ''', (topic, question, answer, difficulty))
            conn.commit()
            return True
        except:
            return False
        finally:
            conn.close()

# Create instance
db = DatabaseManager()