import streamlit as st
import asyncio
import pandas as pd
from datetime import datetime, timedelta
from database import AdvancedLibraryDB
import plotly.express as px
import plotly.graph_objects as go

# Sayfa konfigürasyonu
st.set_page_config(
    page_title="Akıllı Kütüphane Sistemi",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS stil
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stButton>button {
        width: 100%;
    }
    
    /* Metric kartlar için düzeltme */
    .metric-card {
        background-color: #1e1e1e;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #007bff;
        color: white;
    }
    
    .metric-card h2 {
        color: white !important;
        margin: 0.5rem 0;
    }
    
    .metric-card h3 {
        color: white !important;
        font-size: 2rem;
        margin: 0;
    }
    
    .metric-card p {
        color: #cccccc !important;
        margin: 0;
    }
    
    /* Expander düzeltmesi */
    .streamlit-expanderHeader {
        color: white !important;
        background-color: #262730 !important;
    }
    
    /* Genel text rengi */
    p, h1, h2, h3, h4, h5, h6, span, div {
        color: inherit;
    }
    
    /* Success/Error/Info box'lar */
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724 !important;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24 !important;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460 !important;
    }
</style>
""", unsafe_allow_html=True)

# Database bağlantısı
def get_database():
    return AdvancedLibraryDB()

db = get_database()

# Async fonksiyonlar için helper
def run_async(coro):
    """Async fonksiyonları senkron olarak çalıştır"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()

# Session state başlat
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_type = None
    st.session_state.user_id = None
    st.session_state.user_name = None

# ==================== GİRİŞ SAYFASI ====================
def login_page():
    st.title("📚 Akıllı Kütüphane Yönetim Sistemi")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Hoş Geldiniz")
        
        tab1, tab2 = st.tabs(["👤 Üye Girişi", "👨‍💼 Kütüphaneci Girişi"])
        
        with tab1:
            st.markdown("##### Üye Girişi")
            member_id = st.text_input("Üye ID", placeholder="MEM000001", key="member_login")
            
            if st.button("Giriş Yap", key="member_login_btn", type="primary"):
                if member_id:
                    # Üye kontrolü
                    member = run_async(db.get_member_profile(member_id))
                    if member:
                        st.session_state.logged_in = True
                        st.session_state.user_type = "member"
                        st.session_state.user_id = member_id
                        st.session_state.user_name = member['name']
                        st.rerun()
                    else:
                        st.error("❌ Üye bulunamadı!")
                else:
                    st.warning("⚠️ Lütfen Üye ID giriniz")
            
            st.markdown("---")
            st.info("💡 Demo için: MEM000001 veya MEM000002")
        
        with tab2:
            st.markdown("##### Kütüphaneci Girişi")
            admin_user = st.text_input("Kullanıcı Adı", placeholder="admin", key="admin_login")
            admin_pass = st.text_input("Şifre", type="password", placeholder="••••••", key="admin_pass")
            
            if st.button("Giriş Yap", key="admin_login_btn", type="primary"):
                if admin_user == "admin" and admin_pass == "admin123":
                    st.session_state.logged_in = True
                    st.session_state.user_type = "admin"
                    st.session_state.user_id = "ADMIN"
                    st.session_state.user_name = "Kütüphaneci"
                    st.rerun()
                else:
                    st.error("❌ Hatalı kullanıcı adı veya şifre!")
            
            st.markdown("---")
            st.info("💡 Demo için: admin / admin123")

# ==================== ÜYE PANELİ ====================
def member_dashboard():
    st.sidebar.title(f"👤 {st.session_state.user_name}")
    st.sidebar.markdown(f"**Üye ID:** {st.session_state.user_id}")
    
    menu = st.sidebar.radio(
        "Menü",
        ["🏠 Ana Sayfa", "📖 Kitapları Ara", "📚 Kitaplarım", 
         "⭐ Öneriler", "📬 Bildirimler", "👤 Profilim"]
    )
    
    if st.sidebar.button("🚪 Çıkış Yap"):
        st.session_state.logged_in = False
        st.rerun()
    
    # Ana Sayfa
    # Ana Sayfa
    if menu == "🏠 Ana Sayfa":
        st.title("🏠 Ana Sayfa")
        
        # Kullanıcı özeti
        member = run_async(db.get_member_profile(st.session_state.user_id))
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="📚 Aktif Kitap",
                value=member['current_books']
            )
        
        with col2:
            st.metric(
                label="📊 Toplam Okunan",
                value=member['total_books_borrowed']
            )
        
        with col3:
            st.metric(
                label="⭐ Kredi Skoru",
                value=f"{member['credit_score']}/100"
            )
        
        with col4:
            st.metric(
                label="💰 Ödenmemiş Ceza",
                value=f"{member['unpaid_fines']:.2f} TL"
            )
        
        st.markdown("---")
        
        # Aktif kitaplar
        st.subheader("📖 Aktif Ödünç Kitaplarım")
        if member['active_loans']:
            for idx, loan in enumerate(member['active_loans']):  # enumerate ekledik
                with st.expander(f"📚 {loan['title']} - {loan['author']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Ödünç Tarihi:** {loan['loan_date'][:10]}")
                        st.write(f"**İade Tarihi:** {loan['due_date'][:10]}")
                    
                    with col2:
                        due_date = datetime.fromisoformat(loan['due_date'])
                        days_left = (due_date - datetime.now()).days
                        
                        if days_left < 0:
                            st.error(f"⚠️ {abs(days_left)} gün gecikmiş!")
                        elif days_left <= 3:
                            st.warning(f"⏰ {days_left} gün kaldı")
                        else:
                            st.success(f"✅ {days_left} gün kaldı")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        # Index ekleyerek unique key oluşturduk
                        if st.button("🔄 Süre Uzat", key=f"home_renew_{idx}_{loan['isbn']}"):
                            result = run_async(db.renew_loan(loan['isbn'], st.session_state.user_id))
                            if result['success']:
                                st.success(result['message'])
                                st.rerun()
                            else:
                                st.error(result['error'])
                    
                    with col2:
                        if st.button("📥 İade Et", key=f"home_return_{idx}_{loan['isbn']}"):
                            st.session_state['return_book'] = loan['isbn']
                            st.rerun()
                    
                    # İade formu
                    if st.session_state.get('return_book') == loan['isbn']:
                        st.markdown("##### İade ve Değerlendirme")
                        rating = st.slider("Puan", 1, 5, 3, key=f"home_rating_{idx}_{loan['isbn']}")
                        review = st.text_area("Yorumunuz", key=f"home_review_{idx}_{loan['isbn']}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("✅ İade Et ve Değerlendir", key=f"home_confirm_return_{idx}_{loan['isbn']}", type="primary"):
                                result = run_async(db.return_book(
                                    loan['isbn'],
                                    st.session_state.user_id,
                                    rating,
                                    review if review else None
                                ))
                                if result['success']:
                                    st.success(result['message'])
                                    if 'return_book' in st.session_state:
                                        del st.session_state['return_book']
                                    st.rerun()
                                else:
                                    st.error(result['error'])
                        
                        with col2:
                            if st.button("❌ İptal", key=f"home_cancel_return_{idx}_{loan['isbn']}"):
                                del st.session_state['return_book']
                                st.rerun()
        else:
            st.info("📭 Şu anda ödünç aldığınız kitap bulunmuyor")
        
        st.markdown("---")
        
        # Rezervasyonlar
        st.subheader("📋 Rezervasyonlarım")
        if member['reservations']:
            for res in member['reservations']:
                st.write(f"📚 **{res['title']}** - Tarih: {res['date'][:10]}")
        else:
            st.info("📭 Aktif rezervasyonunuz yok")
        
        st.markdown("---")
        
        # Popüler kitaplar
        st.subheader("🔥 Popüler Kitaplar")
        popular = run_async(db.get_popular_books(5, 30))
        
        cols = st.columns(5)
        for i, book in enumerate(popular):
            with cols[i]:
                st.markdown(f"""
                <div style="border: 1px solid #ddd; padding: 10px; border-radius: 5px; height: 200px;">
                    <h4 style="font-size: 14px; height: 60px; overflow: hidden;">{book['title']}</h4>
                    <p style="font-size: 12px; color: #666;">{book['author']}</p>
                    <p style="font-size: 12px;">⭐ {book['rating']:.1f}/5.0</p>
                    <p style="font-size: 11px; color: #888;">{book['recent_loans']} ödünç</p>
                </div>
                """, unsafe_allow_html=True)
    
    # Kitapları Ara
    elif menu == "📖 Kitapları Ara":
        st.title("📖 Kitap Arama")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            search_query = st.text_input("Arama", placeholder="Kitap adı, yazar, ISBN...")
        
        with col2:
            search_type = st.selectbox("Arama Türü", ["title", "author", "isbn", "genre"])
        
        # Filtreler
        with st.expander("🔍 Gelişmiş Filtreler"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                min_rating = st.slider("Minimum Puan", 0.0, 5.0, 0.0, 0.5)
                available_only = st.checkbox("Sadece Müsait Kitaplar")
            
            with col2:
                genres = ["", "Roman", "Bilim Kurgu", "Fantastik", "Polisiye", "Tarih", "Biyografi"]
                genre_filter = st.selectbox("Tür", genres)
                year_from = st.number_input("Yıldan", min_value=1800, max_value=2025, value=1900, step=1)
            
            with col3:
                year_to = st.number_input("Yıla", min_value=1800, max_value=2025, value=2025, step=1)
                sort_by = st.selectbox("Sırala", ["title", "author", "year", "rating", "total_borrows"])
        
        if st.button("🔍 Ara", type="primary"):
            if search_query:
                filters = {
                    'min_rating': min_rating if min_rating > 0 else None,
                    'available_only': available_only,
                    'year_from': year_from,
                    'year_to': year_to,
                    'genre': genre_filter if genre_filter else None,
                    'sort_by': sort_by
                }
                
                books = run_async(db.search_books(search_query, search_type, filters))
                
                if books:
                    st.success(f"✅ {len(books)} kitap bulundu")
                    
                    for book in books:
                        with st.expander(f"📚 {book['title']} - {book['author']} ({book['year'] or 'N/A'})"):
                            col1, col2 = st.columns([2, 1])
                            
                            with col1:
                                st.write(f"**ISBN:** {book['isbn']}")
                                st.write(f"**Yayınevi:** {book['publisher'] or 'Belirtilmemiş'}")
                                st.write(f"**Tür:** {book['genre'] or 'N/A'}")
                                st.write(f"**Sayfa:** {book['pages'] or 'N/A'}")
                                st.write(f"**Dil:** {book['language']}")
                                
                                if book['description']:
                                    st.write(f"**Açıklama:** {book['description']}")
                                
                                st.write(f"**Puan:** ⭐ {book['rating']:.1f}/5.0 ({book['rating_count']} oy)")
                            
                            with col2:
                                st.write(f"**Durum:** {book['available_copies']}/{book['total_copies']} müsait")
                                
                                if book['available_copies'] > 0:
                                    if st.button("📖 Ödünç Al", key=f"borrow_{book['isbn']}", type="primary"):
                                        result = run_async(db.borrow_book(book['isbn'], st.session_state.user_id))
                                        if result['success']:
                                            st.success(result['message'])
                                            st.rerun()
                                        else:
                                            st.error(result['error'])
                                else:
                                    if st.button("📋 Rezerve Et", key=f"reserve_{book['isbn']}"):
                                        result = run_async(db.reserve_book(book['isbn'], st.session_state.user_id))
                                        if result['success']:
                                            st.success(result['message'])
                                            st.rerun()
                                        else:
                                            st.error(result['error'])
                else:
                    st.warning("⚠️ Sonuç bulunamadı")
            else:
                st.warning("⚠️ Lütfen arama terimi giriniz")
    
    # Kitaplarım
    # Kitaplarım
    elif menu == "📚 Kitaplarım":
        st.title("📚 Kitaplarım")
        
        member = run_async(db.get_member_profile(st.session_state.user_id))
        
        tab1, tab2, tab3 = st.tabs(["📖 Aktif Kitaplar", "📜 Geçmiş", "📊 İstatistikler"])
        
        with tab1:
            if member['active_loans']:
                for idx, loan in enumerate(member['active_loans']):  # enumerate ekledik
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.markdown(f"### {loan['title']}")
                        st.write(f"**Yazar:** {loan['author']}")
                    
                    with col2:
                        st.write(f"**Ödünç:** {loan['loan_date'][:10]}")
                        st.write(f"**İade:** {loan['due_date'][:10]}")
                    
                    with col3:
                        due_date = datetime.fromisoformat(loan['due_date'])
                        days_left = (due_date - datetime.now()).days
                        
                        if days_left < 0:
                            st.error(f"{abs(days_left)} gün\ngecikmiş")
                        elif days_left <= 3:
                            st.warning(f"{days_left} gün\nkaldı")
                        else:
                            st.success(f"{days_left} gün\nkaldı")
                    
                    # Unique key'ler - "mybooks" prefix ekledik
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("🔄 Süre Uzat", key=f"mybooks_renew_{idx}_{loan['isbn']}"):
                            result = run_async(db.renew_loan(loan['isbn'], st.session_state.user_id))
                            if result['success']:
                                st.success(result['message'])
                                st.rerun()
                            else:
                                st.error(result['error'])
                    
                    with col2:
                        if st.button("📥 İade Et", key=f"mybooks_return_{idx}_{loan['isbn']}"):
                            result = run_async(db.return_book(loan['isbn'], st.session_state.user_id))
                            if result['success']:
                                st.success(result['message'])
                                st.rerun()
                            else:
                                st.error(result['error'])
                    
                    st.markdown("---")
            else:
                st.info("📭 Aktif ödünç kitabınız bulunmuyor")
        
        with tab2:
            st.subheader("📜 Ödünç Geçmişi")
            # Geçmiş ödünçleri göster
            st.info("💡 Geçmiş kayıtlar yakında eklenecek")
        
        with tab3:
            st.subheader("📊 Okuma İstatistiklerim")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Toplam Okunan", member['total_books_borrowed'])
                st.metric("Geciken İade", member['late_returns'])
            
            with col2:
                st.metric("Aktif Kitap", member['current_books'])
                st.metric("Kredi Skoru", f"{member['credit_score']}/100")
            
            with col3:
                st.metric("Toplam Ceza", f"{member['total_fines']:.2f} TL")
                st.metric("Ödenen", f"{member['paid_fines']:.2f} TL")
    # Öneriler
    elif menu == "⭐ Öneriler":
        st.title("⭐ Size Özel Öneriler")
        
        recommendations = run_async(db.get_recommendations(st.session_state.user_id, 10))
        
        if recommendations:
            st.success(f"✨ {len(recommendations)} kitap önerimiz var!")
            
            for i, book in enumerate(recommendations, 1):
                with st.expander(f"{i}. {book['title']} - {book['author']}"):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.write(f"**Tür:** {book.get('genre', 'Belirtilmemiş')}")
                        st.write(f"**Puan:** ⭐ {book.get('rating', 0):.1f}/5.0")
                        
                        # 'reason' anahtarı varsa göster
                        if 'reason' in book:
                            st.write(f"**Neden öneriliyor:** {book['reason']}")
                        
                        st.write(f"**Toplam ödünç:** {book.get('total_borrows', 0)} kez")
                    
                    with col2:
                        if st.button("📖 Detay", key=f"rec_detail_{book['isbn']}"):
                            book_detail = run_async(db.get_book_details(book['isbn']))
                            if book_detail:
                                st.write(f"**Açıklama:** {book_detail.get('description', 'Yok')}")
                                st.write(f"**Sayfa:** {book_detail.get('pages', 'N/A')}")
                                st.write(f"**Yıl:** {book_detail.get('year', 'N/A')}")
                        
                        # Ödünç alma butonu
                        if st.button("📚 Ödünç Al", key=f"rec_borrow_{book['isbn']}", type="primary"):
                            result = run_async(db.borrow_book(book['isbn'], st.session_state.user_id))
                            if result['success']:
                                st.success(result['message'])
                                st.rerun()
                            else:
                                st.error(result['error'])
        else:
            st.info("💡 Henüz önerimiz yok. Daha fazla kitap okuyun ve puanlayın!")
            
            # Alternatif: Popüler kitapları göster
            st.markdown("---")
            st.subheader("🔥 Bunun yerine popüler kitapları keşfedin:")
            
            popular = run_async(db.get_popular_books(5, 30))
            
            for book in popular:
                with st.expander(f"📚 {book['title']} - {book['author']}"):
                    st.write(f"**Tür:** {book['genre']}")
                    st.write(f"**Puan:** ⭐ {book['rating']:.1f}/5.0")
                    st.write(f"**Son 30 günde:** {book['recent_loans']} kez ödünç alındı")
                    
                    if st.button("📚 Ödünç Al", key=f"pop_borrow_{book['isbn']}", type="primary"):
                        result = run_async(db.borrow_book(book['isbn'], st.session_state.user_id))
                        if result['success']:
                            st.success(result['message'])
                            st.rerun()
                        else:
                            st.error(result['error'])
    
    # Bildirimler
    elif menu == "📬 Bildirimler":
        st.title("📬 Bildirimlerim")
        
        # Bildirimler (database'den çekilecek)
        st.info("Bildirimler burada görüntülenecek")
    
    # Profil
    elif menu == "👤 Profilim":
        st.title("👤 Profilim")
        
        member = run_async(db.get_member_profile(st.session_state.user_id))
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Kişisel Bilgiler")
            st.write(f"**Ad Soyad:** {member['name']}")
            st.write(f"**Üye ID:** {member['member_id']}")
            st.write(f"**Email:** {member['email']}")
            st.write(f"**Telefon:** {member.get('phone', 'Belirtilmemiş')}")
            st.write(f"**Üyelik Tipi:** {member['membership_type']}")
            st.write(f"**Kayıt Tarihi:** {member['join_date'][:10]}")
            st.write(f"**Durum:** {'✅ Aktif' if member['active'] else '❌ Pasif'}")
        
        with col2:
            st.subheader("Hesap İstatistikleri")
            st.metric("Toplam Okunan Kitap", member['total_books_borrowed'])
            st.metric("Aktif Kitaplar", member['current_books'])
            st.metric("Geciken İade", member['late_returns'])
            st.metric("Kredi Skoru", f"{member['credit_score']}/100")
            
            st.markdown("---")
            
            st.subheader("Finansal Durum")
            st.metric("Toplam Ceza", f"{member['total_fines']:.2f} TL")
            st.metric("Ödenen", f"{member['paid_fines']:.2f} TL")
            st.metric("Ödenmemiş", f"{member['unpaid_fines']:.2f} TL")
            
            if member['unpaid_fines'] > 0:
                if st.button("💳 Ödeme Yap", type="primary"):
                    st.session_state['show_payment'] = True
        
        if st.session_state.get('show_payment'):
            st.markdown("---")
            st.subheader("💳 Ödeme")
            
            amount = st.number_input("Tutar (TL)", min_value=0.0, max_value=float(member['unpaid_fines']), value=float(member['unpaid_fines']))
            payment_method = st.selectbox("Ödeme Yöntemi", ["Nakit", "Kredi Kartı", "Banka Transferi"])
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✅ Ödemeyi Onayla", type="primary"):
                    # Ödeme işlemi (simülasyon)
                    st.success(f"✅ {amount:.2f} TL ödeme alındı!")
                    st.session_state['show_payment'] = False
                    st.rerun()
            
            with col2:
                if st.button("❌ İptal"):
                    st.session_state['show_payment'] = False
                    st.rerun()

# ==================== ADMIN PANELİ ====================
def admin_dashboard():
    st.sidebar.title(f"👨‍💼 {st.session_state.user_name}")
    
    menu = st.sidebar.radio(
        "Menü",
        ["📊 Dashboard", "📚 Kitap Yönetimi", "👥 Üye Yönetimi", 
         "📖 Ödünç İşlemleri", "⚠️ Gecikmeler", "📈 Raporlar", "⚙️ Ayarlar"]
    )
    
    if st.sidebar.button("🚪 Çıkış Yap"):
        st.session_state.logged_in = False
        st.rerun()
    
    # Dashboard
    if menu == "📊 Dashboard":
        st.title("📊 Kütüphane Dashboard")
        
        stats = run_async(db.get_library_stats())
        
        # Üst metrikler
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📚 Toplam Kitap",
                stats['books']['total_titles'],
                f"{stats['books']['total_copies']} kopya"
            )
        
        with col2:
            st.metric(
                "👥 Aktif Üye",
                stats['members']['active'],
                f"Toplam: {stats['members']['total']}"
            )
        
        with col3:
            st.metric(
                "📖 Aktif Ödünç",
                stats['loans']['currently_active'],
                f"Son 7 gün: {stats['activity']['loans_last_7_days']}"
            )
        
        with col4:
            st.metric(
                "💰 Ödenmemiş Ceza",
                f"{stats['loans']['unpaid_fines']:.2f} TL",
                f"Toplam: {stats['loans']['total_fines']:.2f} TL"
            )
        
        st.markdown("---")
        
        # Grafikler
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Kitap Durumu")
            
            fig = go.Figure(data=[go.Pie(
                labels=['Müsait', 'Ödünçte'],
                values=[stats['books']['available'], stats['books']['on_loan']],
                hole=.3,
                marker_colors=['#28a745', '#ffc107']
            )])
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("💰 Finansal Durum")
            
            fig = go.Figure(data=[go.Pie(
                labels=['Ödenen', 'Ödenmemiş'],
                values=[stats['loans']['paid_fines'], stats['loans']['unpaid_fines']],
                hole=.3,
                marker_colors=['#28a745', '#dc3545']
            )])
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Son aktiviteler
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔥 Popüler Kitaplar")
            popular = run_async(db.get_popular_books(5, 7))
            
            for i, book in enumerate(popular, 1):
                st.write(f"{i}. **{book['title']}** - {book['author']}")
                st.write(f"   ⭐ {book['rating']:.1f} | 📖 {book['recent_loans']} ödünç")
                st.markdown("---")
        
        with col2:
            st.subheader("⚠️ Dikkat Gereken Durumlar")
            
            overdue = run_async(db.get_overdue_report())
            
            if overdue:
                st.error(f"🚨 {len(overdue)} gecikmiş kitap var!")
                
                for item in overdue[:5]:
                    st.write(f"📚 {item['book_title']}")
                    st.write(f"👤 {item['member_name']} - {item['days_overdue']} gün gecikme")
                    st.markdown("---")
            else:
                st.success("✅ Gecikmiş kitap yok!")
            
            # Düşük stoklar
            st.info("📦 Stok uyarıları burada görünecek")
    
    # Kitap Yönetimi
    elif menu == "📚 Kitap Yönetimi":
        st.title("📚 Kitap Yönetimi")
        
        tab1, tab2, tab3 = st.tabs(["➕ Yeni Kitap Ekle", "📋 Kitap Listesi", "🔍 Kitap Ara"])
        
        with tab1:
            st.subheader("Yeni Kitap Ekle")
            
            with st.form("add_book_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    isbn = st.text_input("ISBN *", placeholder="978-X-XXX-XXXXX-X")
                    title = st.text_input("Başlık *", placeholder="Kitap adı")
                    author = st.text_input("Yazar *", placeholder="Yazar adı")
                    publisher = st.text_input("Yayınevi", placeholder="Yayınevi adı")
                    year = st.number_input("Yayın Yılı", min_value=1800, max_value=2025, value=2024)
                
                with col2:
                    genre = st.selectbox("Tür", ["Roman", "Bilim Kurgu", "Fantastik", "Polisiye", "Tarih", "Biyografi", "Şiir", "Deneme", "Çocuk"])
                    pages = st.number_input("Sayfa Sayısı", min_value=1, value=200)
                    language = st.text_input("Dil", value="Turkish")
                    copies = st.number_input("Kopya Sayısı", min_value=1, value=1)
                
                description = st.text_area("Açıklama", placeholder="Kitap hakkında kısa açıklama...")
                cover_url = st.text_input("Kapak URL (opsiyonel)", placeholder="https://...")
                
                submitted = st.form_submit_button("➕ Kitap Ekle", type="primary")
                
                if submitted:
                    if isbn and title and author:
                        book_data = {
                            'isbn': isbn,
                            'title': title,
                            'author': author,
                            'publisher': publisher if publisher else None,
                            'year': year,
                            'genre': genre,
                            'pages': pages,
                            'language': language,
                            'copies': copies,
                            'description': description if description else None,
                            'cover_url': cover_url if cover_url else None
                        }
                        
                        result = run_async(db.add_book(book_data))
                        
                        if result['success']:
                            st.success(f"✅ {result['message']}")
                        else:
                            st.error(f"❌ {result['error']}")
                    else:
                        st.warning("⚠️ Lütfen zorunlu alanları doldurun (ISBN, Başlık, Yazar)")
        
        with tab2:
            st.subheader("📋 Tüm Kitaplar")
            
            books = run_async(db.search_books("", "title"))
            
            if books:
                # DataFrame oluştur
                df = pd.DataFrame(books)
                df = df[['title', 'author', 'isbn', 'genre', 'year', 'available_copies', 'total_copies', 'rating']]
                df.columns = ['Başlık', 'Yazar', 'ISBN', 'Tür', 'Yıl', 'Müsait', 'Toplam', 'Puan']
                
                st.dataframe(df, use_container_width=True, height=600)
                
                # CSV export
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    "📥 CSV İndir",
                    csv,
                    "kitaplar.csv",
                    "text/csv",
                    key='download-csv'
                )
            else:
                st.info("Henüz kitap eklenmemiş")
        
        with tab3:
            st.subheader("🔍 Kitap Ara ve Düzenle")
            
            search = st.text_input("Ara", placeholder="Kitap adı, yazar veya ISBN...")
            
            if search:
                books = run_async(db.search_books(search, "title"))
                
                for book in books:
                    with st.expander(f"📚 {book['title']} - {book['author']}"):
                        st.write(f"**ISBN:** {book['isbn']}")
                        st.write(f"**Tür:** {book['genre']}")
                        st.write(f"**Yıl:** {book['year']}")
                        st.write(f"**Durum:** {book['available_copies']}/{book['total_copies']}")
                        st.write(f"**Puan:** {book['rating']:.1f}/5.0")
                        
                        if st.button("🗑️ Sil", key=f"delete_{book['isbn']}"):
                            st.warning("Silme işlemi henüz implement edilmedi")
    
    # Üye Yönetimi
    elif menu == "👥 Üye Yönetimi":
        st.title("👥 Üye Yönetimi")
        
        tab1, tab2 = st.tabs(["➕ Yeni Üye Ekle", "📋 Üye Listesi"])
        
        with tab1:
            st.subheader("Yeni Üye Kaydı")
            
            with st.form("add_member_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    member_id = st.text_input("Üye ID *", placeholder="MEM000XXX")
                    name = st.text_input("Ad Soyad *", placeholder="Ad Soyad")
                    email = st.text_input("Email *", placeholder="email@example.com")
                    phone = st.text_input("Telefon", placeholder="5XXXXXXXXX")
                
                with col2:
                    address = st.text_area("Adres", placeholder="Adres bilgisi...")
                    membership_type = st.selectbox("Üyelik Tipi", ["standard", "premium", "student"])
                
                submitted = st.form_submit_button("➕ Üye Ekle", type="primary")
                
                if submitted:
                    if member_id and name and email:
                        member_data = {
                            'member_id': member_id,
                            'name': name,
                            'email': email,
                            'phone': phone if phone else None,
                            'address': address if address else None,
                            'membership_type': membership_type
                        }
                        
                        result = run_async(db.register_member(member_data))
                        
                        if result['success']:
                            st.success(f"✅ {result['message']}")
                        else:
                            st.error(f"❌ {result['error']}")
                    else:
                        st.warning("⚠️ Lütfen zorunlu alanları doldurun")
        
        with tab2:
            st.subheader("📋 Üye Listesi")
            st.info("Üye listesi burada görüntülenecek")
    
    # Ödünç İşlemleri
    elif menu == "📖 Ödünç İşlemleri":
        st.title("📖 Ödünç İşlemleri")
        
        tab1, tab2 = st.tabs(["📤 Ödünç Ver", "📥 İade Al"])
        
        with tab1:
            st.subheader("📤 Kitap Ödünç Ver")
            
            col1, col2 = st.columns(2)
            
            with col1:
                member_id = st.text_input("Üye ID", placeholder="MEM000XXX")
            
            with col2:
                isbn = st.text_input("Kitap ISBN", placeholder="978-X-XXX-XXXXX-X")
            
            days = st.slider("Ödünç Süresi (gün)", 7, 30, 14)
            
            if st.button("📤 Ödünç Ver", type="primary"):
                if member_id and isbn:
                    result = run_async(db.borrow_book(isbn, member_id, days))
                    
                    if result['success']:
                        st.success(f"✅ {result['message']}")
                        st.info(f"İade Tarihi: {result['due_date'][:10]}")
                    else:
                        st.error(f"❌ {result['error']}")
                else:
                    st.warning("⚠️ Lütfen tüm alanları doldurun")
        
        with tab2:
            st.subheader("📥 Kitap İade Al")
            
            col1, col2 = st.columns(2)
            
            with col1:
                member_id_return = st.text_input("Üye ID", placeholder="MEM000XXX", key="return_member")
            
            with col2:
                isbn_return = st.text_input("Kitap ISBN", placeholder="978-X-XXX-XXXXX-X", key="return_isbn")
            
            if st.button("📥 İade Al", type="primary"):
                if member_id_return and isbn_return:
                    result = run_async(db.return_book(isbn_return, member_id_return))
                    
                    if result['success']:
                        st.success(f"✅ {result['message']}")
                        
                        if result['late_days'] > 0:
                            st.warning(f"⚠️ {result['late_days']} gün gecikme - Ceza: {result['fine_amount']:.2f} TL")
                    else:
                        st.error(f"❌ {result['error']}")
                else:
                    st.warning("⚠️ Lütfen tüm alanları doldurun")
    
    # Gecikmeler
    elif menu == "⚠️ Gecikmeler":
        st.title("⚠️ Geciken Kitaplar")
        
        overdue = run_async(db.get_overdue_report())
        
        if overdue:
            st.error(f"🚨 {len(overdue)} gecikmiş kitap bulundu!")
            
            # DataFrame
            df = pd.DataFrame(overdue)
            df = df[['book_title', 'book_author', 'member_name', 'member_email', 'due_date', 'days_overdue', 'fine_amount']]
            df.columns = ['Kitap', 'Yazar', 'Üye', 'Email', 'İade Tarihi', 'Gecikme (gün)', 'Ceza (TL)']
            
            st.dataframe(df, use_container_width=True)
            
            st.markdown("---")
            
            total_fine = sum(item['fine_amount'] for item in overdue)
            st.metric("💰 Toplam Gecikme Cezası", f"{total_fine:.2f} TL")
            
            # En çok geciken
            most_overdue = max(overdue, key=lambda x: x['days_overdue'])
            st.warning(f"⚠️ En fazla gecikme: {most_overdue['member_name']} - {most_overdue['days_overdue']} gün")
        else:
            st.success("✅ Gecikmiş kitap bulunmuyor!")
    
    # Raporlar
    elif menu == "📈 Raporlar":
        st.title("📈 Raporlar ve Analizler")
        
        stats = run_async(db.get_library_stats())
        
        tab1, tab2, tab3 = st.tabs(["📊 Genel İstatistikler", "📈 Trend Analizi", "💰 Finansal Rapor"])
        
        with tab1:
            st.subheader("📊 Genel İstatistikler")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### Kitap İstatistikleri")
                st.write(f"**Farklı Kitap:** {stats['books']['total_titles']}")
                st.write(f"**Toplam Kopya:** {stats['books']['total_copies']}")
                st.write(f"**Müsait:** {stats['books']['available']}")
                st.write(f"**Ödünçte:** {stats['books']['on_loan']}")
                st.write(f"**Ortalama Puan:** {stats['books']['avg_rating']:.2f}/5.0")
            
            with col2:
                st.markdown("### Üye İstatistikleri")
                st.write(f"**Toplam Üye:** {stats['members']['total']}")
                st.write(f"**Aktif Üye:** {stats['members']['active']}")
                st.write(f"**Ort. Kredi Skoru:** {stats['members']['avg_credit_score']:.1f}/100")
            
            st.markdown("---")
            
            st.markdown("### Ödünç İstatistikleri")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Toplam Ödünç", stats['loans']['total_all_time'])
            
            with col2:
                st.metric("Aktif Ödünç", stats['loans']['currently_active'])
            
            with col3:
                st.metric("Son 7 Gün", stats['activity']['loans_last_7_days'])
        
        with tab2:
            st.subheader("📈 Trend Analizi")
            
            st.info(f"🔥 En Popüler Tür: **{stats['trends']['most_popular_genre']}** ({stats['trends']['genre_loan_count']} ödünç)")
            
            # Popüler kitaplar grafiği
            popular = run_async(db.get_popular_books(10, 30))
            
            if popular:
                df_popular = pd.DataFrame(popular)
                
                fig = px.bar(
                    df_popular,
                    x='title',
                    y='recent_loans',
                    title='Son 30 Günün En Popüler Kitapları',
                    labels={'title': 'Kitap', 'recent_loans': 'Ödünç Sayısı'}
                )
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.subheader("💰 Finansal Rapor")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Toplam Ceza", f"{stats['loans']['total_fines']:.2f} TL")
            
            with col2:
                st.metric("Ödenen", f"{stats['loans']['paid_fines']:.2f} TL")
            
            with col3:
                st.metric("Ödenmemiş", f"{stats['loans']['unpaid_fines']:.2f} TL")
            
            # Ödeme yüzdesi
            if stats['loans']['total_fines'] > 0:
                payment_rate = (stats['loans']['paid_fines'] / stats['loans']['total_fines']) * 100
                st.progress(payment_rate / 100)
                st.write(f"**Ödeme Oranı:** %{payment_rate:.1f}")
    
    # Ayarlar
    elif menu == "⚙️ Ayarlar":
        st.title("⚙️ Sistem Ayarları")
        
        tab1, tab2, tab3 = st.tabs(["🔧 Genel", "📧 Bildirimler", "🔒 Güvenlik"])
        
        with tab1:
            st.subheader("Genel Ayarlar")
            
            default_loan_days = st.number_input("Varsayılan Ödünç Süresi (gün)", 7, 30, 14)
            max_renewals = st.number_input("Maksimum Yenileme Sayısı", 0, 5, 2)
            fine_per_day = st.number_input("Günlük Gecikme Cezası (TL)", 0.0, 10.0, 2.0, 0.5)
            
            if st.button("💾 Kaydet", type="primary"):
                st.success("✅ Ayarlar kaydedildi")
        
        with tab2:
            st.subheader("Bildirim Ayarları")
            
            email_notifications = st.checkbox("Email Bildirimleri", value=True)
            reminder_days = st.slider("İade Hatırlatma (gün önce)", 1, 7, 3)
            
            if st.button("💾 Kaydet", type="primary", key="notif_save"):
                st.success("✅ Bildirim ayarları kaydedildi")
        
        with tab3:
            st.subheader("Güvenlik")
            
            st.write("**Şifre Değiştir**")
            old_pass = st.text_input("Mevcut Şifre", type="password")
            new_pass = st.text_input("Yeni Şifre", type="password")
            confirm_pass = st.text_input("Yeni Şifre (Tekrar)", type="password")
            
            if st.button("🔒 Şifre Değiştir", type="primary"):
                if new_pass == confirm_pass:
                    st.success("✅ Şifre değiştirildi")
                else:
                    st.error("❌ Şifreler eşleşmiyor")

# ==================== ANA UYGULAMA ====================
def main():
    # Database'i başlat
    run_async(db.init_database())
    
    # Örnek veri kontrolü ve ekleme
    try:
        # Mevcut üyeleri kontrol et
        member = run_async(db.get_member_profile("MEM000001"))
        
        if not member:
            # Örnek üyeler ekle
            st.info("📝 Örnek veriler ekleniyor...")
            
            sample_members = [
                {
                    "member_id": "MEM000001",
                    "name": "Ahmet Yılmaz",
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
            
            for member_data in sample_members:
                run_async(db.register_member(member_data))
            
            # Örnek kitaplar ekle
            sample_books = [
                {
                    "isbn": "978-0-545-01022-1",
                    "title": "Harry Potter ve Felsefe Taşı",
                    "author": "J.K. Rowling",
                    "publisher": "YKY",
                    "year": 1997,
                    "genre": "Fantastik",
                    "pages": 223,
                    "copies": 3,
                    "description": "Harry Potter serisinin ilk kitabı"
                },
                {
                    "isbn": "978-0-261-10238-4",
                    "title": "Yüzüklerin Efendisi: Yüzük Kardeşliği",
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
                    "publisher": "Can Yayınları",
                    "year": 1949,
                    "genre": "Roman",
                    "pages": 328,
                    "copies": 5,
                    "description": "Distopik klasik"
                },
                {
                    "isbn": "978-0-14-017739-8",
                    "title": "Suc ve Ceza",
                    "author": "Fyodor Dostoyevski",
                    "publisher": "İletişim",
                    "year": 1866,
                    "genre": "Roman",
                    "pages": 551,
                    "copies": 4,
                    "description": "Rus edebiyatının klasiklerinden"
                },
                {
                    "isbn": "978-0-06-112008-4",
                    "title": "Bülbülü Öldürmek",
                    "author": "Harper Lee",
                    "publisher": "Can Yayınları",
                    "year": 1960,
                    "genre": "Roman",
                    "pages": 336,
                    "copies": 3,
                    "description": "Amerikan klasigi"
                }
            ]
            
            for book in sample_books:
                run_async(db.add_book(book))
            
            st.success("✅ Örnek veriler eklendi! Sayfayı yenileyin.")
            st.stop()
    
    except Exception as e:
        st.error(f"Veritabanı hatası: {e}")
    
    # Giriş kontrolü
    if not st.session_state.logged_in:
        login_page()
    else:
        if st.session_state.user_type == "member":
            member_dashboard()
        elif st.session_state.user_type == "admin":
            admin_dashboard()

if __name__ == "__main__":
    main()