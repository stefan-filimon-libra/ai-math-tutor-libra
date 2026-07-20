from .tool import Tool


def step_by_step_solver(equation_type, a, b, c=0):
    try:
        a, b, c = float(a), float(b), float(c)
        if a == 0:
            if equation_type == "linear":
                return "Eroare: Coeficientul 'a' nu poate fi 0 într-o ecuație liniară."
            else:
                return "Eroare: Coeficientul 'a' nu poate fi 0 într-o ecuație de gradul II (devine liniară)."

        steps = []
        if equation_type == "linear":
            steps.append(f"### Rezolvare Ecuație Liniară: ${a}x + {b} = 0$")
            steps.append("**Pasul 1:** Izolăm termenul cu $x$. Scădem ${b}$ din ambele părți:")
            steps.append(f"$$ {a}x = {-b} $$")
            steps.append(f"**Pasul 2:** Împărțim ambele părți la coeficientul lui $x$ ($a = {a}$):")
            sol = -b / a
            steps.append(f"$$ x = \\frac{{{-b}}}{{{a}}} = {sol:.4f} $$")
            steps.append(f"**Soluție Finală:** $x = {sol:.4f}$")

        elif equation_type == "quadratic":
            steps.append(f"### Rezolvare Ecuație de Gradul II: ${a}x^2 + {b}x + {c} = 0$")
            steps.append("**Pasul 1:** Identificăm coeficienții:")
            steps.append(f"$$ a = {a}, \\quad b = {b}, \\quad c = {c} $$")

            steps.append("**Pasul 2:** Calculăm discriminantul Delta ($\\Delta = b^2 - 4ac$):")
            delta = (b ** 2) - (4 * a * c)
            steps.append(f"$$ \\Delta = ({b})^2 - 4 \\cdot ({a}) \\cdot ({c}) $$")
            steps.append(f"$$ \\Delta = {b**2} - {4*a*c} = {delta} $$")

            steps.append("**Pasul 3:** Determinăm rădăcinile în funcție de valoarea lui $\\Delta$:")
            if delta > 0:
                steps.append("Deoarece $\\Delta > 0$, ecuația are două rădăcini reale distincte, folosind formula $x_{1,2} = \\frac{-b \\pm \\sqrt{\\Delta}}{2a}$:")
                x1 = (-b + (delta ** 0.5)) / (2 * a)
                x2 = (-b - (delta ** 0.5)) / (2 * a)
                steps.append(f"$$ x_1 = \\frac{{{-b} + \\sqrt{{{delta}}}}}{{2 \\cdot {a}}} = {x1:.4f} $$")
                steps.append(f"$$ x_2 = \\frac{{{-b} - \\sqrt{{{delta}}}}}{{2 \\cdot {a}}} = {x2:.4f} $$")
                steps.append(f"**Soluții Finale:** $x_1 = {x1:.4f}$ și $x_2 = {x2:.4f}$")
            elif delta == 0:
                steps.append("Deoarece $\\Delta = 0$, ecuația are o singură rădăcină reală dublă ($x = \\frac{-b}{2a}$):")
                x = -b / (2 * a)
                steps.append(f"$$ x = \\frac{{{-b}}}{{2 \\cdot {a}}} = {x:.4f} $$")
                steps.append(f"**Soluție Finală:** $x = {x:.4f}$")
            else:
                steps.append(f"Deoarece $\\Delta < 0$ (${delta}$), ecuația nu are rădăcini reale, ci două soluții complexe conjugate ($x_{{1,2}} = \\frac{{-b \\pm i\\sqrt{{-\\Delta}}}}{{2a}}$):")
                real_part = -b / (2 * a)
                imag_part = (abs(delta) ** 0.5) / (2 * a)
                steps.append(f"$$ x_1 = {real_part:.4f} + {imag_part:.4f}i $$")
                steps.append(f"$$ x_2 = {real_part:.4f} - {imag_part:.4f}i $$")
                steps.append("**Soluții Complexe:** $x_1$ și $x_2$ aparțin mulțimii $\\mathbb{C}$")

        return "\n\n".join(steps)
    except Exception as e:
        return f"Eroare la rezolvarea ecuației: {str(e)}"


step_by_step_solver_tool = Tool(
    name="step_by_step_solver",
    description="INSTRUMENT OBLIGATORIU pentru rezolvarea ORICĂREI ecuații algebrice liniare (ax+b=0) sau de gradul II (ax^2+bx+c=0). Apeleaază MEREU acest tool când primești o ecuație, nu încerca niciodată să o rezolvi manual în text!",
    parameters={
        "type": "object",
        "properties": {
            "equation_type": {
                "type": "string",
                "enum": ["linear", "quadratic"],
                "description": "Tipul ecuației: 'linear' pentru ax+b=0 sau 'quadratic' pentru ax^2+bx+c=0",
            },
            "a": {"type": "number", "description": "Coeficientul 'a' (lângă x^2 sau x)"},
            "b": {"type": "number", "description": "Coeficientul 'b' (lângă x sau termen liber)"},
            "c": {"type": "number", "description": "Coeficientul 'c' (termenul liber pentru gradul II, implicit 0)"},
        },
        "required": ["equation_type", "a", "b"],
    },
    callback=step_by_step_solver,
)