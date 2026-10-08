import uuid
from app import create_app, db
from app.models import Manga, Chapter, ChapterImage

app = create_app()

mangas_data = [
    {
        "title": "One Piece",
        "description": "Gol D. Roger, vị Vua Hải Tặc huyền thoại, trước khi bị xử tử đã tiết lộ kho báu vĩ đại nhất của mình - One Piece. Monkey D. Luffy, một cậu bé mang ước mơ trở thành Vua Hải Tặc mới, đã bắt đầu cuộc hành trình phiêu lưu cùng băng Mũ Rơm.",
        "author": "Eiichiro Oda",
        "cover_image_url": "https://images.unsplash.com/photo-1578632767115-351597cf2477?w=500&auto=format&fit=crop&q=80",
        "genres": "Hành Động, Phiêu Lưu, Hài Hước, Shounen",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Chương 1: Bình minh của cuộc phiêu lưu", "num": 1},
            {"title": "Chương 2: Cậu bé mũ rơm Luffy", "num": 2},
            {"title": "Chương 3: Thợ săn hải tặc Zoro xuất hiện", "num": 3},
        ]
    },
    {
        "title": "Jujutsu Kaisen",
        "description": "Itadori Yuuji là một học sinh trung học sở hữu thể lực phi thường. Sau khi nuốt phải ngón tay của Ryomen Sukuna để cứu bạn bè, cậu bị cuốn vào thế giới của các Chú thuật sư đầy nguy hiểm.",
        "author": "Gege Akutami",
        "cover_image_url": "https://images.unsplash.com/photo-1607604276583-eef5d076aa5f?w=500&auto=format&fit=crop&q=80",
        "genres": "Hành Động, Siêu Nhiên, Kinh Dị, Học Đường",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Chương 1: Ryomen Sukuna", "num": 1},
            {"title": "Chương 2: Án tử hình bí mật", "num": 2},
            {"title": "Chương 3: Vì chính bản thân tôi", "num": 3},
        ]
    },
    {
        "title": "Chainsaw Man",
        "description": "Denji là một thanh niên nghèo sống cùng quỷ cưa Pochita. Bị giết bởi những kẻ đòi nợ, Denji hồi sinh như một sinh vật lai Người Cưa với sức mạnh vô song.",
        "author": "Tatsuki Fujimoto",
        "cover_image_url": "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=500&auto=format&fit=crop&q=80",
        "genres": "Hành Động, Kinh Dị, Hài Hước, Drama",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Chương 1: Chó và Cưa", "num": 1},
            {"title": "Chương 2: Nơi chốn ở Tokyo", "num": 2},
        ]
    },
    {
        "title": "Spy x Family",
        "description": "Để thực hiện một nhiệm vụ tối mật, điệp viên Twilight phải lập một gia đình giả. Anh kết hôn với một sát thủ và nhận nuôi một cô bé có khả năng đọc suy nghĩ mà không ai biết thân phận thật của nhau.",
        "author": "Tatsuya Endo",
        "cover_image_url": "https://images.unsplash.com/photo-1563089145-599997674d42?w=500&auto=format&fit=crop&q=80",
        "genres": "Hài Hước, Điệp Viên, Gia Đình, Hành Động",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Nhiệm vụ 1: Gia đình giả", "num": 1},
            {"title": "Nhiệm vụ 2: Phỏng vấn tại Eden", "num": 2},
        ]
    },
    {
        "title": "Solo Leveling",
        "description": "Sung Jin-Woo là một thợ săn hạng E yếu ớt nhất. Sau một biến cố sinh tử trong hầm ngục kép, cậu nhận được một giao diện bí ẩn giúp cậu tăng cấp không giới hạn.",
        "author": "Chugong",
        "cover_image_url": "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=500&auto=format&fit=crop&q=80",
        "genres": "Hành Động, Giả Tưởng, Phiêu Lưu",
        "status": "Hoàn thành",
        "chapters": [
            {"title": "Chương 1: Thợ săn yếu nhất", "num": 1},
            {"title": "Chương 2: Căn phòng tượng đá", "num": 2},
        ]
    },
    {
        "title": "Frieren: Beyond Journey's End",
        "description": "Sau khi đánh bại Ma Vương cùng nhóm anh hùng, pháp sư Frieren - một yêu tinh sống hàng ngàn năm - bắt đầu hành trình mới để tìm hiểu về bản chất con người và những kỷ niệm đã qua.",
        "author": "Kanehito Yamada",
        "cover_image_url": "https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=500&auto=format&fit=crop&q=80",
        "genres": "Phiêu Lưu, Giả Tưởng, Đời Thường",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Chương 1: Hồi kết của hành trình", "num": 1},
            {"title": "Chương 2: Lời hứa ngàn năm", "num": 2},
        ]
    },
    {
        "title": "Kaguya-sama: Love is War",
        "description": "Miyuki Shirogane và Kaguya Shinomiya là hai thiên tài đứng đầu hội học sinh trường Shuchiin. Cả hai đều có tình cảm với nhau nhưng lòng kiêu hãnh không cho phép họ tỏ tình trước. Cuộc chiến tình yêu hài hước bắt đầu!",
        "author": "Aka Akasaka",
        "cover_image_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=500&auto=format&fit=crop&q=80",
        "genres": "Lãng Mạn, Hài Hước, Học Đường",
        "status": "Hoàn thành",
        "chapters": [
            {"title": "Chương 1: Tôi muốn bạn tỏ tình", "num": 1},
            {"title": "Chương 2: Cuộc chiến vé xem phim", "num": 2},
        ]
    },
    {
        "title": "Oshi no Ko",
        "description": "Bác sĩ sản khoa Goro tái sinh thành con trai của thần tượng mà anh hâm mộ nhất - Ai Hoshino. Cậu bước vào thế giới giải trí đầy cạm bẫy để tìm kiếm sự thật đằng sau cái chết của mẹ mình.",
        "author": "Aka Akasaka & Mengo Yokoyari",
        "cover_image_url": "https://images.unsplash.com/photo-1541701494587-cb58502866ab?w=500&auto=format&fit=crop&q=80",
        "genres": "Drama, Kịch Tính, Siêu Nhiên, Giới Giải Trí",
        "status": "Đang tiến hành",
        "chapters": [
            {"title": "Chương 1: Mẹ và Con", "num": 1},
            {"title": "Chương 2: Ánh hào quang", "num": 2},
        ]
    }
]

# Sample manga page images for reading
sample_pages = [f'/demo-pages/page-{i}.svg' for i in range(1, 6)]

with app.app_context():
    # Only seed if table is empty
    if Manga.query.count() == 0:
        for m_data in mangas_data:
            manga = Manga(
                title=m_data["title"],
                description=m_data["description"],
                author=m_data["author"],
                cover_image_url=m_data["cover_image_url"],
                genres=m_data["genres"],
                status=m_data["status"]
            )
            db.session.add(manga)
            db.session.flush()

            for c_data in m_data["chapters"]:
                chapter = Chapter(
                    manga_id=manga.id,
                    title=c_data["title"],
                    chapter_number=c_data["num"]
                )
                db.session.add(chapter)
                db.session.flush()

                for page_idx, page_url in enumerate(sample_pages, start=1):
                    img = ChapterImage(
                        chapter_id=chapter.id,
                        image_url=page_url,
                        page_number=page_idx
                    )
                    db.session.add(img)

        db.session.commit()
        print("Successfully seeded mangas, chapters, and chapter images!")
    else:
        print(f"Manga table already has {Manga.query.count()} records.")
