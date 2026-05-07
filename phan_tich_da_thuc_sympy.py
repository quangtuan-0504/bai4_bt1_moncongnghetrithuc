"""
Bài 4: Chương trình phân tích đa thức thành nhân tử với lời giải từng bước.
Sử dụng SymPy để factor đa thức, sau đó suy luận ngược ra bài giải
bằng cách tách các hạng tử của thừa số thứ nhất nhân với thừa số còn lại.
"""

from sympy import symbols, factor, expand, Poly, Add, Mul, Pow, latex
from sympy.core.numbers import Integer, NegativeOne


def get_terms(expr):
    """Lấy danh sách các hạng tử của một biểu thức."""
    if isinstance(expr, Add):
        return list(expr.args)
    return [expr]


def format_expr(expr):
    """Định dạng biểu thức thành chuỗi dễ đọc."""
    s = str(expr)
    s = s.replace('**', '^').replace('*', '')
    return s


def format_with_sign(expr):
    """Định dạng biểu thức với dấu phía trước."""
    s = format_expr(expr)
    if s.startswith('-'):
        return ' - ' + s[1:]
    else:
        return ' + ' + s


def format_group(expr):
    """Định dạng một nhóm (có thể cần dấu ngoặc)."""
    s = format_expr(expr)
    terms = get_terms(expr)
    if len(terms) > 1:
        return '(' + s + ')'
    return s


def phan_tich_2_nhan_tu(f1, f2, var_list):
    """
    Phân tích đa thức = f1 * f2 thành nhân tử với lời giải từng bước.
    Phương pháp: Tách các hạng tử của f1 để nhân phân phối với f2.
    
    Ví dụ: x^2 - y^2 = (x+y)(x-y)
    Bước 1: Tách f1 = x + y thành x và y
    Bước 2: x*(x-y) + y*(x-y) = x^2 - xy + xy - y^2
    Nhóm lại: (x^2 - xy) + (xy - y^2) = x(x-y) + y(x-y) = (x+y)(x-y)
    """
    steps = []
    
    # Lấy các hạng tử của thừa số thứ nhất
    terms_f1 = get_terms(f1)
    
    if len(terms_f1) < 2:
        return None  # Không thể tách nếu chỉ có 1 hạng tử
    
    # Bước 1: Tách thành các nhóm
    # Mỗi hạng tử của f1 nhân với f2 tạo thành một nhóm
    groups = []
    for term in terms_f1:
        group = expand(term * f2)
        groups.append(group)
    
    # Hiển thị bước tách nhóm
    group_strs = []
    for g in groups:
        group_strs.append(format_group(g))
    step1 = ' + '.join(group_strs)
    # Sửa lại dấu: thay "+ (-" thành "- ("
    step1 = step1.replace('+ (-', '- (')
    step1 = step1.replace('+ -', '- ')
    steps.append(step1)
    
    # Bước 2: Đặt nhân tử chung mỗi nhóm
    factored_groups = []
    for i, term in enumerate(terms_f1):
        factored_group = format_expr(term) + format_group(f2)
        factored_groups.append(factored_group)
    
    step2_parts = []
    for fg in factored_groups:
        step2_parts.append(fg)
    
    step2 = ' + '.join(step2_parts)
    step2 = step2.replace('+ -', '- ')
    step2 = step2.replace('+ (-', '- (')
    steps.append(step2)
    
    # Bước 3: Kết quả cuối cùng
    step3 = format_group(f1) + format_group(f2)
    steps.append(step3)
    
    return steps


def phan_tich_voi_he_so(coeff, factors, var_list):
    """
    Xử lý trường hợp có hệ số chung: coeff * f1 * f2 * ...
    """
    steps = []
    
    if len(factors) == 2:
        f1, f2 = factors
        inner_steps = phan_tich_2_nhan_tu(f1, f2, var_list)
        if inner_steps:
            if coeff != 1:
                coeff_str = format_expr(coeff)
                for s in inner_steps:
                    steps.append(coeff_str + '[' + s + ']')
            else:
                steps = inner_steps
    elif len(factors) == 1:
        # Chỉ có 1 nhân tử (có thể là lũy thừa)
        steps.append(format_expr(coeff) + format_group(factors[0]))
    else:
        # Nhiều hơn 2 nhân tử - xử lý đệ quy
        # Nhóm 2 nhân tử đầu tiên lại
        f1 = factors[0]
        remaining = factors[1:]
        f2_combined = Mul(*remaining)
        
        inner_steps = phan_tich_2_nhan_tu(f1, expand(f2_combined), var_list)
        if inner_steps:
            if coeff != 1:
                coeff_str = format_expr(coeff)
                for s in inner_steps:
                    steps.append(coeff_str + '[' + s + ']')
            else:
                steps = inner_steps
    
    return steps


def extract_factors(factored_expr):
    """
    Trích xuất hệ số và các nhân tử từ biểu thức đã phân tích.
    Trả về (coefficient, [list of factors])
    """
    if isinstance(factored_expr, Mul):
        coeff = Integer(1)
        factors = []
        for arg in factored_expr.args:
            if arg.is_number:
                coeff *= arg
            elif isinstance(arg, Pow) and arg.args[1].is_number and arg.args[1] > 0:
                # Ví dụ: (x+1)^2 -> thêm (x+1) hai lần
                base = arg.args[0]
                exp_val = int(arg.args[1])
                for _ in range(exp_val):
                    factors.append(base)
            else:
                factors.append(arg)
        return coeff, factors
    elif isinstance(factored_expr, Pow):
        base = factored_expr.args[0]
        exp_val = int(factored_expr.args[1])
        factors = [base] * exp_val
        return Integer(1), factors
    else:
        return Integer(1), [factored_expr]


def giai_phan_tich(expr_str, var_list=None):
    """
    Hàm chính: Phân tích đa thức thành nhân tử với lời giải từng bước.
    
    Parameters:
        expr_str: Chuỗi biểu thức đa thức (ví dụ: "x**2 - y**2")
        var_list: Danh sách biến (nếu None sẽ tự phát hiện)
    """
    # Tạo biến
    if var_list is None:
        # Phát hiện biến từ chuỗi
        x, y, z, a, b, c = symbols('x y z a b c')
        var_list = [x, y, z, a, b, c]
    
    # Parse biểu thức
    from sympy import sympify
    expr = sympify(expr_str)
    
    # Phân tích bằng hàm factor
    factored = factor(expr)
    
    print(f"Phân tích đa thức thành nhân tử: {format_expr(expr)}")
    print(f"{'='*50}")
    
    # Nếu không phân tích được (kết quả giống ban đầu)
    if expand(factored - expr) == 0 and not isinstance(factored, Mul) and not isinstance(factored, Pow):
        print(f"Đa thức {format_expr(expr)} không phân tích được thành nhân tử.")
        return
    
    # Trích xuất các nhân tử
    coeff, factors = extract_factors(factored)
    
    print(f"\nKết quả: {format_expr(expr)} = {format_expr(factored)}")
    print(f"\nLời giải từng bước:")
    print(f"  {format_expr(expr)}")
    
    # Tạo lời giải từng bước
    if len(factors) >= 2:
        steps = phan_tich_voi_he_so(coeff, factors, var_list)
        if steps:
            for step in steps:
                print(f"= {step}")
        else:
            print(f"= {format_expr(factored)}")
    elif coeff != 1 and len(factors) == 1:
        # Trường hợp đặt nhân tử chung là hằng số
        print(f"= {format_expr(coeff)}({format_expr(factors[0])})")
    else:
        print(f"= {format_expr(factored)}")
    
    print()


def giai_phan_tich_chi_tiet(expr_str):
    """
    Phiên bản chi tiết hơn với nhiều phương pháp phân tích.
    Hỗ trợ: đặt nhân tử chung, nhóm hạng tử, hằng đẳng thức.
    """
    from sympy import sympify, gcd, Rational
    
    x, y, z, a, b, c = symbols('x y z a b c')
    expr = sympify(expr_str)
    factored = factor(expr)
    
    print(f"\n{'='*60}")
    print(f"  PHÂN TÍCH ĐA THỨC THÀNH NHÂN TỬ")
    print(f"{'='*60}")
    print(f"\n  Đề bài: Phân tích {format_expr(expr)}")
    print(f"\n  Giải:")
    print(f"  {format_expr(expr)}")
    
    # Kiểm tra nếu không phân tích được
    if expand(factored - expr) == 0 and not isinstance(factored, Mul) and not isinstance(factored, Pow):
        print(f"\n  => Đa thức không phân tích được thành nhân tử trên Q.")
        return
    
    # Trích xuất nhân tử
    coeff, factors = extract_factors(factored)
    
    if len(factors) < 2:
        if coeff != 1:
            print(f"= {format_expr(coeff)}*{format_group(factors[0])}")
        else:
            print(f"= {format_expr(factored)}")
        print(f"\n{'='*60}")
        return
    
    # Phương pháp nhóm hạng tử (cho 2 nhân tử)
    if len(factors) == 2:
        f1, f2 = factors
        terms_f1 = get_terms(f1)
        
        if len(terms_f1) >= 2:
            # Bước 1: Tách thành nhóm
            groups = []
            for term in terms_f1:
                group = expand(term * f2)
                groups.append(group)
            
            # Hiển thị nhóm
            group_strs = []
            for g in groups:
                group_strs.append(format_group(g))
            
            step1 = ''
            for i, gs in enumerate(group_strs):
                if i == 0:
                    step1 += gs
                else:
                    expanded_g = groups[i]
                    terms_g = get_terms(expanded_g)
                    # Kiểm tra dấu của hạng tử đầu tiên trong nhóm
                    first_term = terms_g[0] if terms_g else expanded_g
                    if str(first_term).startswith('-') or (hasattr(first_term, 'could_extract_minus_sign') and first_term.could_extract_minus_sign()):
                        step1 += ' - ' + format_group(-expanded_g)
                    else:
                        step1 += ' + ' + gs
            
            if coeff != 1 and coeff != -1:
                print(f"= {format_expr(coeff)}[{step1}]")
            elif coeff == -1:
                print(f"= -[{step1}]")
            else:
                print(f"= {step1}")
            
            # Bước 2: Đặt nhân tử chung mỗi nhóm
            factored_parts = []
            for i, term in enumerate(terms_f1):
                part = f"{format_expr(term)}{format_group(f2)}"
                factored_parts.append(part)
            
            step2 = ''
            for i, fp in enumerate(factored_parts):
                if i == 0:
                    step2 += fp
                else:
                    if str(terms_f1[i]).startswith('-') or (hasattr(terms_f1[i], 'could_extract_minus_sign') and terms_f1[i].could_extract_minus_sign()):
                        neg_term = -terms_f1[i]
                        step2 += ' - ' + f"{format_expr(neg_term)}{format_group(f2)}"
                    else:
                        step2 += ' + ' + fp
            
            if coeff != 1 and coeff != -1:
                print(f"= {format_expr(coeff)}[{step2}]")
            elif coeff == -1:
                print(f"= -[{step2}]")
            else:
                print(f"= {step2}")
            
            # Bước 3: Kết quả
            result = format_group(f1) + format_group(f2)
            if coeff != 1 and coeff != -1:
                print(f"= {format_expr(coeff)}{result}")
            elif coeff == -1:
                print(f"= -{result}")
            else:
                print(f"= {result}")
        else:
            print(f"= {format_expr(factored)}")
    else:
        # Nhiều hơn 2 nhân tử - hiển thị kết quả trực tiếp
        result = ''
        if coeff != 1:
            result = format_expr(coeff)
        for f in factors:
            result += format_group(f)
        print(f"= {result}")
    
    print(f"\n{'='*60}")


# ==================== CHƯƠNG TRÌNH CHÍNH ====================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  CHƯƠNG TRÌNH PHÂN TÍCH ĐA THỨC THÀNH NHÂN TỬ")
    print("  (Với lời giải từng bước)")
    print("="*60)
    
    # Ví dụ 1: x^2 - y^2 (Hiệu hai bình phương)
    giai_phan_tich_chi_tiet("x**2 - y**2")
    
    # Ví dụ 2: x^2 + 2*x*y + y^2 (Bình phương của tổng)
    giai_phan_tich_chi_tiet("x**2 + 2*x*y + y**2")
    
    # Ví dụ 3: x^3 - y^3 (Hiệu hai lập phương)
    giai_phan_tich_chi_tiet("x**3 - y**3")
    
    # Ví dụ 4: x^2 + 3*x + 2
    giai_phan_tich_chi_tiet("x**2 + 3*x + 2")
    
    # Ví dụ 5: 2*x^2 + 5*x + 3
    giai_phan_tich_chi_tiet("2*x**2 + 5*x + 3")
    
    # Ví dụ 6: x^3 + 3*x^2 + 3*x + 1
    giai_phan_tich_chi_tiet("x**3 + 3*x**2 + 3*x + 1")
    
    print("\n" + "-"*60)
    print("  Nhập đa thức để phân tích (hoặc 'q' để thoát)")
    print("  Cú pháp: dùng ** cho lũy thừa, * cho nhân")
    print("  Ví dụ: x**2 - y**2, x**3 + 8, a**2 - 2*a*b + b**2")
    print("-"*60)
    
    while True:
        try:
            user_input = input("\n  Nhập đa thức: ").strip()
            if user_input.lower() == 'q':
                print("\n  Cảm ơn bạn đã sử dụng chương trình!")
                break
            if user_input:
                giai_phan_tich_chi_tiet(user_input)
        except Exception as e:
            print(f"  Lỗi: {e}")
            print("  Vui lòng kiểm tra lại cú pháp biểu thức.")
