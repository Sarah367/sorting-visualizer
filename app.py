# Main + UI chrome 
import matplotlib.pyplot as plt
import random
#from aquarel import load_theme
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as animation
from matplotlib import rcParams

rcParams['animation.html'] = 'jshtml'
rcParams['animation.embed_limit'] = 50

# Colors are inspired by https://github.com/lgienapp/aquarel 
BG_COLOR = "#ffe6f2" # light pink background
CARD_COLOR = "#ffffff" # white cards
ACCENT_COLOR = "#d94d8f" # pink accent
SECONDARY_COLOR = "#f28e2b" # orange accent
TEXT_COLOR = "#2c3e50" # dark blue-gray text
SUBTLE_COLOR = "#95a5a6" # light gray for secondary text
SUCCESS_COLOR = "#ff1493" # green for sorted state

def bubble_sort_gen(arr):
    n = len(arr)

    for i in range(n):
        swapped = False
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                swapped = True
            yield arr

        if not swapped:
            break

    yield arr # Final yield of array

def bubble_sort(arr):
    n = len(arr)
    start_time = time.time()

    for i in range(n):
        swapped = False
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                swapped = True

        if not swapped:
            break
        
    end_time = time.time()
    return arr, end_time - start_time

class SortingVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Sorting Algorithm Visualizer")
        self.root.geometry("1200x800")
        self.root.configure(bg = BG_COLOR)
        self.benchmark_input = None

        self.animation = None
        self.last_frame = None # last frame?
        self.generator = None
        self.is_animating = False
        # Default speed
        self.sorting_speed = tk.IntVar(value=50)

        # We can always change the theme later.
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Configure custom style, all of this is to make the pink theme.
        self.style.configure('TFrame', background = BG_COLOR)
        self.style.configure('Card.TFrame', background=CARD_COLOR, relief = tk.RAISED, borderwidth=1)
        self.style.configure('Header.TLabel', background=BG_COLOR, foreground=TEXT_COLOR, 
                            font=('Segoe UI', 18, 'bold'))
        self.style.configure('Title.TLabel', background=CARD_COLOR, foreground=TEXT_COLOR,
                            font=('Segoe UI', 11, 'bold'))
        self.style.configure('Subtitle.TLabel', background=CARD_COLOR, foreground=SUBTLE_COLOR,
                            font=('Segoe UI', 9))
        
        self.style.configure('Accent.TButton', background=ACCENT_COLOR, foreground='white',
                            font=('Segoe UI', 10, 'bold'), borderwidth=0, focuscolor='none')
        self.style.map('Accent.TButton', background=[('active', '#bf3f7a')])

        self.style.configure('Secondary.TButton', background=SECONDARY_COLOR, foreground='white',
                            font=('Segoe UI', 10, 'bold'), borderwidth=0)
        self.style.map('Secondary.TButton', background=[('active', '#d97d26')])
        self.style.configure('TScale', background=BG_COLOR)
        self.style.configure('TEntry', fieldbackground='white', foreground=TEXT_COLOR)
        self.style.configure('TCombobox', fieldbackground='white', foreground=TEXT_COLOR)

        self.algorithm_var = tk.StringVar(value = "Bubble Sort")
        self.data_size_var = tk.IntVar(value = 10)
        self.data = []
        self.sorting_time = 0
        self.original_data = []

        self.setup_ui()

    def setup_ui(self):
        # Header
        header_frame = ttk.Frame(self.root, style='TFrame')
        header_frame.pack(fill=tk.X, padx=30, pady=(25,15))

        ttk.Label(header_frame, text="Sorting Visualizer", style='Header.TLabel').pack()
        ttk.Label(header_frame, text="Visualize and compare sorting algorithms", foreground=SUBTLE_COLOR, 
                background=BG_COLOR, font=('Segoe UI', 11)).pack(pady=(5,0))

        main_frame = ttk.Frame(self.root, style='TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)

        # Left panel - User selection
        left_frame = ttk.Frame(main_frame, style='TFrame', width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0,15))
        left_frame.pack_propagate(False)

        # Algorithm Card
        algo_card = ttk.Frame(left_frame, style='Card.TFrame')
        algo_card.pack(fill=tk.X, pady=(0,15))

        ttk.Label(algo_card, text="Select Algorithm", style='Title.TLabel').pack(anchor=tk.W,
                padx=15, pady=(15,5))
        ttk.Label(algo_card, text="Choose which algorithm to visualize", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=(0,10))

        algo_combo = ttk.Combobox(algo_card, textvariable=self.algorithm_var,
                    values=["Bubble Sort"], state="readonly", width=20)
        algo_combo.pack(fill=tk.X,padx=15, pady=(0,15))

        # Data size card
        size_card = ttk.Frame(left_frame, style='Card.TFrame')
        size_card.pack(fill=tk.X, pady=(0,15))

        ttk.Label(size_card, text="Data Size", style='Title.TLabel').pack(anchor=tk.W, padx=15, pady=(15,5))
        ttk.Label(size_card, text="Adjust the number of elements", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=(0,10))

        # Data entry and slider
        size_scale = ttk.Scale(size_card, from_=1, to=10000, variable=self.data_size_var,
                                orient=tk.HORIZONTAL, command=self.on_scale_change, length = 250)
        size_scale.pack(fill=tk.X, padx=15, pady=(0,5))

        size_entry_frame = ttk.Frame(size_card, style='Card.TFrame')
        size_entry_frame.pack(fill=tk.X, padx=15, pady=(0,15))

        ttk.Label(size_entry_frame, text="Elements:", style='Subtitle.TLabel',
                background=CARD_COLOR).pack(side=tk.LEFT, padx=(0,5))

        size_entry = ttk.Entry(size_entry_frame, textvariable=self.data_size_var, width=8)
        size_entry.pack(side=tk.LEFT)
        size_entry.bind('<Return>', self.on_entry_change)

        speed_card = ttk.Frame(left_frame, style='Card.TFrame')
        speed_card.pack(fill=tk.X, pady=(0,15))

        ttk.Label(speed_card, text="Animation Speed", style='Title.TLabel').pack(anchor=tk.W, padx=15, pady=(15,5))
        ttk.Label(speed_card, text="Adjust animation speed", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=(0,10))

        speed_scale = ttk.Scale(speed_card, from_=1, to=100, variable=self.sorting_speed,
                                orient=tk.HORIZONTAL, length=250)

        speed_scale.pack(fill=tk.X, padx=15, pady=(0,15))

        # Actions card
        action_card = ttk.Frame(left_frame, style='Card.TFrame')
        action_card.pack(fill=tk.X, pady=(0,15))

        ttk.Label(action_card, text="Actions", style='Title.TLabel').pack(anchor=tk.W, padx=15,
                pady=(15,5))
        ttk.Label(action_card, text="Generate data or start sorting", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15,
                pady=(0,10))
        
        # Buttons
        ttk.Button(action_card, text="Generate Random Data", command=self.generate_data,
                    style='Accent.TButton').pack(fill=tk.X, padx=15, pady=5)
        ttk.Button(action_card, text="Enter Custom Data", command=self.enter_custom_data,
                    style='Secondary.TButton').pack(fill=tk.X, padx=15, pady=5)
        ttk.Button(action_card, text="Animate Sort", command=self.animate_sort,
                    style='Accent.TButton').pack(fill=tk.X, padx=15, pady=5)
        ttk.Button(action_card, text="Sort Data (No Animation)", command=self.sort_data,
                    style='Secondary.TButton').pack(fill=tk.X, padx=15, pady=5)
        ttk.Button(action_card, text="Performance Analysis", command=self.show_performance,
                    style='Secondary.TButton').pack(fill=tk.X, padx=15, pady=(5,15))
        ttk.Button(action_card, text="Reset", command = self.reset,
                    style = 'Secondary.TButton').pack(fill=tk.X, padx=15, pady=(5,15))

        # Display data card
        data_card = ttk.Frame(left_frame, style='Card.TFrame')
        data_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(data_card, text="Data Values", style='Title.TLabel').pack(anchor=tk.W, padx=15, pady=(15,5))
        ttk.Label(data_card, text="Current dataset values", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=(0,10))

        text_frame = ttk.Frame(data_card, style = 'Card.TFrame')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0,15))


        
        text_frame.grid_columnconfigure(0, weight=1)
        text_frame.grid_rowconfigure(0, weight=1, minsize = 220)
        
        self.data_text = tk.Text(text_frame, height=14, font=('Consolas',9), bg=CARD_COLOR, relief=tk.FLAT, bd=0, wrap=tk.NONE)

        yscroll = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.data_text.yview)
        xscroll = ttk.Scrollbar(text_frame, orient=tk.HORIZONTAL, command=self.data_text.xview)
        self.data_text.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        self.data_text.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")

        
        # Right panel
        right_frame = ttk.Frame(main_frame, style='TFrame')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Visualization card
        viz_card = ttk.Frame(right_frame, style='Card.TFrame')
        viz_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(viz_card, text="Visualization", style = 'Title.TLabel').pack(anchor=tk.W, padx=20, pady=(20,5))
        ttk.Label(viz_card, text="Watch the algorithm in action", style = 'Subtitle.TLabel').pack(anchor=tk.W, padx=20, pady=(0,15))

        # Pink styling for chart
        plt.style.use('default')
        self.fig, self.ax= plt.subplots(figsize=(8,6), facecolor=CARD_COLOR)
        self.fig.tight_layout(pad=3.0)
        self.ax.set_facecolor(CARD_COLOR)

        # Remove chart border
        for spine in self.ax.spines.values():
            spine.set_color(SUBTLE_COLOR)
            spine.set_linewidth(0.5)
        
        self.bars = self.ax.bar(range(len(self.data)), self.data, color=ACCENT_COLOR, alpha=0.8)

        self.canvas = FigureCanvasTkAgg(self.fig, master=viz_card)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=(0,20))

        # Status bar
        status_frame = ttk.Frame(self.root, style='TFrame')
        status_frame.pack(fill=tk.X, padx=30, pady=(0,20))

        self.time_label = ttk.Label(status_frame, text="Sorting Time: N/A",
                                    font = ('Segoe UI', 12, 'bold'), foreground=ACCENT_COLOR, background = BG_COLOR)
        
        self.time_label.pack()

        self.generate_data()

    def on_scale_change(self,value):
        self.data_size_var.set(round(float(value)))

    def on_entry_change(self,event):
        # Update the slider when the user's data input changes.
        try:
            size = int(self.data_size_var.get())
            # The input size should obviously be more than 1.
            if size < 1:
                self.data_size_var.set(1)
            # We are not taking input sizes GREATER than 1000.
            elif size > 10000:
                self.data_size_var.set(10000)
        except ValueError:
            self.data_size_var.set(10)

    # Reset button 
    def reset(self):
        if not self.original_data:
            messagebox.showinfo("Info", "No original data to reset to.")
            return
        
        # Stop the animation if the user presses the reset button during it.
        if self.animation:
            self.animation.event_source.stop()
            self.is_animating = False

        # Reset the data to original data
        self.data = self.original_data.copy()
        self.update_data_display()
        self.plot_data()
        self.time_label.config(text="Sorting Time: N/A", foreground=ACCENT_COLOR)
        self.sorting_time = 0
        self.benchmark_input = None

    # Generate random numbers
    def generate_data(self):
        size = self.data_size_var.get()
        self.data = [random.randint(1, 10000) for _ in range(size)]
        self.original_data = self.data.copy()
        self.update_data_display()
        self.plot_data()
        self.time_label.config(text="Sorting Time: N/A", foreground=ACCENT_COLOR)

        if self.animation:
            self.animation.event_source.stop()
            self.is_animating = False
        self.sorting_time = 0
        self.benchmark_input = None

    # Let users enter custom data
    def enter_custom_data(self):
        self.sorting_time = 0
        self.benchmark_input = None
        try:
            input_str = simpledialog.askstring("Custom Data", "Enter numbers separated by commas:")
            if input_str:
                # Split by the commas
                custom_data = [int(x.strip()) for x in input_str.split(",")]
                
                if custom_data:
                    self.data = custom_data
                    self.original_data = self.data.copy()
                    self.data_size_var.set(len(custom_data))
                    self.update_data_display()
                    self.plot_data()
                    self.time_label.config(text="Sorting Time: N/A", foreground=ACCENT_COLOR)

                    if self.animation:
                        self.animation.event_source.stop()
                        self.is_animating = False
        
        except ValueError:
            messagebox.showerror("Error", "Please enter valid integers separated by commas.")

    def update_data_display(self):
        self.data_text.delete(1.0, tk.END)
        data_str = ", ".join(map(str, self.data))
        # if data is too long
        if len(data_str) > 60:
            chunks = [data_str[i:i+60] for i in range(0, len(data_str), 60)]
            data_str = "\n".join(chunks)
        self.data_text.insert(tk.END, data_str)

    def plot_data(self, sorted=False, current_frame=None):
        self.ax.clear()
        
        if sorted: 
            colors = [SUCCESS_COLOR] * len(self.data)
        else:
            colors = [ACCENT_COLOR] * len(self.data)

        if current_frame is not None and self.is_animating:
            colors = [ACCENT_COLOR] * len(self.data)
            if current_frame < len(self.data):
                colors[current_frame] = SECONDARY_COLOR

        self.bars = self.ax.bar(range(len(self.data)), self.data, color=colors, alpha=0.8)

        self.ax.set_title("Sorted Data" if sorted else "Unsorted Data",
                        fontsize=14, fontweight='bold', pad=15, color=TEXT_COLOR)
        self.ax.set_xlabel("Index", fontweight='bold', color=TEXT_COLOR)
        self.ax.set_ylabel("Value", fontweight='bold', color=TEXT_COLOR)

        self.ax.tick_params(colors=TEXT_COLOR)

        self.ax.grid(True, alpha=0.2, linestyle='-', color=SUBTLE_COLOR)

        for spine in self.ax.spines.values():
            spine.set_color(SUBTLE_COLOR)
            spine.set_linewidth(0.5)

        self.fig.tight_layout()
        self.canvas.draw()
    
    def update_animation(self,frame):
        try:
            arr = next(self.generator)
            self.last_frame = arr[:]
            for i, bar in enumerate(self.bars):
                bar.set_height(arr[i])
            return self.bars
        except StopIteration:
            self.is_animating = False
            if self.animation:
                self.animation.event_source.stop()
            if self.last_frame is not None:
                self.data = self.last_frame[:]

            if self.benchmark_input is not None:
                self.sorting_time = self._benchmark_current_algorithm(self.benchmark_input)
                self.time_label.config(
                    text=f"Sorting Time: {self.sorting_time:.6f} seconds.",
                    foreground = SUCCESS_COLOR
                )
            self.plot_data(sorted=True)
            return self.bars

    def _benchmark_current_algorithm(self,arr):
        if self.algorithm_var.get() == "Bubble Sort":
            start = time.time()
            _sorted, elapsed = bubble_sort(arr.copy())
            return elapsed
        return 0.0

    def animate_sort(self):
        if not self.data:
            messagebox.showwarning("Warning", "No data to sort.")
            return

        if self.is_animating:
            messagebox.showinfo("Info", "Animation is already running!")
            return
        
        self.benchmark_input = self.data.copy()
        self.sorting_time = 0
        self.time_label.config(text="Sorting Time: N/A", foreground=ACCENT_COLOR)

        # Reset to original data if everything is sorted
        # if self.data != self.original_data:
        #     self.data = self.original_data.copy()
        #     self.update_data_display()
        #     self.plot_data()

        # Create generator
        if self.algorithm_var.get() == "Bubble Sort":
            self.last_frame = None
            self.generator = bubble_sort_gen(self.data.copy())

        # Animation starting
        self.is_animating = True
        interval = max(1, 101 - self.sorting_speed.get())
        self.animation = animation.FuncAnimation(
            self.fig,
            self.update_animation,
            interval=interval,
            blit=False,
            repeat = False,
            cache_frame_data = False
        )
        self.canvas.draw()


    def sort_data(self):
        if not self.data:
            messagebox.showwarning("Warning", "No data to sort!")
            return

        # Make copy of data and keep the original data.
        data_to_sort = self.data.copy()

        # Do bubble sort.
        if self.algorithm_var.get() == "Bubble Sort":
            sorted_data, self.sorting_time = bubble_sort(data_to_sort)

        # Update the data with the sorted data...
        self.data = sorted_data
        self.update_data_display()
        self.plot_data(sorted=True)

        # Update the time.
        self.time_label.config(text=f"Sorting Time: {self.sorting_time: .6f} seconds.",
                            foreground=SUCCESS_COLOR)

    def show_performance(self):
        if self.sorting_time == 0:
            messagebox.showinfo("Info", "Please sort the data first to see performance metrics.")
            return
        if self.sorting_time == 0:
            source = self.benchmark_input if self.benchmark_input is not None else self.data
            if not source:
                messagebox.showInfo("Info", "Please sort or animate first to have data to benchmark.")
                return
            self.sorting_time = self._benchmark_current_algorithm(source)
            self.time_label.config(
                text=f"Sorting Time: {self.sorting_time:.6f} seconds",
                foreground=SUCCESS_COLOR
            )

        # Create the performance window
        perf_window = tk.Toplevel(self.root)
        perf_window.title("Algorithm Performance")
        perf_window.geometry("500x400")
        perf_window.configure(bg=BG_COLOR)
        perf_window.resizable(False,False)

        perf_window.transient(self.root)
        perf_window.grab_set()

        ttk.Label(perf_window, text="Algorithm Performance",
                style='Header.TLabel').pack(pady=(20,10))

        content_frame = ttk.Frame(perf_window, style='TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)

        perf_card = ttk.Frame(content_frame, style='Card.TFrame')
        perf_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(perf_card, text="Performance Metrics", style='Title.TLabel').pack(anchor=tk.W, padx=20, pady=(20,5))

        # Metrics
        metrics_frame = ttk.Frame(perf_card, style='Card.TFrame')
        metrics_frame.pack(fill=tk.X, padx=20, pady=10)

        # Show the sorting time of algorithm.
        ttk.Label(metrics_frame, text=f"Algorithm: {self.algorithm_var.get()}",
                style='Title.TLabel').pack(anchor=tk.W, pady=5)
        ttk.Label(metrics_frame, text=f"Data Size: {len(self.data)} elements",
                style='Title.TLabel').pack(anchor=tk.W, pady=5)
        ttk.Label(metrics_frame, text=f"Sorting Time: {self.sorting_time:.6f} seconds",
                style='Title.TLabel', foreground= SUCCESS_COLOR).pack(anchor=tk.W, pady=5)
        
        ttk.Label(perf_card, text="Time Complexity", style='Title.TLabel').pack(anchor=tk.W, padx=20, pady=(20,5))

        complexity_frame = ttk.Frame(perf_card, style='Card.TFrame')
        complexity_frame.pack(fill=tk.W, padx=20, pady=(0,20))
        
        # Show complexity.
        complexity_text = """
        Bubble Sort Complexity:
        - Worst Case: O(n^2)
        - Best Case: O(n)
        - Average case: O(n^2)
        """
        ttk.Label(complexity_frame, text=complexity_text,
                font=('Consolas', 10), background=CARD_COLOR,
                justify=tk.LEFT).pack(anchor=tk.W, padx=10, pady=10)

        # Close the button.
        ttk.Button(perf_card, text="Close", command=perf_window.destroy,
                    style='Accent.TButton').pack(pady=20)

if __name__ == "__main__":
    root = tk.Tk()
    app = SortingVisualizer(root)
    root.mainloop()

