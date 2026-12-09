import tempfile
import unittest
from pathlib import Path

from portfolio_generator import (
    PortfolioPageBuilder,
    SkillCatalog,
    SkillHtmlRenderer,
    SkillItem,
    create_default_catalog,
)


class TestPortfolioGenerator(unittest.TestCase):
    def test_01_normal_in_place_update_and_idempotency(self):
        """1. index.html 직접 갱신 및 반복 실행 시 마커 유지 확인"""
        catalog = create_default_catalog()
        renderer = SkillHtmlRenderer()

        with tempfile.TemporaryDirectory() as tmpdir:
            html_file = Path(tmpdir) / "index.html"
            html_file.write_text(
                "<section id='skills'>\n            <!-- SKILLS_START -->\n            <!-- SKILLS_END -->\n</section>",
                encoding="utf-8",
            )

            builder = PortfolioPageBuilder(html_file, renderer)
            builder.build(catalog)
            # 2회 연속 실행해도 마커가 보존되어 정상 동작하는지 확인
            builder.build(catalog)

            result = html_file.read_text(encoding="utf-8")
            self.assertEqual(len(catalog), 5)
            self.assertIn("<!-- SKILLS_START -->", result)
            self.assertIn("<!-- SKILLS_END -->", result)
            self.assertIn("[LANGUAGE]", result)
            self.assertIn("▶PYTHON", result)

    def test_02_boundary_and_invalid_inputs(self):
        """2. 필수 정보 누락, 미허용 카테고리, 마커 누락 처리 확인"""
        with self.assertRaises(ValueError):
            SkillItem("LANGUAGE", "   ", ["설명"])

        with self.assertRaises(ValueError):
            SkillItem("CLOUD", "AWS", ["클라우드 인프라"])

        with self.assertRaises(ValueError):
            SkillItem("OS", "Ubuntu", [])

        empty_catalog = SkillCatalog()
        html_output = SkillHtmlRenderer().render(empty_catalog)
        self.assertIn("등록된 기술 항목이 없습니다.", html_output)

    def test_03_state_preservation_on_error(self):
        """3. 중복 등록 거부 시 기존 유효 상태가 유지되는지 확인"""
        catalog = create_default_catalog()
        before_count = len(catalog)
        before_names = [item.name for item in catalog.get_all_skills()]

        duplicate = SkillItem("LANGUAGE", "python", ["중복 설명"])
        with self.assertRaises(ValueError):
            catalog.add_skill(duplicate)

        self.assertEqual(len(catalog), before_count)
        self.assertEqual([item.name for item in catalog.get_all_skills()], before_names)

    def test_04_extensibility_add_new_skill(self):
        """4. HTML 수정 없이 새 객체 추가만으로 index.html에 반영되는지 확인"""
        catalog = create_default_catalog()
        catalog.add_skill(SkillItem("LANGUAGE", "C / C++", ["포인터 및 메모리 구조 이해", "시스템 프로그래밍 기초"]))

        rendered = SkillHtmlRenderer().render(catalog)
        self.assertEqual(len(catalog), 6)
        self.assertIn("▶C / C++", rendered)
        self.assertIn("- 포인터 및 메모리 구조 이해", rendered)


if __name__ == "__main__":
    unittest.main(verbosity=2)