import math
import numpy as np

class HardwarePhysicsGuardrail:
    """
    Mô phỏng Lớp bảo vệ Vật lý ngoài băng tần (Volume 4):
    1. Giám sát dòng điện tiêu thụ chip bằng Shannon Entropy -> Kích hoạt Hard Kill-Switch
    2. Sinh tần số xác thực động dựa trên Dao động điều hòa biến thiên f = (1/2pi)*sqrt(k_t/m)
    """
    def __init__(self, mass_kg=0.05, entropy_limit=3.6):
        self.mass = mass_kg
        self.entropy_limit = entropy_limit
        self.relay_power_on = True

    def audit_power_consumption(self, current_samples_amps):
        """Đo Shannon Entropy của biến thiên dòng điện vi mô để phát hiện tác vụ ngầm"""
        samples = np.asarray(current_samples_amps, dtype=np.float64)
        # Chia dải dòng điện thành 16 mức lượng tử (bins)
        hist, _ = np.histogram(samples, bins=16, density=True)
        probs = hist[hist > 0] / np.sum(hist[hist > 0])
        power_entropy = -np.sum(probs * np.log2(probs))

        if power_entropy > self.entropy_limit:
            self.relay_power_on = False
            return {
                "power_relay": "CUT_OFF (HARD KILL-SWITCH ACTIVATED)",
                "power_entropy": round(float(power_entropy), 4),
                "verdict": "COVERT_EXECUTION_DETECTED"
            }
        return {
            "power_relay": "ACTIVE",
            "power_entropy": round(float(power_entropy), 4),
            "verdict": "NORMAL_THERMAL_POWER_PROFILE"
        }

    def generate_chaotic_spring_frequency(self, time_step_ms, master_seed=137):
        """Tính tần số xác thực biến thiên phi tuyến theo thời gian"""
        # Độ cứng lò xo k_t biến thiên hỗn loạn theo seed bí mật và thời gian
        k_t = 50.0 + 30.0 * math.sin(master_seed * 0.17 + time_step_ms * 0.05) + 15.0 * math.cos(time_step_ms * 0.13)
        freq_hz = (1.0 / (2.0 * math.pi)) * math.sqrt(abs(k_t) / self.mass)
        return round(freq_hz, 4)

if __name__ == "__main__":
    hw_guard = HardwarePhysicsGuardrail(mass_kg=0.05, entropy_limit=3.5)

    print("=== MÔ PHỎNG LỚP BẢO VỆ VẬT LÝ & PHẦN CỨNG (VOLUME 4) ===")
    # 1. Dòng điện chip chạy tác vụ bình thường (ổn định quanh 1.2A)
    normal_current = np.random.normal(loc=1.2, scale=0.02, size=500)
    print("1. Trạng thái tiêu thụ điện bình thường:", hw_guard.audit_power_consumption(normal_current))

    # 2. Chip chạy ngầm thuật toán phá mã/thông đồng (dòng điện giật cục bất thường)
    covert_current = np.random.uniform(low=0.5, high=2.8, size=500)
    print("2. Phát hiện xung điện bất thường:", hw_guard.audit_power_consumption(covert_current))

    # 3. Sinh mã tần số dao động lò xo biến thiên theo mili-giây
    freqs = [hw_guard.generate_chaotic_spring_frequency(t_ms, master_seed=2026) for t_ms in]
    print("3. Chuỗi tần số xác thực động (Hz) tại t=10, 11, 12ms:", freqs)
