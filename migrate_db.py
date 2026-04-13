import sqlite3
import os

def migrate_database():
    """Restructure projects and stages tables for better financial tracking"""
    db_path = "burndown.db"
    
    if not os.path.exists(db_path):
        print("Database file not found. Creating new database...")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Step 1: Rename projected_cost to budget in projects table
        cursor.execute("PRAGMA table_info(projects)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'projected_cost' in columns and 'budget' not in columns:
            print("Renaming projected_cost to budget in projects table...")
            cursor.execute("ALTER TABLE projects RENAME COLUMN projected_cost TO budget")
        
        # Step 2: Remove spent_to_date from projects table (will be calculated from stages)
        if 'spent_to_date' in columns:
            print("Removing spent_to_date column from projects table...")
            # SQLite doesn't support DROP COLUMN directly, so we'll create a new table
            cursor.execute("""
                CREATE TABLE projects_new (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    property_id INTEGER NOT NULL,
                    category VARCHAR(50),
                    description TEXT,
                    budget FLOAT DEFAULT 0.0,
                    status VARCHAR(20) DEFAULT 'active',
                    FOREIGN KEY(property_id) REFERENCES properties (id)
                )
            """)
            
            # Copy data from old table to new table
            cursor.execute("""
                INSERT INTO projects_new (id, name, property_id, category, description, budget, status)
                SELECT id, name, property_id, category, description, budget, status FROM projects
            """)
            
            # Drop old table and rename new table
            cursor.execute("DROP TABLE projects")
            cursor.execute("ALTER TABLE projects_new RENAME TO projects")
        
        # Step 3: Add capital_source_id to project_stages table
        cursor.execute("PRAGMA table_info(project_stages)")
        stage_columns = [column[1] for column in cursor.fetchall()]
        
        if 'capital_source_id' not in stage_columns:
            print("Adding capital_source_id column to project_stages table...")
            cursor.execute("ALTER TABLE project_stages ADD COLUMN capital_source_id INTEGER REFERENCES capital_sources(id)")
        
        # Step 4: Add capital_source_id to properties table
        cursor.execute("PRAGMA table_info(properties)")
        property_columns = [column[1] for column in cursor.fetchall()]
        
        if 'capital_source_id' not in property_columns:
            print("Adding capital_source_id column to properties table...")
            cursor.execute("ALTER TABLE properties ADD COLUMN capital_source_id INTEGER REFERENCES capital_sources(id)")
        
        conn.commit()
        print("Migration completed successfully!")
        
        conn.close()
        
    except Exception as e:
        print(f"Error during migration: {e}")
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate_database() 