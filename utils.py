from typing import Dict, List
import re

def validate_isbn(isbn: str) -> bool:
    """ISBN-10 veya ISBN-13 formatını doğrulama"""
    isbn = isbn.replace("-", "").replace(" ", "")

    # ISBN-10
    if len(isbn) == 10:
        if not isbn[:-1].isdigit():
            return False
        return True
    
    #ISBN-13
    if len(isbn) == 13:
        return isbn.isdigit()
    return False

def validate_email(email: str) -> bool:
    """Email formatını doğrula"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def calculate_popularity_score(loans_count: int, rating: float, available_ratio: float) -> float:
    """Kitap popülerlik skoru hesaplama"""
    return (loans_count * 0.4) + (rating * 0.4) + ((1 - available_ratio) * 2.0)

def format_book_info(book: Dict) -> str:
    """Kitap bilgisi formatlama"""
    return f"""
📚 {book['title']}
✍️  Yazar: {book['author']}
🏢 Yayınevi: {book.get('publisher', 'Bilinmiyor')}
📅 Yıl: {book.get('year', 'Bilinmiyor')}
🎭 Tür: {book.get('genre', 'Bilinmiyor')}
📖 ISBN: {book['isbn']}
📊 Durum: {book['available_copies']}/{book['total_copies']} mevcut
⭐ Puan: {book.get('rating', 0):.1f}/5.0
    """.strip()