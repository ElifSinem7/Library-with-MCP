import aiosqlite
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class AdvancedLibraryDB:
    def __init__(self, db_path: str = "advanced_library.db"):
        self.db_path = db_path
    
    async def init_database(self):
        """Gelişmiş veritabanı yapısı"""
        async with aiosqlite.connect(self.db_path) as db:
            # Kitaplar tablosu - genişletilmiş
            await db.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    isbn TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    publisher TEXT,
                    year INTEGER,
                    genre TEXT,
                    pages INTEGER,
                    language TEXT DEFAULT 'Turkish',
                    total_copies INTEGER DEFAULT 1,
                    available_copies INTEGER DEFAULT 1,
                    rating REAL DEFAULT 0.0,
                    rating_count INTEGER DEFAULT 0,
                    total_borrows INTEGER DEFAULT 0,
                    description TEXT,
                    cover_url TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Üyeler tablosu - genişletilmiş
            await db.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    member_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    address TEXT,
                    join_date TEXT DEFAULT CURRENT_TIMESTAMP,
                    membership_type TEXT DEFAULT 'standard',
                    membership_expires TEXT,
                    active INTEGER DEFAULT 1,
                    total_books_borrowed INTEGER DEFAULT 0,
                    current_books INTEGER DEFAULT 0,
                    late_returns INTEGER DEFAULT 0,
                    total_fines REAL DEFAULT 0.0,
                    paid_fines REAL DEFAULT 0.0,
                    credit_score INTEGER DEFAULT 100,
                    preferred_genres TEXT,
                    last_activity TEXT
                )
            """)
            
            # Ödünç alma kayıtları - genişletilmiş
            await db.execute("""
                CREATE TABLE IF NOT EXISTS loans (
                    loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    isbn TEXT NOT NULL,
                    member_id TEXT NOT NULL,
                    loan_date TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    return_date TEXT,
                    status TEXT DEFAULT 'active',
                    renewal_count INTEGER DEFAULT 0,
                    late_days INTEGER DEFAULT 0,
                    fine_amount REAL DEFAULT 0.0,
                    fine_paid INTEGER DEFAULT 0,
                    rating INTEGER,
                    review TEXT,
                    FOREIGN KEY (isbn) REFERENCES books(isbn),
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)
            
            # Rezervasyonlar
            await db.execute("""
                CREATE TABLE IF NOT EXISTS reservations (
                    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    isbn TEXT NOT NULL,
                    member_id TEXT NOT NULL,
                    reservation_date TEXT DEFAULT CURRENT_TIMESTAMP,
                    expiry_date TEXT,
                    status TEXT DEFAULT 'active',
                    notified INTEGER DEFAULT 0,
                    FOREIGN KEY (isbn) REFERENCES books(isbn),
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)
            
            # Bildirimler sistemi
            await db.execute("""
                CREATE TABLE IF NOT EXISTS notifications (
                    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id TEXT NOT NULL,
                    notification_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    read_status INTEGER DEFAULT 0,
                    priority TEXT DEFAULT 'normal',
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)
            
            # Ödeme kayıtları
            await db.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_type TEXT NOT NULL,
                    payment_method TEXT,
                    reference_id TEXT,
                    payment_date TEXT DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'completed',
                    notes TEXT,
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)
            
            # Aktivite log'u
            await db.execute("""
                CREATE TABLE IF NOT EXISTS activity_log (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id TEXT,
                    action TEXT NOT NULL,
                    details TEXT,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    ip_address TEXT
                )
            """)
            
            # İndeksler oluştur (performans için)
            await db.execute("CREATE INDEX IF NOT EXISTS idx_loans_member ON loans(member_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_loans_isbn ON loans(isbn)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_loans_status ON loans(status)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_reservations_member ON reservations(member_id)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_books_genre ON books(genre)")
            await db.execute("CREATE INDEX IF NOT EXISTS idx_books_author ON books(author)")
            
            await db.commit()
    
    # ==================== KİTAP İŞLEMLERİ ====================
    
    async def add_book(self, book_data: Dict) -> Dict:
        """Gelişmiş kitap ekleme"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute("""
                    INSERT INTO books 
                    (isbn, title, author, publisher, year, genre, pages, language, 
                     total_copies, available_copies, description, cover_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    book_data['isbn'],
                    book_data['title'],
                    book_data['author'],
                    book_data.get('publisher'),
                    book_data.get('year'),
                    book_data.get('genre'),
                    book_data.get('pages'),
                    book_data.get('language', 'Turkish'),
                    book_data.get('copies', 1),
                    book_data.get('copies', 1),
                    book_data.get('description'),
                    book_data.get('cover_url')
                ))
                await db.commit()
                
                # Log aktivite
                await self._log_activity(db, None, "BOOK_ADDED", 
                    f"New book added: {book_data['title']}")
                
                return {"success": True, "message": "Kitap başarıyla eklendi"}
            except aiosqlite.IntegrityError:
                return {"success": False, "error": "Bu ISBN zaten kayıtlı"}
    
    async def search_books(self, query: str, search_type: str = "title", 
                          filters: Dict = None) -> List[Dict]:
        """Gelişmiş arama - filtrelerle"""
        async with aiosqlite.connect(self.db_path) as db:
            # Base query
            sql = "SELECT * FROM books WHERE 1=1"
            params = []
            
            # Arama kriteri
            if query:
                if search_type == "title":
                    sql += " AND title LIKE ?"
                    params.append(f"%{query}%")
                elif search_type == "author":
                    sql += " AND author LIKE ?"
                    params.append(f"%{query}%")
                elif search_type == "isbn":
                    sql += " AND isbn LIKE ?"
                    params.append(f"%{query}%")
                elif search_type == "genre":
                    sql += " AND genre = ?"
                    params.append(query)
            
            # Filtreler
            if filters:
                if filters.get('min_rating'):
                    sql += " AND rating >= ?"
                    params.append(filters['min_rating'])
                
                if filters.get('available_only'):
                    sql += " AND available_copies > 0"
                
                if filters.get('year_from'):
                    sql += " AND year >= ?"
                    params.append(filters['year_from'])
                
                if filters.get('year_to'):
                    sql += " AND year <= ?"
                    params.append(filters['year_to'])
                
                if filters.get('genre'):
                    sql += " AND genre = ?"
                    params.append(filters['genre'])
                
                # Sıralama
                sort_by = filters.get('sort_by', 'title')
                if sort_by in ['title', 'author', 'year', 'rating', 'total_borrows']:
                    sql += f" ORDER BY {sort_by}"
            
            cursor = await db.execute(sql, params)
            rows = await cursor.fetchall()
            
            return [
                {
                    'isbn': row[0],
                    'title': row[1],
                    'author': row[2],
                    'publisher': row[3],
                    'year': row[4],
                    'genre': row[5],
                    'pages': row[6],
                    'language': row[7],
                    'total_copies': row[8],
                    'available_copies': row[9],
                    'rating': row[10],
                    'rating_count': row[11],
                    'total_borrows': row[12],
                    'description': row[13],
                    'cover_url': row[14]
                }
                for row in rows
            ]
    
    async def get_book_details(self, isbn: str) -> Dict:
        """Detaylı kitap bilgisi"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT b.*, 
                       COUNT(DISTINCT l.member_id) as unique_readers,
                       AVG(l.rating) as avg_loan_rating
                FROM books b
                LEFT JOIN loans l ON b.isbn = l.isbn
                WHERE b.isbn = ?
                GROUP BY b.isbn
            """, (isbn,))
            
            row = await cursor.fetchone()
            if not row:
                return None
            
            # Son yorumlar
            cursor = await db.execute("""
                SELECT m.name, l.rating, l.review, l.return_date
                FROM loans l
                JOIN members m ON l.member_id = m.member_id
                WHERE l.isbn = ? AND l.review IS NOT NULL
                ORDER BY l.return_date DESC
                LIMIT 5
            """, (isbn,))
            
            reviews = await cursor.fetchall()
            
            return {
                'isbn': row[0],
                'title': row[1],
                'author': row[2],
                'publisher': row[3],
                'year': row[4],
                'genre': row[5],
                'pages': row[6],
                'language': row[7],
                'total_copies': row[8],
                'available_copies': row[9],
                'rating': row[10],
                'rating_count': row[11],
                'total_borrows': row[12],
                'description': row[13],
                'cover_url': row[14],
                'unique_readers': row[17],
                'reviews': [
                    {
                        'member_name': r[0],
                        'rating': r[1],
                        'review': r[2],
                        'date': r[3]
                    }
                    for r in reviews
                ]
            }
    
    async def get_all_books(self, limit: int = 50) -> List[Dict]:
        """Tüm kitapları listele"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT * FROM books LIMIT ?",
                (limit,)
            )
            rows = await cursor.fetchall()
            
            return [
                {
                    'isbn': row[0],
                    'title': row[1],
                    'author': row[2],
                    'publisher': row[3],
                    'year': row[4],
                    'genre': row[5],
                    'pages': row[6],
                    'language': row[7],
                    'total_copies': row[8],
                    'available_copies': row[9],
                    'rating': row[10],
                    'rating_count': row[11],
                    'total_borrows': row[12],
                    'description': row[13],
                    'cover_url': row[14]
                }
                for row in rows
            ]
    
    # ==================== ÜYE İŞLEMLERİ ====================
    
    async def register_member(self, member_data: Dict) -> Dict:
        """Yeni üye kaydı"""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                # Üyelik süresi hesapla
                if member_data.get('membership_type') == 'premium':
                    expires = (datetime.now() + timedelta(days=365)).isoformat()
                elif member_data.get('membership_type') == 'student':
                    expires = (datetime.now() + timedelta(days=180)).isoformat()
                else:
                    expires = (datetime.now() + timedelta(days=365)).isoformat()
                
                # Preferred genres JSON'a çevir
                preferred_genres = json.dumps(member_data.get('preferred_genres', []))
                
                await db.execute("""
                    INSERT INTO members 
                    (member_id, name, email, phone, address, membership_type, 
                     membership_expires, preferred_genres)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    member_data['member_id'],
                    member_data['name'],
                    member_data['email'],
                    member_data.get('phone'),
                    member_data.get('address'),
                    member_data.get('membership_type', 'standard'),
                    expires,
                    preferred_genres
                ))
                await db.commit()
                
                await self._log_activity(db, member_data['member_id'], 
                    "MEMBER_REGISTERED", f"New member: {member_data['name']}")
                
                return {"success": True, "message": "Üye başarıyla kayıt oldu"}
            except aiosqlite.IntegrityError:
                return {"success": False, "error": "Bu email veya ID zaten kayıtlı"}
    
    async def get_member_profile(self, member_id: str) -> Dict:
        """Üye profili ve detayları"""
        async with aiosqlite.connect(self.db_path) as db:
            # Temel bilgiler
            cursor = await db.execute(
                "SELECT * FROM members WHERE member_id = ?",
                (member_id,)
            )
            row = await cursor.fetchone()
            
            if not row:
                return None
            
            # Aktif ödünçler
            cursor = await db.execute("""
                SELECT l.loan_id, l.isbn, b.title, b.author, l.loan_date, l.due_date, 
                       l.renewal_count, l.fine_amount
                FROM loans l
                JOIN books b ON l.isbn = b.isbn
                WHERE l.member_id = ? AND l.status = 'active'
                ORDER BY l.due_date
            """, (member_id,))
            
            active_loans = await cursor.fetchall()
            
            # Geçmiş
            cursor = await db.execute("""
                SELECT COUNT(*), AVG(rating)
                FROM loans
                WHERE member_id = ? AND status = 'returned'
            """, (member_id,))
            
            history = await cursor.fetchone()
            
            # Bildirimler
            cursor = await db.execute("""
                SELECT notification_id, notification_type, title, message, 
                       created_at, read_status
                FROM notifications
                WHERE member_id = ?
                ORDER BY created_at DESC
                LIMIT 10
            """, (member_id,))
            
            notifications = await cursor.fetchall()
            
            # Rezervasyonlar
            cursor = await db.execute("""
                SELECT r.reservation_id, r.isbn, b.title, b.author, 
                       r.reservation_date, r.expiry_date, r.status
                FROM reservations r
                JOIN books b ON r.isbn = b.isbn
                WHERE r.member_id = ? AND r.status = 'active'
                ORDER BY r.reservation_date
            """, (member_id,))
            
            reservations = await cursor.fetchall()
            
            return {
                'member_id': row[0],
                'name': row[1],
                'email': row[2],
                'phone': row[3],
                'address': row[4],
                'join_date': row[5],
                'membership_type': row[6],
                'membership_expires': row[7],
                'active': row[8],
                'total_books_borrowed': row[9],
                'current_books': row[10],
                'late_returns': row[11],
                'total_fines': row[12],
                'paid_fines': row[13],
                'unpaid_fines': row[12] - row[13],
                'credit_score': row[14],
                'preferred_genres': json.loads(row[15]) if row[15] else [],
                'last_activity': row[16],
                'active_loans': [
                    {
                        'loan_id': loan[0],
                        'isbn': loan[1],
                        'title': loan[2],
                        'author': loan[3],
                        'loan_date': loan[4],
                        'due_date': loan[5],
                        'renewal_count': loan[6],
                        'fine_amount': loan[7]
                    }
                    for loan in active_loans
                ],
                'reading_stats': {
                    'total_read': history[0] or 0,
                    'avg_rating': round(history[1], 2) if history[1] else 0
                },
                'notifications': [
                    {
                        'id': notif[0],
                        'type': notif[1],
                        'title': notif[2],
                        'message': notif[3],
                        'created_at': notif[4],
                        'read': bool(notif[5])
                    }
                    for notif in notifications
                ],
                'reservations': [
                    {
                        'reservation_id': res[0],
                        'isbn': res[1],
                        'title': res[2],
                        'author': res[3],
                        'reservation_date': res[4],
                        'expiry_date': res[5],
                        'status': res[6]
                    }
                    for res in reservations
                ]
            }
    
    async def get_all_members(self, active_only: bool = False) -> List[Dict]:
        """Tüm üyeleri listele"""
        async with aiosqlite.connect(self.db_path) as db:
            sql = "SELECT * FROM members"
            if active_only:
                sql += " WHERE active = 1"
            
            cursor = await db.execute(sql)
            rows = await cursor.fetchall()
            
            return [
                {
                    'member_id': row[0],
                    'name': row[1],
                    'email': row[2],
                    'phone': row[3],
                    'membership_type': row[6],
                    'active': bool(row[8]),
                    'current_books': row[10],
                    'credit_score': row[14]
                }
                for row in rows
            ]
    
    # ==================== ÖDÜNÇ ALMA İŞLEMLERİ ====================
    
    async def borrow_book(self, isbn: str, member_id: str, days: int = 14) -> Dict:
        """Kitap ödünç ver"""
        async with aiosqlite.connect(self.db_path) as db:
            # Kitap kontrolü
            cursor = await db.execute(
                "SELECT available_copies, title FROM books WHERE isbn = ?",
                (isbn,)
            )
            book = await cursor.fetchone()
            
            if not book:
                return {"success": False, "error": "Kitap bulunamadı"}
            
            if book[0] <= 0:
                return {"success": False, "error": "Kitap müsait değil"}
            
            # Üye kontrolü
            cursor = await db.execute("""
                SELECT current_books, credit_score, membership_type
                FROM members WHERE member_id = ?
            """, (member_id,))
            member = await cursor.fetchone()
            
            if not member:
                return {"success": False, "error": "Üye bulunamadı"}
            
            # Limit kontrolü
            membership_type = member[2]
            max_books = 5 if membership_type == 'premium' else 3
            
            if member[0] >= max_books:
                return {"success": False, "error": f"Maksimum {max_books} kitap ödünç alınabilir"}
            
            # Kredi skoru kontrolü
            if member[1] < 50:
                return {"success": False, "error": "Kredi skoru çok düşük"}
            
            # Ödünç kaydı oluştur
            loan_date = datetime.now().isoformat()
            due_date = (datetime.now() + timedelta(days=days)).isoformat()
            
            await db.execute("""
                INSERT INTO loans (isbn, member_id, loan_date, due_date, status)
                VALUES (?, ?, ?, ?, 'active')
            """, (isbn, member_id, loan_date, due_date))
            
            # Kitap stok güncelle
            await db.execute("""
                UPDATE books 
                SET available_copies = available_copies - 1,
                    total_borrows = total_borrows + 1
                WHERE isbn = ?
            """, (isbn,))
            
            # Üye istatistik güncelle
            await db.execute("""
                UPDATE members
                SET current_books = current_books + 1,
                    total_books_borrowed = total_books_borrowed + 1,
                    last_activity = ?
                WHERE member_id = ?
            """, (datetime.now().isoformat(), member_id))
            
            await db.commit()
            
            # Bildirim oluştur
            await self._create_notification(
                db, member_id, 'LOAN',
                'Kitap Ödünç Verildi',
                f"{book[1]} kitabını {days} gün için ödünç aldınız. İade tarihi: {due_date[:10]}"
            )
            
            await self._log_activity(db, member_id, "BOOK_BORROWED", 
                f"Borrowed: {book[1]}")
            
            return {
                "success": True,
                "message": "Kitap başarıyla ödünç verildi",
                "due_date": due_date
            }
    
    async def return_book(self, isbn: str, member_id: str, 
                         rating: int = None, review: str = None) -> Dict:
        """Kitap iade et"""
        async with aiosqlite.connect(self.db_path) as db:
            # Aktif ödünç kaydı bul
            cursor = await db.execute("""
                SELECT loan_id, due_date, b.title
                FROM loans l
                JOIN books b ON l.isbn = b.isbn
                WHERE l.isbn = ? AND l.member_id = ? AND l.status = 'active'
            """, (isbn, member_id))
            
            loan = await cursor.fetchone()
            if not loan:
                return {"success": False, "error": "Aktif ödünç kaydı bulunamadı"}
            
            loan_id = loan[0]
            due_date = datetime.fromisoformat(loan[1])
            book_title = loan[2]
            
            # Gecikme hesapla
            return_date = datetime.now()
            late_days = max(0, (return_date - due_date).days)
            fine_amount = late_days * 2.0  # Günlük 2 TL ceza
            
            # İade kaydı güncelle
            await db.execute("""
                UPDATE loans
                SET return_date = ?,
                    status = 'returned',
                    late_days = ?,
                    fine_amount = ?,
                    rating = ?,
                    review = ?
                WHERE loan_id = ?
            """, (return_date.isoformat(), late_days, fine_amount, rating, review, loan_id))
            
            # Kitap stok güncelle
            await db.execute("""
                UPDATE books
                SET available_copies = available_copies + 1
                WHERE isbn = ?
            """, (isbn,))
            
            # Rating güncelle
            if rating:
                cursor = await db.execute("""
                    SELECT rating, rating_count FROM books WHERE isbn = ?
                """, (isbn,))
                book_rating = await cursor.fetchone()
                
                new_count = book_rating[1] + 1
                new_rating = ((book_rating[0] * book_rating[1]) + rating) / new_count
                
                await db.execute("""
                    UPDATE books
                    SET rating = ?, rating_count = ?
                    WHERE isbn = ?
                """, (new_rating, new_count, isbn))
            
            # Üye güncelle
            await db.execute("""
                UPDATE members
                SET current_books = current_books - 1,
                    total_fines = total_fines + ?,
                    late_returns = late_returns + ?,
                    last_activity = ?
                WHERE member_id = ?
            """, (fine_amount, 1 if late_days > 0 else 0, 
                  datetime.now().isoformat(), member_id))
            
            # Kredi skoru ayarla
            if late_days == 0:
                await self._adjust_credit_score(db, member_id, 5)
            elif late_days <= 3:
                await self._adjust_credit_score(db, member_id, -5)
            else:
                await self._adjust_credit_score(db, member_id, -10)
            
            await db.commit()
            
            # Bildirimler
            if fine_amount > 0:
                await self._create_notification(
                    db, member_id, 'FINE',
                    'Gecikme Cezası',
                    f"{book_title} kitabı {late_days} gün gecikmeyle iade edildi. Ceza: {fine_amount:.2f} TL"
                )
            
            await self._log_activity(db, member_id, "BOOK_RETURNED", 
                f"Returned: {book_title}")
            
            # Bekleme listesini bilgilendir
            await self._notify_waitlist(db, isbn)
            
            return {
                "success": True,
                "message": "Kitap basariyla iade edildi",
                "late_days": late_days,
                "fine_amount": fine_amount
            }
    
    async def renew_loan(self, isbn: str, member_id: str) -> Dict:
        """Ödünç süresini uzat"""
        async with aiosqlite.connect(self.db_path) as db:
            # Ödünç kaydı bul
            cursor = await db.execute("""
                SELECT loan_id, renewal_count, due_date, b.title
                FROM loans l
                JOIN books b ON l.isbn = b.isbn
                WHERE l.isbn = ? AND l.member_id = ? AND l.status = 'active'
            """, (isbn, member_id))
            
            loan = await cursor.fetchone()
            if not loan:
                return {"success": False, "error": "Aktif ödünç kaydı bulunamadı"}
            
            # Yenileme limiti kontrolü
            max_renewals = 2
            if loan[1] >= max_renewals:
                return {"success": False, "error": f"Maksimum {max_renewals} kez yenilenebilir"}
            
            # Rezervasyon kontrolü
            cursor = await db.execute("""
                SELECT COUNT(*) FROM reservations
                WHERE isbn = ? AND status = 'active'
            """, (isbn,))
            
            if (await cursor.fetchone())[0] > 0:
                return {"success": False, "error": "Kitap rezerve edilmis, yenilenemez"}
            
            # Yeni tarih hesapla
            due_date = datetime.fromisoformat(loan[2])
            new_due_date = due_date + timedelta(days=14)
            
            # Güncelle
            await db.execute("""
                UPDATE loans
                SET due_date = ?,
                    renewal_count = renewal_count + 1
                WHERE loan_id = ?
            """, (new_due_date.isoformat(), loan[0]))
            
            await db.commit()
            
            await self._create_notification(
                db, member_id, 'RENEWAL',
                'Odunc Suresı Uzatildi',
                f"{loan[3]} kitabının iade tarihi uzatildi. Yeni tarih: {new_due_date.strftime('%Y-%m-%d')}"
            )
            
            return {
                "success": True,
                "message": "Ödünç süresi uzatıldı",
                "new_due_date": new_due_date.isoformat()
            }
    
    # ==================== REZERVASYON ====================
    
    async def reserve_book(self, isbn: str, member_id: str) -> Dict:
        """Kitap rezervasyonu yap"""
        async with aiosqlite.connect(self.db_path) as db:
            # Kitap kontrolü
            cursor = await db.execute("""
                SELECT available_copies, title
                FROM books WHERE isbn = ?
            """, (isbn,))
            
            book = await cursor.fetchone()
            if not book:
                return {"success": False, "error": "Kitap bulunamadı"}
            
            if book[0] > 0:
                return {"success": False, "error": "Kitap müsait, direkt ödünç alabilirsiniz"}
            
            # Mevcut rezervasyon kontrolü
            cursor = await db.execute("""
                SELECT COUNT(*) FROM reservations
                WHERE isbn = ? AND member_id = ? AND status = 'active'
            """, (isbn, member_id))
            
            if (await cursor.fetchone())[0] > 0:
                return {"success": False, "error": "Zaten rezerve ettiniz"}
            
            # Rezervasyon oluştur
            expiry = (datetime.now() + timedelta(days=30)).isoformat()
            
            await db.execute("""
                INSERT INTO reservations (isbn, member_id, expiry_date)
                VALUES (?, ?, ?)
            """, (isbn, member_id, expiry))
            
            await db.commit()
            
            # Sıradaki numarayı hesapla
            cursor = await db.execute("""
                SELECT COUNT(*) FROM reservations
                WHERE isbn = ? AND status = 'active'
            """, (isbn,))
            
            queue_position = (await cursor.fetchone())[0]
            
            await self._create_notification(
                db, member_id, 'RESERVATION',
                'Rezervasyon Oluşturuldu',
                f"{book[1]} kitabı için rezervasyon oluşturuldu. Sira: {queue_position}"
            )
            
            return {
                "success": True,
                "message": "Rezervasyon basariyla olusturuldu",
                "queue_position": queue_position
            }
    
    async def cancel_reservation(self, isbn: str, member_id: str) -> Dict:
        """Rezervasyonu iptal et"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE reservations
                SET status = 'cancelled'
                WHERE isbn = ? AND member_id = ? AND status = 'active'
            """, (isbn, member_id))
            
            if db.total_changes == 0:
                return {"success": False, "error": "Aktif rezervasyon bulunamadı"}
            
            await db.commit()
            return {"success": True, "message": "Rezervasyon iptal edildi"}
    
    # ==================== ÖDEME ====================
    
    async def record_payment(self, member_id: str, amount: float, 
                            payment_type: str, payment_method: str = "cash") -> Dict:
        """Ödeme kaydı"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO payments (member_id, amount, payment_type, payment_method)
                VALUES (?, ?, ?, ?)
            """, (member_id, amount, payment_type, payment_method))
            
            # Eğer ceza ödemesiyse, üye bilgilerini güncelle
            if payment_type == 'fine':
                await db.execute("""
                    UPDATE members
                    SET paid_fines = paid_fines + ?
                    WHERE member_id = ?
                """, (amount, member_id))
                
                # İlgili loan kaydını güncelle
                await db.execute("""
                    UPDATE loans
                    SET fine_paid = 1
                    WHERE member_id = ? AND fine_amount <= ? AND fine_paid = 0
                    ORDER BY return_date DESC
                    LIMIT 1
                """, (member_id, amount))
            
            await db.commit()
            
            return {"success": True, "message": "Ödeme kaydedildi"}
    
    # ==================== İSTATİSTİKLER & RAPORLAR ====================
    
    async def get_popular_books(self, limit: int = 10, days: int = 30) -> List[Dict]:
        """Popüler kitaplar"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT b.isbn, b.title, b.author, b.genre, b.rating,
                       COUNT(l.loan_id) as recent_loans
                FROM books b
                LEFT JOIN loans l ON b.isbn = l.isbn 
                    AND l.loan_date > datetime('now', '-' || ? || ' days')
                GROUP BY b.isbn
                HAVING recent_loans > 0
                ORDER BY recent_loans DESC, b.rating DESC
                LIMIT ?
            """, (days, limit))
            
            rows = await cursor.fetchall()
            return [
                {
                    'isbn': row[0],
                    'title': row[1],
                    'author': row[2],
                    'genre': row[3],
                    'rating': round(row[4], 2),
                    'recent_loans': row[5]
                }
                for row in rows
            ]
    
    async def get_recommendations(self, member_id: str, limit: int = 5) -> List[Dict]:
        """Kişiselleştirilmiş öneriler"""
        async with aiosqlite.connect(self.db_path) as db:
            # Üyenin tercih ettiği türleri al
            cursor = await db.execute("""
                SELECT preferred_genres FROM members WHERE member_id = ?
            """, (member_id,))
            
            result = await cursor.fetchone()
            if not result or not result[0]:
                # Tercih yoksa popüler kitapları öner
                return await self.get_popular_books(limit)
            
            preferred_genres = json.loads(result[0])
            
            # Henüz okumadığı, tercih ettiği türlerden kitaplar
            placeholders = ','.join('?' * len(preferred_genres))
            cursor = await db.execute(f"""
                SELECT b.isbn, b.title, b.author, b.genre, b.rating, b.total_borrows
                FROM books b
                WHERE b.genre IN ({placeholders})
                  AND b.isbn NOT IN (
                      SELECT isbn FROM loans WHERE member_id = ?
                  )
                  AND b.available_copies > 0
                ORDER BY b.rating DESC, b.total_borrows DESC
                LIMIT ?
            """, (*preferred_genres, member_id, limit))
            
            rows = await cursor.fetchall()
            return [
                {
                    'isbn': row[0],
                    'title': row[1],
                    'author': row[2],
                    'genre': row[3],
                    'rating': round(row[4], 2),
                    'total_borrows': row[5],
                    'reason': f"'{row[3]}' turunu seviyorsunuz"
                }
                for row in rows
            ]
    
    async def get_library_stats(self) -> Dict:
        """Kütüphane genel istatistikleri"""
        async with aiosqlite.connect(self.db_path) as db:
            stats = {}
            
            # Kitap istatistikleri
            cursor = await db.execute("""
                SELECT 
                    COUNT(DISTINCT isbn) as total_books,
                    SUM(total_copies) as total_copies,
                    SUM(available_copies) as available_copies,
                    AVG(rating) as avg_rating
                FROM books
            """)
            row = await cursor.fetchone()
            stats['books'] = {
                'total_titles': row[0] or 0,
                'total_copies': row[1] or 0,
                'available': row[2] or 0,
                'on_loan': (row[1] or 0) - (row[2] or 0),
                'avg_rating': round(row[3], 2) if row[3] else 0
            }
            
            # Üye istatistikleri
            cursor = await db.execute("""
                SELECT 
                    COUNT(*) as total_members,
                    SUM(CASE WHEN active = 1 THEN 1 ELSE 0 END) as active_members,
                    AVG(credit_score) as avg_credit_score
                FROM members
            """)
            row = await cursor.fetchone()
            stats['members'] = {
                'total': row[0] or 0,
                'active': row[1] or 0,
                'avg_credit_score': round(row[2], 2) if row[2] else 0
            }
            
            # Ödünç istatistikleri
            cursor = await db.execute("""
                SELECT 
                    COUNT(*) as total_loans,
                    SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active_loans,
                    SUM(fine_amount) as total_fines,
                    SUM(CASE WHEN fine_paid = 1 THEN fine_amount ELSE 0 END) as paid_fines
                FROM loans
            """)
            row = await cursor.fetchone()
            stats['loans'] = {
                'total_all_time': row[0] or 0,
                'currently_active': row[1] or 0,
                'total_fines': round(row[2], 2) if row[2] else 0,
                'paid_fines': round(row[3], 2) if row[3] else 0,
                'unpaid_fines': round((row[2] or 0) - (row[3] or 0), 2)
            }
            
            # Güncel aktivite
            cursor = await db.execute("""
                SELECT COUNT(*) FROM loans
                WHERE loan_date > datetime('now', '-7 days')
            """)
            stats['activity'] = {
                'loans_last_7_days': (await cursor.fetchone())[0]
            }
            
            # En popüler tür
            cursor = await db.execute("""
                SELECT genre, COUNT(*) as count
                FROM loans l
                JOIN books b ON l.isbn = b.isbn
                WHERE l.loan_date > datetime('now', '-30 days')
                GROUP BY genre
                ORDER BY count DESC
                LIMIT 1
            """)
            row = await cursor.fetchone()
            stats['trends'] = {
                'most_popular_genre': row[0] if row else 'N/A',
                'genre_loan_count': row[1] if row else 0
            }
            
            return stats
    
    async def get_overdue_report(self) -> List[Dict]:
        """Geciken kitaplar raporu"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT 
                    l.loan_id,
                    b.title,
                    b.author,
                    m.name,
                    m.email,
                    m.phone,
                    l.loan_date,
                    l.due_date,
                    julianday('now') - julianday(l.due_date) as days_overdue,
                    (julianday('now') - julianday(l.due_date)) * 2 as fine_amount,
                    m.credit_score
                FROM loans l
                JOIN books b ON l.isbn = b.isbn
                JOIN members m ON l.member_id = m.member_id
                WHERE l.status = 'active' AND l.due_date < datetime('now')
                ORDER BY days_overdue DESC
            """)
            
            rows = await cursor.fetchall()
            return [
                {
                    'loan_id': row[0],
                    'book_title': row[1],
                    'book_author': row[2],
                    'member_name': row[3],
                    'member_email': row[4],
                    'member_phone': row[5],
                    'loan_date': row[6],
                    'due_date': row[7],
                    'days_overdue': int(row[8]),
                    'fine_amount': round(row[9], 2),
                    'credit_score': row[10]
                }
                for row in rows
            ]
    
    # ==================== YARDIMCI FONKSİYONLAR ====================
    
    async def _log_activity(self, db, member_id: Optional[str], 
                           action: str, details: str):
        """Aktivite log'u"""
        await db.execute("""
            INSERT INTO activity_log (member_id, action, details)
            VALUES (?, ?, ?)
        """, (member_id, action, details))
    
    async def _create_notification(self, db, member_id: str, 
                                   notification_type: str, 
                                   title: str, message: str):
        """Bildirim oluştur"""
        await db.execute("""
            INSERT INTO notifications (member_id, notification_type, title, message)
            VALUES (?, ?, ?, ?)
        """, (member_id, notification_type, title, message))
    
    async def _adjust_credit_score(self, db, member_id: str, adjustment: int):
        """Kredi skoru güncelle"""
        await db.execute("""
            UPDATE members
            SET credit_score = MAX(0, MIN(100, credit_score + ?))
            WHERE member_id = ?
        """, (adjustment, member_id))
    
    async def _get_membership_type(self, db, member_id: str) -> str:
        """Üyelik tipini al"""
        cursor = await db.execute(
            "SELECT membership_type FROM members WHERE member_id = ?",
            (member_id,)
        )
        result = await cursor.fetchone()
        return result[0] if result else 'standard'
    
    async def _notify_waitlist(self, db, isbn: str):
        """Bekleyenleri bilgilendir"""
        cursor = await db.execute("""
            SELECT r.member_id, b.title
            FROM reservations r
            JOIN books b ON r.isbn = b.isbn
            WHERE r.isbn = ? AND r.status = 'active'
            ORDER BY r.reservation_date
            LIMIT 1
        """, (isbn,))
        
        result = await cursor.fetchone()
        if result:
            await self._create_notification(
                db, result[0], 'AVAILABLE',
                'Kitap müsait!',
                f"{result[1]} artık müsait. 48 saat içerisinde ödünç alabilirsiniz."
            )