import numpy as np
from .tool import Tool

def matrix_calculator(matrix_data, operation):
    try:
        A = np.array(matrix_data, dtype=float)
        rows, cols = A.shape
        
        result_text = [f"### Rezultat Operație Matrice: {operation.upper()}"]
        result_text.append(f"Matricea introdusă are dimensiunea ${rows} \\times {cols}$:")
        
        # Formatare matrice în stil LaTeX bmatrix pentru aspect vizual frumos
        def to_latex_matrix(arr):
            matrix_str = " \\\\ ".join([" & ".join([f"{val:.2f}" for val in row]) for row in arr])
            return f"$$ \\begin{{bmatrix}} {matrix_str} \\end{{bmatrix}} $$"
        
        result_text.append(to_latex_matrix(A))

        if operation == "transpose":
            res = A.T
            result_text.append("**Matricea Transpusă ($A^T$):**")
            result_text.append(to_latex_matrix(res))
            
        elif operation == "determinant":
            if rows != cols:
                return "Eroare: Determinantul se poate calcula doar pentru matrici pătratice (număr rânduri = număr coloane)."
            det = np.linalg.det(A)
            result_text.append("**Determinantul ($\\det(A)$):**")
            result_text.append(f"$$ \\det(A) = {det:.4f} $$")
            
        elif operation == "inverse":
            if rows != cols:
                return "Eroare: Matricea inversă există doar pentru matrici pătratice."
            det = np.linalg.det(A)
            if abs(det) < 1e-9:
                return f"Eroare: Matricea nu este inversabilă deoarece determinantul este 0 ($\\det(A) = {det:.4f}$)."
            res = np.linalg.inv(A)
            result_text.append("**Matricea Inversă ($A^{{-1}}$):**")
            result_text.append(to_latex_matrix(res))
            
        elif operation == "eigenvalues":
            if rows != cols:
                return "Eroare: Valorile proprii se pot calcula doar pentru matrici pătratice."
            eigenvals = np.linalg.eigvals(A)
            result_text.append("**Valorile Proprii (Eigenvalues):**")
            vals_str = ", ".join([f"{val.real:.4f}" if np.isreal(val) else f"{val.real:.4f} + {val.imag:.4f}i" for val in eigenvals])
            result_text.append(f"$$ \\lambda = \\{{ {vals_str} \\}} $$")
            
        else:
            return f"Eroare: Operația '{operation}' nu este recunoscută."

        return "\n\n".join(result_text)
    except Exception as e:
        return f"Eroare la procesarea matricei: {str(e)}"

matrix_calculator_tool = Tool(
    name="matrix_calculator",
    description="Efectuează operații de algebră liniară (determinant, inversare, transpunere, valori proprii) pe o matrice.",
    parameters={
        "type": "object",
        "properties": {
            "matrix_data": {
                "type": "array",
                "items": {
                    "type": "array",
                    "items": {"type": "number"}
                },
                "description": "Matricea reprezentată ca listă de liste, de exemplu [[1, 2], [3, 4]]"
            },
            "operation": {
                "type": "string",
                "enum": ["determinant", "inverse", "transpose", "eigenvalues"],
                "description": "Operația matematică dorită"
            }
        },
        "required": ["matrix_data", "operation"]
    },
    callback=matrix_calculator
)