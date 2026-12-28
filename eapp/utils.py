def tao_ma(prefix, so_thu_tu):
    """Tạo mã có số thứ tự ba chữ số, ví dụ PTN001 hoặc HD012."""
    return f"{prefix}{int(so_thu_tu):03d}"


CHU_SO = ("không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín")
TEN_NHOM = ("", "nghìn", "triệu", "tỷ", "nghìn tỷ", "triệu tỷ")


def _doc_nhom_ba_so(number, doc_du=False):
    tram = number // 100
    chuc = (number % 100) // 10
    don_vi = number % 10
    words = []

    if tram:
        words.extend((CHU_SO[tram], "trăm"))
    elif doc_du and number:
        words.extend(("không", "trăm"))

    if chuc > 1:
        words.extend((CHU_SO[chuc], "mươi"))
        if don_vi == 1:
            words.append("mốt")
        elif don_vi == 4:
            words.append("tư")
        elif don_vi == 5:
            words.append("lăm")
        elif don_vi:
            words.append(CHU_SO[don_vi])
    elif chuc == 1:
        words.append("mười")
        if don_vi == 5:
            words.append("lăm")
        elif don_vi:
            words.append(CHU_SO[don_vi])
    elif don_vi:
        if tram or doc_du:
            words.append("lẻ")
        words.append(CHU_SO[don_vi])

    return " ".join(words)


def doc_so_tien(amount):
    """Đọc số tiền nguyên VND bằng chữ để in trên hóa đơn."""
    number = int(round(float(amount or 0)))
    if number == 0:
        return "Không đồng"

    prefix = "âm " if number < 0 else ""
    number = abs(number)
    groups = []
    while number:
        groups.append(number % 1000)
        number //= 1000

    highest_group = len(groups) - 1
    parts = []
    for index in range(highest_group, -1, -1):
        group = groups[index]
        if group == 0:
            continue
        text = _doc_nhom_ba_so(group, doc_du=index < highest_group)
        scale = TEN_NHOM[index] if index < len(TEN_NHOM) else ""
        parts.append(" ".join(part for part in (text, scale) if part))

    return prefix + " ".join(parts).capitalize() + " đồng"
