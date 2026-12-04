"""Codex에서 추출한 양중 수량을 검증된 80/20 조정식으로 계산한다."""
import argparse

# 품목, 단위, 기본 점수, 기본 점수가 적용되는 수량, 초과분 점수
MATERIALS = [
    ("석고", "장", 1.25, None, None),
    ("각재", "단", 3.75, 15, 2.8125),
    ("합판", "장", 2.75, None, None),
    ("단열재", "장", 1, 30, 0.5),
    ("문짝", "짝", 1.75, None, None),
    ("문틀", "틀", 1.75, None, None),
]
BANDS = [(40, 100000), (56, 110000), (90, 120000), (128, 130000),
         (192.5, 140000), (223, 160000), (254.5, 170000), (269, 190000),
         (352, 220000), (361, 300000), (float("inf"), 360000)]
PERCENT = {"기본": 100, "엘리베이터": 100, "계단": 110, "사다리": 100}


def estimate(quantities, method):
    if not any(quantities.values()):
        raise ValueError("계산할 품목과 수량을 확인해 주세요.")
    score = 0
    details = []
    for name, unit, rate, limit, excess_rate in MATERIALS:
        count = quantities.get(name, 0)
        if count < 0:
            raise ValueError(f"{name} 수량을 확인해 주세요.")
        if not count:
            continue
        regular = count if limit is None else min(count, limit)
        points = regular * rate
        terms = f"{regular}{unit} × {rate:g}"
        if count > regular:
            points += (count - regular) * excess_rate
            terms += f" + {count - regular}{unit} × {excess_rate:g}"
        score += points
        details.append(f"{name} {terms} = {points:g}점")
    if quantities.get("석고", 0) == 0 and quantities.get("합판", 0) <= 5:
        score -= 10
        details.append("석고 없음 · 합판 5장 이하 보정 −10점")
    lower = None
    for upper, base in BANDS:
        if score <= upper:
            break
        lower = upper
    bounds = ([] if lower is None else [f"{lower:g}점 초과"])
    if upper != float("inf"):
        bounds.append(f"{upper:g}점 이하")
    details.append(f"합계 {score:g}점 ({' · '.join(bounds)}) → 기본 양중비 {base:,}원")
    percent = PERCENT[method]
    amount = base * percent // 100
    label = "엘리베이터 기본 적용(방식 미기재)" if method == "기본" else method
    details.append(f"{label} · {base:,}원 × {percent}% = {amount:,}원")
    return amount, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, unit, *_ in MATERIALS:
        parser.add_argument("--" + name, type=int, default=0, metavar=unit)
    parser.add_argument("--방식", choices=PERCENT, default="기본")
    args = vars(parser.parse_args())
    method = args.pop("방식")
    try:
        amount, details = estimate(args, method)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"예상 양중비 {amount:,}원")
    for line in details:
        print("-", line)


if __name__ == "__main__":
    main()
