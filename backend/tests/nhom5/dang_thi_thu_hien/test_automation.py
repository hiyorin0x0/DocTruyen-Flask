"""AUTOMATION TESTS — Đặng Thị Thu Hiền — Epic 5 (45 Unit / 30 Automation)"""
import io
import pytest
from app.catalog import staff_role
from app.models import MediaAsset
from tests.nhom5.conftest import (
    BaseSuiteTestCase,
    auth_hdr as _hdr,
    login_token as _tok,
    mk_user as _mk_user,
)


@pytest.mark.automation
class TestAutoEpic5ThuHien(BaseSuiteTestCase):
    """[AUTOMATION - 15 tests] Đặng Thị Thu Hiền — Luồng CMS, RBAC, Upload WebP, Moderation & Audit."""

    def _admin_token(self, email="admin@raiku.vn"):
        self._create_user(email, role="admin")
        return self._login(email)

    def test_a51_admin_dashboard_returns_accurate_counts(self):
        """GET /api/admin/dashboard trả đúng thống kê số lượng truyện, chương, người dùng."""
        self._seed_manga("m-d1", chapters_count=2)
        tok = self._admin_token()
        res = self.client.get("/api/admin/dashboard", headers=self._auth_header(tok))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["mangas"], 1)
        self.assertEqual(res.json["chapters"], 2)
        self.assertEqual(res.json["role"], "admin")

    def test_a52_cms_manga_full_lifecycle_draft_publish_archive_restore(self):
        """Vòng đời truyện CMS: Tạo nháp → Upload bìa & chương → Xuất bản → Lưu trữ → Khôi phục."""
        tok = self._admin_token()
        cover_url = self._upload_sample_image(tok, "cover.png")
        page_url = self._upload_sample_image(tok, "p1.png")

        c = self.client.post("/api/admin/mangas", headers=self._auth_header(tok), json={"title": "CMS Life", "author": "Hiền"})
        self.assertEqual(c.status_code, 201)
        mid, ver = c.json["id"], c.json["version"]
        self.assertEqual(self.client.get(f"/api/manga/{mid}").status_code, 404)

        ch = self.client.post(f"/api/admin/mangas/{mid}/chapters", headers=self._auth_header(tok), json={"title": "Ch 1", "chapter_number": 1})
        self.client.put(
            f"/api/admin/chapters/{ch.json['id']}",
            headers=self._auth_header(tok),
            json={"version": ch.json["version"], "images": [{"image_url": page_url}], "published": True},
        )

        p = self.client.put(
            f"/api/admin/mangas/{mid}",
            headers=self._auth_header(tok),
            json={"cover_image_url": cover_url, "published": True, "version": ver},
        )
        self.assertEqual(p.status_code, 200)
        self.assertEqual(self.client.get(f"/api/manga/{mid}").status_code, 200)

        a = self.client.put(
            f"/api/admin/mangas/{mid}",
            headers=self._auth_header(tok),
            json={"archived": True, "version": p.json["version"]},
        )
        self.assertEqual(self.client.get(f"/api/manga/{mid}").status_code, 404)

        r = self.client.put(
            f"/api/admin/mangas/{mid}",
            headers=self._auth_header(tok),
            json={"archived": False, "version": a.json["version"]},
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get(f"/api/manga/{mid}").status_code, 200)

    def test_a53_cms_manga_optimistic_locking_returns_409(self):
        """Sửa truyện với version cũ bị chặn bằng HTTP 409 Conflict (chống ghi đè đồng thời)."""
        tok = self._admin_token()
        c = self.client.post("/api/admin/mangas", headers=self._auth_header(tok), json={"title": "Lock Test"})
        mid, v1 = c.json["id"], c.json["version"]
        self.assertEqual(
            self.client.put(f"/api/admin/mangas/{mid}", headers=self._auth_header(tok), json={"title": "V2", "version": v1}).status_code,
            200,
        )
        stale = self.client.put(f"/api/admin/mangas/{mid}", headers=self._auth_header(tok), json={"title": "Stale", "version": v1})
        self.assertEqual(stale.status_code, 409)

    def test_a54_cms_chapter_create_and_publish_flow(self):
        """Tạo chương mới trong CMS (mặc định nháp) → Gắn ảnh & Xuất bản → Người đọc xem được."""
        tok = self._admin_token()
        page_url = self._upload_sample_image(tok, "ch1_p1.png")
        self._seed_manga("m-cch", chapters_count=0)
        ch = self.client.post(
            "/api/admin/mangas/m-cch/chapters",
            headers=self._auth_header(tok),
            json={"title": "Chương Mở Đầu", "chapter_number": 1},
        )
        self.assertEqual(ch.status_code, 201)
        cid, ver = ch.json["id"], ch.json["version"]
        self.assertEqual(self.client.get(f"/api/manga/m-cch/chapters/{cid}").status_code, 404)
        pub = self.client.put(
            f"/api/admin/chapters/{cid}",
            headers=self._auth_header(tok),
            json={"published": True, "images": [{"image_url": page_url}], "version": ver},
        )
        self.assertEqual(pub.status_code, 200)
        self.assertEqual(self.client.get(f"/api/manga/m-cch/chapters/{cid}").status_code, 200)

    def test_a55_cms_chapter_optimistic_locking_returns_409(self):
        """Sửa chương với version cũ bị chặn bằng HTTP 409 Conflict."""
        tok = self._admin_token()
        self._seed_manga("m-clck", chapters_count=1)
        cid = "m-clck-ch-1"
        r1 = self.client.put(f"/api/admin/chapters/{cid}", headers=self._auth_header(tok), json={"title": "Mới", "version": 1})
        self.assertEqual(r1.status_code, 200)
        r2 = self.client.put(f"/api/admin/chapters/{cid}", headers=self._auth_header(tok), json={"title": "Cũ", "version": 1})
        self.assertEqual(r2.status_code, 409)

    def test_a56_cms_upload_valid_png_converts_to_webp(self):
        """Upload ảnh PNG hợp lệ tự động chuyển đổi sang định dạng tối ưu WebP và lưu MediaAsset."""
        tok = self._admin_token()
        url = self._upload_sample_image(tok, "page1.png")
        self.assertTrue(url.endswith(".webp"))

    def test_a57_cms_upload_corrupt_file_rolls_back_entire_batch(self):
        """Batch chứa 1 ảnh thật + 1 file giả mạo bị từ chối và rollback toàn bộ (không sinh rác)."""
        tok = self._admin_token()
        png = self._make_png_bytes()
        res = self.client.post(
            "/api/admin/media",
            headers=self._auth_header(tok),
            data={"files": [(io.BytesIO(png), "good.png"), (io.BytesIO(b"not-an-image"), "fake.png")]},
            content_type="multipart/form-data",
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(MediaAsset.query.count(), 0)

    def test_a58_cms_rejects_unregistered_cover_url_on_update(self):
        """Cập nhật truyện với cover_image_url bên ngoài chưa upload lên server bị từ chối 400."""
        tok = self._admin_token()
        c = self.client.post("/api/admin/mangas", headers=self._auth_header(tok), json={"title": "Bad Cover"})
        res = self.client.put(
            f"/api/admin/mangas/{c.json['id']}",
            headers=self._auth_header(tok),
            json={"version": c.json["version"], "cover_image_url": "https://untrusted.example/x.jpg"},
        )
        self.assertEqual(res.status_code, 400)

    def test_a59_rbac_reader_forbidden_on_all_cms_routes(self):
        """Tài khoản Reader bị chặn HTTP 403 trên toàn bộ route /api/admin/*."""
        self._create_user("rd@raiku.vn")
        tok = self._login("rd@raiku.vn")
        self.assertEqual(self.client.get("/api/admin/dashboard", headers=self._auth_header(tok)).status_code, 403)
        self.assertEqual(self.client.get("/api/admin/mangas", headers=self._auth_header(tok)).status_code, 403)
        self.assertEqual(self.client.get("/api/admin/users", headers=self._auth_header(tok)).status_code, 403)

    def test_a60_rbac_editor_can_manage_content_but_forbidden_on_users(self):
        """Editor quản lý được truyện nhưng bị chặn HTTP 403 ở /api/admin/users (PTPMCN-55)."""
        self._create_user("ed@raiku.vn", role="editor")
        tok = self._login("ed@raiku.vn")
        self.assertEqual(self.client.get("/api/admin/dashboard", headers=self._auth_header(tok)).status_code, 200)
        self.assertEqual(self.client.get("/api/admin/users", headers=self._auth_header(tok)).status_code, 403)

    def test_a61_rbac_admin_can_promote_and_demote_user_role(self):
        """Admin nâng quyền Reader → Editor rồi hạ lại Reader thành công qua PUT /users/<uid>/role."""
        tok = self._admin_token()
        target = self._create_user("member@raiku.vn")
        up = self.client.put(
            f"/api/admin/users/{target.id}/role",
            headers=self._auth_header(tok),
            json={"role": "editor"},
        )
        self.assertEqual(up.status_code, 200)
        self.assertEqual(staff_role(target.id), "editor")
        down = self.client.put(
            f"/api/admin/users/{target.id}/role",
            headers=self._auth_header(tok),
            json={"role": "reader"},
        )
        self.assertEqual(down.status_code, 200)
        self.assertEqual(staff_role(target.id), "reader")

    def test_a62_cms_comment_moderation_hide_and_restore_preserves_replies(self):
        """Admin ẩn bình luận vi phạm vẫn giữ reply con; khôi phục trả lại nội dung gốc."""
        self._seed_manga("m-mod")
        self._create_user("u-mod@raiku.vn")
        utok = self._login("u-mod@raiku.vn")
        atok = self._admin_token()
        root_id = self.client.post("/api/manga/m-mod/comments", headers=self._auth_header(utok), json={"body": "Nội dung gốc"}).json["id"]
        self.client.post("/api/manga/m-mod/comments", headers=self._auth_header(utok), json={"body": "Reply con", "parent_id": root_id})

        hide = self.client.put(f"/api/admin/comments/{root_id}", headers=self._auth_header(atok), json={"hidden": True})
        self.assertEqual(hide.status_code, 200)
        items_hidden = {c["id"]: c for c in self.client.get("/api/manga/m-mod/comments").json["data"]}
        self.assertEqual(items_hidden[root_id]["body"], "[Bình luận đã được ẩn]")
        self.assertEqual(len(items_hidden), 2)

        restore = self.client.put(f"/api/admin/comments/{root_id}", headers=self._auth_header(atok), json={"hidden": False})
        self.assertEqual(restore.status_code, 200)
        items_restored = {c["id"]: c for c in self.client.get("/api/manga/m-mod/comments").json["data"]}
        self.assertEqual(items_restored[root_id]["body"], "Nội dung gốc")

    def test_a63_cms_audit_log_records_admin_actions(self):
        """Mọi thao tác quản trị (tạo truyện, đổi quyền) đều được ghi vào /api/admin/audit."""
        tok = self._admin_token()
        self.client.post("/api/admin/mangas", headers=self._auth_header(tok), json={"title": "Audited Manga"})
        audit_res = self.client.get("/api/admin/audit", headers=self._auth_header(tok))
        self.assertEqual(audit_res.status_code, 200)
        self.assertGreaterEqual(audit_res.json["total"], 1)

    def test_a64_cms_mangas_search_and_state_filter(self):
        """CMS hỗ trợ tìm kiếm theo tên và lọc theo trạng thái draft/published/archived."""
        tok = self._admin_token()
        self._seed_manga("m-s1", title="Naruto Shippuden", published=True)
        self._seed_manga("m-s2", title="Bleach Draft", published=False)
        res_q = self.client.get("/api/admin/mangas?q=Naruto", headers=self._auth_header(tok))
        self.assertEqual(res_q.json["total"], 1)
        res_draft = self.client.get("/api/admin/mangas?state=draft", headers=self._auth_header(tok))
        self.assertEqual(res_draft.json["total"], 1)

    def test_a65_cms_users_list_returns_paginated_members(self):
        """GET /api/admin/users trả danh sách tài khoản phân trang cho Admin."""
        tok = self._admin_token()
        self._create_user("usr1@raiku.vn")
        self._create_user("usr2@raiku.vn")
        res = self.client.get("/api/admin/users", headers=self._auth_header(tok))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json["total"], 3)


@pytest.mark.automation
@pytest.mark.parametrize(
    "role,method,path,expected_status",
    [
        ("reader", "GET", "/api/admin/dashboard", 403),
        ("reader", "GET", "/api/admin/mangas", 403),
        ("reader", "POST", "/api/admin/mangas", 403),
        ("reader", "GET", "/api/admin/users", 403),
        ("reader", "GET", "/api/admin/comments", 403),
        ("reader", "GET", "/api/admin/audit", 403),
        ("editor", "GET", "/api/admin/dashboard", 200),
        ("editor", "GET", "/api/admin/mangas", 200),
        ("editor", "GET", "/api/admin/comments", 200),
        ("editor", "GET", "/api/admin/users", 403),
        ("editor", "GET", "/api/admin/audit", 403),
        ("admin", "GET", "/api/admin/dashboard", 200),
        ("admin", "GET", "/api/admin/mangas", 200),
        ("admin", "GET", "/api/admin/users", 200),
        ("admin", "GET", "/api/admin/audit", 200),
    ],
)
def test_thuhien_auto_rbac_matrix(app_ctx, role, method, path, expected_status):
    """[AUTOMATION - Thu Hiền] Ma trận kiểm thử tự động 15 kịch bản phân quyền RBAC 3 cấp (Reader/Editor/Admin)."""
    _, client = app_ctx
    email = f"{role}@raiku.vn"
    _mk_user(email, role=None if role == "reader" else role)
    tok = _tok(client, email)
    fn = getattr(client, method.lower())
    res = fn(path, headers=_hdr(tok), json={"title": "T"} if method == "POST" else None)
    assert res.status_code == expected_status
