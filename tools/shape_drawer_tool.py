import matplotlib.pyplot as plt
import numpy as np
from .tool import Tool

def draw_2d_shape(shape_type, width=0.0, height=0.0, radius=0.0):
    try:
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.set_aspect('equal')
        ax.grid(True, linestyle='--', alpha=0.6)
        
        title_text = ""
        
        if shape_type == "circle":
            if radius <= 0: 
                return "Eroare: Raza cercului trebuie să fie strict pozitivă."
            circle = plt.Circle((0, 0), radius, color='#3b82f6', alpha=0.6, ec='#1d4ed8', lw=2)
            ax.add_patch(circle)
            limit = radius * 1.3
            ax.set_xlim(-limit, limit)
            ax.set_ylim(-limit, limit)
            title_text = f"Cerc cu raza $r = {radius}$"
            
        elif shape_type == "rectangle":
            if width <= 0 or height <= 0: 
                return "Eroare: Lățimea și înălțimea trebuie să fie pozitive."
            # Centrăm dreptunghiul în origine pentru aspect curat
            x_min, y_min = -width / 2, -height / 2
            rect = plt.Rectangle((x_min, y_min), width, height, color='#10b981', alpha=0.6, ec='#047857', lw=2)
            ax.add_patch(rect)
            x_lim = (width / 2) * 1.4
            y_lim = (height / 2) * 1.4
            ax.set_xlim(-x_lim, x_lim)
            ax.set_ylim(-y_lim, y_lim)
            title_text = f"Dreptunghi ${width} \\times {height}$"
            
        elif shape_type == "triangle":
            if width <= 0 or height <= 0: 
                return "Eroare: Baza (width) și înălțimea (height) trebuie să fie pozitive."
            # Desenăm un triunghi isoscel centrat bazat pe lățime (bază) și înălțime
            points = np.array([[-width/2, 0], [width/2, 0], [0, height]])
            tri = plt.Polygon(points, color='#8b5cf6', alpha=0.6, ec='#6d28d9', lw=2)
            ax.add_patch(tri)
            ax.set_xlim(-width * 0.8, width * 0.8)
            ax.set_ylim(-height * 0.3, height * 1.3)
            title_text = f"Triunghi cu baza = {width}, înălțimea = {height}"
        
        else:
            return f"Eroare: Tipul de formă '{shape_type}' nu este suportat."
            
        ax.set_title(title_text, fontsize=12, pad=10)
        
        # Salvăm imaginea pe disc într-un fișier fix
        output_image_path = "current_shape.png"
        plt.savefig(output_image_path, bbox_inches='tight', dpi=150)
        plt.close(fig)
        
        return f"[IMAGE_GENERATED] Forma geometrică de tip {shape_type} a fost desenată și salvată în {output_image_path}."
    except Exception as e:
        return f"Eroare la desenarea formei geometrice: {str(e)}"

shape_drawer_tool = Tool(
    name="draw_2d_shape",
    description="Generează vizual forme geometrice plane (cerc, dreptunghi, triunghi) pe bază de dimensiuni și le salvează ca imagine.",
    parameters={
        "type": "object",
        "properties": {
            "shape_type": {
                "type": "string",
                "enum": ["circle", "rectangle", "triangle"],
                "description": "Tipul figurii geometrice 2D"
            },
            "width": {"type": "number", "description": "Lățimea dreptunghiului sau baza triunghiului (implicit 0)"},
            "height": {"type": "number", "description": "Înălțimea dreptunghiului sau înălțimea triunghiului (implicit 0)"},
            "radius": {"type": "number", "description": "Raza cercului (necesară doar pentru cerc, implicit 0)"}
        },
        "required": ["shape_type"]
    },
    callback=draw_2d_shape
)