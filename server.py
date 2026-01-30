import asyncio
import json
from typing import Any
from datetime import datetime
import aiosqlite

from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from database import AdvancedLibraryDB

# Server ve database
server = Server("advanced-library-system")
db = AdvancedLibraryDB()


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """Tüm tool'ları listele"""
    return [
        # ==================== KITAP YÖNETİMİ ====================
        Tool(
            name="add_book",
            description="Kütüphaneye detaylı kitap ekle",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "ISBN numarasi"},
                    "title": {"type": "string", "description": "Kitap basligi"},
                    "author": {"type": "string", "description": "Yazar adi"},
                    "publisher": {"type": "string", "description": "Yayınevi"},
                    "year": {"type": "integer", "description": "Yayın yılı"},
                    "genre": {
                        "type": "string",
                        "enum": ["Roman", "Bilim Kurgu", "Fantastik", "Polisiye", 
                                "Tarih", "Biyografi", "Siir", "Deneme", "Cocuk"],
                        "description": "Kitap türü"
                    },
                    "pages": {"type": "integer", "description": "Sayfa sayısı"},
                    "language": {"type": "string", "default": "Turkish", "description": "Dil"},
                    "copies": {"type": "integer", "default": 1, "description": "Kopya sayısı"},
                    "description": {"type": "string", "description": "Kitap açıklaması"},
                    "cover_url": {"type": "string", "description": "Kapak resmi URL"}
                },
                "required": ["isbn", "title", "author"]
            }
        ),
        
        Tool(
            name="search_books",
            description="Gelişmiş kitap arama - filtreler ve sıralama ile",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Arama kelimesi"},
                    "search_type": {
                        "type": "string",
                        "enum": ["title", "author", "isbn", "genre"],
                        "default": "title"
                    },
                    "min_rating": {"type": "number", "description": "Minimum puan (0-5)"},
                    "available_only": {"type": "boolean", "description": "Sadece müsait kitaplar"},
                    "year_from": {"type": "integer", "description": "Başlangıç yılı"},
                    "year_to": {"type": "integer", "description": "Bitiş yılı"},
                    "genre": {"type": "string", "description": "Belirli bir tür"},
                    "sort_by": {
                        "type": "string",
                        "enum": ["title", "author", "year", "rating", "total_borrows"],
                        "default": "title"
                    }
                },
                "required": ["query"]
            }
        ),
        
        Tool(
            name="get_book_details",
            description="Kitap detayları ve istatistikleri",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "ISBN numarasi"}
                },
                "required": ["isbn"]
            }
        ),
        
        Tool(
            name="get_all_books",
            description="Tüm kitapları listele",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "default": 50, "description": "Maksimum sonuç"}
                }
            }
        ),
        
        # ==================== ÜYE YÖNETİMİ ====================
        Tool(
            name="register_member",
            description="Yeni üye kaydı oluştur",
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {
                        "type": "string",
                        "pattern": "^MEM[0-9]{6}$",
                        "description": "Uye ID (ornek: MEM000001)"
                    },
                    "name": {"type": "string", "description": "Ad soyad"},
                    "email": {"type": "string", "format": "email", "description": "Email adresi"},
                    "phone": {"type": "string", "description": "Telefon"},
                    "address": {"type": "string", "description": "Adres"},
                    "membership_type": {
                        "type": "string",
                        "enum": ["standard", "premium", "student"],
                        "default": "standard",
                        "description": "Uyelik tipi"
                    },
                    "preferred_genres": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tercih edilen turler"
                    }
                },
                "required": ["member_id", "name", "email"]
            }
        ),
        
        Tool(
            name="get_member_profile",
            description="Üye profili ve detaylı bilgiler",
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {"type": "string", "description": "Uye ID"}
                },
                "required": ["member_id"]
            }
        ),
        
        # ==================== ÖDÜNÇ ALMA ====================
        Tool(
            name="borrow_book",
            description="Kitap ödünç ver - kontroller ve bildirimlerle",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "Kitap ISBN"},
                    "member_id": {"type": "string", "description": "Uye ID"},
                    "days": {
                        "type": "integer",
                        "default": 14,
                        "minimum": 7,
                        "maximum": 30,
                        "description": "Ödünç süresi (gun)"
                    }
                },
                "required": ["isbn", "member_id"]
            }
        ),
        
        Tool(
            name="return_book",
            description="Kitap iade et - rating ve review ile",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "Kitap ISBN"},
                    "member_id": {"type": "string", "description": "Uye ID"},
                    "rating": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 5,
                        "description": "Puan (1-5)"
                    },
                    "review": {"type": "string", "description": "Yorum"}
                },
                "required": ["isbn", "member_id"]
            }
        ),
        
        Tool(
            name="renew_loan",
            description="Ödünç süresini uzat",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "Kitap ISBN"},
                    "member_id": {"type": "string", "description": "Uye ID"}
                },
                "required": ["isbn", "member_id"]
            }
        ),
        
        # ==================== REZERVASYON ====================
        Tool(
            name="reserve_book",
            description="Müsait olmayan kitap için rezervasyon yap",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "Kitap ISBN"},
                    "member_id": {"type": "string", "description": "Uye ID"}
                },
                "required": ["isbn", "member_id"]
            }
        ),
        
        Tool(
            name="cancel_reservation",
            description="Rezervasyonu iptal et",
            inputSchema={
                "type": "object",
                "properties": {
                    "isbn": {"type": "string", "description": "Kitap ISBN"},
                    "member_id": {"type": "string", "description": "Uye ID"}
                },
                "required": ["isbn", "member_id"]
            }
        ),
        
        # ==================== RAPORLAR & İSTATİSTİKLER ====================
        Tool(
            name="get_popular_books",
            description="Popüler kitapları listele",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "default": 10, "description": "Sonuç sayısı"},
                    "days": {"type": "integer", "default": 30, "description": "Son X gun"}
                }
            }
        ),
        
        Tool(
            name="get_recommendations",
            description="Üye için kişiselleştirilmiş oneriler",
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {"type": "string", "description": "Uye ID"},
                    "limit": {"type": "integer", "default": 5, "description": "Öneri sayısı"}
                },
                "required": ["member_id"]
            }
        ),
        
        Tool(
            name="get_library_stats",
            description="Kütüphane genel istatistikleri"
        ),
        
        Tool(
            name="get_overdue_report",
            description="Geciken kitaplar raporu"
        ),
        
        Tool(
            name="get_all_members",
            description="Tüm üyeleri listele",
            inputSchema={
                "type": "object",
                "properties": {
                    "active_only": {"type": "boolean", "default": False}
                }
            }
        ),
        
        # ==================== ÖDEME ====================
        Tool(
            name="record_payment",
            description="Ödeme kaydı oluştur",
            inputSchema={
                "type": "object",
                "properties": {
                    "member_id": {"type": "string", "description": "Uye ID"},
                    "amount": {"type": "number", "description": "Miktar (TL)"},
                    "payment_type": {
                        "type": "string",
                        "enum": ["fine", "membership", "other"],
                        "description": "Ödeme tipi"
                    },
                    "payment_method": {
                        "type": "string",
                        "enum": ["cash", "card", "transfer"],
                        "default": "cash"
                    }
                },
                "required": ["member_id", "amount", "payment_type"]
            }
        ),
        
        # ==================== GELİŞMİŞ ====================
        Tool(
            name="bulk_import_books",
            description="Toplu kitap ekleme (JSON array)",
            inputSchema={
                "type": "object",
                "properties": {
                    "books": {
                        "type": "array",
                        "items": {"type": "object"}
                    }
                },
                "required": ["books"]
            }
        ),
        
        Tool(
            name="export_data",
            description="Veri dışa aktarma (CSV)",
            inputSchema={
                "type": "object",
                "properties": {
                    "data_type": {
                        "type": "string",
                        "enum": ["books", "members", "loans", "overdue"],
                        "description": "Dışarı aktarılacak veri tipi"
                    }
                },
                "required": ["data_type"]
            }
        ),
        
        Tool(
            name="generate_report",
            description="Özel rapor oluştur",
            inputSchema={
                "type": "object",
                "properties": {
                    "report_type": {
                        "type": "string",
                        "enum": ["monthly_activity", "member_activity", "book_popularity"],
                        "description": "Rapor tipi"
                    }
                },
                "required": ["report_type"]
            }
        ),
        
        Tool(
            name="get_financial_report",
            description="Finansal rapor - ödemeler ve cezalar",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_date": {"type": "string", "description": "Başlangıç tarihi (YYYY-MM-DD)"},
                    "end_date": {"type": "string", "description": "Bitiş tarihi (YYYY-MM-DD)"}
                }
            }
        )
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Tool çağrılarını işle"""
    try:
        # ==================== KITAP YÖNETİMİ ====================
        if name == "add_book":
            result = await db.add_book(arguments)
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] {result['message']}\nISBN: {arguments['isbn']}\nBaslik: {arguments['title']}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "search_books":
            filters = {k: v for k, v in arguments.items() if k not in ['query', 'search_type']}
            results = await db.search_books(
                arguments.get('query', ''),
                arguments.get('search_type', 'title'),
                filters if filters else None
            )
            
            if not results:
                return [TextContent(type="text", text="[INFO] Hiç kitap bulunamadı")]
            
            response = f"[SEARCH RESULTS] {len(results)} kitap bulundu\n\n"
            for book in results[:10]:
                response += f"📚 {book['title']}\n"
                response += f"   Yazar: {book['author']}\n"
                response += f"   ISBN: {book['isbn']}\n"
                response += f"   Tur: {book.get('genre', 'N/A')}\n"
                response += f"   Puan: {book['rating']:.1f}/5.0\n"
                response += f"   Müsait: {book['available_copies']}/{book['total_copies']}\n\n"
            
            if len(results) > 10:
                response += f"... ve {len(results) - 10} kitap daha"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_book_details":
            book = await db.get_book_details(arguments['isbn'])
            
            if not book:
                return [TextContent(type="text", text="[ERROR] Kitap bulunamadı")]
            
            response = f"[BOOK DETAILS]\n\n"
            response += f"📚 {book['title']}\n"
            response += f"✍️  Yazar: {book['author']}\n"
            response += f"🏢 Yayınevi: {book.get('publisher', 'N/A')}\n"
            response += f"📅 Yıl: {book.get('year', 'N/A')}\n"
            response += f"🎭 Tür: {book.get('genre', 'N/A')}\n"
            response += f"📄 Sayfa: {book.get('pages', 'N/A')}\n"
            response += f"🌍 Dil: {book.get('language', 'N/A')}\n"
            response += f"📖 ISBN: {book['isbn']}\n\n"
            response += f"📊 DURUMU\n"
            response += f"Müsait: {book['available_copies']}/{book['total_copies']}\n"
            response += f"Toplam Ödünç: {book['total_borrows']}\n"
            response += f"Farklı Okuyucu: {book.get('unique_readers', 0)}\n"
            response += f"⭐ Puan: {book['rating']:.1f}/5.0 ({book['rating_count']} oy)\n\n"
            
            if book.get('description'):
                response += f"📝 AÇIKLAMA\n{book['description']}\n\n"
            
            if book.get('reviews'):
                response += f"💬 YORUMLAR ({len(book['reviews'])})\n"
                for review in book['reviews'][:3]:
                    response += f"- {review['member_name']} ({review['rating']}/5): {review.get('review', 'Yorum yok')}\n"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_all_books":
            books = await db.get_all_books(arguments.get('limit', 50))
            
            if not books:
                return [TextContent(type="text", text="[INFO] Kütüphanede hiç kitap yok")]
            
            response = f"[ALL BOOKS] {len(books)} kitap listelendi\n\n"
            for book in books:
                response += f"📚 {book['title']} - {book['author']} ({book['available_copies']}/{book['total_copies']} musait)\n"
            
            return [TextContent(type="text", text=response)]
        
        # ==================== ÜYE YÖNETİMİ ====================
        elif name == "register_member":
            result = await db.register_member(arguments)
            
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] {result['message']}\nUye ID: {arguments['member_id']}\nAd: {arguments['name']}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "get_member_profile":
            member = await db.get_member_profile(arguments['member_id'])
            
            if not member:
                return [TextContent(type="text", text="[ERROR] Üye bulunamadı")]
            
            response = f"[MEMBER PROFILE]\n\n"
            response += f"👤 {member['name']}\n"
            response += f"🆔 {member['member_id']}\n"
            response += f"📧 {member['email']}\n"
            response += f"📱 {member.get('phone', 'N/A')}\n"
            response += f"🎫 Uyelik: {member['membership_type'].upper()}\n"
            response += f"📅 Katilim: {member['join_date'][:10]}\n\n"
            response += f"📊 İSTATİSTİKLER\n"
            response += f"Aktif Kitap: {member['current_books']}\n"
            response += f"Toplam Okunan: {member['total_books_borrowed']}\n"
            response += f"Kredi Skoru: {member['credit_score']}/100\n"
            response += f"Gecikme Sayısı: {member['late_returns']}\n"
            response += f"Toplam Ceza: {member['total_fines']:.2f} TL\n"
            response += f"Ödenmemiş: {member['unpaid_fines']:.2f} TL\n\n"
            
            if member['active_loans']:
                response += f"📚 AKTIF KİTAPLAR ({len(member['active_loans'])})\n"
                for loan in member['active_loans']:
                    response += f"- {loan['title']} (Iade: {loan['due_date'][:10]})\n"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_all_members":
            members = await db.get_all_members(arguments.get('active_only', False))
            
            if not members:
                return [TextContent(type="text", text="[INFO] Hiç üye bulunamadı")]
            
            response = f"[ALL MEMBERS] {len(members)} uye listelendi\n\n"
            for member in members:
                status = "✅" if member['active'] else "❌"
                response += f"{status} {member['name']} ({member['member_id']}) - {member['current_books']} kitap\n"
            
            return [TextContent(type="text", text=response)]
        
        # ==================== ÖDÜNÇ ALMA ====================
        elif name == "borrow_book":
            result = await db.borrow_book(
                arguments['isbn'],
                arguments['member_id'],
                arguments.get('days', 14)
            )
            
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] {result['message']}\nIade Tarihi: {result['due_date'][:10]}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "return_book":
            result = await db.return_book(
                arguments['isbn'],
                arguments['member_id'],
                arguments.get('rating'),
                arguments.get('review')
            )
            
            if result['success']:
                message = f"[SUCCESS] {result['message']}"
                if result['late_days'] > 0:
                    message += f"\nGecikme: {result['late_days']} gun"
                    message += f"\nCeza: {result['fine_amount']:.2f} TL"
                return [TextContent(type="text", text=message)]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "renew_loan":
            result = await db.renew_loan(arguments['isbn'], arguments['member_id'])
            
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] {result['message']}\nYeni Iade Tarihi: {result['new_due_date'][:10]}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        # ==================== REZERVASYON ====================
        elif name == "reserve_book":
            result = await db.reserve_book(arguments['isbn'], arguments['member_id'])
            
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] {result['message']}\nSiradaki Pozisyon: {result['queue_position']}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "cancel_reservation":
            result = await db.cancel_reservation(arguments['isbn'], arguments['member_id'])
            
            if result['success']:
                return [TextContent(type="text", text=f"[SUCCESS] {result['message']}")]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        # ==================== RAPORLAR & İSTATİSTİKLER ====================
        elif name == "get_popular_books":
            books = await db.get_popular_books(
                arguments.get('limit', 10),
                arguments.get('days', 30)
            )
            
            if not books:
                return [TextContent(type="text", text="[INFO] Hiç popüler kitap bulunamadı")]
            
            response = f"[POPULAR BOOKS] Son {arguments.get('days', 30)} Gun\n\n"
            for i, book in enumerate(books, 1):
                response += f"{i}. {book['title']} - {book['author']}\n"
                response += f"   Odunc: {book['recent_loans']} | Puan: {book['rating']}/5.0\n"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_recommendations":
            recommendations = await db.get_recommendations(
                arguments['member_id'],
                arguments.get('limit', 5)
            )
            
            if not recommendations:
                return [TextContent(type="text", text="[INFO] Öneri bulunamadı")]
            
            response = "[RECOMMENDATIONS] Size Özel Öneriler\n\n"
            for i, book in enumerate(recommendations, 1):
                response += f"{i}. {book['title']} - {book['author']}\n"
                response += f"   {book['reason']}\n"
                response += f"   Puan: {book['rating']}/5.0\n"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_library_stats":
            stats = await db.get_library_stats()
            
            response = "[LIBRARY STATISTICS]\n\n"
            response += "📚 KİTAPLAR\n"
            response += f"Farklı Kitap: {stats['books']['total_titles']}\n"
            response += f"Toplam Kopya: {stats['books']['total_copies']}\n"
            response += f"Müsait: {stats['books']['available']}\n"
            response += f"Ödünçte: {stats['books']['on_loan']}\n"
            response += f"Ort. Puan: {stats['books']['avg_rating']}/5.0\n\n"
            response += "👥 ÜYELER\n"
            response += f"Toplam: {stats['members']['total']}\n"
            response += f"Aktif: {stats['members']['active']}\n"
            response += f"Ort. Kredi: {stats['members']['avg_credit_score']}/100\n\n"
            response += "📖 ÖDÜNÇLER\n"
            response += f"Toplam: {stats['loans']['total_all_time']}\n"
            response += f"Aktif: {stats['loans']['currently_active']}\n"
            response += f"Son 7 Gun: {stats['activity']['loans_last_7_days']}\n\n"
            response += "💰 FİNANS\n"
            response += f"Toplam Ceza: {stats['loans']['total_fines']:.2f} TL\n"
            response += f"Odenen: {stats['loans']['paid_fines']:.2f} TL\n"
            response += f"Ödenmemiş: {stats['loans']['unpaid_fines']:.2f} TL\n\n"
            response += "🔥 TREND\n"
            response += f"En Popüler Tür: {stats['trends']['most_popular_genre']}\n"
            
            return [TextContent(type="text", text=response)]
        
        elif name == "get_overdue_report":
            overdue = await db.get_overdue_report()
            
            if not overdue:
                return [TextContent(type="text", text="[INFO] Geciken kitap yok")]
            
            response = f"[OVERDUE REPORT] {len(overdue)} geciken kitap\n\n"
            for item in overdue:
                response += f"📕 {item['book_title']}\n"
                response += f"   Uye: {item['member_name']} ({item['member_email']})\n"
                response += f"   Gecikme: {item['days_overdue']} gun\n"
                response += f"   Ceza: {item['fine_amount']:.2f} TL\n"
                response += f"   Kredi Skoru: {item['credit_score']}/100\n\n"
            
            return [TextContent(type="text", text=response)]
        
        # ==================== ÖDEME ====================
        elif name == "record_payment":
            result = await db.record_payment(
                arguments['member_id'],
                arguments['amount'],
                arguments['payment_type'],
                arguments.get('payment_method', 'cash')
            )
            
            if result['success']:
                return [TextContent(
                    type="text",
                    text=f"[SUCCESS] Ödeme kaydedildi\nMiktar: {arguments['amount']:.2f} TL\nYontem: {arguments.get('payment_method', 'cash')}"
                )]
            else:
                return [TextContent(type="text", text=f"[ERROR] {result['error']}")]
        
        elif name == "get_financial_report":
            # Finansal rapor
            async with aiosqlite.connect(db.db_path) as conn:
                sql = "SELECT SUM(amount), payment_method, COUNT(*) FROM payments WHERE 1=1"
                params = []
                
                if arguments.get('start_date'):
                    sql += " AND payment_date >= ?"
                    params.append(arguments['start_date'])
                
                if arguments.get('end_date'):
                    sql += " AND payment_date <= ?"
                    params.append(arguments['end_date'])
                
                sql += " GROUP BY payment_method"
                
                cursor = await conn.execute(sql, params)
                payments = await cursor.fetchall()
            
            result = "[FINANCIAL REPORT]\n\n"
            total = 0
            
            for payment in payments:
                result += f"{payment[1].upper()}: {payment[0]:.2f} TL ({payment[2]} islem)\n"
                total += payment[0]
            
            result += f"\nTOPLAM: {total:.2f} TL"
            
            return [TextContent(type="text", text=result)]
        
        # ==================== GELİŞMİŞ ====================
        elif name == "bulk_import_books":
            books = arguments['books']
            success_count = 0
            error_count = 0
            errors = []
            
            for book in books:
                result = await db.add_book(book)
                if result['success']:
                    success_count += 1
                else:
                    error_count += 1
                    errors.append(f"{book.get('title', 'Unknown')}: {result['error']}")
            
            message = f"[BULK IMPORT] Tamamlandı\nBaşarılı: {success_count}\nHata: {error_count}"
            
            if errors:
                message += "\n\nHATALAR:\n" + "\n".join(errors[:10])
                if len(errors) > 10:
                    message += f"\n... ve {len(errors) - 10} hata daha"
            
            return [TextContent(type="text", text=message)]
        
        elif name == "export_data":
            data_type = arguments['data_type']
            
            async with aiosqlite.connect(db.db_path) as conn:
                if data_type == "books":
                    cursor = await conn.execute("SELECT * FROM books")
                elif data_type == "members":
                    cursor = await conn.execute("SELECT * FROM members")
                elif data_type == "loans":
                    cursor = await conn.execute("SELECT * FROM loans")
                elif data_type == "overdue":
                    cursor = await conn.execute("""
                        SELECT * FROM loans 
                        WHERE status = 'active' AND due_date < datetime('now')
                    """)
                
                rows = await cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
            
            # CSV formatı
            csv = ",".join(columns) + "\n"
            for row in rows[:100]:  # İlk 100 satır
                csv += ",".join(str(x) if x is not None else "" for x in row) + "\n"
            
            if len(rows) > 100:
                csv += f"\n... ve {len(rows) - 100} satir daha"
            
            return [TextContent(type="text", text=f"[EXPORT CSV]\n\n{csv}")]
        
        elif name == "generate_report":
            report_type = arguments['report_type']
            
            # Basit rapor örnekleri
            if report_type == "monthly_activity":
                stats = await db.get_library_stats()
                
                result = "[MONTHLY ACTIVITY REPORT]\n\n"
                result += f"Aktif Odunc: {stats['loans']['currently_active']}\n"
                result += f"Son 7 Gun: {stats['activity']['loans_last_7_days']}\n"
                result += f"Toplam Uye: {stats['members']['total']}\n"
                
                return [TextContent(type="text", text=result)]
            
            return [TextContent(type="text", text="[INFO] Rapor hazırlanıyor...")]
        
        # Bilinmeyen tool
        return [TextContent(type="text", text=f"[ERROR] Bilinmeyen tool: {name}")]
    
    except Exception as e:
        return [TextContent(type="text", text=f"[ERROR] Hata olustu: {str(e)}")]


async def main():
    """Sunucuyu başlat"""
    # Veritabanını hazırla
    await db.init_database()
    print("[OK] Veritabanı hazır", flush=True)
    
    # Örnek veriler
    sample_books = [
        {
            "isbn": "978-0-545-01022-1",
            "title": "Harry Potter ve Felsefe Tasi",
            "author": "J.K. Rowling",
            "publisher": "YKY",
            "year": 1997,
            "genre": "Fantastik",
            "pages": 223,
            "copies": 3,
            "description": "Harry Potter serisinin ilk kitabi"
        },
        {
            "isbn": "978-0-261-10238-4",
            "title": "Yuzuklerin Efendisi: Yuzuk Kardesligi",
            "author": "J.R.R. Tolkien",
            "publisher": "Ithaki",
            "year": 1954,
            "genre": "Fantastik",
            "pages": 423,
            "copies": 2,
            "description": "Epik fantastik roman"
        },
        {
            "isbn": "978-0-7432-7356-4",
            "title": "1984",
            "author": "George Orwell",
            "publisher": "Can Yayinlari",
            "year": 1949,
            "genre": "Roman",
            "pages": 328,
            "copies": 5,
            "description": "Distopik klasik"
        }
    ]
    
    for book in sample_books:
        await db.add_book(book)
    
    # Örnek üyeler
    sample_members = [
        {
            "member_id": "MEM000001",
            "name": "Ahmet Yilmaz",
            "email": "ahmet@email.com",
            "phone": "5551234567",
            "membership_type": "premium",
            "preferred_genres": ["Fantastik", "Bilim Kurgu"]
        },
        {
            "member_id": "MEM000002",
            "name": "Ayse Kaya",
            "email": "ayse@email.com",
            "phone": "5559876543",
            "membership_type": "student",
            "preferred_genres": ["Roman", "Tarih"]
        }
    ]
    
    for member in sample_members:
        await db.register_member(member)
    
    print("[OK] Örnek veriler eklendi", flush=True)
    print("[OK] MCP Server başlatılıyor...", flush=True)
    print("[INFO] 18 gelişmiş tool hazır!", flush=True)
    
    # Sunucuyu başlat
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="advanced-library-system",
                server_version="2.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())