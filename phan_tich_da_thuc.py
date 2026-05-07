"""
Bài 4: Chương trình phân tích đa thức thành nhân tử với lời giải từng bước.

Phương pháp:
- Sử dụng hàm factor (tự cài đặt) để có kết quả phân tích.
- Từ kết quả, suy luận ngược ra bài giải bằng cách tách các hạng tử
  của thừa số thứ nhất nhân với thừa số còn lại.
- Hỗ trợ đệ quy cho trường hợp nhiều nhân tử.

Hỗ trợ: đa thức 1 biến (x) với hệ số nguyên.
Phương pháp phân tích: tìm nghiệm hữu tỉ + chia đa thức.
"""


# ======================== PHẦN 1: CÀI ĐẶT ĐA THỨC ========================

class Polynomial:
    """
    Lớp biểu diễn đa thức 1 biến.
    coeffs[i] là hệ số của x^i.
    Ví dụ: x^2 - 1 -> coeffs = [-1, 0, 1]
    """
    
    def __init__(self, coeffs=None):
        """coeffs[i] = hệ số của x^i"""
        if coeffs is None:
            self.coeffs = [0]
        else:
            self.coeffs = list(coeffs)
            self._trim()
    
    def _trim(self):
        """Loại bỏ các hệ số 0 ở bậc cao nhất."""
        while len(self.coeffs) > 1 and self.coeffs[-1] == 0:
            self.coeffs.pop()
    
    @property
    def degree(self):
        """Bậc của đa thức."""
        return len(self.coeffs) - 1
    
    def evaluate(self, x):
        """Tính giá trị đa thức tại x."""
        result = 0
        for i in range(len(self.coeffs) - 1, -1, -1):
            result = result * x + self.coeffs[i]
        return result
    
    def __add__(self, other):
        if isinstance(other, (int, float)):
            other = Polynomial([other])
        n = max(len(self.coeffs), len(other.coeffs))
        result = [0] * n
        for i in range(len(self.coeffs)):
            result[i] += self.coeffs[i]
        for i in range(len(other.coeffs)):
            result[i] += other.coeffs[i]
        return Polynomial(result)
    
    def __sub__(self, other):
        if isinstance(other, (int, float)):
            other = Polynomial([other])
        n = max(len(self.coeffs), len(other.coeffs))
        result = [0] * n
        for i in range(len(self.coeffs)):
            result[i] += self.coeffs[i]
        for i in range(len(other.coeffs)):
            result[i] -= other.coeffs[i]
        return Polynomial(result)
    
    def __mul__(self, other):
        if isinstance(other, (int, float)):
            other = Polynomial([other])
        n = len(self.coeffs) + len(other.coeffs) - 1
        result = [0] * n
        for i in range(len(self.coeffs)):
            for j in range(len(other.coeffs)):
                result[i + j] += self.coeffs[i] * other.coeffs[j]
        return Polynomial(result)
    
    def __neg__(self):
        return Polynomial([-c for c in self.coeffs])
    
    def __eq__(self, other):
        if isinstance(other, (int, float)):
            other = Polynomial([other])
        return self.coeffs == other.coeffs
    
    def is_zero(self):
        return all(c == 0 for c in self.coeffs)
    
    def divmod(self, divisor):
        """Chia đa thức: trả về (thương, dư)."""
        if divisor.is_zero():
            raise ValueError("Không thể chia cho đa thức 0")
        
        # Sử dụng phân số để tránh sai số
        from fractions import Fraction
        
        dividend = [Fraction(c) for c in self.coeffs]
        div_coeffs = [Fraction(c) for c in divisor.coeffs]
        
        if len(dividend) < len(div_coeffs):
            return Polynomial([0]), Polynomial(self.coeffs)
        
        quotient = [Fraction(0)] * (len(dividend) - len(div_coeffs) + 1)
        
        for i in range(len(quotient) - 1, -1, -1):
            quotient[i] = dividend[i + len(div_coeffs) - 1] / div_coeffs[-1]
            for j in range(len(div_coeffs)):
                dividend[i + j] -= quotient[i] * div_coeffs[j]
        
        # Chuyển về int nếu có thể
        q_int = []
        for c in quotient:
            if c.denominator == 1:
                q_int.append(int(c))
            else:
                q_int.append(float(c))
        
        r_int = []
        for c in dividend[:len(div_coeffs) - 1]:
            if isinstance(c, Fraction) and c.denominator == 1:
                r_int.append(int(c))
            else:
                r_int.append(float(c) if isinstance(c, Fraction) else c)
        
        return Polynomial(q_int), Polynomial(r_int if r_int else [0])
    
    def __str__(self):
        return format_polynomial(self)
    
    def __repr__(self):
        return f"Polynomial({self.coeffs})"


def format_polynomial(poly, var='x'):
    """Định dạng đa thức thành chuỗi đẹp."""
    if poly.is_zero():
        return "0"
    
    terms = []
    for i in range(len(poly.coeffs) - 1, -1, -1):
        c = poly.coeffs[i]
        if c == 0:
            continue
        
        if i == 0:
            term = str(abs(c))
        elif i == 1:
            if abs(c) == 1:
                term = var
            else:
                term = f"{abs(c)}{var}"
        else:
            if abs(c) == 1:
                term = f"{var}^{i}"
            else:
                term = f"{abs(c)}{var}^{i}"
        
        if not terms:
            if c < 0:
                terms.append(f"-{term}")
            else:
                terms.append(term)
        else:
            if c < 0:
                terms.append(f" - {term}")
            else:
                terms.append(f" + {term}")
    
    return ''.join(terms) if terms else "0"


def format_factor(poly, var='x'):
    """Định dạng nhân tử (thêm ngoặc nếu cần)."""
    s = format_polynomial(poly, var)
    if poly.degree >= 1 and len([c for c in poly.coeffs if c != 0]) > 1:
        return f"({s})"
    return s


# ======================== PHẦN 2: PHÂN TÍCH NHÂN TỬ ========================

def find_rational_roots(poly):
    """
    Tìm nghiệm hữu tỉ của đa thức bằng định lý nghiệm hữu tỉ.
    Nếu p/q là nghiệm thì p | a0 và q | an.
    """
    from fractions import Fraction
    
    if poly.degree == 0:
        return []
    
    a0 = abs(int(poly.coeffs[0])) if poly.coeffs[0] != 0 else 0
    an = abs(int(poly.coeffs[-1]))
    
    if a0 == 0:
        # x = 0 là nghiệm
        roots = [Fraction(0)]
        # Chia cho x và tìm tiếp
        quotient, _ = poly.divmod(Polynomial([0, 1]))
        roots.extend(find_rational_roots(quotient))
        return roots
    
    # Tìm ước của a0 và an
    divisors_a0 = get_divisors(a0)
    divisors_an = get_divisors(an)
    
    roots = []
    candidates = set()
    for p in divisors_a0:
        for q in divisors_an:
            candidates.add(Fraction(p, q))
            candidates.add(Fraction(-p, q))
    
    for r in sorted(candidates, key=lambda x: (abs(x), x)):
        # Kiểm tra r có phải nghiệm không
        val = Fraction(0)
        for i in range(len(poly.coeffs)):
            val += Fraction(poly.coeffs[i]) * (r ** i)
        if val == 0:
            roots.append(r)
    
    return roots


def get_divisors(n):
    """Tìm tất cả ước dương của n."""
    if n == 0:
        return [1]
    divisors = []
    for i in range(1, abs(n) + 1):
        if n % i == 0:
            divisors.append(i)
    return divisors


def factor_polynomial(poly):
    """
    Phân tích đa thức thành nhân tử.
    Trả về: (hệ_số_chung, [(nhân_tử_1, số_mũ_1), (nhân_tử_2, số_mũ_2), ...])
    """
    from fractions import Fraction
    
    if poly.degree == 0:
        return poly.coeffs[0], []
    
    # Đặt hệ số chung (GCD của tất cả hệ số)
    from math import gcd
    common = abs(poly.coeffs[-1])
    for c in poly.coeffs:
        if c != 0:
            common = gcd(common, abs(int(c)))
    
    if poly.coeffs[-1] < 0:
        common = -common
    
    # Chia cho hệ số chung
    if common != 0 and common != 1:
        reduced = Polynomial([c // common for c in poly.coeffs])
    else:
        common = 1
        reduced = poly
    
    # Phân tích đa thức đã rút gọn
    factors = []
    current = reduced
    
    while current.degree >= 1:
        roots = find_rational_roots(current)
        if not roots:
            # Không tìm được nghiệm hữu tỉ -> đa thức bất khả quy
            factors.append((current, 1))
            break
        
        root = roots[0]
        # Nhân tử tương ứng: (x - root)
        # Nếu root = p/q thì nhân tử là (qx - p)
        if root.denominator == 1:
            linear = Polynomial([-int(root), 1])  # x - root
        else:
            linear = Polynomial([-int(root.numerator), int(root.denominator)])
            # Cần điều chỉnh hệ số chung
            common = common  # giữ nguyên vì ta sẽ xử lý sau
        
        # Đếm bội số
        count = 0
        while True:
            q, r = current.divmod(linear)
            if r.is_zero():
                count += 1
                current = q
            else:
                break
        
        factors.append((linear, count))
    
    # Nếu current còn lại là hằng số != 1
    if current.degree == 0 and current.coeffs[0] != 1:
        common *= current.coeffs[0]
    
    return common, factors


# ======================== PHẦN 3: GIẢI TỪNG BƯỚC ========================

def giai_tung_buoc(poly, var='x'):
    """
    Giải từng bước bài toán phân tích đa thức thành nhân tử.
    Sử dụng phương pháp: tách hạng tử + nhóm + đặt nhân tử chung.
    """
    print(f"\n{'='*60}")
    print(f"  PHÂN TÍCH ĐA THỨC THÀNH NHÂN TỬ")
    print(f"{'='*60}")
    print(f"\n  Đề bài: Phân tích  {format_polynomial(poly, var)}")
    print(f"\n  Giải:")
    
    # Phân tích
    coeff, factors = factor_polynomial(poly)
    
    # Kiểm tra nếu không phân tích được
    if not factors:
        print(f"  {format_polynomial(poly, var)} không phân tích được thành nhân tử.")
        print(f"\n{'='*60}")
        return
    
    if len(factors) == 1 and factors[0][1] == 1 and coeff == 1:
        print(f"  {format_polynomial(poly, var)} không phân tích được thành nhân tử trên Q.")
        print(f"\n{'='*60}")
        return
    
    # Xây dựng danh sách tất cả nhân tử (kể cả lặp)
    all_factors = []
    for f, exp in factors:
        for _ in range(exp):
            all_factors.append(f)
    
    # Hiển thị lời giải
    print(f"  {format_polynomial(poly, var)}")
    
    if coeff != 1:
        # Bước đặt hệ số chung
        inner_poly = Polynomial([c // coeff for c in poly.coeffs])
        print(f"= {coeff}({format_polynomial(inner_poly, var)})")
        giai_nhom_de_quy(inner_poly, all_factors, var, prefix=f"{coeff}")
    else:
        giai_nhom_de_quy(poly, all_factors, var, prefix="")
    
    print(f"\n{'='*60}")


def giai_nhom_de_quy(poly, factors, var='x', prefix=""):
    """
    Giải bằng phương pháp nhóm - đệ quy.
    Tách hạng tử của nhân tử thứ nhất, nhân với tích các nhân tử còn lại.
    """
    if len(factors) < 2:
        return
    
    # Lấy nhân tử thứ nhất và phần còn lại
    f1 = factors[0]
    remaining_factors = factors[1:]
    
    # Tính tích các nhân tử còn lại
    f2 = remaining_factors[0]
    for i in range(1, len(remaining_factors)):
        f2 = f2 * remaining_factors[i]
    
    # Lấy các hạng tử của f1
    terms_f1 = []
    for i in range(len(f1.coeffs) - 1, -1, -1):
        if f1.coeffs[i] != 0:
            p = [0] * (i + 1)
            p[i] = f1.coeffs[i]
            terms_f1.append(Polynomial(p))
    
    if len(terms_f1) < 2:
        # f1 chỉ có 1 hạng tử, thử với f2
        if len(remaining_factors) >= 2:
            f1 = remaining_factors[0]
            f2_new = factors[0]
            for i in range(1, len(remaining_factors)):
                if i > 0:
                    f2_new = f2_new * remaining_factors[i]
            # Thử lại
            terms_f1 = []
            for i in range(len(f1.coeffs) - 1, -1, -1):
                if f1.coeffs[i] != 0:
                    p = [0] * (i + 1)
                    p[i] = f1.coeffs[i]
                    terms_f1.append(Polynomial(p))
            f2 = f2_new
    
    if len(terms_f1) < 2:
        # Hiển thị kết quả trực tiếp
        result = prefix
        for f in factors:
            result += format_factor(f, var)
        print(f"= {result}")
        return
    
    # Bước 1: Tách thành nhóm
    # Mỗi hạng tử của f1 nhân với f2
    groups = []
    for term in terms_f1:
        group = term * f2
        groups.append(group)
    
    # Hiển thị bước nhóm
    step1_parts = []
    for g in groups:
        step1_parts.append(format_factor(g, var))
    
    step1 = step1_parts[0]
    for i in range(1, len(step1_parts)):
        g_str = format_polynomial(groups[i], var)
        # Kiểm tra dấu
        highest_nonzero = 0
        for j in range(len(groups[i].coeffs) - 1, -1, -1):
            if groups[i].coeffs[j] != 0:
                highest_nonzero = j
                break
        if groups[i].coeffs[highest_nonzero] < 0:
            neg_group = -groups[i]
            step1 += f" - {format_factor(neg_group, var)}"
        else:
            step1 += f" + {step1_parts[i]}"
    
    if prefix:
        print(f"= {prefix}[{step1}]")
    else:
        print(f"= {step1}")
    
    # Bước 2: Đặt nhân tử chung mỗi nhóm
    step2_parts = []
    for term in terms_f1:
        part = f"{format_polynomial(term, var)}{format_factor(f2, var)}"
        step2_parts.append(part)
    
    step2 = step2_parts[0]
    for i in range(1, len(step2_parts)):
        # Kiểm tra dấu của hạng tử
        highest_idx = 0
        for j in range(len(terms_f1[i].coeffs) - 1, -1, -1):
            if terms_f1[i].coeffs[j] != 0:
                highest_idx = j
                break
        if terms_f1[i].coeffs[highest_idx] < 0:
            neg_term = -terms_f1[i]
            step2 += f" - {format_polynomial(neg_term, var)}{format_factor(f2, var)}"
        else:
            step2 += f" + {step2_parts[i]}"
    
    if prefix:
        print(f"= {prefix}[{step2}]")
    else:
        print(f"= {step2}")
    
    # Bước 3: Kết quả cuối cùng
    if len(remaining_factors) >= 2:
        # Đệ quy: phân tích f2 tiếp
        result = prefix + format_factor(f1, var)
        for rf in remaining_factors:
            result += format_factor(rf, var)
        print(f"= {result}")
    else:
        result = prefix + format_factor(f1, var) + format_factor(f2, var)
        print(f"= {result}")


# ======================== PHẦN 4: PARSE BIỂU THỨC ========================

def parse_polynomial(expr_str, var='x'):
    """
    Parse chuỗi biểu thức thành đối tượng Polynomial.
    Hỗ trợ: x^n, ax^n, +, -, hằng số.
    Ví dụ: "x^2 - 3x + 2", "2x^3 + x - 1"
    """
    import re
    
    expr_str = expr_str.replace(' ', '').replace('-', '+-')
    expr_str = expr_str.replace('**', '^')
    
    # Tách thành các hạng tử
    terms = [t for t in expr_str.split('+') if t]
    
    coeffs_dict = {}
    
    for term in terms:
        term = term.strip()
        if not term:
            continue
        
        if var not in term:
            # Hằng số
            coeffs_dict[0] = coeffs_dict.get(0, 0) + int(term)
        elif '^' in term:
            # ax^n
            parts = term.split(var + '^')
            if len(parts) == 2:
                coeff_str = parts[0]
                exp_str = parts[1]
                
                if coeff_str == '' or coeff_str == '+':
                    coeff = 1
                elif coeff_str == '-':
                    coeff = -1
                else:
                    coeff = int(coeff_str)
                
                exp = int(exp_str)
                coeffs_dict[exp] = coeffs_dict.get(exp, 0) + coeff
        else:
            # ax (bậc 1)
            parts = term.split(var)
            coeff_str = parts[0]
            
            if coeff_str == '' or coeff_str == '+':
                coeff = 1
            elif coeff_str == '-':
                coeff = -1
            else:
                coeff = int(coeff_str)
            
            coeffs_dict[1] = coeffs_dict.get(1, 0) + coeff
    
    if not coeffs_dict:
        return Polynomial([0])
    
    max_deg = max(coeffs_dict.keys())
    coeffs = [0] * (max_deg + 1)
    for exp, coeff in coeffs_dict.items():
        coeffs[exp] = coeff
    
    return Polynomial(coeffs)


# ======================== PHẦN 5: CHƯƠNG TRÌNH CHÍNH ========================

def main():
    print("\n" + "="*60)
    print("  CHƯƠNG TRÌNH PHÂN TÍCH ĐA THỨC THÀNH NHÂN TỬ")
    print("  (Giải từng bước - Phương pháp nhóm hạng tử)")
    print("="*60)
    
    # Các ví dụ minh họa
    examples = [
        ("x^2 - 1", "Hiệu hai bình phương"),
        ("x^2 - 3x + 2", "Tam thức bậc hai"),
        ("x^3 - 1", "Hiệu hai lập phương"),
        ("x^3 + 3x^2 + 3x + 1", "Lập phương của tổng"),
        ("2x^2 + 5x + 3", "Tam thức có hệ số"),
        ("x^4 - 1", "Nhiều nhân tử"),
    ]
    
    print("\n  Các ví dụ minh họa:")
    print("  " + "-"*56)
    
    for expr_str, desc in examples:
        print(f"\n  [{desc}]")
        poly = parse_polynomial(expr_str)
        giai_tung_buoc(poly)
    
    # Cho phép người dùng nhập
    print("\n" + "-"*60)
    print("  NHẬP ĐA THỨC ĐỂ PHÂN TÍCH")
    print("  Cú pháp: dùng ^ cho lũy thừa")
    print("  Ví dụ: x^2-1, x^3+3x^2+3x+1, 2x^2+5x+3")
    print("  Nhập 'q' để thoát")
    print("-"*60)
    
    while True:
        try:
            user_input = input("\n  Nhập đa thức: ").strip()
            if user_input.lower() == 'q':
                print("\n  Cảm ơn bạn đã sử dụng chương trình!")
                break
            if user_input:
                poly = parse_polynomial(user_input)
                print(f"  Đa thức nhận được: {format_polynomial(poly)}")
                giai_tung_buoc(poly)
        except Exception as e:
            print(f"  Lỗi: {e}")
            print("  Vui lòng kiểm tra lại cú pháp.")


if __name__ == "__main__":
    main()
