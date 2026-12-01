import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import random
import math
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import codificare
import incrucisare

class GeneticAlgorithmGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("GA Visualizer - Full Generation Dashboard")
        self.root.geometry("1400x950")
        
        self.nr_sim = 10
        self.intA, self.intB = -1.0, 2.0
        self.a, self.b, self.c = -1.0, 1.0, 2.0
        self.d_input = 2
        self.p_crossover = 0.8
        self.p_mutation = 0.1
        
        self.current_step = 0
        self.pop = []
        self.l = 0

        self.setup_ui()

    def setup_ui(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        ctrl_frame = ttk.Frame(self.root, padding=10)
        ctrl_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        params = [
            ("Pop Size", "10"),
            ("Interval", "-1 2"),
            ("Coeffs", "-1 1 2"),
            ("Precision", "2"),
            ("P Cross", "0.8"),
            ("P Mut", "0.1")
        ]
        
        self.entries = {}
        for i, (label, default) in enumerate(params):
            ttk.Label(ctrl_frame, text=label).grid(row=0, column=i*2, padx=5)
            entry = ttk.Entry(ctrl_frame, width=8)
            entry.insert(0, default)
            entry.grid(row=0, column=i*2+1, padx=5)
            self.entries[label] = entry

        ttk.Button(ctrl_frame, text="Init", command=self.initialize_ga).grid(row=0, column=len(params)*2, padx=10)
        self.next_btn = ttk.Button(ctrl_frame, text="Next Gen", command=self.next_generation, state="disabled")
        self.next_btn.grid(row=0, column=len(params)*2+1, padx=5)

        self.status_label = ttk.Label(ctrl_frame, text="Status: Ready", font=("Arial", 10, "bold"))
        self.status_label.grid(row=0, column=len(params)*2+2, padx=20)

        left_panel = ttk.Frame(self.root)
        left_panel.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        self.fig, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas_plot = FigureCanvasTkAgg(self.fig, master=left_panel)
        self.canvas_plot.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        vis_container = ttk.LabelFrame(self.root, text="Generation Lifecycle Report")
        vis_container.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        
        self.v_scroll = ttk.Scrollbar(vis_container, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.vis_canvas = tk.Canvas(vis_container, bg="white", yscrollcommand=self.v_scroll.set)
        self.vis_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.v_scroll.config(command=self.vis_canvas.yview)

    def f(self, x):
        return self.a * x**2 + self.b * x + self.c

    def initialize_ga(self):
        try:
            self.nr_sim = int(self.entries["Pop Size"].get())
            int_vals = self.entries["Interval"].get().split()
            self.intA, self.intB = float(int_vals[0]), float(int_vals[1])
            abc_vals = self.entries["Coeffs"].get().split()
            self.a, self.b, self.c = float(abc_vals[0]), float(abc_vals[1]), float(abc_vals[2])
            self.d_input = int(self.entries["Precision"].get())
            self.p_crossover = float(self.entries["P Cross"].get())
            self.p_mutation = float(self.entries["P Mut"].get())
        except: return

        self.l = math.ceil(math.log2((self.intB - self.intA) * (10 ** self.d_input)))
        codificare.a, codificare.d, codificare.l = self.intA, (self.intB - self.intA) / (2 ** self.l), self.l
        self.pop = [codificare.TO(np.random.uniform(self.intA, self.intB)) for _ in range(self.nr_sim)]
        self.current_step = 0
        self.next_btn.config(state="normal")
        self.status_label.config(text="Status: Initialized")
        self.vis_canvas.delete("all")
        self.vis_canvas.create_text(20, 30, text="Generation 0 Initialized. Click 'Next Gen' to start.", anchor="w", font=("Arial", 12))
        self.update_plot()

    def draw_chromosome(self, x, y, binary, label="", highlight_idx=None, crossover_at=None, color_mode="binary"):
        box_size = 12
        self.vis_canvas.create_text(x - 10, y + box_size/2, text=label, anchor="e", font=("Arial", 8))
        for i, bit in enumerate(binary):
            fill = "black" if bit == '1' else "white"
            outline = "red" if highlight_idx is not None and i in highlight_idx else "gray"
            width = 2 if highlight_idx is not None and i in highlight_idx else 1
            self.vis_canvas.create_rectangle(x + i*box_size, y, x + (i+1)*box_size, y + box_size, fill=fill, outline=outline, width=width)
        
        if crossover_at is not None:
            lx = x + crossover_at * box_size
            self.vis_canvas.create_line(lx, y - 5, lx, y + box_size + 5, fill="red", width=2, dash=(4, 2))

    def update_plot(self):
        self.ax.clear()
        x_vals = np.linspace(self.intA, self.intB, 400)
        self.ax.plot(x_vals, [self.f(x) for x in x_vals], 'b-', alpha=0.3)
        pop_x = [codificare.FROM(c) for c in self.pop]
        self.ax.scatter(pop_x, [self.f(x) for x in pop_x], color='red', s=30)
        self.ax.set_title(f"Gen {self.current_step}")
        self.canvas_plot.draw()

    def next_generation(self):
        self.vis_canvas.delete("all")
        y_ptr = 30
        
        self.vis_canvas.create_text(20, y_ptr, text=f"GENERATION {self.current_step} -> {self.current_step + 1}", anchor="w", font=("Arial", 14, "bold"), fill="darkblue")
        y_ptr += 40

        x_vals = [codificare.FROM(c) for c in self.pop]
        fits = [self.f(x) for x in x_vals]
        elite_bin, elite_fit = self.pop[np.argmax(fits)], np.max(fits)
        total_fit = sum(fits)
        probs = [f / total_fit for f in fits]
        q = [0.0]
        for p in probs: q.append(q[-1] + p)

        self.vis_canvas.create_text(20, y_ptr, text="1. SELECTION (Roulette Wheel)", anchor="w", font=("Arial", 11, "bold"))
        y_ptr += 25
        new_pop, selected_indices = [], []
        for _ in range(self.nr_sim):
            u = np.random.random()
            idx = 0
            for j in range(len(q)-1):
                if q[j] <= u < q[j+1]: idx = j; break
            new_pop.append(self.pop[idx])
            selected_indices.append(idx)

        col_w = 100 + self.l * 12 + 50
        for i, chrom in enumerate(self.pop):
            count = selected_indices.count(i)
            self.draw_chromosome(100, y_ptr + i*20, chrom, label=f"Chr {i+1}:")
            if count > 0:
                self.vis_canvas.create_text(100 + self.l*12 + 10, y_ptr + i*20 + 6, text=f"Selected x{count}", fill="green", font=("Arial", 7, "bold"), anchor="w")
        
        y_ptr += self.nr_sim * 20 + 30
        self.pop = new_pop

        self.vis_canvas.create_text(20, y_ptr, text="2. CROSSOVER", anchor="w", font=("Arial", 11, "bold"))
        y_ptr += 25
        candidates = [i for i in range(self.nr_sim) if np.random.random() < self.p_crossover]
        random.shuffle(candidates)
        if len(candidates) % 2 != 0: candidates.pop()
        
        if not candidates:
            self.vis_canvas.create_text(50, y_ptr, text="No pairs selected for crossover.", fill="gray", anchor="w")
            y_ptr += 25
        else:
            for i in range(0, len(candidates), 2):
                i1, i2 = candidates[i], candidates[i+1]
                p = random.randint(1, self.l - 1)
                c1, c2 = incrucisare.crossover(self.pop[i1], self.pop[i2], p)
                self.draw_chromosome(80, y_ptr, self.pop[i1], label=f"P1({i1+1}):", crossover_at=p)
                self.draw_chromosome(80, y_ptr + 15, self.pop[i2], label=f"P2({i2+1}):", crossover_at=p)
                self.vis_canvas.create_line(80 + self.l*12 + 20, y_ptr + 10, 80 + self.l*12 + 50, y_ptr + 10, arrow=tk.LAST)
                self.draw_chromosome(col_w + 100, y_ptr, c1, label="C1:")
                self.draw_chromosome(col_w + 100, y_ptr + 15, c2, label="C2:")
                self.pop[i1], self.pop[i2] = c1, c2
                y_ptr += 45

        y_ptr += 20
        self.vis_canvas.create_text(20, y_ptr, text="3. MUTATION", anchor="w", font=("Arial", 11, "bold"))
        y_ptr += 25
        mutated_count = 0
        for i in range(self.nr_sim):
            b_list, m_bits = list(self.pop[i]), []
            for j in range(self.l):
                if np.random.random() < self.p_mutation:
                    b_list[j] = '1' if b_list[j] == '0' else '0'
                    m_bits.append(j)
            if m_bits:
                self.draw_chromosome(100, y_ptr, self.pop[i], label=f"Chr {i+1} Pre:")
                self.draw_chromosome(col_w + 100, y_ptr, "".join(b_list), label="Post:", highlight_idx=m_bits)
                self.pop[i] = "".join(b_list)
                y_ptr += 25
                mutated_count += 1
        
        if mutated_count == 0:
            self.vis_canvas.create_text(50, y_ptr, text="No mutations occurred.", fill="gray", anchor="w")
            y_ptr += 25

        y_ptr += 20
        self.vis_canvas.create_text(20, y_ptr, text="4. ELITISM & FINAL STATE", anchor="w", font=("Arial", 11, "bold"))
        y_ptr += 25
        
        x_final = [codificare.FROM(c) for c in self.pop]
        f_final = [self.f(x) for x in x_final]
        best_new_idx = np.argmax(f_final)
        
        if f_final[best_new_idx] < elite_fit:
            worst_idx = np.argmin(f_final)
            self.pop[worst_idx] = elite_bin
            self.vis_canvas.create_text(50, y_ptr, text=f"Elite re-introduced: Replaced Chr {worst_idx+1} with fitness {elite_fit:.4f}", fill="blue", anchor="w")
            y_ptr += 25
        else:
            self.vis_canvas.create_text(50, y_ptr, text="Elite was preserved or surpassed naturally.", fill="green", anchor="w")
            y_ptr += 25

        self.vis_canvas.create_text(50, y_ptr, text=f"Max Fitness: {max(f_final):.6f} | Avg Fitness: {sum(f_final)/self.nr_sim:.6f}", font=("Arial", 10, "bold"), anchor="w")
        y_ptr += 50

        self.current_step += 1
        self.vis_canvas.config(scrollregion=(0, 0, 800, y_ptr))
        self.update_plot()

if __name__ == "__main__":
    root = tk.Tk()
    app = GeneticAlgorithmGUI(root)
    root.mainloop()
