"""Restricted public LP-60 fixture; not a natural-language compiler."""
import json
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SumRange:
    start: int
    stop: int


NUMBERS = {"零": 0, "一": 1, "二": 2, "十": 10, "一百": 100, "负二": -2}
PATTERNS = {
    "zh": r'定义函数“”，前提“”：\n    从(.+?)加到(.+?)的和\n\n显示结果',
    "en": r'Anonymous function, no preconditions:\n    Sum from (-?\d+) to (-?\d+) inclusive\n\nShow result',
}


def parse(text, language):
    match = re.fullmatch(PATTERNS[language], text)
    if not match:
        raise ValueError("无法识别此表达" if language == "zh" else "Unsupported expression")
    try:
        a, b = (NUMBERS[x] if language == "zh" else int(x) for x in match.groups())
    except (KeyError, ValueError):
        raise ValueError("未支持的数字" if language == "zh" else "Unsupported number") from None
    if a > b or b - a > 10000:
        raise ValueError("范围无效" if language == "zh" else "Invalid range")
    return SumRange(a, b)


def run_fixture():
    cases = []
    for left, right in [("一", "一百"), ("零", "零"), ("负二", "二"), ("十", "十"), ("二", "十")]:
        a, b = NUMBERS[left], NUMBERS[right]
        zh = f'定义函数“”，前提“”：\n    从{left}加到{right}的和\n\n显示结果'
        en = f'Anonymous function, no preconditions:\n    Sum from {a} to {b} inclusive\n\nShow result'
        z, e = parse(zh, "zh"), parse(en, "en")
        assert z == e == SumRange(a, b)
        expected = (b - a + 1) * (a + b) // 2
        actual = sum(range(z.start, z.stop + 1))
        assert actual == expected
        cases.append({"start": a, "stop": b, "result": actual, "ir_equal": True})
    rejected = []
    for left, right in [("十", "二"), ("甲", "十")]:
        try:
            parse(f'定义函数“”，前提“”：\n    从{left}加到{right}的和\n\n显示结果', "zh")
        except ValueError as exc:
            rejected.append(str(exc))
        else:
            raise AssertionError("Invalid input accepted")
    return {"scope": "synthetic fixed grammar only", "cases": cases, "zh_rejections": rejected,
            "human_study": "NOT_RUN", "sami": "NOT_IMPLEMENTED", "ai_comparison": "NOT_RUN",
            "production_pyignite": "NOT_RUN"}


if __name__ == "__main__":
    print(json.dumps(run_fixture(), ensure_ascii=False, indent=2))
