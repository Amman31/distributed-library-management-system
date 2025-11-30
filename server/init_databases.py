import sqlite3
import os
from datetime import datetime, timedelta
import random

# Database paths
DB_DIR = os.path.join(os.path.dirname(__file__), 'databases')
REGIONS = ['europe', 'asia', 'africa']

os.makedirs(DB_DIR, exist_ok=True)

def create_schema(conn):
    """Create all tables in the database"""
    cursor = conn.cursor()
    
    cursor.execute('PRAGMA foreign_keys = ON')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Authors (
            AuthorID INTEGER PRIMARY KEY AUTOINCREMENT,
            FirstName VARCHAR(50) NOT NULL,
            LastName VARCHAR(50) NOT NULL,
            BirthYear INT,
            Nationality VARCHAR(50)
        )
    ''')
    
    # Books table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Books (
            BookID INTEGER PRIMARY KEY AUTOINCREMENT,
            Title VARCHAR(100) NOT NULL,
            AuthorID INTEGER NOT NULL,
            Genre VARCHAR(50),
            PublishedYear INT,
            ISBN VARCHAR(20) UNIQUE,
            FOREIGN KEY (AuthorID) REFERENCES Authors(AuthorID) ON DELETE CASCADE
        )
    ''')
    
    # Members table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Members (
            MemberID INTEGER PRIMARY KEY AUTOINCREMENT,
            FirstName VARCHAR(50) NOT NULL,
            LastName VARCHAR(50) NOT NULL,
            JoinDate DATE NOT NULL,
            Email VARCHAR(100) UNIQUE
        )
    ''')
    
    # Loans table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Loans (
            LoanID INTEGER PRIMARY KEY AUTOINCREMENT,
            BookID INTEGER NOT NULL,
            MemberID INTEGER NOT NULL,
            LoanDate DATE NOT NULL,
            ReturnDate DATE,
            Status VARCHAR(20) DEFAULT 'borrowed',
            FOREIGN KEY (BookID) REFERENCES Books(BookID) ON DELETE CASCADE,
            FOREIGN KEY (MemberID) REFERENCES Members(MemberID) ON DELETE CASCADE
        )
    ''')
    
    # Reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Reviews (
            ReviewID INTEGER PRIMARY KEY AUTOINCREMENT,
            BookID INTEGER NOT NULL,
            MemberID INTEGER NOT NULL,
            Rating INTEGER CHECK (Rating >= 1 AND Rating <= 5),
            Comment TEXT,
            ReviewDate DATE NOT NULL,
            FOREIGN KEY (BookID) REFERENCES Books(BookID) ON DELETE CASCADE,
            FOREIGN KEY (MemberID) REFERENCES Members(MemberID) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()

# Replicated data (same across all databases)
REPLICATED_AUTHORS = [
    ('William', 'Shakespeare', 1564, 'English'),
    ('Jane', 'Austen', 1775, 'English'),
    ('Charles', 'Dickens', 1812, 'English'),
    ('Leo', 'Tolstoy', 1828, 'Russian'),
    ('Mark', 'Twain', 1835, 'American'),
]

REPLICATED_BOOKS = [
    ('Romeo and Juliet', 'Drama', 1597, '978-0140714848'),
    ('Pride and Prejudice', 'Romance', 1813, '978-0141439518'),
    ('Great Expectations', 'Fiction', 1861, '978-0141439563'),
    ('War and Peace', 'Historical Fiction', 1869, '978-0140447934'),
    ('The Adventures of Tom Sawyer', 'Adventure', 1876, '978-0143039563'),
]

REPLICATED_MEMBERS = [
    ('John', 'Smith', '2020-01-15', 'john.smith@email.com'),
    ('Sarah', 'Johnson', '2020-03-20', 'sarah.johnson@email.com'),
    ('Michael', 'Brown', '2020-05-10', 'michael.brown@email.com'),
    ('Emily', 'Davis', '2020-07-05', 'emily.davis@email.com'),
    ('David', 'Wilson', '2020-09-12', 'david.wilson@email.com'),
]

# Region-specific data (fragmented)
REGION_AUTHORS = {
    'europe': [
        ('Victor', 'Hugo', 1802, 'French'),
        ('Johann', 'Goethe', 1749, 'German'),
        ('Miguel', 'Cervantes', 1547, 'Spanish'),
        ('Dante', 'Alighieri', 1265, 'Italian'),
        ('Franz', 'Kafka', 1883, 'Czech'),
    ],
    'asia': [
        ('Rabindranath', 'Tagore', 1861, 'Indian'),
        ('Haruki', 'Murakami', 1949, 'Japanese'),
        ('Lu', 'Xun', 1881, 'Chinese'),
        ('Rumi', 'Jalāl', 1207, 'Persian'),
        ('Murasaki', 'Shikibu', 973, 'Japanese'),
    ],
    'africa': [
        ('Chinua', 'Achebe', 1930, 'Nigerian'),
        ('Nadine', 'Gordimer', 1923, 'South African'),
        ('Wole', 'Soyinka', 1934, 'Nigerian'),
        ('Ngũgĩ', 'wa Thiong\'o', 1938, 'Kenyan'),
        ('Mariama', 'Bâ', 1929, 'Senegalese'),
    ],
}

REGION_BOOKS = {
    'europe': [
        ('Les Misérables', 'Historical Fiction', 1862, '978-0140444308'),
        ('Faust', 'Drama', 1808, '978-0140449013'),
        ('Don Quixote', 'Adventure', 1605, '978-0142437230'),
        ('The Divine Comedy', 'Poetry', 1320, '978-0140448955'),
        ('The Metamorphosis', 'Fiction', 1915, '978-0143105254'),
    ],
    'asia': [
        ('Gitanjali', 'Poetry', 1910, '978-0140449860'),
        ('Norwegian Wood', 'Fiction', 1987, '978-0375704024'),
        ('The True Story of Ah Q', 'Fiction', 1921, '978-0140446173'),
        ('The Masnavi', 'Poetry', 1258, '978-0140447910'),
        ('The Tale of Genji', 'Fiction', 1008, '978-0142437148'),
    ],
    'africa': [
        ('Things Fall Apart', 'Fiction', 1958, '978-0385474542'),
        ('July\'s People', 'Fiction', 1981, '978-0140061406'),
        ('Death and the King\'s Horseman', 'Drama', 1975, '978-0393322489'),
        ('Weep Not, Child', 'Fiction', 1964, '978-0141186996'),
        ('So Long a Letter', 'Fiction', 1979, '978-0435905554'),
    ],
}

REGION_MEMBERS = {
    'europe': [
        ('Emma', 'Schmidt', '2021-02-14', 'emma.schmidt@email.com'),
        ('Lucas', 'Müller', '2021-04-18', 'lucas.muller@email.com'),
        ('Sophie', 'Dubois', '2021-06-22', 'sophie.dubois@email.com'),
        ('Marco', 'Rossi', '2021-08-30', 'marco.rossi@email.com'),
        ('Anna', 'Kowalski', '2021-10-15', 'anna.kowalski@email.com'),
    ],
    'asia': [
        ('Wei', 'Chen', '2021-02-14', 'wei.chen@email.com'),
        ('Yuki', 'Tanaka', '2021-04-18', 'yuki.tanaka@email.com'),
        ('Priya', 'Patel', '2021-06-22', 'priya.patel@email.com'),
        ('Min', 'Kim', '2021-08-30', 'min.kim@email.com'),
        ('Raj', 'Kumar', '2021-10-15', 'raj.kumar@email.com'),
    ],
    'africa': [
        ('Amina', 'Hassan', '2021-02-14', 'amina.hassan@email.com'),
        ('Kwame', 'Asante', '2021-04-18', 'kwame.asante@email.com'),
        ('Zara', 'Mbeki', '2021-06-22', 'zara.mbeki@email.com'),
        ('Idris', 'Okafor', '2021-08-30', 'idris.okafor@email.com'),
        ('Fatima', 'Diallo', '2021-10-15', 'fatima.diallo@email.com'),
    ],
}

def populate_database(conn, region):
    """Populate database with dummy data"""
    cursor = conn.cursor()
    
    # Insert authors (replicated + region-specific)
    all_authors = REPLICATED_AUTHORS + REGION_AUTHORS[region]
    author_ids = []
    
    for author in all_authors:
        cursor.execute('''
            INSERT INTO Authors (FirstName, LastName, BirthYear, Nationality)
            VALUES (?, ?, ?, ?)
        ''', author)
        author_ids.append(cursor.lastrowid)
    
    # Insert books (half replicated, half fragmented)
    all_books = REPLICATED_BOOKS + REGION_BOOKS[region]
    book_ids = []
    
    # Replicated books (from first 5 authors)
    for i, (title, genre, year, isbn) in enumerate(REPLICATED_BOOKS):
        author_id = author_ids[i % len(REPLICATED_AUTHORS)]
        cursor.execute('''
            INSERT INTO Books (Title, AuthorID, Genre, PublishedYear, ISBN)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, author_id, genre, year, isbn))
        book_ids.append(cursor.lastrowid)
    
    # Region-specific books
    for i, (title, genre, year, isbn) in enumerate(REGION_BOOKS[region]):
        author_id = author_ids[len(REPLICATED_AUTHORS) + i]
        cursor.execute('''
            INSERT INTO Books (Title, AuthorID, Genre, PublishedYear, ISBN)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, author_id, genre, year, isbn))
        book_ids.append(cursor.lastrowid)
    
    # Insert members (replicated + region-specific)
    all_members = REPLICATED_MEMBERS + REGION_MEMBERS[region]
    member_ids = []
    
    for member in all_members:
        cursor.execute('''
            INSERT INTO Members (FirstName, LastName, JoinDate, Email)
            VALUES (?, ?, ?, ?)
        ''', member)
        member_ids.append(cursor.lastrowid)
    
    # Insert loans (mix of replicated and fragmented)
    # First 5 loans are replicated
    for i in range(5):
        book_id = book_ids[i]
        member_id = member_ids[i % len(REPLICATED_MEMBERS)]
        loan_date = (datetime.now() - timedelta(days=30-i*5)).strftime('%Y-%m-%d')
        # Some loans are returned, some are still active
        if i < 3:
            return_date = (datetime.now() - timedelta(days=20-i*5)).strftime('%Y-%m-%d')
            status = 'returned'
        else:
            return_date = None
            status = 'borrowed'
        
        cursor.execute('''
            INSERT INTO Loans (BookID, MemberID, LoanDate, ReturnDate, Status)
            VALUES (?, ?, ?, ?, ?)
        ''', (book_id, member_id, loan_date, return_date, status))
    
    # Region-specific loans
    for i in range(5):
        book_id = book_ids[5 + i]
        member_id = member_ids[len(REPLICATED_MEMBERS) + (i % len(REGION_MEMBERS[region]))]
        loan_date = (datetime.now() - timedelta(days=25-i*4)).strftime('%Y-%m-%d')
        if i < 2:
            return_date = (datetime.now() - timedelta(days=15-i*4)).strftime('%Y-%m-%d')
            status = 'returned'
        else:
            return_date = None
            status = 'borrowed'
        
        cursor.execute('''
            INSERT INTO Loans (BookID, MemberID, LoanDate, ReturnDate, Status)
            VALUES (?, ?, ?, ?, ?)
        ''', (book_id, member_id, loan_date, return_date, status))
    
    # Insert reviews (mix of replicated and fragmented)
    review_comments = [
        'Excellent book, highly recommended!',
        'A classic that everyone should read.',
        'Well-written and engaging.',
        'Good story but a bit slow in parts.',
        'Amazing characters and plot.',
        'One of my favorite books!',
        'Beautiful prose and storytelling.',
        'Thought-provoking and insightful.',
        'A must-read for all book lovers.',
        'Captivating from start to finish.',
    ]
    
    # First 5 reviews are replicated
    for i in range(5):
        book_id = book_ids[i]
        member_id = member_ids[(i + 1) % len(REPLICATED_MEMBERS)]
        rating = random.randint(3, 5)
        comment = review_comments[i]
        review_date = (datetime.now() - timedelta(days=15-i*2)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            INSERT INTO Reviews (BookID, MemberID, Rating, Comment, ReviewDate)
            VALUES (?, ?, ?, ?, ?)
        ''', (book_id, member_id, rating, comment, review_date))
    
    # Region-specific reviews
    for i in range(5):
        book_id = book_ids[5 + i]
        member_id = member_ids[len(REPLICATED_MEMBERS) + ((i + 1) % len(REGION_MEMBERS[region]))]
        rating = random.randint(3, 5)
        comment = review_comments[5 + i]
        review_date = (datetime.now() - timedelta(days=12-i*2)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            INSERT INTO Reviews (BookID, MemberID, Rating, Comment, ReviewDate)
            VALUES (?, ?, ?, ?, ?)
        ''', (book_id, member_id, rating, comment, review_date))
    
    conn.commit()

def init_database(region):
    """Initialize a single database for a region"""
    db_path = os.path.join(DB_DIR, f'{region}.db')
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"Removed existing {region}.db")
    
    # Create new database
    conn = sqlite3.connect(db_path)
    print(f"Creating {region}.db...")
    
    # Create schema
    create_schema(conn)
    print(f"Schema created for {region}.db")
    
    # Populate with data
    populate_database(conn, region)
    print(f"Data populated for {region}.db")
    
    # Verify data
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Authors")
    author_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Books")
    book_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Members")
    member_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Loans")
    loan_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Reviews")
    review_count = cursor.fetchone()[0]
    
    print(f"  Authors: {author_count}")
    print(f"  Books: {book_count}")
    print(f"  Members: {member_count}")
    print(f"  Loans: {loan_count}")
    print(f"  Reviews: {review_count}")
    
    conn.close()
    print(f"[OK] {region}.db initialized successfully!\n")

def main():
    """Initialize all databases"""
    print("=" * 50)
    print("Initializing Distributed Library Management Databases")
    print("=" * 50)
    print()
    
    for region in REGIONS:
        init_database(region)
    
    print("=" * 50)
    print("All databases initialized successfully!")
    print("=" * 50)

if __name__ == "__main__":
    main()
