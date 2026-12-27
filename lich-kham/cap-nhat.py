#!/usr/bin/env python3
"""Cập nhật lịch khám trong index.html từ 2 file JSON của API đặt lịch.

Dùng:  python3 lich-kham/cap-nhat.py <tan-binh.json> <quan-7.json> [--ghi]
  - File JSON: phản hồi gốc của API, hoặc file kết quả Firecrawl (có khóa rawHtml).
  - Không có --ghi: chỉ báo thay đổi, không sửa file.
Mã thoát: 0 = xong (dòng KET_QUA cho biết có thay đổi hay không),
          2 = dữ liệu bất thường, KHÔNG ghi, cần người xem lại.
Ngày đã qua được giữ nguyên; từ ngày đầu tiên API trả về trở đi thì thay bằng dữ liệu mới.
"""
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
README = HERE.parent / "README.md"
SPEC = {"47": (0, 0), "17": (1, 0), "16": (2, 1), "90": (2, 2), "48": (2, 3), "5": (3, 0), "84": (4, 0)}
DEPT = ["Nội Thận", "Nội tiết", "Tim mạch", "Nội tổng quát", "Béo phì"]
SITE = ["Tân Bình", "Quận 7"]
TITLES = {"pgs": "PGS", "gs": "GS", "ts": "TS", "ths": "ThS", "bsnt": "BSNT", "bs": "BS", "ckii": "CKII",
          "cki": "CKI", "ck2": "CKII", "ck1": "CKI", "cn": "CN", "cv": "CV"}
TITLE_RE = re.compile(r"(pgs|gs|ths|ts|bsnt|bs|ckii|cki|ck2|ck1|cn|cv)[\s.]*", re.I)


def stop(msg):
    print("BẤT THƯỜNG:", msg)
    print("KET_QUA: DUNG_LAI")
    sys.exit(2)


def load(path, site_code):
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(d, dict) and "rawHtml" in d:
            t = re.sub(r"^.*?<pre[^>]*>|</pre>.*$", "", d["rawHtml"], flags=re.S)
            try:
                d = json.loads(t)
            except ValueError:
                d = json.loads(html.unescape(t))
        rows = d["data"]["data"]["result"]
    except (ValueError, KeyError, TypeError) as e:
        stop(f"{path}: không đọc được dữ liệu lịch ({type(e).__name__}). API có thể đã đổi.")
    if not rows:
        stop(f"{path}: API không trả về ca nào.")
    if {str(x.get("site_code")) for x in rows} != {site_code}:
        stop(f"{path}: sai cơ sở, cần site_code={site_code}.")
    return [x for x in rows if str(x["specialist_code"]) in SPEC]


def minutes(s):
    return int(s[:2]) * 60 + int(s[3:5])


def room_label(name):
    s = re.sub(r"^TA5 - ", "", re.sub(r"\s+", " ", (name or "").strip()))
    low = s.lower()
    m = re.search(r"(\d+)$", s)
    k = str(int(m.group(1))) if m else ""
    cn, ng = "chủ nhật" in low, "ngoài giờ" in low
    if "nghiệm pháp" in low:
        return "P. Nghiệm pháp bàn nghiêng"
    if "dinh dưỡng" in low:
        return "P. Tư vấn dinh dưỡng"
    if "vận động" in low:
        return "P. Tư vấn vận động"
    if "tạo dáng" in low:
        return "P. Tạo dáng" + (f" CN {k}" if cn else f" ngoài giờ {k}" if ng else "")
    if "cân nặng" in low:
        return "PK Cân nặng " + ("CN " if cn else "") + k
    if "bàn chân" in low:
        return ("PK Bàn chân ĐTĐ " + k).strip()
    if "suy tim" in low:
        return "PK 2 – Suy Tim"
    if "van tim" in low:
        return "PK 4 – Bệnh van tim"
    if " nhi" in low:
        return ("PK Nhi " + k).strip()
    if cn and k:
        return "PK CN " + k
    if ng and k:
        return "PK ngoài giờ " + k
    m = re.search(r"(\d+) ngoài giờ", low)
    if m:
        return f"PK {m.group(1)} ngoài giờ"
    return "PK " + k if k else (s or "Chưa rõ phòng")


def parse_name(raw):
    """Trả về [học vị, tên, ẩn danh]."""
    s = re.sub(r"\s+", " ", raw.strip())
    if "oncall" in s.lower():
        return ["chưa công bố tên", "BS VIP trực", 1]
    if s.lower() in ("cv vận động", "cv dinh dưỡng"):
        return ["chuyên viên, chưa công bố tên", "Tư vấn " + s[3:].lower(), 1]
    got = []
    while True:
        m = TITLE_RE.match(s)
        if not m:
            break
        got.append(TITLES[m.group(1).lower()])
        s = s[m.end():]
    return [".".join(got) or "BS", s.strip(), 0]


def dm(d):
    return f"{int(d[8:])}/{int(d[5:7])}"


def main():
    args = [a for a in sys.argv[1:] if a != "--ghi"]
    write = "--ghi" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    text = PAGE.read_text(encoding="utf-8")
    m = re.search(r"const RAW = (\{.*?\})(;?\n)", text, re.S)
    raw = json.loads(m.group(1))
    api = [(0, x) for x in load(args[0], "1")] + [(1, x) for x in load(args[1], "3")]
    docs, rooms, old_days = raw["docs"], raw["rooms"], raw["days"]
    pos = {d[0]: i for i, d in enumerate(docs)}
    cut = min(x["start"][:10] for _, x in api)
    today = datetime.now(timezone(timedelta(hours=7))).date().isoformat()
    if cut > (date.fromisoformat(today) + timedelta(days=4)).isoformat():
        stop(f"Lịch bắt đầu từ {cut}, quá xa hôm nay {today}.")

    new_docs, warn, seen = [], [], set()
    fresh = []
    for site, x in api:
        code = str(x["employee_code"])
        if code not in pos:
            docs.append([code, *parse_name(x["employee_name"])])
            pos[code] = len(docs) - 1
            new_docs.append(code)
        dept, sub = SPEC[str(x["specialist_code"])]
        label = room_label(x["room_name"])
        if label not in rooms:
            rooms.append(label)
            warn.append(f"phòng mới: {label}")
        key = (pos[code], site, dept, sub, x["start"][:10], minutes(x["start_hour"]), minutes(x["end_hour"]),
               rooms.index(label), int(bool(x["room"].get("vip"))))
        if key not in seen:
            seen.add(key)
            fresh.append(key)

    old = [tuple(s[:4]) + (old_days[s[4]],) + tuple(s[5:]) for s in raw["sess"]]
    keep = [s for s in old if s[4] < cut]
    before = {s for s in old if s[4] >= cut}
    after = set(fresh)
    old_last, new_last = old_days[-1], max(s[4] for s in fresh)

    # Chốt chặn: so số ca từng cơ sở, từng khoa trên các ngày cả hai bên cùng có
    both = {s[4] for s in before}
    cb = Counter((s[1], s[2]) for s in before)
    ca = Counter((s[1], s[2]) for s in after if s[4] in both)
    for (site, dept), n in cb.items():
        if n >= 30 and ca[(site, dept)] < 0.6 * n:
            stop(f"{DEPT[dept]} {SITE[site]} giảm từ {n} còn {ca[(site, dept)]} ca trên cùng khoảng ngày.")
    if new_last < old_last:
        stop(f"Lịch mới chỉ đến {new_last}, ngắn hơn lịch đang có ({old_last}).")

    gone, come = before - after, {s for s in after - before if s[4] <= old_last}
    extra = [s for s in fresh if s[4] > old_last]
    by_day = Counter(s[4] for s in fresh)
    normal = sorted(n for d, n in by_day.items() if date.fromisoformat(d).weekday() < 6)
    mid = normal[len(normal) // 2]
    for d, n in sorted(by_day.items()):
        if date.fromisoformat(d).weekday() < 6 and n < 0.5 * mid:
            warn.append(f"ngày {dm(d)} chỉ có {n} ca (ngày thường khoảng {mid}): có thể nghỉ lễ hoặc chưa công bố đủ")

    def line(s):
        d = docs[s[0]]
        return (f"{dm(s[4])} {SITE[s[1]]} {DEPT[s[2]]}: {d[1]} {d[2]} "
                f"{s[5]//60:02d}:{s[5]%60:02d}–{s[6]//60:02d}:{s[6]%60:02d} {rooms[s[7]]}{' (VIP)' if s[8] else ''}")

    print(f"Lịch trên web: đến {dm(old_last)}. Lịch mới: {dm(cut)}–{dm(new_last)}, {len(fresh)} ca.")
    print(f"Ca bỏ: {len(gone)}. Ca thêm trong các ngày đã có: {len(come)}. Ca ở ngày mới công bố: {len(extra)}.")
    if gone or come:
        per = defaultdict(lambda: [0, 0])
        for s in gone:
            per[(s[1], s[2])][0] += 1
        for s in come:
            per[(s[1], s[2])][1] += 1
        for (site, dept), (a, b) in sorted(per.items()):
            print(f"  {SITE[site]} – {DEPT[dept]}: bỏ {a}, thêm {b}")
        for sign, group in (("-", gone), ("+", come)):
            for s in sorted(group, key=lambda s: (s[4], s[1], s[2], s[5]))[:25]:
                print("  ", sign, line(s))
    for c in new_docs:
        d = docs[pos[c]]
        where = sorted({f"{DEPT[s[2]]} {SITE[s[1]]}" for s in fresh if s[0] == pos[c]})
        print(f"Bác sĩ mới: {d[1]} {d[2]} ({', '.join(where)})")
    for w in warn:
        print("Lưu ý:", w)
    # ngày thường quá ít ca: đưa vào "partial" để trang cảnh báo
    few = [d for d, n in sorted(by_day.items()) if date.fromisoformat(d).weekday() < 6 and n < 0.5 * mid]
    if before == after:
        print("KET_QUA: KHONG_DOI")
        return

    days = [d for d in old_days if d < cut] + sorted({s[4] for s in fresh})
    idx = {d: i for i, d in enumerate(days)}
    fresh.sort(key=lambda s: (s[2], s[4], s[0], s[1], s[5]))
    raw["days"] = days
    raw["partial"] = sorted({d for d in raw["partial"] if d in idx and d < cut} | set(few))
    raw["sess"] = [list(s[:4]) + [idx[s[4]]] + list(s[5:]) for s in keep + fresh]
    out = text[:m.start()] + "const RAW = " + json.dumps(raw, ensure_ascii=False, separators=(",", ":")) + m.group(2) + text[m.end():]
    t = date.fromisoformat(today)
    out, n = re.subn(r"lấy lần gần nhất ngày \d+/\d+/\d+", f"lấy lần gần nhất ngày {t.day}/{t.month}/{t.year}", out)
    if n != 1:
        stop("Không tìm thấy dòng ngày lấy dữ liệu ở chân trang.")
    if write:
        PAGE.write_text(out, encoding="utf-8")
        r = README.read_text(encoding="utf-8")
        r = re.sub(r"\(\d+/\d+/\d+–\d+/\d+/\d+, chọn theo tháng\)",
                   f"({dm(days[0])}/{days[0][:4]}–{dm(days[-1])}/{days[-1][:4]}, chọn theo tháng)", r)
        README.write_text(r, encoding="utf-8")
    print("KET_QUA: " + ("DA_GHI" if write else "CO_THAY_DOI"))


if __name__ == "__main__":
    main()
