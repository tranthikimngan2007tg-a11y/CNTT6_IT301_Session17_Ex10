"""Bảng thi đua tài xế FUTA: xếp nhiều tiêu chí bằng sorted, key và tính ổn định."""

RULES = ("thi đua", "danh bạ")


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def valid_drivers(drivers):
    """Trả (list tài xế hợp lệ, list thông báo bỏ qua); điểm phải từ 0 đến 5, số chuyến không âm."""
    hop_le = []
    bo_qua = []
    for code, name, trips, score in drivers:
        # Kiểm tra điểm trước, rồi mới kiểm tra số chuyến.
        if not 0 <= score <= 5:
            bo_qua.append(f"Bỏ qua {code}: điểm {score}")
        elif trips < 0:
            bo_qua.append(f"Bỏ qua {code}: số chuyến {trips}")
        else:
            hop_le.append((code, name, trips, score))
    return hop_le, bo_qua


def _sap_xep_theo_quy_tac(drivers, rule):
    """Trả list tài xế đã xếp theo quy tắc (đã chuẩn hóa), hoặc None nếu quy tắc sai."""
    if rule == "thi đua":
        # Điểm giảm dần, số chuyến giảm dần, mã tăng dần:
        # đổi dấu hai giá trị số để sorted tăng dần, mã giữ nguyên chiều tăng.
        return sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
    if rule == "danh bạ":
        # Tên giảm dần nhưng khi cùng tên thì mã phải tăng dần.
        # Không đổi dấu được chuỗi nên xếp hai lượt dựa vào tính ổn định:
        # lượt 1 xếp phụ (mã tăng dần), lượt 2 xếp chính (tên giảm dần).
        theo_ma = sorted(drivers, key=lambda d: d[0])
        return sorted(theo_ma, key=lambda d: d[1], reverse=True)
    return None


def rank_drivers(drivers, rule):
    """List mã tài xế theo quy tắc; quy tắc sai trả thông báo "Quy tắc không hợp lệ: ..."."""
    rule = normalize(rule)
    da_xep = _sap_xep_theo_quy_tac(drivers, rule)
    if da_xep is None:
        return f"Quy tắc không hợp lệ: {rule}"
    return [d[0] for d in da_xep]


def board(drivers, rule, k):
    """Bảng k dòng "1. TX098 Hưng 4.9 điểm, 61 chuyến" sau khi bỏ bản ghi lỗi, rồi các dòng "Bỏ qua ..."."""
    rule = normalize(rule)
    if rule not in RULES:
        return [f"Quy tắc không hợp lệ: {rule}"]
    hop_le, bo_qua = valid_drivers(drivers)
    dong = []
    if k > 0:
        da_xep = _sap_xep_theo_quy_tac(hop_le, rule)
        for hang, (code, name, trips, score) in enumerate(da_xep[:k], start=1):
            dong.append(f"{hang}. {code} {name} {score} điểm, {trips} chuyến")
    dong.extend(bo_qua)
    return dong


if __name__ == "__main__":
    drivers = [("TX204", "Minh", 52, 4.8), ("TX117", "Khang", 61, 4.9), ("TX309", "Long", 48, 4.8),
               ("TX150", "Minh", 52, 4.8), ("TX221", "Tâm", 40, 4.6), ("TX098", "Hưng", 61, 4.9),
               ("TX999", "Phúc", 30, 5.5)]
    print("\n".join(board(drivers, "Thi đua", 4)))
    print("Danh bạ:", rank_drivers(valid_drivers(drivers)[0], " danh bạ "))
    print(board(drivers, "doanh thu", 3))
    print(len(board(drivers, "thi đua", 0)), len(board(drivers, "thi đua", 99)))
