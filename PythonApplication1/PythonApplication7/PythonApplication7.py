import sympy as sp
from sympy.plotting import plot
import numpy as np
from scipy.optimize import fsolve

def main():
    # ==========================================
    # ЧАСТЬ 1: Символьные вычисления (SymPy)
    # ==========================================
    print("--- ЧАСТЬ 1: Символьные вычисления ---")
    x = sp.Symbol('x')
    f = x**2 * sp.sin(x)
    
    # Нахождение производной и интеграла
    df = sp.diff(f, x)
    int_f = sp.integrate(f, x)
    
    # Вывод результатов в консоль
    print("Исходная функция f(x):", f)
    print("Производная f'(x):", df)
    print("Интеграл F(x):", int_f)
    print("\n")

    # ==========================================
    # ЧАСТЬ 2: Численное решение уравнений (SciPy)
    # ==========================================
    print("--- ЧАСТЬ 2: Численное решение уравнений ---")
    
    # 2.1 Одиночное уравнение: e^x - 5x = 0
    def nonlinear_equation(var):
        return np.exp(var) - 5 * var
    
    root = fsolve(nonlinear_equation, 1.0)
    print(f"Корень одиночного уравнения: x = {root[0]:.5f}")
    
    # 2.2 Система уравнений: x^2 + y^2 = 4 и e^x + y = 1
    def system_of_equations(vars_array):
        x_val, y_val = vars_array
        eq1 = x_val**2 + y_val**2 - 4
        eq2 = np.exp(x_val) + y_val - 1
        return [eq1, eq2]
    
    solution = fsolve(system_of_equations, [1.0, -1.0])
    print(f"Решение системы уравнений:")
    print(f"x = {solution[0]:.5f}")
    print(f"y = {solution[1]:.5f}")
    print("\n")

    # ==========================================
    # ЧАСТЬ 3: Графическое отображение
    # ==========================================
    print("--- ЧАСТЬ 3: Построение графиков ---")
    print("Окно с графиками открывается... (скрипт завершит работу после его закрытия)")
    
    # Подготовка графиков
    p = plot(f, df, int_f, (x, -10, 10), show=False, legend=True, 
             title="Графики функции, ее производной и интеграла")
    
    # Настройка стилей
    p[0].line_color = 'blue'
    p[0].label = 'f(x) = x^2*sin(x)'
    
    p[1].line_color = 'red'
    p[1].label = "f'(x) (Производная)"
    
    p[2].line_color = 'green'
    p[2].label = 'F(x) (Интеграл)'
    
    # Отображение (блокирует выполнение, поэтому стоит в конце)
    p.show()

if __name__ == "__main__":
    main()