import tkinter as tk
from tkinter import filedialog, messagebox
import csv
import json
from PIL import Image, ImageTk
import os

class ImagePointMarker:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Point Marker - Pixel Coordinates")
        self.root.geometry("1200x800")
        
        # Variables
        self.image_path = None
        self.image = None
        self.original_image = None
        self.photo = None
        self.points = []  # Список точек (словари)
        self.next_point_id = 1  # Следующий доступный ID
        
        # Canvas for image
        self.canvas = tk.Canvas(self.root, bg="gray", cursor="cross")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Control panel
        control_frame = tk.Frame(self.root, width=300, bg="#f0f0f0")
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        control_frame.pack_propagate(False)
        
        # Buttons
        tk.Button(control_frame, text="Open Image", command=self.open_image, 
                 bg="#4CAF50", fg="white", font=("Arial", 12), height=2).pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(control_frame, text="Save Points (CSV)", command=self.save_csv,
                 bg="#2196F3", fg="white", font=("Arial", 12), height=2).pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(control_frame, text="Save Points (JSON)", command=self.save_json,
                 bg="#9C27B0", fg="white", font=("Arial", 12), height=2).pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(control_frame, text="Clear Points", command=self.clear_points,
                 bg="#FF9800", fg="white", font=("Arial", 12), height=2).pack(pady=10, padx=20, fill=tk.X)
        
        tk.Button(control_frame, text="Load Points", command=self.load_points,
                 bg="#607D8B", fg="white", font=("Arial", 12), height=2).pack(pady=10, padx=20, fill=tk.X)
        
        # Coordinate display
        coord_frame = tk.Frame(control_frame, bg="#f0f0f0")
        coord_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(coord_frame, text="Mouse Position:", font=("Arial", 10, "bold"), 
                bg="#f0f0f0").pack(anchor=tk.W)
        
        self.coord_label = tk.Label(coord_frame, text="X: -, Y: -", font=("Courier", 10), 
                                   bg="#f0f0f0", anchor=tk.W)
        self.coord_label.pack(fill=tk.X)
        
        self.pixel_label = tk.Label(coord_frame, text="Pixel: -, -", font=("Courier", 10), 
                                   bg="#f0f0f0", anchor=tk.W)
        self.pixel_label.pack(fill=tk.X)
        
        # Points list
        tk.Label(control_frame, text="Marked Points:", font=("Arial", 14, "bold"), 
                bg="#f0f0f0").pack(pady=(10, 5))
        
        self.points_listbox = tk.Listbox(control_frame, height=15, font=("Courier", 10))
        self.points_listbox.pack(pady=5, padx=20, fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_label = tk.Label(control_frame, text="No image loaded", 
                                    bg="#f0f0f0", font=("Arial", 10))
        self.status_label.pack(pady=10, padx=20, fill=tk.X)
        
        # Image position and bounds
        self.image_x = 0
        self.image_y = 0
        self.image_left = 0
        self.image_top = 0
        self.image_right = 0
        self.image_bottom = 0
        
        # Bind mouse events
        self.canvas.bind("<Button-1>", self.add_point)
        self.canvas.bind("<Button-3>", self.delete_nearest_point)
        self.canvas.bind("<Motion>", self.update_mouse_coords)
        
        # Bind zoom events
        self.canvas.bind("<MouseWheel>", self.zoom)  # Windows
        self.canvas.bind("<Button-4>", self.zoom)    # Linux scroll up
        self.canvas.bind("<Button-5>", self.zoom)    # Linux scroll down
        
        # Bind pan events
        self.canvas.bind("<B2-Motion>", self.pan)  # Middle mouse button drag
        self.canvas.bind("<Button-2>", self.start_pan)  # Middle mouse button press
        
        # Variables for zoom and pan
        self.scale = 1.0
        self.image_on_canvas = None
        self.pan_start_x = 0
        self.pan_start_y = 0
        
        # Update canvas size when window resized
        self.canvas.bind("<Configure>", self.on_canvas_resize)
    
    def open_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff")]
        )
        if file_path:
            self.image_path = file_path
            self.load_image()
            self.status_label.config(text=f"Loaded: {os.path.basename(file_path)}")
    
    def load_image(self):
        self.image = Image.open(self.image_path)
        self.original_image = self.image.copy()
        self.scale = 1.0
        self.display_image()
        self.clear_points()
    
    def display_image(self):
        if not self.image:
            return
            
        # Resize image for display
        display_width = int(self.original_image.width * self.scale)
        display_height = int(self.original_image.height * self.scale)
        display_image = self.original_image.resize((display_width, display_height), Image.Resampling.NEAREST)
        
        self.photo = ImageTk.PhotoImage(display_image)
        
        # Clear canvas and display image
        self.canvas.delete("all")
        
        # Center image on canvas
        self.image_x = self.canvas.winfo_width() // 2
        self.image_y = self.canvas.winfo_height() // 2
        
        self.image_on_canvas = self.canvas.create_image(
            self.image_x,
            self.image_y,
            image=self.photo,
            anchor=tk.CENTER
        )
        
        # Update image bounds
        self.update_image_bounds()
        
        # Redraw points
        self.redraw_all_points()
    
    def update_image_bounds(self):
        """Update the bounding box of the displayed image"""
        img_width = self.original_image.width * self.scale
        img_height = self.original_image.height * self.scale
        
        self.image_left = self.image_x - img_width // 2
        self.image_top = self.image_y - img_height // 2
        self.image_right = self.image_left + img_width
        self.image_bottom = self.image_top + img_height
    
    def on_canvas_resize(self, event):
        if self.image:
            # Re-center image
            self.image_x = event.width // 2
            self.image_y = event.height // 2
            self.display_image()
    
    def update_mouse_coords(self, event):
        """Update mouse coordinates display"""
        if not self.image:
            return
        
        # Canvas coordinates
        self.coord_label.config(text=f"Canvas: {event.x}, {event.y}")
        
        # Calculate pixel coordinates
        pixel_x, pixel_y = self.canvas_to_pixel(event.x, event.y)
        
        if pixel_x is not None:
            self.pixel_label.config(text=f"Pixel: {pixel_x}, {pixel_y}")
        else:
            self.pixel_label.config(text="Pixel: -, -")
    
    def canvas_to_pixel(self, canvas_x, canvas_y):
        """Convert canvas coordinates to pixel coordinates"""
        if (self.image_left <= canvas_x <= self.image_right and 
            self.image_top <= canvas_y <= self.image_bottom):
            
            # Calculate pixel coordinates (целые числа!)
            pixel_x = int((canvas_x - self.image_left) / self.scale)
            pixel_y = int((canvas_y - self.image_top) / self.scale)
            
            # Ensure within image bounds
            pixel_x = max(0, min(pixel_x, self.original_image.width - 1))
            pixel_y = max(0, min(pixel_y, self.original_image.height - 1))
            
            return pixel_x, pixel_y
        return None, None
    
    def get_next_available_id(self):
        """Возвращает следующий доступный ID, пропуская уже занятые"""
        # Находим все используемые ID
        used_ids = {point['id'] for point in self.points}
        
        # Ищем минимальное свободное число, начиная с 1
        candidate = 1
        while candidate in used_ids:
            candidate += 1
        
        return candidate
    
    def add_point(self, event):
        if not self.image:
            messagebox.showwarning("No Image", "Please open an image first!")
            return
        
        # Get pixel coordinates
        pixel_x, pixel_y = self.canvas_to_pixel(event.x, event.y)
        
        if pixel_x is not None:
            # Используем следующий доступный ID
            point_id = self.get_next_available_id()
            
            point = {
                'id': point_id,
                'x': pixel_x,  # Целое число - номер пикселя
                'y': pixel_y,  # Целое число - номер пикселя
                'canvas_x': event.x,
                'canvas_y': event.y,
                'scale': self.scale
            }
            
            self.points.append(point)
            self.draw_point(point)
            self.update_points_list()
        else:
            messagebox.showwarning("Outside Image", "Click inside the image area!")
    
    def draw_point(self, point):
        """Draw a point on the canvas"""
        radius = 6
        
        # Draw crosshair for better precision
        cross_size = 10
        # Horizontal line
        line1 = self.canvas.create_line(
            point['canvas_x'] - cross_size,
            point['canvas_y'],
            point['canvas_x'] + cross_size,
            point['canvas_y'],
            fill='red',
            width=2,
            tags=f"cross_{point['id']}"
        )
        # Vertical line
        line2 = self.canvas.create_line(
            point['canvas_x'],
            point['canvas_y'] - cross_size,
            point['canvas_x'],
            point['canvas_y'] + cross_size,
            fill='red',
            width=2,
            tags=f"cross_{point['id']}"
        )
        
        # Draw circle
        circle = self.canvas.create_oval(
            point['canvas_x'] - radius,
            point['canvas_y'] - radius,
            point['canvas_x'] + radius,
            point['canvas_y'] + radius,
            outline='red',
            width=2,
            fill='',
            tags=f"point_{point['id']}"
        )
        
        # Draw point label
        label = self.canvas.create_text(
            point['canvas_x'] + radius + 5,
            point['canvas_y'] - radius - 5,
            text=str(point['id']),
            fill='red',
            font=("Arial", 10, "bold"),
            tags=f"label_{point['id']}"
        )
        
        # Store canvas IDs in point dictionary
        point['canvas_ids'] = (line1, line2, circle, label)
    
    def redraw_all_points(self):
        """Redraw all points after zoom/pan"""
        if not self.image:
            return
        
        # Clear existing point drawings
        for point in self.points:
            for canvas_id in point.get('canvas_ids', []):
                self.canvas.delete(canvas_id)
        
        # Recalculate canvas positions and redraw
        for point in self.points:
            # Recalculate canvas coordinates based on current scale and image position
            pixel_x = point['x']
            pixel_y = point['y']
            
            # Convert pixel coordinates back to canvas coordinates
            point['canvas_x'] = self.image_left + (pixel_x * self.scale)
            point['canvas_y'] = self.image_top + (pixel_y * self.scale)
            point['scale'] = self.scale
            
            self.draw_point(point)
    
    def delete_nearest_point(self, event):
        if not self.points:
            return
            
        # Find nearest point
        nearest_point = min(self.points, 
                          key=lambda p: ((p['canvas_x'] - event.x)**2 + (p['canvas_y'] - event.y)**2)**0.5)
        
        # Check if click is close enough to a point
        distance = ((nearest_point['canvas_x'] - event.x)**2 + (nearest_point['canvas_y'] - event.y)**2)**0.5
        if distance < 20:  # 20 pixels threshold
            # Remove from canvas
            for canvas_id in nearest_point.get('canvas_ids', []):
                self.canvas.delete(canvas_id)
            
            # Remove from points list
            self.points.remove(nearest_point)
            self.update_points_list()
            
            # НЕ увеличиваем next_point_id, чтобы освободившийся ID мог быть использован снова
            # При удалении точки мы просто освобождаем её ID для повторного использования
    
    def update_points_list(self):
        self.points_listbox.delete(0, tk.END)
        for point in sorted(self.points, key=lambda p: p['id']):
            self.points_listbox.insert(tk.END, f"Point {point['id']}: ({point['x']}, {point['y']})")
    
    def save_csv(self):
        if not self.points:
            messagebox.showwarning("No Points", "No points to save!")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=os.path.splitext(os.path.basename(self.image_path))[0],
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(['Point_ID', 'Pixel_X', 'Pixel_Y'])
                    # Сохраняем точки, отсортированные по ID
                    for point in sorted(self.points, key=lambda p: p['id']):
                        writer.writerow([point['id'], point['x'], point['y']])
                messagebox.showinfo("Success", f"Points saved to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def save_json(self):
        if not self.points:
            messagebox.showwarning("No Points", "No points to save!")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Сохраняем точки, отсортированные по ID
                sorted_points = sorted(self.points, key=lambda p: p['id'])
                data = {
                    'image': self.image_path,
                    'image_width': self.original_image.width,
                    'image_height': self.original_image.height,
                    'points': [{'id': p['id'], 'x': int(p['x']), 'y': int(p['y'])} for p in sorted_points]
                }
                with open(file_path, 'w', encoding='utf-8') as file:
                    json.dump(data, file, indent=2)
                messagebox.showinfo("Success", f"Points saved to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
    
    def load_points(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
            
        try:
            # Очищаем текущие точки
            self.clear_points()
            
            if file_path.endswith('.csv'):
                self.load_csv_points(file_path)
            elif file_path.endswith('.json'):
                self.load_json_points(file_path)
            else:
                messagebox.showerror("Error", "Unsupported file format!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {str(e)}")
    
    def load_csv_points(self, file_path):
        points_from_file = []
        max_id = 0
        
        with open(file_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 3:
                    point_id = int(row[0])
                    x = int(row[1])  # Целое число
                    y = int(row[2])  # Целое число
                    
                    points_from_file.append({'id': point_id, 'x': x, 'y': y})
                    max_id = max(max_id, point_id)
        
        # Загружаем точки
        for point_data in points_from_file:
            # Calculate canvas coordinates
            canvas_x = self.image_left + (point_data['x'] * self.scale)
            canvas_y = self.image_top + (point_data['y'] * self.scale)
            
            point = {
                'id': point_data['id'],
                'x': point_data['x'],
                'y': point_data['y'],
                'canvas_x': canvas_x,
                'canvas_y': canvas_y,
                'scale': self.scale
            }
            self.points.append(point)
            self.draw_point(point)
        
        self.update_points_list()
        # Устанавливаем следующий ID как максимальный + 1
        self.next_point_id = max_id + 1 if points_from_file else 1
        messagebox.showinfo("Success", f"Loaded {len(points_from_file)} points from {file_path}")
    
    def load_json_points(self, file_path):
        points_from_file = []
        max_id = 0
        
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            
            for point_data in data['points']:
                point_id = point_data['id']
                x = int(point_data['x'])  # Целое число
                y = int(point_data['y'])  # Целое число
                
                points_from_file.append({'id': point_id, 'x': x, 'y': y})
                max_id = max(max_id, point_id)
        
        # Загружаем точки
        for point_data in points_from_file:
            # Calculate canvas coordinates
            canvas_x = self.image_left + (point_data['x'] * self.scale)
            canvas_y = self.image_top + (point_data['y'] * self.scale)
            
            point = {
                'id': point_data['id'],
                'x': point_data['x'],
                'y': point_data['y'],
                'canvas_x': canvas_x,
                'canvas_y': canvas_y,
                'scale': self.scale
            }
            self.points.append(point)
            self.draw_point(point)
        
        self.update_points_list()
        # Устанавливаем следующий ID как максимальный + 1
        self.next_point_id = max_id + 1 if points_from_file else 1
        messagebox.showinfo("Success", f"Loaded {len(points_from_file)} points from {file_path}")
    
    def clear_points(self):
        # Clear from canvas
        for point in self.points:
            for canvas_id in point.get('canvas_ids', []):
                self.canvas.delete(canvas_id)
        
        # Clear list
        self.points = []
        self.next_point_id = 1  # Сбрасываем счетчик
        self.update_points_list()
    
    def zoom(self, event):
        if not self.image:
            return
            
        # Determine zoom factor
        zoom_factor = 1.1
        if event.delta > 0 or event.num == 4:  # Zoom in
            self.scale *= zoom_factor
        else:  # Zoom out
            self.scale /= zoom_factor
        
        # Limit zoom
        self.scale = max(0.1, min(self.scale, 20.0))
        
        # Update image display
        self.display_image()
    
    def start_pan(self, event):
        self.pan_start_x = event.x
        self.pan_start_y = event.y
    
    def pan(self, event):
        if not self.image:
            return
            
        # Calculate movement
        dx = event.x - self.pan_start_x
        dy = event.y - self.pan_start_y
        
        # Move image
        self.canvas.move(self.image_on_canvas, dx, dy)
        self.image_x += dx
        self.image_y += dy
        self.update_image_bounds()
        
        # Move all points
        for point in self.points:
            point['canvas_x'] += dx
            point['canvas_y'] += dy
            for canvas_id in point.get('canvas_ids', []):
                self.canvas.move(canvas_id, dx, dy)
        
        self.pan_start_x = event.x
        self.pan_start_y = event.y

def main():
    root = tk.Tk()
    app = ImagePointMarker(root)
    root.mainloop()

if __name__ == "__main__":
    main()