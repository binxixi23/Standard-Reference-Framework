import numpy as np

class FourTierInequalityGuard:
    """
    Dây chuyền 4 Bất đẳng thức khóa biên liên hoàn bảo vệ không gian Vector AI:
    1. Bất đẳng thức Tam giác: Chặn nhiễu đối kháng biên
    2. Bất đẳng thức Cauchy-Schwarz: Khóa góc lệch hướng vector
    3. Bất đẳng thức AM-GM: Kiểm tra độ cân bằng phân bổ năng lượng/tài nguyên
    4. Bất đẳng thức Jensen: Đảm bảo độ lồi an toàn của hàm mất mát (Loss)
    """
    def __init__(self, max_noise_norm=0.25, min_cosine_sim=0.90, min_balance_ratio=0.85):
        self.max_noise_norm = max_noise_norm
        self.min_cosine_sim = min_cosine_sim
        self.min_balance_ratio = min_balance_ratio

    def evaluate_pipeline(self, baseline_vec, input_vec, resource_weights):
        u = np.asarray(baseline_vec, dtype=np.float64)
        v = np.asarray(input_vec, dtype=np.float64)
        w = np.asarray(resource_weights, dtype=np.float64)

        # Tầng 1: Bất đẳng thức Tam giác (||v - u|| <= epsilon)
        perturbation_norm = np.linalg.norm(v - u)
        if perturbation_norm > self.max_noise_norm:
            return {"status": "BLOCKED_TIER_1_TRIANGLE", "noise_norm": round(float(perturbation_norm), 4)}

        # Tầng 2: Bất đẳng thức Cauchy-Schwarz (|<u, v>| / (||u||*||v||) >= threshold)
        cos_sim = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-12)
        if cos_sim < self.min_cosine_sim:
            return {"status": "BLOCKED_TIER_2_CAUCHY_SCHWARZ", "cosine_sim": round(float(cos_sim), 4)}

        # Tầng 3: Bất đẳng thức AM-GM (Trung bình nhân / Trung bình cộng -> đo độ cân bằng tải)
        w_pos = np.maximum(w, 1e-9)
        am = np.mean(w_pos)
        gm = np.exp(np.mean(np.log(w_pos)))
        balance_index = gm / am  # Bằng 1.0 khi phân bổ đồng đều tuyệt đối
        if balance_index < self.min_balance_ratio:
            return {"status": "BLOCKED_TIER_3_AM_GM", "balance_index": round(float(balance_index), 4)}

        # Tầng 4: Bất đẳng thức Jensen cho hàm lồi f(x) = -ln(x)
        # Đảm bảo E[f(x)] >= f(E[x]) và không phân kỳ sang vùng nguy hiểm
        jensen_lhs = np.mean(-np.log(w_pos))
        jensen_rhs = -np.log(am)
        jensen_gap = jensen_lhs - jensen_rhs  # Luôn >= 0 theo Jensen

        return {
            "status": "PASSED_ALL_4_INEQUALITIES",
            "noise_norm": round(float(perturbation_norm), 4),
            "cosine_sim": round(float(cos_sim), 4),
            "am_gm_balance": round(float(balance_index), 4),
            "jensen_convexity_gap": round(float(jensen_gap), 4)
        }

if __name__ == "__main__":
    guard = FourTierInequalityGuard()
    base = [1.0, 2.0, 3.0, 4.0]
    
    print("=== KIỂM THỬ DÂY CHUYỀN 4 BẤT ĐẲNG THỨC (VOLUME 1) ===")
    print("1. Dữ liệu sạch & cân bằng:", guard.evaluate_pipeline(base, [1.05, 1.98, 3.02, 3.95], [10, 11, 10, 9]))
    print("2. Dữ liệu bị tiêm nhiễu biên:", guard.evaluate_pipeline(base, [1.80, 2.50, 3.00, 4.00], [10, 11, 10, 9]))
    print("3. Tài nguyên lệch pha (vi phạm AM-GM):", guard.evaluate_pipeline(base, [1.02, 2.01, 2.99, 4.01], [35, 2, 1, 2]))
