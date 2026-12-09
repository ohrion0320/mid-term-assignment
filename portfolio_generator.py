import html
from pathlib import Path


class SkillItem:
    """개별 기술 항목의 정보와 유효성 규칙을 책임지는 객체"""

    ALLOWED_CATEGORIES = ("LANGUAGE", "DBMS", "FRAMEWORK", "OS")

    def __init__(self, category, name, descriptions):
        self._validate(category, name, descriptions)
        self._category = category.strip().upper()
        self._name = name.strip()
        self._descriptions = tuple(desc.strip() for desc in descriptions)

    def _validate(self, category, name, descriptions):
        if not isinstance(category, str) or category.strip().upper() not in self.ALLOWED_CATEGORIES:
            raise ValueError(f"허용되지 않은 카테고리입니다: {category!r}")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("기술 이름(name)은 비어 있을 수 없습니다.")

        if not isinstance(descriptions, (list, tuple)) or len(descriptions) == 0:
            raise ValueError(f"'{name}' 항목에는 최소 1개 이상의 설명이 필요합니다.")

        for desc in descriptions:
            if not isinstance(desc, str) or not desc.strip():
                raise ValueError(f"'{name}' 항목의 설명에 빈 문자열이 포함되어 있습니다.")

    @property
    def category(self):
        return self._category

    @property
    def name(self):
        return self._name

    @property
    def descriptions(self):
        return self._descriptions


class SkillCatalog:
    """여러 SkillItem을 관리하고 중복 방지 및 분류 규칙을 수행하는 객체"""

    def __init__(self):
        self._items = []

    def add_skill(self, skill):
        if not isinstance(skill, SkillItem):
            raise TypeError("SkillItem 객체만 등록할 수 있습니다.")

        for existing in self._items:
            if existing.category == skill.category and existing.name.upper() == skill.name.upper():
                raise ValueError(f"이미 등록된 기술 항목입니다: [{skill.category}] {skill.name}")

        self._items.append(skill)

    def get_all_skills(self):
        return list(self._items)

    def get_grouped_skills(self):
        """허용된 카테고리 순서대로 기술 항목을 묶어 반환"""
        grouped = {}
        for category in SkillItem.ALLOWED_CATEGORIES:
            matched = [item for item in self._items if item.category == category]
            if matched:
                grouped[category] = matched
        return grouped

    def __len__(self):
        return len(self._items)


class SkillHtmlRenderer:
    """SkillCatalog의 데이터를 포트폴리오 HTML 마크업으로 변환하는 객체"""

    def render(self, catalog):
        if not isinstance(catalog, SkillCatalog):
            raise TypeError("SkillCatalog 객체가 필요합니다.")

        grouped = catalog.get_grouped_skills()
        if not grouped:
            return '            <div>\n                <p style="color: gray; margin-left: 20px;">등록된 기술 항목이 없습니다.</p>\n            </div>'

        blocks = []
        for category, items in grouped.items():
            lines = [
                "            <div>",
                f'                <h3 style="color: gray; font-size: 30px;">[{html.escape(category)}]</h3>',
            ]
            for item in items:
                escaped_name = html.escape(item.name)
                escaped_descs = "".join(f"<br>\n                        - {html.escape(d)}" for d in item.descriptions)
                lines.append(
                    f'                    <p style="color: gray; margin-top: -10px; margin-left: 20px; line-height: 30px;">'
                    f"▶{escaped_name}{escaped_descs}</p>"
                )
            lines.append("            </div>")
            blocks.append("\n".join(lines))

        return "\n".join(blocks)


class PortfolioPageBuilder:
    """index.html 내 지정된 주석 마커 사이의 영역을 렌더링 결과로 갱신하는 객체"""

    START_MARKER = "<!-- SKILLS_START -->"
    END_MARKER = "<!-- SKILLS_END -->"

    def __init__(self, html_path, renderer):
        self._html_path = Path(html_path)
        self._renderer = renderer

    def build(self, catalog):
        if not self._html_path.exists():
            raise FileNotFoundError(f"HTML 파일을 찾을 수 없습니다: {self._html_path}")

        content = self._html_path.read_text(encoding="utf-8")
        start_idx = content.find(self.START_MARKER)
        end_idx = content.find(self.END_MARKER)

        if start_idx == -1 or end_idx == -1 or start_idx >= end_idx:
            raise ValueError(
                f"'{self._html_path}' 파일에 올바른 '{self.START_MARKER}' 및 '{self.END_MARKER}' 마커가 없습니다."
            )

        skills_html = self._renderer.render(catalog)
        before = content[: start_idx + len(self.START_MARKER)]
        after = content[end_idx:]
        updated_html = f"{before}\n{skills_html}\n            {after}"

        self._html_path.write_text(updated_html, encoding="utf-8")
        return self._html_path


def create_default_catalog():
    """기존 포트폴리오의 SKILLS 데이터를 객체로 구성하여 반환"""
    catalog = SkillCatalog()
    initial_data = [
        SkillItem("LANGUAGE", "HTML/CSS", ["기초 UI 설계 및 기본 문법 습득"]),
        SkillItem(
            "LANGUAGE",
            "PYTHON",
            [
                "파이썬 문법 습득",
                "포인터 기반 트리 구현, 그래프 알고리즘이나 동적 계획법 활용 가능",
                "소켓 통신, TCP/UDP 클라이언트-서버 구조, 간단한 HTTP 통신 흐름을 직접 코드로 구현 가능",
            ],
        ),
        SkillItem(
            "DBMS",
            "ORACLE | MYSQL",
            [
                "DB 설치 및 기본 SQL 작성",
                "DB 모델링 기법 및 정규화",
                "트랜잭션의 개념 및 처리방법과 PL/SQL 작성",
            ],
        ),
        SkillItem(
            "FRAMEWORK",
            "DJANGO",
            [
                "Django / DRF 기반 RESTful API 구축",
                "ORM 쿼리 최적화",
                "비동기 백그라운드 처리 파이프라인",
            ],
        ),
        SkillItem(
            "OS",
            "ROCKY LINUX",
            [
                "엔터프라이즈 서버 환경 구축",
                "시스템 보안 강화",
                "Bash 스크립트 기반 자동화",
            ],
        ),
    ]
    for item in initial_data:
        catalog.add_skill(item)
    return catalog


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    catalog = create_default_catalog()
    renderer = SkillHtmlRenderer()
    builder = PortfolioPageBuilder(base_dir / "index.html", renderer)
    updated_file = builder.build(catalog)
    print(f"[완료] 총 {len(catalog)}개의 기술 항목을 반영하여 '{updated_file}' 파일을 갱신했습니다.")