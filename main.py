import math
import tkinter as tk
from tkinter import ttk, messagebox


class ReliabilityApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Расчет надежности системы (7 элементов)")
        self.root.geometry("760x620")
        self.root.resizable(False, False)

        # Стоимость одного исходного элемента по заданию
        self.BASE_UNIT_COST = 5.0
        self.BASE_ELEMENTS_COUNT = 7

        # Варианты дополнительного резервирования: (название, кол-во, P_рез, цена за 1 шт)
        self.RESERVE_OPTIONS = {
            "none": ("Без дополнительного резерва", 0, 0.0, 0.0),
            "opt1": ("3 элемента (P = 0.60, цена = 7.0)", 3, 0.60, 7.0),
            "opt2": ("4 элемента (P = 0.30, цена = 2.0)", 4, 0.30, 2.0),
            "opt3": ("5 элементов (P = 0.26, цена = 1.3)", 5, 0.26, 1.3),
        }

        self._build_ui()
        # Показываем приветствие и инструкцию сразу после запуска окна
        self.root.after(200, self.show_instruction)

    def _build_ui(self):
        pad = {"padx": 12, "pady": 6}

        # Верхняя панель с заголовком и кнопкой инструкции
        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=12, pady=(12, 4))

        ttk.Label(
            header,
            text="Структурный расчет надежности: Э1 → Э2 → Э3 → (Э4 ‖ Э5) → Э6 → Э7",
            font=("Segoe UI", 12, "bold"),
        ).pack(side="left")

        ttk.Button(
            header,
            text="Инструкция",
            command=self.show_instruction,
        ).pack(side="right")

        # Блок ввода времени и интенсивностей отказов
        input_frame = ttk.LabelFrame(self.root, text="1. Исходные параметры")
        input_frame.pack(fill="x", **pad)

        # Время работы t
        time_row = ttk.Frame(input_frame)
        time_row.pack(fill="x", padx=10, pady=6)
        ttk.Label(time_row, text="Время работы t (ч):", width=24).pack(side="left")
        self.time_var = tk.StringVar(value="1000")
        ttk.Entry(time_row, textvariable=self.time_var, width=18).pack(side="left")

        # Интенсивности отказов для 7 элементов
        grid_frame = ttk.Frame(input_frame)
        grid_frame.pack(fill="x", padx=10, pady=(4, 10))

        self.lambda_vars = []
        default_lambdas = [
            "4.1e-5", "4.5e-5", "4.5e-5",
            "4.7e-5", "4.5e-5", "4.9e-5", "4.1e-5"
        ]
        for i in range(7):
            row = i // 4
            col = (i % 4) * 2
            ttk.Label(grid_frame, text=f"λ{i+1} (ч⁻¹):").grid(
                row=row, column=col, padx=(8, 4), pady=4, sticky="e"
            )
            var = tk.StringVar(value=default_lambdas[i])
            self.lambda_vars.append(var)
            ttk.Entry(grid_frame, textvariable=var, width=12).grid(
                row=row, column=col + 1, padx=(0, 10), pady=4, sticky="w"
            )

        # Блок выбора резервирования
        res_frame = ttk.LabelFrame(self.root, text="2. Способ повышения надежности (резерв)")
        res_frame.pack(fill="x", **pad)

        self.reserve_choice = tk.StringVar(value="none")
        for key, (label, _, _, _) in self.RESERVE_OPTIONS.items():
            ttk.Radiobutton(
                res_frame,
                text=label,
                variable=self.reserve_choice,
                value=key,
            ).pack(anchor="w", padx=14, pady=3)

        # Кнопка расчета
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=12, pady=8)
        ttk.Button(
            btn_frame,
            text="Рассчитать надежность и стоимость",
            command=self.calculate,
        ).pack(side="left", ipadx=14, ipady=4)

        ttk.Button(
            btn_frame,
            text="Очистить результаты",
            command=self.clear_results,
        ).pack(side="left", padx=10, ipadx=8, ipady=4)

        # Поле вывода результатов
        out_frame = ttk.LabelFrame(self.root, text="3. Результаты расчета")
        out_frame.pack(fill="both", expand=True, padx=12, pady=(4, 12))

        self.result_text = tk.Text(
            out_frame,
            height=14,
            font=("Consolas", 10),
            state="disabled",
            wrap="word",
            bg="#f8f9fa",
            padx=10,
            pady=8,
        )
        self.result_text.pack(fill="both", expand=True, padx=6, pady=6)

    def show_instruction(self):
        text = (
            "Добро пожаловать в программу расчета надежности системы!\n\n"
            "Что делает приложение:\n"
            "Программа рассчитывает суммарную вероятность безотказной работы PΣ "
            "и общую стоимость системы из 7 элементов по схеме:\n"
            "Э1 → Э2 → Э3 → (Э4 ‖ Э5) → Э6 → Э7.\n"
            "Также можно оценить, как изменится надежность и цена при добавлении "
            "параллельного резерва.\n\n"
            "Как пользоваться:\n"
            "1. Введите время работы t в часах.\n"
            "2. Задайте интенсивности отказов λ1…λ7 (поддерживается формат 4.1e-5).\n"
            "3. При необходимости выберите один из трех вариантов резервирования:\n"
            "   • 3 элемента с надежностью 0.6 и стоимостью 7\n"
            "   • 4 элемента с надежностью 0.3 и стоимостью 2\n"
            "   • 5 элементов с надежностью 0.26 и стоимостью 1.3\n"
            "4. Нажмите «Рассчитать надежность и стоимость».\n\n"
            "Подсказка: вернуться к этой памятке можно в любой момент по кнопке «Инструкция»."
        )
        messagebox.showinfo("Приветствие и инструкция", text)

    def clear_results(self):
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.config(state="disabled")

    def calculate(self):
        try:
            t = float(self.time_var.get().strip().replace(",", "."))
            if t < 0:
                raise ValueError("Время не может быть отрицательным.")

            lambdas = []
            for idx, var in enumerate(self.lambda_vars, start=1):
                val = float(var.get().strip().replace(",", "."))
                if val < 0:
                    raise ValueError(f"Интенсивность λ{idx} не может быть отрицательной.")
                lambdas.append(val)
        except ValueError as err:
            messagebox.showerror("Ошибка ввода", f"Проверьте введенные числа:\n{err}")
            return

        # Надежность каждого из 7 исходных элементов
        p_vals = [math.exp(-lam * t) for lam in lambdas]
        q_vals = [1.0 - p for p in p_vals]

        # Схема: Э1 -> Э2 -> Э3 -> (Э4 || Э5) -> Э6 -> Э7
        p_parallel_45 = 1.0 - q_vals[3] * q_vals[4]
        p_base = p_vals[0] * p_vals[1] * p_vals[2] * p_parallel_45 * p_vals[5] * p_vals[6]
        cost_base = self.BASE_ELEMENTS_COUNT * self.BASE_UNIT_COST

        # Резерв
        choice = self.reserve_choice.get()
        opt_name, res_count, res_p, res_unit_cost = self.RESERVE_OPTIONS[choice]

        if res_count > 0:
            # Параллельное подключение резервной группы к системе
            q_res_group = (1.0 - res_p) ** res_count
            p_res_group = 1.0 - q_res_group
            p_total = 1.0 - (1.0 - p_base) * q_res_group
            cost_res = res_count * res_unit_cost
            cost_total = cost_base + cost_res
        else:
            p_res_group = 0.0
            p_total = p_base
            cost_res = 0.0
            cost_total = cost_base

        lines = [
            f"Время наработки: t = {t:.2f} ч",
            "-" * 58,
            "Вероятности безотказной работы исходных элементов:",
        ]
        for i in range(7):
            lines.append(
                f"  Э{i+1}: λ{i+1} = {lambdas[i]:.2e} ч⁻¹  |  p{i+1} = {p_vals[i]:.6f}  |  q{i+1} = {q_vals[i]:.6f}"
            )

        lines.extend([
            "-" * 58,
            f"Узел (Э4 ‖ Э5):         P4-5 = {p_parallel_45:.6f}",
            f"Исходная система:       Pисх = {p_base:.6f}  (Qисх = {1 - p_base:.6f})",
            f"Стоимость исходная:     Cисх = {cost_base:.2f} у.е. (7 × {self.BASE_UNIT_COST:.2f})",
            "-" * 58,
            f"Выбранный резерв:       {opt_name}",
        ])

        if res_count > 0:
            lines.extend([
                f"Надежность группы рез.: Pрез = {p_res_group:.6f}",
                f"Стоимость резерва:      Cрез = {cost_res:.2f} у.е. ({res_count} × {res_unit_cost:.2f})",
                f"Итоговая надежность:    PΣ   = {p_total:.6f}  (QΣ = {1 - p_total:.6f})",
                f"Прирост надежности:     ΔP   = +{p_total - p_base:.6f}",
                f"Итоговая стоимость:     CΣ   = {cost_total:.2f} у.е.",
            ])
        else:
            lines.extend([
                f"Итоговая надежность:    PΣ   = {p_total:.6f}",
                f"Итоговая стоимость:     CΣ   = {cost_total:.2f} у.е.",
            ])

        self.result_text.config(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", "\n".join(lines))
        self.result_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = ReliabilityApp(root)
    root.mainloop()